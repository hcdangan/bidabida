"""LangGraph planner for the BidaBida bid-readiness workflow."""

from __future__ import annotations

import json
from datetime import date
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.agent.router import ModelRouter
from app.guardrails.injection import InjectionClassifier
from app.guardrails.output_validation import validate_report
from app.guardrails.pii import redact
from app.logging import get_logger
from app.prompts.extraction import build_extraction_messages
from app.report.builder import ReportBuilder
from app.schemas.checks import CheckResult, CheckStatus
from app.schemas.document import DocumentInput, ExtractedDocument, ExtractedField
from app.schemas.profile import SupplierProfile
from app.schemas.report import Report
from app.tools.capacity import CapacityInput
from app.tools.deadline import DeadlineInput
from app.tools.documents import DocumentsInput
from app.tools.eligibility import EligibilityInput
from app.tools.rules import RulesInput
from app.tools.tender import TenderInput

TOOL_ALLOWLIST: tuple[str, ...] = (
    "check_eligibility",
    "check_deadline",
    "check_documents",
    "check_budget_capacity",
    "check_tender_compliance",
    "lookup_rules",
)

EXTRACTION_SCHEMA = """Return one JSON object:
{"fields": [{"name": "...", "value": ..., "confidence": 0.0, "evidence": "..."}]}
Use only these names, and only when the document states them:
- advertisement_start, deadline (ISO dates, YYYY-MM-DD)
- abc_php, bid_security_php, performance_security_php (numbers, in pesos)
- pcab_level (integer), pcab_expiry (ISO date)
- documents_required (list of document names)
- eligibility_requirements (list of requirement names)
- evaluation_criteria_disclosed (boolean), bac_composition (text), bid_security_rules (text)
Omit a name or set its value to null when it is not stated. Never invent a value."""

DATE_KEYS: tuple[str, ...] = ("advertisement_start", "deadline")
AMOUNT_KEYS: tuple[str, ...] = ("abc_php", "bid_security_php", "performance_security_php")
RETRIEVAL_STOPWORDS = "eligibility requirements advertisement deadline documents bid security"

logger = get_logger(__name__)


class PlannerState(TypedDict, total=False):
    document: DocumentInput
    profile: SupplierProfile | None
    extracted: ExtractedDocument | None
    query: str
    passages: list[dict[str, Any]]
    tool_names: list[str]
    results: list[CheckResult]
    report: Report | None
    issues: list[str]
    clarification: str | None
    refusal: str | None
    escalation: str | None
    retries: int
    final: Report | str | None


def field_values(extracted: ExtractedDocument | None) -> dict[str, Any]:
    """Flatten the extracted fields into a name to value mapping."""
    if extracted is None:
        return {}
    return {field.name: field.value for field in extracted.fields}


def as_date(value: Any) -> date | None:
    if isinstance(value, date):
        return value
    if value is None:
        return None
    try:
        return date.fromisoformat(str(value).strip()[:10])
    except ValueError:
        return None


def as_amount(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    kept = "".join(ch for ch in str(value) if ch.isdigit() or ch in ".-")
    try:
        return float(kept)
    except ValueError:
        return None


def as_bool(value: Any) -> bool | None:
    if value is None or isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"true", "yes", "y", "1"}:
        return True
    if text in {"false", "no", "n", "0"}:
        return False
    return None


def as_text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def unverifiable(name: str, summary: str) -> CheckResult:
    """A check that could not run, kept visible in the report."""
    return CheckResult(
        check=name,
        status=CheckStatus.UNVERIFIABLE,
        summary=summary,
        items=[],
        citations=[],
    )


class Planner:
    """Deterministic workflow: guard, extract, retrieve, check, synthesize, validate."""

    def __init__(
        self,
        model_router: ModelRouter | None,
        tools: dict[str, Any],
        retriever: Any,
        report_builder: ReportBuilder,
        *,
        classifier: InjectionClassifier | None = None,
        holidays: list[date] | None = None,
        max_retries: int = 1,
        top_k: int = 5,
    ) -> None:
        self.model_router = model_router
        self.tools = tools
        self.retriever = retriever
        self.report_builder = report_builder
        self.classifier = classifier or InjectionClassifier()
        self.holidays = list(holidays or [])
        self.max_retries = max_retries
        self.top_k = top_k
        self.graph: Any = self._build_graph()

    def _build_graph(self) -> Any:
        workflow: Any = StateGraph(PlannerState)
        for name, node in (
            ("guard", self._guard),
            ("extract", self._extract),
            ("confirm", self._confirm),
            ("retrieve", self._retrieve),
            ("run_tools", self._run_tools),
            ("synthesize", self._synthesize),
            ("validate", self._validate),
            ("respond", self._respond),
            ("clarify", self._clarify),
            ("refuse", self._refuse),
            ("escalate", self._escalate),
        ):
            workflow.add_node(name, node)
        workflow.add_edge(START, "guard")
        workflow.add_conditional_edges(
            "guard", self._route_guard, {"extract": "extract", "refuse": "refuse"}
        )
        workflow.add_edge("extract", "confirm")
        workflow.add_conditional_edges(
            "confirm", self._route_confirm, {"clarify": "clarify", "retrieve": "retrieve"}
        )
        workflow.add_edge("retrieve", "run_tools")
        workflow.add_edge("run_tools", "synthesize")
        workflow.add_edge("synthesize", "validate")
        workflow.add_conditional_edges(
            "validate",
            self._route_validate,
            {"synthesize": "synthesize", "respond": "respond", "escalate": "escalate"},
        )
        workflow.add_edge("respond", END)
        workflow.add_edge("clarify", END)
        workflow.add_edge("refuse", END)
        workflow.add_edge("escalate", END)
        return workflow.compile()

    async def _guard(self, state: PlannerState) -> dict[str, Any]:
        """Input guardrails: block injections, redact PII before any model call."""
        text = state["document"].text or ""
        result = self.classifier.is_injected(text)
        if result.flagged:
            return {
                "refusal": (
                    "I cannot process this request because the safety filter flagged it as a "
                    f"prompt-injection attempt ({result.reason}). Paste the bidding document or "
                    "TOR text instead."
                )
            }
        redacted = redact(text)
        if redacted.findings:
            return {"document": state["document"].model_copy(update={"text": redacted.redacted})}
        return {}

    def _route_guard(self, state: PlannerState) -> str:
        return "refuse" if state.get("refusal") else "extract"

    async def _extract(self, state: PlannerState) -> dict[str, Any]:
        document = state["document"]
        if not (document.text or "").strip():
            return {"extracted": ExtractedDocument(fields=[], warnings=["empty document"])}
        if self.model_router is None:
            return {"extracted": ExtractedDocument(fields=[], warnings=["no model configured"])}
        messages = build_extraction_messages(document.text, EXTRACTION_SCHEMA)
        try:
            response = await self.model_router.complete(messages, json_mode=True, max_tokens=1024)
            data: Any = json.loads(response.text)
            raw_fields = data.get("fields", []) if isinstance(data, dict) else []
            fields = [
                ExtractedField(
                    name=str(item["name"]),
                    value=item.get("value"),
                    confidence=float(item.get("confidence", 0.5)),
                    evidence=item.get("evidence"),
                )
                for item in raw_fields
                if isinstance(item, dict) and item.get("name")
            ]
        except Exception as exc:  # a provider or JSON failure must not crash the request
            logger.warning("extract.failed", error=f"{type(exc).__name__}: {exc}")
            return {
                "extracted": ExtractedDocument(
                    fields=[], warnings=["the model could not read the document"]
                )
            }
        return {"extracted": ExtractedDocument(fields=fields)}

    async def _confirm(self, state: PlannerState) -> dict[str, Any]:
        extracted = state.get("extracted")
        if extracted is None or not extracted.fields:
            warnings = "; ".join(extracted.warnings) if extracted else "no extraction"
            return {
                "clarification": (
                    "I could not find the eligibility, deadline, or budget requirements in the "
                    f"document ({warnings}). Paste the bidding document or TOR text and try again."
                )
            }
        return {}

    def _route_confirm(self, state: PlannerState) -> str:
        return "clarify" if state.get("clarification") else "retrieve"

    async def _retrieve(self, state: PlannerState) -> dict[str, Any]:
        query = self._build_query(state.get("extracted"))
        passages: list[dict[str, Any]] = []
        if self.retriever is not None and query:
            try:
                passages = list(self.retriever.retrieve(query, top_k=self.top_k))
            except Exception:  # the corpus is optional; the checks still run
                passages = []
        return {"query": query, "passages": passages}

    def _build_query(self, extracted: ExtractedDocument | None) -> str:
        values = field_values(extracted)
        names = [name for name in values if values[name] is not None]
        return " ".join([*names, RETRIEVAL_STOPWORDS]).strip()

    async def _run_tools(self, state: PlannerState) -> dict[str, Any]:
        values = field_values(state.get("extracted"))
        results: list[CheckResult] = []
        for name in TOOL_ALLOWLIST:
            tool = self.tools.get(name)
            if tool is None:
                results.append(unverifiable(name, "tool is not registered"))
                continue
            payload = self._payload(name, state, values)
            if payload is None:
                results.append(
                    unverifiable(name, "the document did not provide the required inputs")
                )
                continue
            try:
                results.append(await tool.run(payload))
            except Exception as exc:  # a failing tool must not lose the other checks
                results.append(unverifiable(name, f"tool error: {type(exc).__name__}: {exc}"))
        return {"results": results, "tool_names": list(TOOL_ALLOWLIST)}

    def _payload(self, name: str, state: PlannerState, values: dict[str, Any]) -> Any:
        """Build the typed tool input, or None when the document lacks the inputs."""
        profile = state.get("profile")
        if name == "check_eligibility":
            requirements: list[dict[str, Any]] = []
            if values.get("pcab_level") is not None:
                requirements.append({"type": "pcab_level", "required": values["pcab_level"]})
            extra = values.get("eligibility_requirements")
            if isinstance(extra, list):
                for item in extra:
                    if isinstance(item, str):
                        requirements.append({"type": item, "required": None})
                    elif isinstance(item, dict) and item.get("type"):
                        requirements.append(
                            {"type": str(item["type"]), "required": item.get("required")}
                        )
            profile_dict = profile.model_dump(mode="json") if profile else {}
            return EligibilityInput(requirements=requirements, profile=profile_dict)

        if name == "check_documents":
            required = values.get("documents_required")
            if not isinstance(required, list) or not required:
                return None
            on_hand = [{"document": doc} for doc in (profile.documents_on_hand if profile else [])]
            return DocumentsInput(
                required=[{"document": str(doc)} for doc in required], on_hand=on_hand
            )

        if name == "check_deadline":
            advertisement_start = as_date(values.get("advertisement_start"))
            deadline = as_date(values.get("deadline"))
            if advertisement_start is None or deadline is None:
                return None
            return DeadlineInput(
                advertisement_start=advertisement_start,
                deadline=deadline,
                holidays=self.holidays,
            )

        if name == "check_budget_capacity":
            bid_security = as_amount(values.get("bid_security_php"))
            performance = as_amount(values.get("performance_security_php"))
            if bid_security is None and performance is None:
                return None
            return CapacityInput(
                abc_php=as_amount(values.get("abc_php")) or 0.0,
                bid_security_php=bid_security or 0.0,
                performance_security_php=performance or 0.0,
                line_of_credit_php=profile.line_of_credit_php if profile else 0.0,
                cash_available_php=profile.cash_available_php if profile else 0.0,
            )

        if name == "check_tender_compliance":
            tender_requirements: list[dict[str, Any]] = []
            extra = values.get("eligibility_requirements")
            if isinstance(extra, list):
                tender_requirements = [
                    {"type": str(item)} if isinstance(item, str) else item
                    for item in extra
                    if isinstance(item, (str, dict))
                ]
            return TenderInput(
                advertisement_start=as_date(values.get("advertisement_start")),
                deadline=as_date(values.get("deadline")),
                evaluation_criteria_disclosed=as_bool(values.get("evaluation_criteria_disclosed")),
                bac_composition=as_text(values.get("bac_composition")),
                eligibility_requirements=tender_requirements,
                bid_security_rules=as_text(values.get("bid_security_rules")),
            )

        if name == "lookup_rules":
            return RulesInput(query=state.get("query") or RETRIEVAL_STOPWORDS, top_k=self.top_k)

        return None

    async def _synthesize(self, state: PlannerState) -> dict[str, Any]:
        report = self.report_builder.build(state.get("results", []), state.get("passages", []))
        return {"report": report, "retries": state.get("retries", 0) + 1}

    async def _validate(self, state: PlannerState) -> dict[str, Any]:
        report = state.get("report")
        if report is None:
            return {"issues": ["no report was produced"]}
        retrieved = {str(p.get("passage_id") or "") for p in state.get("passages", [])}
        retrieved.discard("")
        return {"issues": validate_report(report.model_dump(mode="json"), retrieved)}

    def _route_validate(self, state: PlannerState) -> str:
        if not state.get("issues"):
            return "respond"
        if state.get("retries", 0) <= self.max_retries:
            return "synthesize"
        return "escalate"

    async def _respond(self, state: PlannerState) -> dict[str, Any]:
        return {"final": state.get("report")}

    async def _clarify(self, state: PlannerState) -> dict[str, Any]:
        return {"final": state.get("clarification") or "Please provide more information."}

    async def _refuse(self, state: PlannerState) -> dict[str, Any]:
        return {"final": state.get("refusal") or "I cannot help with that request."}

    async def _escalate(self, state: PlannerState) -> dict[str, Any]:
        return {
            "final": (
                "I could not produce a report that passes validation. This request needs human "
                "review: please check the requirements with the BAC and PhilGEPS."
            )
        }

    async def run(
        self, document: DocumentInput, profile: SupplierProfile | None = None
    ) -> Report | str | None:
        """Run the workflow and return the report, or a plain message to show the user."""
        state: PlannerState = {"document": document, "profile": profile}
        result: dict[str, Any] = await self.graph.ainvoke(state)
        return result.get("final")
