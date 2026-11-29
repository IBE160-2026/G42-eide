# Story 1.21 back to start and demo acceptance

## 2026-11-29 kl. 10:36 — Amma Kwaasi-Eide

> **Type of record:** a retrospective summary written by Claude Code at the end of the work. It is **not** a verbatim transcript; prompts are paraphrased. Claude Code observed the git, test and build results. The manual G2 checks were performed and reported by the developer with ChatGPT's guidance; Claude Code performed none of them and has not seen the screenshots ChatGPT reviewed.

### Task
Deliver Story 1.21, the last story of Epic 1: a `Tilbake til start` button that returns the demo from the results to the start screen, and the demo acceptance checks with their recorded results. The work followed the BMAD gates G0–G3, with the developer's approval at each checkpoint (312–323).

### Plan
- Spec: [spec-1-21-back-to-start-and-demo-acceptance.md](../../_bmad-output/implementation-artifacts/spec-1-21-back-to-start-and-demo-acceptance.md).
- Discovery, draft, independent review, freeze (G0); implementation and automated tests (G1); manual checks (G2); independent review (G3); implementation commit; documentation.

### Result
**Specification**
- Discovery and draft at Checkpoints 312–313. The independent review (314) gave one MAJOR finding, corrected and verified at 315.
- Approved and frozen at 316: `f59e109` (21 rows).
- During G1 (317) the backend test `test_readme` failed. It pinned README wording from Story 1.13 D13 that this story replaces, a cross-story dependency missed at 312–315 (G1-317-01). The developer approved an amendment at 318, including a limited supersession of D13's line-13 clause: `7ad79bc` (22 rows, frozen-block SHA-256 `42d1e170c6dc32d8d1108d6875429ae9e1c97830ad50af3f4851ec7ac16bf408`).

**Implementation decisions**
- `reset()` acts only in the results state, sends no request, announces nothing and clears the status region.
- Focus moves to `Vis eksempel` synchronously in the click handler, before React removes the button.
- A wrapping heading row holds the existing `h2` and the secondary button; no dialog and no leave warning.
- The README describes the demo and gains the section "Prøve demoen".

**Automated tests (G1 PASS, final files, Checkpoint 321A):** `npm test` 647/647 in three runs; tsc, lint and build pass; backend 1,132 passed.

**Independent review (G3 PASS WITH FINDINGS) and corrections**
- The Checkpoint 320 review found no product defect, but found test gaps through which deliberately introduced defects went undetected, and gaps in the manual evidence (G3-320-01, MAJOR).
- Checkpoint 321A strengthened `back-to-start.test.tsx` and corrected one comment; app behaviour is unchanged. Every non-equivalent mutant that had survived, or been missed by its intended row, at Checkpoint 320 is now killed, independently verified. The verification found one more gap (R321-01), which was fixed and verified.
- Two earlier statements by Claude Code were corrected: the Checkpoint 317 claim that no Story 1.13 requirement was affected, and the Checkpoint 318 claim that every row was backed by a caught mutation.
- The same reviewer checked this documentation at Checkpoint 323: PASS WITH FINDINGS, no MAJOR; the findings were applied except one optional note (R323-08).

**Manual verification (G2 PASS with two approved exceptions, Checkpoint 322)**
- MB1–MB6, MB8 and MB9: PASS.
- MB7: PASS WITH APPROVED EXCEPTION. In Narrator with Chrome, H read the Sammendrag panel heading and Down Arrow did not; the other three panel headings were not heard. Automated evidence shows the correct heading first in every panel.
- MB10 (macOS): NOT TESTED; exception approved on 2026-11-29.
- Evidence, sources and limits: [test-notes.md](../../docs/testing/test-notes.md).

**Commits** on `story/1-21-back-to-start` (local, not pushed): `f59e109` (spec freeze), `7ad79bc` (amendment) and `9983dfd6f97eaf50517d4d04abca1abed01d9446` (implementation, 14 files). The documentation commit that contains this log follows.

**Issues:** closed the Story 1.19 remount reset (evidence covers the complete S4→S1→S3→S4 cycle, not `reset()` in isolation) and the screen-reader follow-up (pointing to the new entry). Updated G-4 and the Story 1.16 G2 entry. Added one new entry, listed below.

### Open items
- **Narrator Down Arrow and the panel `h3`** (new): check at Story 3.6 alongside T-3. Not a confirmed product defect.
- **Story 1.16 G2:** M-2 done (MB9); M-4 not tested, with the approved exception.
- **G-4:** the demo part is recorded; Story 3.6 remains.
- **Unchanged and open:** `DemoProvider` effect cleanup, U-1, R224-05, G3-283-01 and G3-283-02.

All are listed in `issues.md`. Next steps: push, pull request, merge verification and closeout (Story 1.21 and Epic 1 to `done`), each with separate approval.
