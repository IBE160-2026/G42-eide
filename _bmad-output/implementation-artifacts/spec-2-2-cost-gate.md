---
title: 'Story 2.2: Cost gate (call cap, token ceiling, paid-call counter)'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-11-run-a-complete-pass-one-at-a-time-stage-6.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-1-upload-route-with-the-byte-cap.md'
---

<!-- APPROVED and frozen at Checkpoint 333 (2026-11-29) by the developer, as reviewed and corrected at Checkpoint 332, including Q1 (margin 1,000, reviewed after the first real session), Q2 (0 for ai_call_cap only), Q3 (deferred-work.md) and Q4 (ConnectorError to ai_unavailable, anything else internal_error).
Freeze edits: status, the frozen markers, the Q3 and Q4 tags and the "Decided questions" heading; no requirement, row or value changed. Whole file as presented at Handover A: 9a3c54306cea468b33b4ee9880d8aeea7f72949a54dd54b21a69e7730414fd4f.
Frozen-block SHA-256 (R235-01: CRLF to LF, the lines from "## Intent" through the last line matching ^\| CG\d+ , joined with LF, no trailing LF, UTF-8): a52d398843adbe8ab95930bfabbca813f866c68feaea0a306c4b3c7af6b316a4; 23 rows (CG1-CG23). The marker lines are excluded. -->

> **Status:** approved and frozen at Checkpoint 333 (2026-11-29). Implemented as `e9f7f62`; merged into `main` as `5ba6706` via PR #55 (2026-11-29); `status` is `done` since the closeout carried on Story 2.3's branch.

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** nothing limits paid AI calls. The real connector (Story 2.3) must not exist before the safeguards do.

**Approach:** a cost gate inside `run_pass`, between stage 3 and stage 4, real mode only: call cap, then token count plus margin against the ceiling, then the paid-call counter, which is incremented immediately before `generate`.

These are **spending safeguards, never a guarantee** that the budget cannot be exceeded. The hard limits are outside the app: the Anthropic Console spend limit and prepaid credit with auto-reload off.

**Out of scope:** the real connector, the SDK, retries, prices or amounts in the app, the README's real-mode section (2.11), every frontend change, CI (C2).

## Verified facts

1. **Provider documentation** (`platform.claude.com/docs`, pages "Token counting" and "Pricing", read 2026-11-29; documentation, not measured):
   - token counting is "free to use", with its own requests-per-minute limit, separate from message creation;
   - the count "is an **estimate**"; the actual number "might differ by a small amount", and it might include system-added tokens that are not billed;
   - Claude Haiku 5.5 costs USD 0.10 per million input and 0.50 per million output tokens, for prompts up to 100,000 tokens. A pass at the 60,000 ceiling with 16,000 output tokens is then about USD 0.014, and 20 such passes about USD 0.28. Prices can change, and none of this is used in code.
2. **What is not known:** whether a failed, refused, timed-out or abandoned generation is billed. This spec assumes that **any** started generation may be.
3. **Counting sends the document to the provider.** Free is not private: a pass that is refused by the cap must therefore not count.
4. **Code today:** `PassRunner` never counts; `PassGuard` holds only the lock; `ai_call_cap` is a `PositiveInt`, so 0 refuses to start; `/api/status` has no field for the cap, the ceiling or the margin.
5. **Prototype** on a scratch copy of the design below: 1,380 of 1,385 existing tests pass. The five failures come from CC-22 item 1 (one) and `BlockingConnector` in item 2 (four); `Broken` in item 2 would pass, but for the wrong reason. Story 1.11's frozen "No cost gate" row and its test are unedited and still pass: the test covers demo-mode passes and the source of `pass_runner.py`, and the gate is a module of its own (see SV-22).

## Requirements

| Source | Requirement | Covered by |
|---|---|---|
| Story 2.2 AC 1–2, AR-16, AD-15 | cap first; then count + margin against 60,000 | D2–D4; CG1–CG8 |
| AC 3 (D4's reading, Q4) | counting failure → `ai_unavailable`, no paid call | D4; CG9–CG10 |
| AC 4, AR-17, AD-16 | counter in `PassGuard`, immediately before `generate`, whatever the outcome; counting not counted | D5; CG11–CG14 |
| "And": demo skips; settings; cap never sent to the frontend | D1, D6; CG15–CG17 |
| "And": described as spending safeguards | Intent; D7; CG20 |
| AR-26, AD-6 | nothing from the document or provider in logs or errors | D8; CG18 |
| C1, Story 3.7 | a cap of 0 gives `session_call_limit_reached`, no paid call | D6; CG2, CG16 |
| `issues.md` (Story 1.14 D11) | `GET /api/demo/sample.pdf` leaves the counter unchanged | CG15 |

## Decisions

- **D1 — where:** a new `backend/app/pipeline/cost_gate.py` with `check_cost_gate(connector, request, settings, guard)`, called by `run_pass` after `build_request` and before the connector, only when `settings.ai_mode == "real"`, for both sources. Every route and the Story 3.1 recording script must use `run_pass`. The gate is active only with real-mode settings, so a provider connector must never be combined with demo settings (D11 e). Demo mode calls neither the gate nor the counter.
- **D2 — exact order in real mode:**
  1. pass lock (existing); stages 1, 2 and 3 (existing);
  2. `paid_calls >= ai_call_cap` → `session_call_limit_reached` (503). Nothing is sent to the provider, not even a count;
  3. `count_input_tokens(request)`, exactly once;
  4. `count + ai_token_margin > max_input_tokens` → `file_too_large`, `limit: "tokens"` (413);
  5. `try_count_paid_call(cap)`: re-checks the cap and increments in one step. Refused → `session_call_limit_reached`;
  6. `generate(request)` with the **same** request object, as the next statement.
- **D3 — cap meaning:** `ai_call_cap` is the number of `generate` calls one server process may **start**. 0 allows none. The count is in memory and starts at 0 with each process; a restart (or `--reload`) resets it. It is per server process, shared by every tab and both sources.
- **D4 — counting [APPROVED, Q4]:** AC 3's "raises" is read as the contract's `ConnectorError`; anything else is a programming error, and never a paid call. Any `ConnectorError` from counting, whatever its code (also rate limit and credit), → `ai_unavailable`. A result that is not exactly an `int` of at least 0 is a programming error: fixed-message `TypeError` → `internal_error`. Any other exception propagates to `internal_error`, as in stage 4. In every case there is no generation and no counted call. No retry. The failure is raised after the `except` clause has ended.
- **D5 — what counts:** one per started `generate`, incremented before it and never decremented. So these **count**: success, every `ConnectorError` (timeout, rate limit, credit), an unexpected exception, a refusal or cut-off, output that fails stage 5, a client that has left, and each user-triggered retry (a new pass). These **do not count**: a refusal by stages 1–3, the busy lock, the cap or the ceiling; token counting, successful or not; demo passes. The app makes no automatic retry; an SDK retry would escape the counter, so Story 2.3 must keep `max_retries=0`.
- **D6 — settings (C1):** `ai_call_cap: NonNegativeInt = 20` (was `PositiveInt`); new `ai_token_margin: PositiveInt = 1000`; `max_input_tokens` and every other positive setting unchanged. A margin greater than the ceiling refuses every document (fail closed); a margin equal to it allows only a count of 0. No literal in the gate. None of the three values appears in any reply, and `/api/status` is unchanged (UX-DR-7).
- **D7 — wording:** code comments say "spending safeguard" and never "budget guarantee". README text belongs to Story 2.11.
- **D8 — privacy and diagnostics:** the gate and the counter log nothing and keep no request or count. Failures are the existing codes and one existing `app.errors` line, without the count, the cap or the counter. No new error code, message or status.
- **D9 — atomicity:** `PassGuard` gets a read-only `paid_calls` and `try_count_paid_call(cap) -> bool`. The latter is valid only while the pass lock is held (`RuntimeError` otherwise), which catches a call made while nobody holds the lock. Ownership is a usage rule, as for `release()`: only `run_pass`, holding its own acquisition, calls it, so a check and its increment cannot interleave with another pass. No second lock, which would also break Story 1.11's non-blocking lock tests. Both routes share the app's one guard (existing). Several worker processes would each have their own counter; the supported deployment is one process (AD-3).
- **D10 — cancellation:** a client that leaves does not stop the pass (Story 2.1 D6): counting and generation still happen and count. No cancellation mechanism is added.
- **D11 — fail closed until Story 2.3:** this story creates no real connector and does not touch `generate_runner`. Story 2.3 must (a) create its runner only in real mode, with `app.state.pass_guard` and the app's settings; (b) count exactly the payload `generate` sends, including the output schema if the endpoint accepts it; (c) set `max_retries=0` for both calls; (d) map every counting failure to `ConnectorError`; (e) give the real connector the same `Settings` object as its runner, and refuse construction unless `ai_mode == "real"` (tested in 2.3). Story 3.1 also loads real-mode settings and passes that one object to both.

### CC-22 — authorized changes to existing tests

1. `tests/test_config.py`: `"AI_CALL_CAP"` leaves `POSITIVE_INT_FIELDS`. The cap's own cases (0 accepted; negative, non-numeric refused) are in CG16. Story 1.2's frozen block names only the default; its "positive" wording for the cap lies outside the block and is not edited.
2. `tests/test_generate.py` helpers only: `BlockingConnector.count_input_tokens` delegates to its inner connector, and the `Broken` connector in `test_ur17_a_failing_pass_releases_the_lock` returns 1000, so that `generate` is still what fails. No UR row, assertion or expected value changes.

### SV-22 — supersession

Story 1.11's statement that **every** path has no cost gate (the "No cost gate" row, AC 5 of that story) described that story. AR-16 and this story supersede it for real-mode passes only. The Story 1.11 spec and test are not edited.

**Ask first:** any other file, setting, error code or status.
**Never:** a provider client, SDK or network call; dependencies; contracts; connectors; `app/api/`; `application.py`; stages 1–3 and 5; `DemoConnector`; frontend; README; CI; any other existing test.

## I/O matrix

Tests: `backend/tests/test_cost_gate.py`, with a connector that records the order of `count` and `generate`. "No paid call" means: zero `generate` calls **and** an unchanged counter. Real mode with the default settings unless stated. Every refusal row also checks that the lock is free afterwards (CG8 busy: still held by its owner).

| Row | Setup | Expected |
|---|---|---|
| CG1 | success, PDF and TXT, both sources | stages 1–3, `count`, `generate`, stages 5–6 in that order; one count, one generate, the same request object in both; counter 1 |
| CG2 | cap 0 | `session_call_limit_reached`; **zero counts**, no paid call |
| CG3 | cap 1 and 3: exactly cap passes, then two more | the first cap passes run; the rest are refused with zero counts; the counter stays at the cap |
| CG4 | counter at `cap - 1`, `cap` and above the cap (seeded through `try_count_paid_call` with a larger cap, under the lock) | allowed; refused with zero counts; refused with zero counts |
| CG5 | count 58,999, 59,000 and 59,001 (ceiling 60,000, margin 1,000) | allowed, allowed, `file_too_large` with `limit: "tokens"` and no paid call |
| CG6 | ceiling 10: margin 3 with counts 7 and 8; margin 10 and margin 11 with count 0 | allowed, refused; allowed, refused |
| CG7 | cap reached **and** count over the ceiling **and** counting failing | `session_call_limit_reached`; zero counts (cap first) |
| CG8 | a document refused by stage 1, 2 or 3; a busy lock | the existing code; zero counts, no paid call |
| CG9 | counting raises `ConnectorError` with each of the three codes, and with an invalid code | `ai_unavailable`; one count, no paid call, no retry; `__context__` and `__cause__` are `None` |
| CG10 | counting returns `None`, `True`, `1.0`, `"1"`, `-1`, an `int` subclass; raises `RuntimeError`, or `KeyboardInterrupt` (direct call only) | `TypeError` (fixed message) or the error itself; `internal_error` over HTTP; no paid call |
| CG11 | the counter's value as seen **inside** `generate`, and inside `count` | already incremented; not yet incremented |
| CG12 | `generate` raises each `ConnectorError`, `RuntimeError`, `KeyboardInterrupt`; returns an invalid reply, `stop="length"`, `stop="refusal"`, invalid JSON, `insufficient_content` | the existing result for each; every one counts exactly one; lock free |
| CG13 | a user retry after each kind of failure, until the cap | each started generation counts; the cap then refuses |
| CG14 | token refusals and counting failures repeated 50 times with cap 1 | counter 0; a following good pass is allowed |
| CG15 | demo mode, also with cap 0, ceiling 1 and a failing count; `POST /api/demo`, `GET /api/demo/sample.pdf`, `GET /api/status`, `POST /api/generate` (refused) | demo results as before; zero counts; counter 0 |
| CG16 | settings: `AI_CALL_CAP` 0, 1, 20, default; -1, 1.5, text. `AI_TOKEN_MARGIN` 1, default 1000; 0, -1. `MAX_INPUT_TOKENS` and the other positive settings 0 | accepted; refused with the existing generic message |
| CG17 | `/api/status` and every error body, with distinctive cap, ceiling and margin values | status keys and values unchanged; every error body has exactly the AD-11 keys with the fixed message |
| CG18 | success and every refusal, with markers in the document, course code and exception text | no log from the gate or counter; over HTTP one `app.errors` line per error, matching exactly the existing `stage/code/duration_ms[/reference_id]` pattern; no marker in replies, records, stdout or stderr. Distinctive cap, ceiling, margin, count and seeded counter values do not appear either, searched after removing `duration_ms` and `reference_id` |
| CG19 | concurrency, cap 1, one guard: (a) 8 threads released together; (b) a pass held inside `count`, (c) a pass held inside `generate`, while others try; (d) two runners, upload and sample | exactly one `generate` in total; the others get `generation_in_progress` or, afterwards, `session_call_limit_reached`; a pass held in `count` blocks every other pass |
| CG20 | `PassGuard`: `try_count_paid_call` without the lock; at cap 0, 1 and below; `paid_calls` assignment; two guards. Source of the new code | `RuntimeError`, counter unchanged; `False`/`True` with exact increments; read-only; independent counters. The docstrings of the gate and of the counter each say "spending safeguard"; "budget guarantee" appears nowhere in the new code |
| CG21 | D2 step 5 alone: the counter reaches the cap **during** counting (a connector that raises it through the guard) | `session_call_limit_reached`, zero `generate` calls |
| CG22 | HTTP, `POST /api/generate` with an injected real-mode runner: success, cap, tokens, counting failure; and the client leaving during counting | 200, 503, 413 (`limit: "tokens"`), 502 in the AD-11 envelope; the abandoned pass still generates, counts 1 and releases the lock |
| CG23 | `create_app` in both modes | one guard, counter 0; `generate_runner` is still `None`; import scan: `cost_gate.py` imports only `app.config`, contracts and pipeline modules, and no logging |

</frozen-after-approval>

## Code Map

| File | Change |
|---|---|
| `backend/app/pipeline/cost_gate.py` | new: D2 steps 2–4, D4 |
| `backend/app/pipeline/pass_guard.py` | D9 counter; module docstring |
| `backend/app/pipeline/pass_runner.py` | D1, D2 steps 5–6; module docstring |
| `backend/app/config.py` | D6 |
| `backend/tests/test_cost_gate.py` | new: CG1–CG23 |
| `backend/tests/test_config.py`, `backend/tests/test_generate.py` | CC-22 only |
| this spec, the Story 2.2 session log, `issues.md`, `sprint-status.yaml` | documentation and tracking |
| **Story 2.1 closeout, carried on this branch:** `spec-2-1-…md` (outside its frozen block), session log 961, `issues.md`, `sprint-status.yaml` | `done`, merge record, two carried items |
| **`_bmad-output/implementation-artifacts/deferred-work.md`** [APPROVED, Q3] | one `resolution:` line each for 1.8-R3 and 1.8-R4 |

## Verification

- **Development:** `test_cost_gate.py`, `test_pass_runner.py`, `test_generate.py`, `test_config.py`.
- **Before the PR:** one full backend run. Frontend unchanged; CI runs it.
- **Mutations (scratch copy, selected):** cap `>` for `>=` at both places; cap check after counting; cap check, ceiling or margin removed; margin subtracted; `>=` for `>`; counter after `generate`, only on success, or before the gate; counter decremented on failure; counting retried; counting errors mapped by their own code or ignored (0); gate also in demo, or skipped for `sample`; step 5 ignored; lock requirement removed; a second request object; a value logged. Each must be killed.
- **Independent code review** before delivery. No manual test, no paid call.

## Decided questions (Q1–Q4 approved as recommended by the developer at Checkpoint 333)

- **Q1 (D6):** a margin of 1,000 tokens? **Recommended: yes.** The provider documents only "a small amount" of difference; 1,000 is an engineering choice, about 1.7% of the ceiling, and stays far from the 100,000-token price step. D-12 reviews it after the first real session.
- **Q2 (C1):** 0 allowed for `ai_call_cap` only. **Already approved in direction; recommended: yes.**
- **Q4 (D4):** read AC 3's "the connector raises" as `ConnectorError`? **Recommended: yes**, as in Stories 1.9 and 1.11. Anything else is `internal_error`, with no paid call either way.
- **Q3:** correct `deferred-work.md` in this story? **Recommended: yes**, two lines.

## Review log

**Checkpoint 332, independent specification review** (a reviewer that did not write the spec; scratch experiments): PASS WITH FINDINGS, 0 BLOCKER, 1 MAJOR, 6 MINOR, 2 NOTE. D2's order and the money logic were found sound. All findings are applied; the design is unchanged.

| Finding | Severity | Disposition |
|---|---|---|
| R332-01 | MAJOR | Applied: D1 and D11 (e). The gate follows the settings, not the connector: demo settings with another connector would bypass it, so Story 2.3's connector refuses demo settings |
| R332-02 | MINOR | Applied: D6, CG6 |
| R332-03 | MINOR | Applied: D4 marked for approval (Q4) |
| R332-04 | MINOR | Applied: fact 5, SV-22 |
| R332-05 | MINOR | Applied: CG17, CG18 |
| R332-06 | MINOR | Applied: CG20 requires the positive wording |
| R332-07 | MINOR | Applied: D9, the ownership rule |
| R332-08, 09 | NOTE | Applied: CG4, CG8, CG10, CG19 |

**Checkpoint 333, independent code review** (a reviewer that did not write the code; scratch copy): PASS WITH FINDINGS, 0 BLOCKER, 0 MAJOR, 4 MINOR, 1 NOTE; no money, correctness, concurrency or privacy bug. It confirmed the frozen hash, D1–D10 and this story's part of D11, CC-22, SV-22, the Code Map, the Checkpoint 332 corrections, and that the five prototype failures are resolved without weakened assertions.

| Finding | Severity | Disposition |
|---|---|---|
| R333-01 | MINOR | Closed: CG18 checks every refusal on every logger |
| R333-02 | MINOR | Closed: gate, counter and runner state compared before and after |
| R333-03 | MINOR | Closed: CG20 also scans `config.py` |
| R333-04 | MINOR | Closed: CG19 asserts that refusals count nothing |
| R333-05 | NOTE | Closed: session log, `issues.md`, sprint status |

The author closed the findings after the review; the reviewer did not review them again. Its five surviving mutants were rebuilt and are killed.

## Verification record (Checkpoint 333, 2026-11-29)

| Check | Result |
|---|---|
| CG1–CG23, `test_cost_gate.py` | 157 passed |
| Full backend suite, once by the author, on the final files | 1,539 passed, exit 0 (1,385 − 3 CC-22 cases + 157) |
| Selected mutations (scratch copy, control passes) | 51 of 51 killed before the review's findings; 6 of 6 for the findings killed afterwards |
| Frontend | unchanged, not run locally; CI runs it |
| Manual, paid calls | none |

Two of the 51 mutants survived at first. One ("count retried") was built so that it changed nothing and was corrected. The other ("lock released early") showed a gap in CG11, which now asserts one lock acquisition around the whole sequence. Two further mutants that duplicated others were replaced.

**Limits:** no provider was contacted; the provider statements under "Verified facts" are documentation claims. The safeguards follow the settings, not the connector, until Story 2.3 fulfils D11 (e). The counter is per process and resets at restart.

## Closeout (Checkpoint 335, 2026-11-29)

- **Pull request:** [#55](https://github.com/IBE160-2026/G42-eide/pull/55), head `276b46431321a281b5ecb87d8edfa1a15410e6c1`; 4 commits (`b06d0c4`, `679d898`, `e9f7f62`, `276b464`), 14 files, 1,153 insertions, 19 deletions. Created and merged by the developer.
- **Merge:** `5ba67064af8b676ce767c8cd19f50463df967170`, parents `2cead45` and `276b464`; the merged tree equals the approved head's tree. CI run 46296643907: Backend (pytest) and Frontend (Vitest) success.
- **Verified fact 2, later documentation** (read at Checkpoint 335, not measured): Anthropic's billing article says that failed requests are not charged, but that a request on track to succeed is charged when the client disconnects or times out; some refusals are billed. D5's rule (every started generation counts) is unchanged.
- **Carried forward:** the Story 2.3 and 3.1 duties (D11) and the limits review, all in `issues.md`.
- The frozen block (23 rows) is unchanged.
