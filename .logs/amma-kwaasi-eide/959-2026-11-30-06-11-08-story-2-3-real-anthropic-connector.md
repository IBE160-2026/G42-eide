# Story 2.3 real Anthropic connector

## 2026-11-30 kl. 06:11 — Amma Kwaasi-Eide

> **Type of record:** a retrospective summary written by Claude Code at the end of the work. It is **not** a verbatim transcript; prompts are paraphrased. Claude Code ran the tests and mutations; the reviews were done by reviewer agents that did not write what they reviewed. No developer manual test, no real key and no call to the provider.

### Task
Deliver Story 2.3: the connector to the Anthropic API behind the safeguards of Story 2.2. The branch also carries the Story 2.2 closeout (log 960).

### Plan
- **Checkpoint 335 (Handover A):** PR #55 verified; specification drafted from the code, the SDK's source and official documentation, and independently reviewed.
- **Checkpoint 336 (Handover B):** Q1–Q7 approved; freeze, approved SDK installation, probe, implementation, tests, mutations, one independent code review and corrections.
- Spec: [spec-2-3-real-anthropic-connector.md](../../_bmad-output/implementation-artifacts/spec-2-3-real-anthropic-connector.md).

### Result
- **Specification:** frozen, SHA-256 `3f2bca4952160f2ff69ab7356161c635f1d04dfd5c4a8547ad0be312d8ef9268`, 26 rows.
- **Dependency:** `uv add "anthropic>=2.3,<2.4"` added `anthropic` 2.3.0, `docstring-parser`, `jiter` and `sniffio`; nothing was upgraded. `opentelemetry-api` was already locked.
- **Implementation:** new `connectors/real.py`; `build_real_runner` in `application.py`; a 20-second counting timeout and an environment check in `config.py`; the `app.ai` log line in `errors.py`. One HTTP request per call: no retries and no redirects. Counting and generating send the same payload, apart from `max_tokens`. Only codes leave the connector.
- **The five duties from Story 2.2** are met and tested (`issues.md`).
- **Found on the way:** the SDK converts wrong types in optional integer fields, so the connector reads the raw reply; `ANTHROPIC_LOG` and `ANTHROPIC_CUSTOM_HEADERS` make real mode refuse to start.
- **Verification:** RC1–RC26 pass (463 tests); 158 selected mutants killed; full backend suite on the final code 2,007 passed. The frontend is unchanged; CI runs it.
- **Independent reviews:** specification PASS WITH FINDINGS (4 MAJOR, all applied); code PASS WITH FINDINGS (no MAJOR; three small defects fixed, test gaps closed, not re-reviewed).
- **Evidence limit:** everything was tested against a fake transport. **No real provider call has been made, and real generation is not verified.**
- **Tracking:** Story 2.3 `review`; `done` only after the merge, on Story 2.4's branch.

### Open items
- **First approved real call** and the first-use schema compilation against the 90-second timeout.
- **Story 3.1 duty:** `build_real_runner` with one real-mode settings object.
- **Limits, margin and timeouts:** reviewed after the first real session.
- **C2, U-1, U-2:** open, unchanged.

## 2026-11-30 kl. 06:43 — Amma Kwaasi-Eide

### Task
Post-merge closeout of Story 2.3, to be carried on Story 2.4's branch, and preparation of the first approved real call.

### Plan
- Verify PR #56 through the GitHub API and git, fast-forward `main`, prepare the closeout lines and propose the controlled test.

### Result
- **PR [#56](https://github.com/IBE160-2026/G42-eide/pull/56)** merged 2026-11-30 05:38:57Z as `74d08d8f4d1ab11e163800d6d4170acbd4003b7a` (parents `5ba6706`, `7a4c595`; same tree as the approved head). CI run 46360664160: both checks success, the backend on Linux. `main` fast-forwarded.
- Story 2.3: `done`. Commits `1de9cbd`, `78bc5a2`, `71d4664` and `7a4c595`.
- The first real call was proposed only. No credentials, no server and no provider call.

### Open items
- Unchanged: the first approved real call, schema compilation, the Story 3.1 duty, the limits review, C2, U-1 and U-2 (`issues.md`).

## 2026-11-30 kl. 18:57 — Amma Kwaasi-Eide

### Task
Record the first approved real AI generation (Checkpoints 338–341).

### Plan
- Prepare and verify the machine without reading `backend/.env`; the developer runs every command, approves the single upload and reports the results; Claude Code inspects the saved response locally.

### Result
- **Developer-reported:** Console limits (organization USD 5, workspace USD 2, USD 5 prepaid, automatic top-up off); one upload, HTTP 200 in 9.552402 s; one count line (3,171 input tokens, 372 ms) and one generate line (3,171 input, 1,798 output tokens, 9,152 ms, `stop=complete`).
- **Independently verified:** document hash unchanged; response structure, counts and empty page lists; contract validation; content against the document; the estimate USD 0.0012161 and the zero token difference, computed from the reported numbers; one listener on 127.0.0.1 and one server process.
- **Quality:** no unsupported facts found. One spelling error («tør luft» instead of «tørr luft» in quiz answer 2) and a few unidiomatic phrases.
- **Console reconciliation: pending.** The pages showed zero as of 16:56 UTC, before the call.
- Claude Code made no provider request and never read the key. The response is not committed.
- This is **not** full real-mode acceptance: no PDF, no browser, no English, one document.

### Open items
- Console usage and cost; a wrong key and an empty balance; limits and margin review; Norwegian quality session (Story 3.5); C2, U-1, U-2.

## 2026-11-30 kl. 19:20 — Amma Kwaasi-Eide

### Task
Record the cleanup after the first real call (Checkpoint 342).

### Plan
- Update the closeout to what was actually done.

### Result
- **Developer-reported:** log lines saved locally; normal shutdown; `backend/.env` kept, with the key, and set to `AI_MODE=demo` (`mode demo | key set True`), `AI_CALL_CAP=1`; the key is retained for later approved tests; no second generation.
- **Independently verified, without reading the file:** `backend/.env` is ignored, untracked and in no commit; the two processes are gone; port 8000 has no listener; the saved log holds exactly the two recorded lines.
- The deletion proposed at Checkpoints 338 and 341 was not carried out, by the developer's decision.

### Open items
- **A key is stored locally in demo mode.** Changing one line to `real` makes paid calls possible again. It expires after 30 days (developer-reported).
- Console reconciliation: unchanged, pending. The actual charge is not verified.
