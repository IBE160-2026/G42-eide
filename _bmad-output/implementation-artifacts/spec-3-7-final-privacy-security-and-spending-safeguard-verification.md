---
title: 'Story 3.7: Final privacy, security and spending-safeguard verification'
type: 'verification'
created: '2026-12-12'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/docs/testing/test-notes.md'
  - '{project-root}/docs/testing/cost-log.md'
  - '{project-root}/.logs/amma-kwaasi-eide/issues.md'
---

<!-- Frozen at Checkpoint 479 (G0). The frozen block runs from "## Intent" up to, not including, the line "<!-- End of the proposed frozen block. -->"; SHA-256 90c0a44cf8504bacf35668d43b1a84cfd6a97ca1986954a22ca1337fd7a60207 (LF-normalised lines joined with LF). Records go after the end marker. -->

> **Status:** revision 1 (Checkpoint 478, 2026-12-12); approved and frozen at G0, Checkpoint 479. Decisions D1–D4 as recorded below. Base: branch `story/3-7-final-privacy-security-and-spending-safeguard-verification` at `20472dd` (Story 3.6 closeout, documentation only, not pushed) on `main` `a600e53`.

## Intent

**Problem:** the privacy, secret-handling and spending-safeguard promises must be confirmed on the final code (NFR-1, AR-7, AR-8, AR-16, AR-19, AR-26). Several earlier items were carried here:
- the npm audit findings (`issues.md:125`, `:29`);
- the session-day Console reconciliation and the billing deductions, together with an unexplained `not_found` entry (`:126`);
- key housekeeping (`:97`) and the Console controls (`:4`);
- the empty-balance answer (`:93`);
- the logging limit (`:90`).

**Approach:**
- Reuse the automated and manual evidence that still applies; the code baseline is unchanged since Story 2.10.
- Add one short keyless automated run of the real backend by Claude Code, with no key and a cap of 0, so no provider request is possible.
- One developer Console check.
- Decide the npm findings.

No paid call, no new key, no application change. The only possible change is a dependency lockfile update, and only if decided separately (D1).

## Acceptance criteria (authoritative: `epics.md` Story 3.7)

- **C1:** the logs contain no document text, AI output or key; no upload or result files remain after a run; `backend/.env` is ignored by Git and absent from the history; no key appears in the frontend or in any `NEXT_PUBLIC_*` value; the real-mode external-AI notice is shown (AR-7, AR-8, AR-26).
- **C2 (all free):**
  - a call cap of 0 gives `session_call_limit_reached` with no paid call;
  - a low token ceiling gives `file_too_large` with `limit: "tokens"` (token counting is free);
  - oversize, unsupported and no-text files are rejected before any AI call;
  - no automatic retry is observed (AR-16).
- **C3:** the safeguards are described as spending safeguards, not budget guarantees; the Console spend limit and prepaid credit with auto-reload off remain the outside hard limits.
- **EV:** the privacy, security and safeguard sections of `docs/testing/test-notes.md`.

## Facts verified at Checkpoint 478 [A]

- **Ignore rules:** `backend/.env` is ignored (`.gitignore:42`), and `frontend/.env.local` is ignored (`frontend/.gitignore:34`).
- **Tracked and historical env files:** only `backend/.env.example` and `frontend/.env.example` are tracked, and no other `.env` file was ever added in any branch's history.
- **Key patterns:** `sk-ant-` followed by at least 20 key characters matches 0 times in the full `git log --all -p` and in the built frontend (`frontend/.next`).
- **`NEXT_PUBLIC_*`:** the frontend source uses only `NEXT_PUBLIC_API_BASE_URL`.
- **Uploads:** the generate route reads the request body without `Form`, `File` or `UploadFile`, so python-multipart never spools parts to disk (`backend/app/api/generate.py:17`); covered by `test_generate.py::test_ur14_no_temp_file`.
- **Retries:** the real connector sets `max_retries=0` (`backend/app/connectors/real.py:104`).
- **`not_found`:** the code is produced only by the framework's 404 handler for an unknown address (`backend/app/api/errors.py:124`; `_FRAMEWORK_ONLY` in `errors.py:42` and `pipeline/failures.py:8`), never by the generation pipeline. The Story 3.5 `not_found` entry therefore **could not have involved a provider request or a paid call**; which address was requested stays unknown.
- **npm audit, run read-only** (it sends package names and versions to the npm registry): 8 findings, 7 moderate and 1 critical, **all in development tooling**. `npm ls --omit=dev` lists none of the affected packages; the production dependencies are `next`, `react` and `react-dom` only.

| Package | Severity | Direct? | Path | Advisories | Exposure | Fix |
|---|---|---|---|---|---|---|
| `cross-spawn` 7.0.6 | critical (plus 2 high) | transitive | `eslint` → `cross-spawn` | GHSA-ghv9-86vm-4v8m, GHSA-m6qr-m48x-3xhh, GHSA-w3gc-668g-rf8f: command or argument injection **on Windows** when spawning with attacker-influenced commands or arguments | development only: run when the developer lints locally, with the project's own trusted arguments. Not in the built app, the production server or the backend; CI runs on Linux and does not lint | available without `--force` (lockfile update) |
| `minimatch` 10.2.6 (and the `@typescript-eslint/*` and `typescript-eslint` 8.72.2 packages that depend on it, 6 entries) | moderate | transitive | `eslint-config-next` → `typescript-eslint` → `@typescript-eslint/typescript-estree` → `minimatch` | GHSA-g3hv-75wg-m249 (denial of service by glob amplification), GHSA-c859-jr93-m5j4 (`escape()` mismatch) | development only: glob patterns come from the project's own lint configuration | available without `--force` |

**Assessment (Claude Code, for the developer's decision):**
- No finding applies to the running app in either mode.
- The critical `cross-spawn` advisory needs attacker-influenced spawn arguments on Windows. ESLint's use in this project does not take such input, so this is a low practical risk on the developer's machine.
- `issues.md:29` (the minimatch findings since Story 1.1) is the same chain.

## Requirement matrix

Classes:
- **R**: reusable evidence;
- **A**: automated by Claude Code in this story;
- **M**: developer check;
- **L**: limitation;
- **D**: decision.

| Requirement | Class | Evidence or check |
|---|---|---|
| Logs: no document text, AI output or key | R + A | R: `test_cost_gate.py::test_cg18_gate_and_counter_never_log_or_keep`, `test_config.py::test_key_never_shown_when_printed_or_logged`, `test_demo.py` log tests, 2.11 RA10 (no key or content in the log). A: the keyless run (below) with a marker document, then a search of the captured log for the marker text, the dummy key and output text |
| Logging limit (`issues.md:90`) | A + D | A: the keyless run uses the README command; check that no pypdf or python-multipart record appears. D: accept the documented limit for other logging set-ups |
| No upload or result files remain | R + A | R: `test_ur14_no_temp_file`, the streaming design. A: compare the temporary folder and the repository's untracked files before and after the keyless run |
| `backend/.env` ignored and absent from the history | A | done (facts above) |
| No key in the frontend or `NEXT_PUBLIC_*` | A | done (facts above); re-run on the final build |
| Real-mode external-AI notice | R | Story 2.4 tests, 2.11 RA16, the Story 3.6 probe (the notice link in real S1, simulated real mode) |
| Plain-text rendering (AR-19) | R | Story 3.4 traceability (no `dangerouslySetInnerHTML`; the frontend tests) |
| Call cap 0 → `session_call_limit_reached`, no paid call | R + A | R: `test_cg2_cap_zero`, `test_cg7_the_cap_comes_first`, 2.11 RA10. A: the keyless run (no `stage=ai` log line) |
| Low token ceiling → `file_too_large`, `limit: "tokens"` | R + L | R: `test_cg5_cg6_token_boundaries`, `test_cg1_order`, fakes only. L: a live check needs the provider's count endpoint and therefore a key; no new key is allowed, so it is **not observed live**. Historical live counts (Story 2.11, Story 3.5: counted equal to reported input, 6 runs) show the count works but not the refusal |
| Oversize, unsupported and no-text files rejected before any AI call | R + A | R: `test_cg8_earlier_refusals`, 2.11 RA10 (oversize), the Story 2.8 smoke check. A: the keyless run with an oversize file, a PNG renamed `.pdf` and a text-free PDF; no `stage=ai` line |
| No automatic retry | R | `max_retries=0`; `test_rc8_no_retry_on_status`, `test_rc8_no_retry_on_fault`; 2.11 RA22 and the Story 3.5 log lines (one count and one generation per run) |
| Wording: spending safeguards, not a budget guarantee (C3) | R | README "Kostnadskontroll" ("ikke en budsjettgaranti"; Console limit and prepaid credits with automatic top-up off), tested by `test_readme_real_mode.py`; the README itself is Story 3.8 |
| Console controls (`issues.md:4`) | R | Story 3.5 G-CONSOLE, 2026-12-12 [S]: automatic top-up off, organization USD 5, workspace USD 2; the smallest purchase recorded 2026-12-08 |
| Key revocation (`issues.md:97`) | R | Story 3.5 G-KEY-END and G-CLOSE [D, S]: key deleted, `API-nøkler: 0`, `.env` back to demo with cap 1 and an empty key line |
| Console reconciliation 12 December and billing deductions (`issues.md:126`) | M | one developer check of the Console usage and billing pages once the 12 December data appear |
| Empty-balance answer (`issues.md:93`) | R + L | R: the `ai_credits_exhausted` mapping and texts (`test_errors.py`, `test_real_connector.py`, `test_pass_runner.py`). L: not observed live; it would need an exhausted balance |
| npm audit (`issues.md:125`, `:29`) | D | the table above; D1 |
| Backend dependency vulnerabilities | L | not in the criteria; no audit tool installed (`pip-audit` absent); not run |

## Keyless automated run (A, about 5 minutes, Claude Code)

- **Environment:**
  - The real backend from a scratch copy of `backend/` without `.env`.
  - The inherited `ANTHROPIC_*` and `AI_*` variables removed.
  - `AI_MODE=real` with a dummy key and `AI_CALL_CAP=0`. The cap is checked before any count, so no provider request is possible.
  - The README command on `127.0.0.1:8000`, output captured to a scratch log.
  - The loaded settings are checked first (the RA10 method).
- **Inputs (synthetic):**
  - a marker PDF with a unique text;
  - an oversize file;
  - a PNG renamed `.pdf`;
  - a text-free PDF.
- **Checks:**
  - the HTTP codes and error codes;
  - no `stage=ai` line;
  - the marker text, the dummy key and the output words absent from the log;
  - no pypdf or multipart records;
  - the temporary folder and the untracked files unchanged.
- **Afterwards:** the process is stopped and the scratch copy deleted.

## Proposed decisions

- **D1, npm audit:** choose one.
  - **(a) Lockfile-only update:** `npm audit fix` without `--force` on a separate approval. Then verify:
    - `npm ls --omit=dev` is unchanged;
    - the frontend tests, lint and production build pass;
    - CI is green.
  - **(b) Document acceptance:** dev-only, not applicable to the running app, no change before submission.

  Recommendation: **(a)** if time allows on 12–13 December, since it removes a "critical" label without touching runtime code; otherwise (b).
- **D2:** approve the keyless automated run above.
- **D3:** accept the limitations: the token ceiling not observed live, the empty-balance answer not observed, the logging limit (`:90`) for other logging set-ups, and no backend dependency audit.
- **D4:** the developer's Console check (`:126`), done once the data appear; if it is still not visible before submission, it stays recorded as pending, not as zero.

## Requirements

| ID | Requirement |
|---|---|
| SR1 | No key, `.env` read or change, provider request or paid call. The keyless run uses a scratch copy without `.env`, a dummy key and cap 0 |
| SR2 | Evidence tags [D], [S], [A] and R as in Story 3.6; reused evidence cites its record and is never presented as new |
| SR3 | npm: no `npm audit fix` or dependency change without D1 (a) approval; after any change, the production dependency tree unchanged, and tests, lint, build and CI green |
| SR4 | No claim of zero cost, of a budget guarantee or of complete security; unresolved items stay unresolved |
| SR5 | No credential, personal path, email or document content in the records |

## Allowlist

| Path | Change |
|---|---|
| this specification | records after the frozen block; status |
| `_bmad-output/implementation-artifacts/sprint-status.yaml` | the Story 3.7 line only |
| `docs/testing/test-notes.md` | a Story 3.7 privacy, security and safeguard section |
| `docs/testing/cost-log.md` | the 12 December reconciliation record (D4) |
| `.logs/amma-kwaasi-eide/issues.md` | dispositions of lines 4, 29, 90, 93, 97, 125, 126 |
| `.logs/amma-kwaasi-eide/944-…-story-3-7-final-privacy-security-and-spending-safeguard-verification.md` | the session log |
| `frontend/package-lock.json` | only with D1 (a) |

Excluded: application code, tests, `package.json`, fixtures, samples, `.env*`, README (Story 3.8), CI, the 30 protected entries.

## Verification

| ID | Pass |
|---|---|
| V1 | every C1 and C2 element is R or A with a cited result, or L with an accepted limitation |
| V2 | keyless run: the expected codes, no `stage=ai` line, nothing sensitive in the log, no leftover files |
| V3 | npm: D1 recorded; with (a), the production tree unchanged and tests, lint, build and CI green |
| V4 | issue dispositions recorded with evidence |
| V5 | only allowlisted paths changed; SR5 |
| V6 | pull-request CI green |

## Gates

1. **G0:** approval of this specification and D1–D4; freeze; sprint line `ready-for-dev`.
2. **G-RUN:** the keyless automated run (D2); with D1 (a), the lockfile update and local tests, lint and build.
3. **G-CONSOLE:** the developer's Console check (D4), at any point before the records are written.
4. **Records → G-COMMIT → G-PR (CI) → G-MERGE → G-CLOSE.**

## Out of scope

- Application changes.
- Paid or free provider requests.
- README wording (Story 3.8).
- `package.json` range changes or `npm audit fix --force`.
- A backend dependency audit tool.

<!-- End of the proposed frozen block. -->

## Freeze record and decisions (Checkpoint 479) [D]

- **Approved decisions:**
  - D1 (a): lockfile-only `npm audit fix` without `--force`. `package.json` is preserved, production dependency versions and resolution must be unchanged, and the audit is rechecked after the update. Tests, lint and build are run, with pre-existing lint failures kept apart from regressions. Stop if the fix needs broader dependency or application changes.
  - D2: the keyless run. An isolated copy without the real `.env`, a dummy key and a cap of 0. **Outbound provider access is blocked independently of the cap.** Synthetic data only; the environment is stopped and cleaned up afterwards.
  - D3: the limitations are accepted. Unperformed live tests and the Python dependency audit are recorded as not performed, never as passed.
  - D4: one developer Console usage and billing check. Expected cumulative usage: 38,864 input, 16,838 output, 55,702 total tokens. Delayed reporting is recorded as pending, not zero.
- **`not_found`:** recorded as a backend routing finding [A], kept separate from the billing reconciliation (D4).
- **Frozen block:** SHA-256 `90c0a44cf8504bacf35668d43b1a84cfd6a97ca1986954a22ca1337fd7a60207`; `review_loop_iteration` 0; no review cycle.
- **Sprint status:** `3-7-final-privacy-security-and-spending-safeguard-verification: backlog` → `ready-for-dev`.

## G-RUN record (Checkpoint 479) [A]

### D1: npm audit fix (lockfile only)

- **Command:** `npm audit fix` in `frontend/`, without `--force` (npm 10.9.3, Node 22.19.0): 1 package added and 15 changed, then "found 0 vulnerabilities".
- **Protected:** `package.json` is byte-identical (SHA-256 checked before and after).
- **Production:** the lockfile's 55 non-development entries are identical in version, resolution and integrity, and the root entry is unchanged. `npm ls --omit=dev --all` gives the same tree before and after. The two extraneous local packages `@emnapi/runtime` and `@img/sharp-wasm32` were present before and are unchanged.
- **Changed (all `dev: true`):**
  - `cross-spawn` 7.0.6 → 7.1.2;
  - `@typescript-eslint/*` and `typescript-eslint` 8.72.2 → 8.75.0 (10 entries);
  - nested `minimatch` 10.2.6 → 11.0.12;
  - nested `brace-expansion` 5.0.12 → 5.1.4;
  - nested `ignore` 7.0.14 → 7.0.17;
  - new `@isaacs/nonrecursive-glob-match` 1.1.0.
- **Audit after the fix:** 0 findings at every severity.
- **Checks:** lint passed before and after (no pre-existing failures, no regressions), the frontend tests passed (41 files, 1,441 tests) and the production build succeeded. 0 key-pattern hits in the new `frontend/.next`; the source still uses `NEXT_PUBLIC_API_BASE_URL` only. CI runs `npm ci`, `npm test` and `npm run build`, not lint.
- **Scope:** no broader dependency or application change was needed.

### D2: keyless real-backend run

- **Environment:**
  - a scratch copy of `backend/app` with `pyproject.toml`, `uv.lock` and `.python-version`, and no `.env`;
  - the project's virtual environment and the README Uvicorn command on `127.0.0.1:8000`, no `--reload`;
  - inherited `ANTHROPIC_*`, `AI_*` and `PYTHON*` variables removed, then `AI_MODE=real`, a dummy non-key value and `AI_CALL_CAP=0` set;
  - a dedicated empty temp folder (`TMP`, `TEMP`, `TMPDIR`).
- **Outbound block, independent of the cap:**
  - A Python audit hook in the harness (loaded through `sitecustomize`, outside the copy) refuses every non-loopback DNS lookup and connection, and records each attempt.
  - Self-test before the run: a connection to the provider host was refused.
  - The hook was confirmed loaded in the process listening on port 8000.
- **Loaded settings before any request:** no `.env` file, mode `real`, cap 0, key present (value never shown); `/api/status` reported `real`; the listener was on loopback only.
- **Synthetic requests and results (all passed):**
  - marker PDF and marker TXT → 503 `session_call_limit_reached`;
  - a PNG renamed `.pdf`, and a `.png` file → 400 `unsupported_file_type`;
  - a text-free PDF → 400 `no_extractable_text`;
  - a 10,485,760-byte TXT → 413 `file_too_large`, `limit: "characters"`;
  - one byte more → 413, `limit: "bytes"`;
  - a declared 60 MB body → early 413;
  - an unknown address → 404 `not_found`.
- **Log:** 9 `stage=api` lines, one per refused request, and otherwise only the Uvicorn start lines.
  - No `stage=ai` line.
  - No document or course-code marker, no dummy value, no `sk-ant` pattern.
  - No pypdf or python-multipart record (`issues.md:90`, README command).
- **No outbound attempt** was recorded by the hook during the run.
- **Files and cleanup:**
  - the temp folder stayed empty;
  - the copy's files were unchanged;
  - the repository status was unchanged;
  - port 8000 was free after the stop;
  - the copy was deleted.
- **Result:** 30 of 30 checks passed.
- **First attempt:** 20 of 30. The 10 failures were harness faults: it read `code` instead of `error_code`, compared a path with a trailing newline, and checked the venv launcher's PID instead of the server's. The observed HTTP statuses, log lines and the absence of outbound attempts were the same as in the passing rerun. Corrected and rerun once.

### `not_found` (backend routing finding, separate from billing)

- `not_found` is produced only by the framework's 404 handler for an unknown address (`backend/app/api/errors.py:124`), never by the pipeline; an unknown address gave exactly this in the D2 run, with no `stage=ai` line.
- So the Story 3.5 entry **cannot have been a provider request or a paid call**. Which address was requested, and why, stays **unknown**.
- This is a code finding only. It says nothing about Console usage or billing, which D4 reconciles separately.

## G-CONSOLE record (D4, Checkpoint 480) [S]

From the developer's Console screenshots (workspace AI Study Buddy; all API keys, accounts and models; data last updated 2026-12-12 07:46 UTC):

- **Tokens:** 30-day 38,864 input, 16,838 output, 55,702 total, all equal to the expected figures. 12 December UTC: 19,118.
- **Cost:** 12 December UTC USD 0.0045 for Claude Haiku 5.5, against USD 0.004537 calculated: a match at the displayed precision. Web searches 0.
- **Billing:**
  - The displayed balance went from USD 5.00 to USD 4.99 (a displayed reduction of USD 0.01), consistent with the recorded spending. Automatic top-up is off.
  - The Console states that API requests stop when the balance is exhausted.
- **Not claimed:** exact unrounded credit deductions, or a per-request billing reconciliation.
- **Developer decision:** D4 accepted as complete within the Console's reporting precision.

## Verification status (Checkpoint 480)

| ID | Status |
|---|---|
| V1 | **met.** Every C1 and C2 element is R or A with a cited result. The token-ceiling element is R (automated tests) plus L (D3) |
| V2 | **met.** Keyless run 30 of 30 (second attempt); the first attempt's harness faults are recorded |
| V3 | **met locally.** D1 recorded; production tree unchanged; lint, tests and build green. CI pending (G-PR) |
| V4 | **met.** `issues.md` lines 4, 29, 90, 93, 97, 125 and 126 closed with evidence. Line 93 is closed as an accepted limitation, not as a passed test |
| V5 | **met.** Only allowlisted paths changed; no credential, email or personal path in the records (SR5) |
| V6 | pending (G-PR); met at G-CLOSE (see below) |

- **Acceptance:** C1 met; C2 met (the low-token-ceiling element by automated tests only, D3); C3 met. Evidence: `docs/testing/test-notes.md` (Story 3.7 section) and `docs/testing/cost-log.md` (Story 3.7 section).
- **Accepted limitations (D3):**
  - the token-ceiling refusal and the empty-balance answer were not observed live;
  - the logging limit holds for other logging set-ups;
  - no Python dependency audit was performed;
  - billing is reconciled to displayed precision only.
- **Status:** `review`; sprint line `ready-for-dev` → `review`. No independent review cycle (`review_loop_iteration` 0).

## G-CLOSE record (Checkpoint 482)

- **Pull request:** PR #71, head `eb9c82ac2d258057d487858d776676ce81e3a784` (commits `20472dd`, the Story 3.6 closeout, and `eb9c82a`).
- **CI (V6): met.** Run 48955352932 passed [A].
  - Frontend job 150571943630: `npm ci` on the updated lockfile installed 430 packages and found 0 vulnerabilities; 1,441 tests passed; the production build succeeded.
  - Backend job 150571943959: 2,251 passed, 2 skipped (the known Linux skips).
- **Merge:** normal merge commit `a2e4ec400bcb00bbad023de766af968f72da4e3c` at 2026-12-12T09:03:47Z, pinned to the head; parents `a600e53` and `eb9c82a`.
  - The merged tree `bf89b225…` equals the head tree.
  - Local `main` = `origin/main`; the Story 3.7 branch is kept.
- **Final status, unchanged from Checkpoint 480:**
  - C1 met; C2 met, with the low-token-ceiling element by automated tests only; C3 met.
  - The D3 limitations are accepted, and the D4 reconciliation is to the Console's displayed precision only.
  - The keyless run passed 30 of 30 on the second attempt; the first attempt's 20 of 30 were harness faults.
  - `issues.md:93` is closed as an accepted limitation, not as a passed live test.
- **Status:** `done` (spec and sprint line).
