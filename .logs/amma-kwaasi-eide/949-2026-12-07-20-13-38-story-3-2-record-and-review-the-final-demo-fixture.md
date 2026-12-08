# Story 3.2 record and review the final demo fixture

## 2026-12-07 kl. 20:13 — Amma Kwaasi-Eide

> **Type of record:** a retrospective summary written by Claude Code at the end of the specification phase. It is **not** a verbatim transcript; prompts are paraphrased.

### Task
Checkpoints 411–419: requirements discovery for Story 3.2, the developer's decisions, a specification draft with independent reviews and revisions, the U-1 assessment (G-U1), the README disclosure amendment CR-1, and the G0 freeze of the Story 3.2 specification. No implementation, no provider contact, no recording.

### Plan
- Read the Story 3.2/3.3 criteria, the Story 3.1 script and tests, the fixture-dependent backend and frontend tests, `samples/PROVENANCE.md`, the README and `issues.md` (not `architecture/technology.md`).
- Draft the specification, review it with fresh read-only subagents, revise, and stop at every checkpoint for approval; any contradiction with a frozen specification stops the checkpoint.
- Specification: [spec-3-2-record-and-review-the-final-demo-fixture.md](../../_bmad-output/implementation-artifacts/spec-3-2-record-and-review-the-final-demo-fixture.md).

### Result
- **Decisions:** CD1–CD9 (Checkpoint 412); A1, A2, S1, T1, A4, P1–P5, CL1–CL6 (413); OD1–OD2 (414); the kill rule KR (415); amendment A5 and the gate clarification UG1 (416).
- **Reviews and revisions:**
  - revision 1 reviewed as R413-01 to R413-20 (413);
  - revision 2 as R414-01 to R414-12 (414);
  - revision 3 as R415-01 to R415-15 (415);
  - revision 4 as R416-01 to R416-04 (416; the reviewer was interrupted by an HTTP 429 usage limit and resumed; verdict BLOCKED on R416-01: a 20-character data guard in the leak test could reject a valid fixture with short texts);
  - revision 5 corrected R416-01 to R416-03 (417); targeted verification READY, with non-blocking notes B-1 to B-3.
- **Checkpoint 418:** revision 5 technically accepted; B-1 accepted as non-blocking; B-2 (ST30e and M16/M17) and B-3 (stale gate wording) corrected. **G-U1 approved** by the developer: UQ1–UQ8 confirmed, adviser designated as "ChatGPT — AI project adviser" (not a human adviser or lecturer), result *allowed with conditions* (five conditions), Appendix C populated. No lecturer approval is claimed.
- **Checkpoint 419:** CR-1 approved: the Appendix B README template now also names the AI assistance in the sample PDF ("Eksempeldokumentet er utviklet av studenten med KI-assistanse fra ChatGPT og Claude Code, og inneholder en KI-generert illustrasjon. Se [`samples/PROVENANCE.md`](samples/PROVENANCE.md) for nærmere dokumentasjon."), verified by the new check B-V7. **G0 approved and the specification frozen.**
- **Freeze identifiers:**
  - frozen block SHA-256 `6725efd1e072cbf5d8d1a4dbc8d3b3a17d44563953518908ab3ef2495716812c`, lines 26–588 (end marker at line 589; LF-normalised lines joined with LF);
  - file SHA-256 before the administrative G0 lines `d4bf8d32d3df3cbcef0cd78d6553d599c1d208fde46d8b9340f99aed832223fe`;
  - final file SHA-256 `f77e859f9f62e90619fbb1759fed47fa382350adf1cf57824333daba8bf6bf47` (raw equals LF-normalised), 684 lines, LF;
  - spec `status: 'ready-for-dev'`, `review_loop_iteration: 4`.
- **Sprint status:** `3-2-record-and-review-the-final-demo-fixture: backlog` → `ready-for-dev`; `epic-3` already `in-progress`.
- **`issues.md`:** unchanged (the frozen phase-0 plan, SR37, places its updates in phases 1, 4 and 6); 45 open items. The deferred R416-01 note needs no issue, because R416-01 is resolved in the frozen specification.
- **Isolation:** no implementation, test or mutation run, no `.env`, no server, no provider contact, no `README.md` or `PROVENANCE.md` change. Nothing staged or committed: under SR37 this log, the specification and the sprint status are committed only within an approved commit gate (G-RCOMMIT), not by this skill.

### Open items
- **Phase 1 (awaiting approval):** group-1 implementation within the allowlist, mutations M1–M17, MP and FM, the fixture-independence proof V9, then G-PRE.
- **U-1 (`issues.md:19`, open):** dated update in phase 1; final re-check in Story 3.10.
- **F1, F2 and the proxy follow-up:** existing `issues.md` items; F1 and F2 are closed with evidence in phase 4 (SR25).
- **A new API key** is needed before the recording (G-KEY).

## 2026-12-08 kl. 03:08 — Amma Kwaasi-Eide

### Task
Checkpoint 420: Story 3.2 phase 1, the pre-recording implementation and verification within the frozen specification (group 1), up to G-PRE.

### Plan
- Group-1 backend changes (A1, A2, CL1, A5, SR36, SR39) and tests; the U-1 provenance subsection, the pin and `issues.md:19`.
- Frontend FI1–FI7 with data guards and synthetic tests; full suites and build.
- Mutations M1–M17 and FM1–FM5 and the V9 proof in an isolated scratch copy; G-PRE; proposed G-RCOMMIT.

### Result
- Group-1 files changed as recorded in the specification's "Phase-1 verification record (Checkpoint 420)"; nothing staged or committed.
- Backend 2,210 passed and 4 symbolic-link skips; frontend 1,441 passed; build passes.
- Mutations: 26 of 26 killed under KR. V9 passed. G-PRE satisfied.
- Pin `STORY_112_SECTION_SHA256` updated (old `75093dc9…`, new `3bae2f22…`).

### Open items
- G-RCOMMIT (the local recovery commit of the phase-0 and phase-1 files) awaits separate developer approval.
- Phases 2–6 (key, cost gate, recording, review, promotion, synchronization) not started.
- U-1 (`issues.md:19`) stays open until the final check in Story 3.10.
