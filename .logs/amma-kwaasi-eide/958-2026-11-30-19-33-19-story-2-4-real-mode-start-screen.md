# Story 2.4 real-mode start screen

## 2026-11-30 kl. 19:33 — Amma Kwaasi-Eide

> **Type of record:** a retrospective summary written by Claude Code at the end of the work. It is **not** a verbatim transcript; prompts are paraphrased. Claude Code ran the tests and the browser check; the developer did the manual smoke check and reported it.

### Task
Deliver Story 2.4: the external-AI notice, the settings and the guidance of the real-mode start screen. The branch also carries the Story 2.3 closeout (log 959).

### Plan
- **Checkpoint 342 (Handover A):** specification from the UX documents and a prototype, normal review.
- **Checkpoint 343 (Handover B):** Q1–Q6 approved; freeze, implementation, tests, automated browser check, normal code review.
- Spec: [spec-2-4-real-mode-start-screen.md](../../_bmad-output/implementation-artifacts/spec-2-4-real-mode-start-screen.md).

### Result
- **Specification:** frozen, SHA-256 `72cd35c9d9a81ea5325a0e9cf6233e135f85a408546a22bea04208738f8d081c`, 20 rows. Before freezing, R342-06 was resolved as the developer required: the limit is rounded **down**, so it is never overstated. No approved requirement changed.
- **Implementation:** `ExternalAiNotice`, `RealControls`, `RealOutcome`, `lib/format.ts`, one CSS section, three lines of placement in `page.tsx`. No upload and no generation; `Last opp` and `Generer` are focusable and guarded. Demo components are not edited.
- **Verification:** 44 new tests; full frontend suite 691 passed; lint, type check and production build pass; 64 browser checks pass; demo S1 identical to `main` at seven widths.
- **Manual smoke check (developer-reported):** all checks passed with the status-only stub. Details given: notice and guidance visible; the privacy link opened in a separate tab; language `Engelsk`, detail level `Detaljert` and course code `LOG 201` could be set; `Last opp` and `Generer` stayed guarded, with no file picker and no generation. No detail was given for `Prøv igjen`, the `Tab` order and the demo screen, which the general statement covers.
- **Isolation:** no backend was started; every API request was answered by the test; `backend/.env` was not read; the temporary server on port 3100 is stopped.
- **Procedural deviation (Checkpoint 342):** while prototyping, Claude Code ran `npx`, which downloaded `vitest` 5.1.2, `eslint` 10 and a package named `tsc` into npm's global cache, although dependency installation was not allowed. No project file, lockfile or installed module changed, and no result uses them. The developer acknowledged it at Checkpoint 343 and asked that the three cache folders be left untouched; `npx` is not used again.
- **Tracking:** Story 2.4 `review`; `done` only after the merge, on Story 2.5's branch.

### Open items
- **Story 2.5:** `Last opp` gets its file input.
- **Story 2.11:** the privacy link and its name in Narrator.
- **Unchanged:** Console reconciliation, the local API key, the Story 3.1 duty, the limits review, C2, U-1 and U-2.

## 2026-12-01 kl. 16:24 — Amma Kwaasi-Eide

### Task
Post-merge closeout of Story 2.4, carried on Story 2.5's branch.

### Plan
- Verify PR #57 through the GitHub API and git, fast-forward `main`, and prepare the closeout lines.

### Result
- **PR [#57](https://github.com/IBE160-2026/G42-eide/pull/57)** merged 2026-11-30 18:58:05Z as `d85d46b923a016f0d4c5d3f4002bf57aef03fa0d` (parents `74d08d8`, `d1c6903`; same tree as the approved head). CI run 46489717141: both checks success. `main` fast-forwarded.
- Story 2.4: `done`. Commits `9920a20`, `503c496`, `b8318f9` and `d1c6903`.

### Open items
- Unchanged: Console reconciliation, the local API key, the Story 2.11 items, the Story 3.1 duty, the limits review, Norwegian quality, C2, U-1 and U-2 (`issues.md`).
