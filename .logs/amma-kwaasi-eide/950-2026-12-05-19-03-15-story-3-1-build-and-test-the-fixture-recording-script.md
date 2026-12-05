# Story 3.1 build and test the fixture-recording script

## 2026-12-05 kl. 19:03 — Amma Kwaasi-Eide

> **Type of record:** a retrospective summary written by Claude Code at the end of the work. It is **not** a verbatim transcript; prompts are paraphrased.

### Task
Checkpoints 385–391: requirements discovery for Story 3.1, the developer's decisions, a specification draft, two independent reviews, two revisions, and the G0 freeze of the Story 3.1 specification. No implementation.

### Plan
- Checkpoint 385: verify the branch and baselines after the Epic 2 closeout commit `6249f8f`; read the Story 3.1–3.3 criteria, the Epic 3 rules, the requirement inventory, the architecture spine (not `technology.md`), the specs of Stories 1.13, 2.2, 2.3 and 2.11, the pipeline, connectors, settings, fixture tests and `issues.md`; establish the scope boundary between Stories 3.1, 3.2 and 3.3.
- Checkpoint 386: draft the specification from the approved decisions Q1–Q10.
- Checkpoints 387 and 389: independent adversarial review and focused re-review by fresh subagents that did not write the draft; the parent assessed each finding against the code.
- Checkpoints 388 and 390: revisions 2 and 3 with fail-closed section, count and cross-reference checks.
- Checkpoint 391: G0 freeze, sprint status, this log.
- Specification: [spec-3-1-build-and-test-the-fixture-recording-script.md](../../_bmad-output/implementation-artifacts/spec-3-1-build-and-test-the-fixture-recording-script.md).

### Result
- **Scope established (Checkpoint 385):** Story 3.1 builds and tests the recording script only; the paid recording, review and promotion of the real fixture belong to Story 3.2, the envelope regeneration and offline check to Story 3.3. `run_pass` returns validated results, not the raw reply, so the script captures `ConnectorReply.raw_json` through a connector wrapper.
- **Decisions (Checkpoint 386):**
  - Q1: approval before any provider contact, the free token count included.
  - Q2: an optional keyword-only `wrap_connector` in `build_real_runner`.
  - Q3: settings forced to `real` with call cap 1; one attempt per process.
  - Q4: Git-ignored `backend/recordings/` for the candidate and its content-free metadata.
  - Q5: mechanical JSON re-serialisation at promotion.
  - Q6: compatibility with the existing fixture tests reported; tests not changed.
  - Q7: refuse under CI or without interactive input.
  - Q8: the sample's pinned SHA-256.
  - Q9: docstring only, no README.
  - Q10: failed output is not kept.
- **Review 1 (Checkpoint 387):** 15 findings (R387-01 to R387-15), none a blocker; verdict READY AFTER CORRECTIONS. QA1–QA5 approved: approved default settings, the exact approval word `RECORD`, exit codes 0/2/3/4/5, original key order, the `/samples/.*.promote-tmp` ignore rule.
- **Revision 2 (Checkpoint 388):**
  - R387-01 to R387-15 resolved;
  - new decisions D16–D19 (spending wording, paths and junctions, line endings, file-system outcomes);
  - new compatibility check C0 (strict parse).
- **Review 2 (Checkpoint 389):** 12 of 15 earlier findings fully resolved and 3 partly; 8 new findings (R389-01 to R389-08), one MEDIUM (T35 could not pass a correct implementation); verdict READY AFTER CORRECTIONS.
- **Revision 3 (Checkpoint 390):**
  - R389-01 to R389-08 and four further corrections resolved (value comparison in D4a, the T38 positive control, the promote argument as a path, refused reparse points as a residual risk);
  - follow-ups, residual risks and the implementation-time obligations moved inside the frozen block.
- **G0 (Checkpoint 391):**
  - revision 3 approved with file SHA-256 `f3eb618bec817333cfc478c8966b3841942487751bab3c89137975a7948c456f` and frozen block `01eb6c9788f0ba67ee0167998f247ffa32d06293150bcbb6e6725dee82d6f2c0`: RF1–RF31, T1–T42, D1–D19 and D4a, C0–C7, I1–I8, M1–M7, V1–V2;
  - spec `status: 'ready-for-dev'`;
  - `sprint-status.yaml`: `epic-3` backlog → in-progress, Story 3.1 backlog → ready-for-dev.
- **Implementation allowlist:** `backend/scripts/record_fixture.py`, `backend/tests/test_record_fixture.py`, `.gitignore`, `backend/app/application.py`; none changed.
- **Process notes:** three of Claude Code's own check scripts stopped falsely during the revisions (a garbled character in a shell heredoc, an unmatched edit, a pattern that matched the header comment or a review-log label); each stopped before passing anything, was corrected and rerun. The specification was never affected.
- **Isolation:** no `backend/.env`, no key, no provider call, no server, no installation, no code or fixture change; `issues.md` unchanged by instruction; nothing staged or committed.

### Open items
- **Implementation-time obligations (RF31):** mutation checks M1–M7, the installed-source re-read V1 (`anthropic`, `httpx2`, `httpcore2`), and the Windows replacement-failure check V2.
- **F1 (unresolved, Stories 3.2/3.3):** after a promotion, `test_provenance`, `test_provenance_citation_table` and `test_response_fixture*` fail until `PROVENANCE.md` and `demo-response.json` are updated; a genuine recording may also fail C1, C3, C5 or C7. How Stories 3.2 and 3.3 keep CI green is decided when Story 3.2 starts.
- **F2 (unresolved, Story 3.2):** whether frontend tests pin fixture content such as exactly 5 items.
- **F1 and F2 not yet in `issues.md`:** the file was left unchanged at Checkpoint 391 by instruction; add both with approval.
- **Carried to Story 3.2:** U-1; a new API key (v5 revoked).
