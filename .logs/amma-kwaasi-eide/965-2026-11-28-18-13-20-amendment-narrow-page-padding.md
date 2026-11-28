# Amendment: narrow page padding

## 2026-11-28 kl. 18:13 — Amma Kwaasi-Eide

> **Type of record:** a retrospective summary written by Claude Code at the end of the work. It is **not** a verbatim transcript; prompts are paraphrased. The authoritative record is the frozen amendment spec ([spec-amendment-narrow-page-padding.md](../../_bmad-output/implementation-artifacts/spec-amendment-narrow-page-padding.md): CSS contract D2, CC-NP 1–3, SV-NP 1–5, the 12-row matrix and MP1–MP8) together with the commits listed under Result. G2 observations and measurements are the developer's own, made in the browser with ChatGPT's guidance and reported to Claude Code. Claude Code did not observe or perform the manual browser testing.

### Task
Implement the cross-story narrow-page-padding amendment, approved as Story 1.20 D5 option 2: after the Story 1.20 merge and before Story 1.21. The work was approved at every checkpoint.

At 320 CSS px the 48px page padding from Story 1.4 D-9 left the quiz answer column narrow, with many mid-word breaks (G2-D5-01). The fix is one global `@media (max-width: 480px)` rule that gives the page frame and the header band 16px side padding, with the header keeping its 12px vertical padding. Nothing changes above 480 CSS px.

The work was done on branch `amendment/narrow-page-padding`, created from `main` at `e272825` after the Story 1.20 closeout (#49).

### Plan
- **Discovery and draft (Checkpoint 294):** the developer decided the approach:
  - mechanism M-a1, a separate global media query;
  - the existing 480px breakpoint and `--space-4`, with the header included;
  - a standalone amendment spec;
  - renegotiation of Story 1.4 D-9 and Story 1.19 FR13;
  - Story 1.19 FR11 and D3a preserved;
  - `DESIGN.md` and `EXPERIENCE.md` left to the R224-05 follow-up.

  Discovery found that the new block, being placed earlier in the file, would fail FR13's count and position checks. It would also make FR12 and Story 1.20 QR9 measure the new block instead of D3a while still passing.
- **Independent spec review (Checkpoint 295):** PASS WITH FINDINGS, R295-01 to R295-10.
- **Corrections and decisions (Checkpoint 296):** the corrections were applied. NP6 became a structural selector-list check, NP4 a substring count and NP1 a case-insensitive at-rule check; one `lastIndexOf` anchor was chosen; MP4 got six widths and MP6 a 400% zoom case. The developer decided G0-Q1 to Q5:
  - Q1: a standalone spec;
  - Q2: both anchor fixes;
  - Q3: a 167px ±1px width check instead of an arbitrary 160px minimum, with the readability judgement kept separate;
  - Q4: a comment in the D3a style;
  - Q5: no `sprint-status.yaml` entry.
- **G0 (Checkpoints 297–298):** approved and frozen (frozen-block SHA-256 `8e11cd13ad139fd38371e7b55c768354312e805947cf7165029217dcede1b1cc`, 12 rows); committed alone.
- **Implementation and G1 (Checkpoint 299):** the four Code Map files were implemented, followed by the full G1 run and an independent mutation run.
- **G2 (Checkpoints 300–304):**
  - preparation (CP300);
  - consolidation found missing evidence (CP301);
  - supplementary checks (CP302);
  - the final focus and clipping checks, and the S1 overflow measurement (CP303–304).
- **G3 (Checkpoint 303):** an independent adversarial review.
- **Acceptance and commit (Checkpoint 304):** the developer accepted G2 and G3 and approved the four-file commit.
- **Documentation (Checkpoint 305):** this step.
- **Plan document:** [spec-amendment-narrow-page-padding.md](../../_bmad-output/implementation-artifacts/spec-amendment-narrow-page-padding.md). Related: [spec-1-20-quiz.md](../../_bmad-output/implementation-artifacts/spec-1-20-quiz.md) (D5), [spec-1-19-flashkort.md](../../_bmad-output/implementation-artifacts/spec-1-19-flashkort.md) (D3a, FR11–FR13), [spec-1-4-page-shell-and-visual-foundation.md](../../_bmad-output/implementation-artifacts/spec-1-4-page-shell-and-visual-foundation.md) (D-9). The earlier specs were not edited.

### Result
- **Commits on the branch** (local; not pushed, no PR yet):
  - `8720351a071d3370d9999bd34307b2a3ad1fdbb6`, "docs: approve and freeze narrow page-padding amendment specification" (G0; parent `e272825`; the spec only).
  - `78a7f3300551d3cfff701662d9a88bf15a251c5a`, "feat: narrow page padding at 480 CSS px or less (amendment NP)" (parent `8720351`). It contains 4 files, 430 insertions and 9 deletions:
    - `frontend/app/globals.css`: the 12-line D2 block, directly after the base `.page` rule;
    - `frontend/__tests__/page-padding-css.test.ts`: new, rows NP1–NP9;
    - `frontend/__tests__/flashcards-css.test.ts`: CC-NP 1 (FR13 renegotiated to two approved 480px blocks, with D3a located by `lastIndexOf`) and CC-NP 2 (FR12 anchor);
    - `frontend/__tests__/quiz-css.test.ts`: CC-NP 3 (QR9 anchor).
  - The documentation for this step (spec Implementation Notes and Verification, `issues.md`, this log) is not committed yet.
- **Approved cross-story changes:** none of these edits an earlier spec; each is recorded in the amendment's SV-NP list.
  - Story 1.4 D-9 is narrowed at 480 CSS px or less: the page side padding is 16px and the header 12px / 16px. The token values are unchanged.
  - Story 1.19 FR13 changes from "exactly once" to "exactly twice" (the page-padding block and D3a).
  - The FR12 and QR9 test anchors point explicitly at D3a.
  - D3a's width estimates become historical.
  - Story 1.20 D5 option 2 is fulfilled.
- **G1 PASS** (Checkpoint 299):
  - the 8 CSS test files: 91/91;
  - `npm test` three runs in a row: 25 files and 626/626 each (617 before plus 9);
  - tsc, lint and build: exit 0;
  - backend: 1,132 passed.

  There was one test correction inside the new file before the full run: NP4's base-rule lookup now uses the text before the block, without weakening the check. The independent mutation run had 84 mutants: 80 killed, 2 survived (both accepted D3 limitations) and 2 negative controls that passed.
- **G2 PASS**, developer-reported (Chrome 158.0.8127.88 on Windows 11 26H2, build 26300.10075):
  - No overflow at 320, 375, 480, 481, 768 and 1280 CSS px (S4), and at 320 and 375 in S1.
  - Paddings 16 / 12-16 with the query active up to 480, and 48 / 12-48 from 481.
  - Header and content aligned at 16, 48 and 160px.
  - The quiz answers measured 168px at 320 (approved check 167 ±1) and 223px at 375. The developer judged the text readable at 320 and 375, with and without WCAG text spacing.
  - Real 200% zoom: `innerWidth` 469. Real 400% zoom: `innerWidth` 234 with DevTools docked. Both had no overflow and the query active.
  - No clipping, and focus visible, at all six widths and at 200%.
  - Keyboard checks passed at 320.
  - Tab list: two rows at 320 and 375.
  - Target sizes were measured at 320 (rounded) and 375 (exact). At the other widths, under zoom and with text spacing, and for the S1 buttons and the tab height at 375, they are inferred from the unchanged CSS `min-height` rules, not measured (the developer's acceptance decision).
- **G3 PASS WITH FINDINGS** (Checkpoint 303):
  - no blocker or major finding;
  - fresh `npm test` 626/626, tsc and lint exit 0;
  - 57 mutations: 49 killed, 8 survived.

  The developer's dispositions at Checkpoint 304:
  - G3-303-01: further NP6 structural limitations, accepted. Six override forms escape NP6: `[class~="page"]`, `main`, `body > main`, `&` nesting, the `.p\61 ge` escape and `:where(.page) { all: unset }`. They are recorded in the spec, with no test change.
  - G3-303-02: resolved by the S1 overflow measurement and the extended target-size decision.
  - G3-303-03 to 06 (notes): accepted and recorded.
- **Limitations kept in the spec:**
  - jsdom tests prove only the CSS text;
  - NP6 is a structural check;
  - mutation placement: overrides at the end of the file are also caught by QR7;
  - the 320px control sizes were rounded;
  - the 400% case was measured at 234px with DevTools docked; the readable case with DevTools closed was not measured;
  - occasional mid-word breaks in long Norwegian compound words remain;
  - the tab list wraps onto two rows;
  - flashcard widths and a separate "480/481 step" observation were not recorded.
- **Frozen specs:** amendment `8e11cd13…b1cc` (12 rows) and Story 1.20 `8b618660…dbb19` (39 rows) are unchanged. The amendment's `status` stays `ready-for-dev` until the post-merge closeout. `sprint-status.yaml` is unchanged (G0-Q5).
- **`issues.md`:**
  - G2-D5-01 closed (løst 2026-11-28);
  - G-4 extended with the amendment's reflow and accessibility evidence; still open;
  - R224-05 extended to cover both breakpoint rules; still open.

### Open items
- **R224-05:** `DESIGN.md:356` and `EXPERIENCE.md:280` must record both 480px breakpoint rules (D3a and this amendment) at their next approved revision (`issues.md`).
- **G-4:** the binding T-1 zoom and reflow checks remain for Stories 1.21 and 3.6 (`issues.md`).
- **Story 1.21:** stays `backlog` until this amendment is merged and closed out. Its remount-reset item, the screen-reader follow-up, the incomplete Story 1.16 G2 and the optional G3-283-01/02 tests are unchanged in `issues.md`.

All product items above are already listed in `issues.md`.
