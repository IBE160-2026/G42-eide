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
