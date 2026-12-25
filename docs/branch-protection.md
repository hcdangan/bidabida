# Branch Protection

The repository uses GitHub Actions as the CI gate. Branch protection should require the following status checks on `main`:

| Check | Job | What it proves |
|---|---|---|
| `lint` | `lint` | Ruff lint rules pass |
| `format` | `format` | Ruff formatting is clean |
| `types` | `types` | Mypy type checking passes |
| `unit` | `unit` | Fast isolated unit tests pass |
| `integration` | `integration` | API and SQLite integration tests pass |
| `e2e` | `e2e` | A live server starts and answers health/index/API checks |
| `spec` | `spec` | The repository matches the intended plan/contract |
| `lock` | `lock` | `requirements.lock` is reproducible and up to date |
| `secrets` | `secrets` | No private keys or provider secrets are committed |
| `build` | `build` | The Docker image builds, starts, serves `/health`, runs as non-root, and produces SBOM/Trivy artifacts |

Non-required jobs: `spec-strict` (pending items; `continue-on-error`) and `security` (`pip-audit`; `continue-on-error`).

## Recommended protection settings

- Require status checks to pass before merging: the ten checks above.
- Require branches to be up to date before merging: **on**.
- Require conversation resolution before merging: **on**.
- Allow force pushes: **off**.
- Allow deletions: **off**.
- Require pull request reviews: optional. With a single contributor, a review requirement can block the author; start with the status checks and add reviews later.
- Enforce admin: optional. `false` lets the repository admin bypass a red gate; set `true` when the team is ready.

## Apply with the GitHub CLI

```bash
gh auth status
gh repo view hcdangan/bidabida
bash scripts/apply-branch-protection.sh
```

The payload sets `required_status_checks` with `strict: true` and the ten `contexts` above.

The script sends a JSON payload to:

```
PUT /repos/hcdangan/bidabida/branches/main/protection
```

It does not run the checks; the checks must exist first. The workflow is `.github/workflows/ci.yml`.

## Manual equivalent

1. Open **Settings → Branches → Add rule**.
2. Branch name pattern: `main`.
3. Enable **Require a pull request before merging** (optional).
4. Enable **Require status checks to pass before merging**.
5. Search for and select: `lint`, `format`, `types`, `unit`, `integration`, `e2e`, `spec`, `lock`, `secrets`, `build`.
6. Enable **Require branches to be up to date before merging**.
7. Enable **Require conversation resolution before merging**.
8. Disable **Allow force pushes** and **Allow deletions**.
9. Save changes.

## Notes

- The `spec` check is the plan/contract gate: it verifies the architecture, constraints, deployment, evaluation, and safety decisions, not just "tests pass".
- The `spec-strict` job is intentionally non-blocking until the golden dataset, tool implementations, eval results, and demo video are complete.
- The `security` job is non-blocking until vulnerabilities are triaged.
- If a check is renamed, update both the workflow and the branch-protection contexts.
