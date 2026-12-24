<p align="center">
  <img src="assets/aim_logo.png" alt="Asian Institute of Management" width="240">
</p>

# BidaBida

**Government Bid-Readiness and Tender-Compliance Copilot for Philippine MSMEs**

> A capstone project submitted to the **Asian Institute of Management** in partial fulfillment of the requirements for the **Post-Graduate Certificate in Generative AI and Agentic AI**, Pillar 5 (Weeks 23–24).

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Python-3.12-blue.svg" alt="Python 3.12">
  <img src="https://img.shields.io/badge/FastAPI-0.115+-009688.svg" alt="FastAPI">
  <img src="https://img.shields.io/badge/status-design%20baseline-blueviolet.svg" alt="Status: design baseline">
</p>

---

## Status

**Design baseline complete. Build and evaluation in progress (Week 23–24).**

This repository currently contains the capstone project documentation: the problem framing, architecture, tool specifications, data plan, prompt variants, evaluation plan, responsible-AI design, deployment plan, and rubric alignment. The application, evaluation results, and demo video will be added as they are completed.

## The problem

Government procurement is a recurring source of revenue for Philippine micro, small, and medium enterprises (MSMEs), but the bidding document is where a supplier can lose before evaluation. A single missed PCAB level, a missing tax clearance, a deadline counted in the wrong kind of day, or a performance security the supplier cannot front can disqualify an otherwise capable bidder. The tender itself can also be defective — an advertisement period below the IRR minimum, undisclosed evaluation criteria, or an incomplete BAC composition — and the supplier may never know it could have asked.

A general-purpose chat model can summarise a bidding document. It cannot reliably run a requirement-by-requirement eligibility matrix, compute a business-day deadline around Philippine holidays, compare the ABC and securities with a supplier's line of credit, or audit the tender against the IRR with a citation for every claim.

## The solution

BidaBida reads a bidding document, Terms of Reference, or PhilGEPS posting; extracts the eligibility, documentary, deadline, and budget requirements; checks them against Republic Act No. 9184 and its IRR, the relevant GPPB and PhilGEPS issuances, and the supplier's own profile; and returns a cited bid-readiness report in English with a Filipino plain-language summary.

The report states:

- the overall verdict — eligible, conditional, not eligible, or needs more information;
- an item-by-item eligibility matrix with the exact document clause for each result;
- a document checklist with missing, expiring, and ready items;
- the deadline in calendar days and business days, with the holiday list;
- the capacity check for the ABC, bid security, and performance security;
- tender-compliance red flags and the questions to ask the BAC;
- the extracted facts used, so the supplier can correct an OCR error;
- next steps and the official escalation routes.

BidaBida never bids, pays, submits, or contacts the BAC on the supplier's behalf.

## The six checks

| # | Check | Question answered | Rule / data anchor |
|---|---|---|---|
| 1 | `check_eligibility` | Does the supplier meet each stated requirement? | TOR; RA 9184/IRR eligibility rules |
| 2 | `check_deadline` | When is it due in business days? Is the ad period long enough? | IRR advertisement period; PH holiday proclamation |
| 3 | `check_documents` | Which required documents are missing or expiring? | TOR documentary requirements |
| 4 | `check_budget_capacity` | Can the supplier handle the ABC, bid security, and performance security? | TOR; IRR security rules |
| 5 | `check_tender_compliance` | Does the tender itself comply with the IRR? | RA 9184/IRR; GPPB issuances |
| 6 | `lookup_rules` | What exactly does the rule say, with citation? | RA 9184, IRR, GPPB/PhilGEPS corpus |

Each check returns **pass / flag / needs-info / unverifiable**, a short reason, the evidence, and a citation with the document and section.

## Agentic capabilities

- **Tool / function calling** — six typed tools with schemas, timeouts, and defined failure modes.
- **RAG with citations** — hybrid BM25 + embedding retrieval over a dated rule corpus; every flag is tied to a retrieved passage.
- **Multi-step planning** — extract → confirm → select checks → run → synthesise → validate → respond.
- **Session memory** — supplier profile and corrections with a TTL and an explicit reset; no durable PII.
- **Multimodal intake** — text, PDF, and screenshot extraction with confidence and source snippets.
- **Clarification, refusal, escalation** — ask for missing fields, refuse unsafe or out-of-scope requests, and escalate legal or protest questions.

## Architecture

![BidaBida end-to-end architecture](docs/architecture/bidabida_architecture.png)

The request enters through a FastAPI layer, is planned by a small state machine, and is processed by an LLM for extraction and synthesis. The deterministic tool layer performs the checks. RAG supplies rule citations. Session memory holds the profile. Guardrails and tracing wrap every layer.

## Evaluation plan

- **Golden RAG set:** 24 questions with reference answers and gold citations across advertisement, eligibility, BAC, evaluation methods, securities, prohibited acts, protests, and e-procurement.
- **Agent scenarios:** 20 scripted cases covering eligible and ineligible suppliers, missing information, holiday deadlines, non-compliant tenders, capacity mismatches, tool failure, unsafe requests, and bilingual output.
- **Baseline:** a general-purpose model given the same documents and profile but no tools.
- **Prompt variants:** three variants — JSON-first, conversational, and bilingual report-first — compared on the same inputs.
- **Targeted improvement:** deterministic deadline arithmetic with the official holiday calendar, measured before and after.
- **Failure case:** an OCR misread of a PCAB level, traced from extraction to verdict, with the fix and the remaining limitation.

Measured results will be added to `evals/results/` as the build and evaluation are completed. No result in the documentation is invented.

## Repository structure

```
bidabida/
├─ app/                    # FastAPI, planner, tools, RAG, prompts, report, guardrails
├─ data/                   # dated snapshots, rule corpus, fixtures
├─ evals/                  # golden RAG set, scenarios, judge prompt, results
├─ docs/                   # project documentation, architecture, runbook
├─ tests/                  # unit tests for tools, schemas, and guardrails
├─ Dockerfile
├─ docker-compose.yml
├─ requirements.txt
├─ .env.example
├─ README.md
└─ LICENSE
```

The `app/`, `data/`, `evals/`, and `tests/` directories will be populated during the Week 23 build. The current commit contains the documentation, the architecture figure, and this README.

## Documentation

- **[BidaBida Project Documentation (Word)](BidaBida_Project_Documentation_v1.0.docx)** — the full capstone project documentation: problem, scope, architecture, tools, data, prompts, evaluation, responsible AI, deployment, rubric alignment, timeline, risks, and references.
- **[PDF preview](docs/preview/BidaBida_Project_Documentation.pdf)** — a rendered copy of the same document.
- **[Architecture figure](docs/architecture/bidabida_architecture.png)** — the end-to-end diagram used in the documentation.

## Responsible AI

- **Decision support only.** BidaBida advises; the supplier decides.
- **No guarantee.** The report states findings and uncertainty; it never says a bid or a tender is "safe" or "legal."
- **Cite or stay silent.** Every claim is tied to a retrieved passage; if the corpus has no passage, the report says so.
- **Minimise data.** Only business data is collected; no personal data; session-only memory; no durable document store.
- **Fail honestly.** Missing information, unreadable documents, and tool failures are reported, not hidden.
- **Human oversight.** The supplier confirms the extracted facts and the profile before the checks run.

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE).

The MIT License covers the original code and documentation in this repository. It does **not** cover third-party content, including public bidding documents, legal texts, or the Asian Institute of Management logo. The AIM logo is a trademark of the Asian Institute of Management and is used here for identification of the capstone submission only; it is not licensed under the MIT License.

## Acknowledgments

- **Asian Institute of Management** — Post-Graduate Certificate in Generative AI and Agentic AI, Capstone (Pillar 5, Weeks 23–24).
- **Government Procurement Policy Board (GPPB)** and the **Philippine Government Electronic Procurement System (PhilGEPS)** — public procurement rules and postings used as reference material.
- **Official Gazette of the Republic of the Philippines** — Republic Act No. 9184 and its Implementing Rules and Regulations.

## Disclaimer

BidaBida is a capstone project and a decision-support prototype. It is not legal advice, it is not an official tool of the Asian Institute of Management, the GPPB, or PhilGEPS, and it does not guarantee eligibility or compliance. Verify the requirements with the BAC and PhilGEPS before you bid.
