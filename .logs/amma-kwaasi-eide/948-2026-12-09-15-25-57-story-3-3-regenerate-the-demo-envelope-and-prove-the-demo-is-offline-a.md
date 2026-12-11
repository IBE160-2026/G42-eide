# Story 3.3 regenerate the demo envelope and prove the demo is offline and keyless

## 2026-12-09 kl. 15:25 — Amma Kwaasi-Eide

> **Type of record:** a retrospective summary written by Claude Code at the end of the specification phase. It is **not** a verbatim transcript; prompts are paraphrased.

### Task
Checkpoints 435–437: discovery and planning for Story 3.3, a concise verification specification, one independent read-only review, revision 2 with the review corrections, and the G0 freeze. No implementation, test run, credential access, API call, commit or push.

### Plan
- Read the Story 3.3 criteria and the S1 amendment (`epics.md`), AR-13, AR-14 and AR-21, the regeneration code (`render_fixtures()`), the demo connector, the backend and frontend tests that cover AC1 and AC2, the README quickstart, the UI controls and `docs/testing/test-notes.md` (not `architecture/technology.md`, not any `.env` file).
- Cover AC1 and AC2 with existing tests (one local cycle plus pull-request CI), AC3 with a new manual network-off check by the developer, and the one-line SR33 docstring correction.
- Specification: [spec-3-3-regenerate-the-demo-envelope-and-prove-the-demo-is-offline-a.md](../../_bmad-output/implementation-artifacts/spec-3-3-regenerate-the-demo-envelope-and-prove-the-demo-is-offline-a.md).

### Result
- **Decisions (Checkpoint 435):** D1 SR33 included as the one-line `demo.py` docstring correction; D2 AC3 screenshots stay local, only written evidence is committed; D3 lightweight specification, one review pass, existing tests, no mutation testing. D4: in-memory envelope verification, `write_fixtures` not run to disk.
- **Checkpoint 436:** revision 1 written; one independent read-only review found R436-01 to R436-09 (2 MAJOR, 6 MINOR, 1 INFO); privacy and scope clean.
- **Checkpoint 437:** all nine findings accepted and corrected in revision 2, R436-05 scoped to `samples/` as directed: the network is disabled and confirmed before the servers start; the real Flashkort and Quiz controls; two PDF page links from different tabs; network evidence for the main app tab and the PDF viewer tab; failed external attempts count as external and fail AC3; a scheme rule fixed in advance. Dispositions are recorded in the spec's review log. No second review cycle; the corrections were verified by a line diff of revision 1 against revision 2.
- **Freeze identifiers:**
  - frozen block SHA-256 `a7b3d78cded0f6290b829d8ab110e2f8272b3993aed1c31aaad88559bf1d3021`, lines 21–139 (end marker at line 140; LF-normalised lines joined with LF);
  - file SHA-256 before the G0 administrative lines `8851879fc0bab5be08e3d626bcf61983b66776558b0e61d0a6fdbed008d4d26c`;
  - spec `status: 'ready-for-dev'`, `review_loop_iteration: 1`.
- **Sprint status:** `3-3-regenerate-the-demo-envelope-and-prove-the-demo-is-offline-a: backlog` → `ready-for-dev`.
- **`issues.md`:** unchanged (line 122, SR33, is closed only after the merge, SR8).
- **Isolation:** no implementation, test run, server, `.env` access or provider contact. Nothing staged or committed: the specification, the sprint status and this log are committed only within an approved commit gate.

### Open items
- **Phase 1 (awaiting approval):** SR3, the `demo.py` line 1 docstring, and V2.
- **Then:** V1 (one local cycle), the AC3 manual check step by step and its record in `test-notes.md`, G-COMMIT, G-PR, G-MERGE and G-CLOSE, each separately approved.
- Existing follow-ups outside Story 3.3 remain open in `issues.md` (Console billing reconciliation, key housekeeping, R428-03, U-1, the Story 2.11 findings, the proxy item).

## 2026-12-09 kl. 21:09 — Amma Kwaasi-Eide

### Task
Checkpoint 438: phases 1 and 2 under the frozen Story 3.3 specification: the SR33 docstring correction, the SR2 integrity checks and one local automated verification cycle, with the evidence recorded. No credential access, API calls, dependency installation, staging, commits or pushes.

### Plan
- Apply SR3 exactly; check the line diff and that the parsed code is unchanged apart from the docstring.
- Run SR2 (a)–(c) and the sample PDF hash before the suites; stop on any failure.
- Run the full backend suite, `npm test` and `npm run build` once; extract the 14 named backend tests and the 2 named frontend tests from the run reports.
- Record the evidence in the specification ("Implementation and automated verification record") and here.

### Result
- **SR3:** `backend/app/connectors/demo.py` line 1 now reads "returns the bundled recorded fixture (Stories 1.13 and 3.2; AD-4, AD-13)."; one line changed, CRLF working copy kept; code identical apart from the docstring (`ast` comparison); nothing reads `__doc__`. V2 PASS.
- **SR2:** diff against `7de9ef4` for `samples/` and `status-response.json` exit 0; `samples/` status clean; fixture hash `c141b691…` and sample PDF hash `2e831fac…` as expected.
- **V1:** backend 2,252 collected, 2,248 passed, 4 skipped (known Windows symbolic-link skips), 0 failed; frontend 41 files, 1,441 passed; build compiled with TypeScript and 3 static pages. All 14 named backend tests and both frontend contract tests passed.
- **AC1 and AC2:** met locally; final crediting with green pull-request CI. AC3 not started.
- **Integrity:** frozen block `a7b3d78c…` unchanged; changed paths within the allowlist; 30 protected entries unchanged and unstaged; index empty. `write_fixtures` not run; no test added; no mutation testing.

### Open items
- **Phase 3 (awaiting approval):** the AC3 manual network-off check M0–M11, step by step, and its record in `docs/testing/test-notes.md`.
- Then phase 4 (records, V4, G-COMMIT), phase 5 (G-PR, CI, G-MERGE) and phase 6 (G-CLOSE, `issues.md` line 122), each separately approved.

## 2026-12-11 kl. 23:40 — Amma Kwaasi-Eide

### Task
Checkpoints 439–440: a standalone checklist for the AC3 network-off check (kept outside the repository), the developer's manual run, and the AC3 record, Phase 4 records and delivery-readiness report. No test rerun, credential access, API call, staging, commit or push.

### Plan
- Checkpoint 439: write the M0–M11 checklist with the README commands for Windows, DevTools steps, pass and fail criteria, screenshot rules and a results form.
- Checkpoint 440: record the developer's results in `docs/testing/test-notes.md` (new section only), set the sprint line to `review`, append the spec record and this section, re-check V4 and the frozen hash, and propose the commit scope.

### Result
- **Runs:** the 10 December run was made while still online and is recorded as a clarification only, not as AC3 evidence. The 11 December run (about 23:15–23:40 CET; M2–M11 repeated after M0 and M1) is the AC3 evidence: all steps PASS; network confirmed off (`ERR_INTERNET_DISCONNECTED`) before the servers started; main app tab 0 of 24 requests after the domain filter; PDF viewer tab 13 of 15 remaining, all Chrome-internal and status 200, with no external `http`/`https`/`ws`/`wss` request. **AC3 PASS** [D, S].
- **Evidence handling:** photographs were reviewed in the developer's ChatGPT conversation; Claude Code has not seen them and none is in the repository.
- **Records:** `test-notes.md` +55 lines appended (none changed); `sprint-status.yaml` Story 3.3 → `review`; spec "AC3 manual verification and delivery-readiness record (Checkpoint 440)". `issues.md` unchanged; line 122 stays open until after the merge.
- **Integrity:** frozen block `a7b3d78c…` unchanged; `samples/` and `status-response.json` unchanged; `demo.py` unchanged since the Checkpoint 438 cycle, so no rerun was needed; changed paths within the allowlist; 30 protected entries untouched; nothing staged.

### Open items
- **G-COMMIT (awaiting approval):** five paths (spec, sprint status, `demo.py`, `test-notes.md`, this log).
- Then G-PR with CI (V5), G-MERGE and G-CLOSE (`issues.md` line 122), each separately approved.
- Limits recorded: the 13 PDF-viewer entries were not itemised by scheme; the Chrome version at run time was not reported.
