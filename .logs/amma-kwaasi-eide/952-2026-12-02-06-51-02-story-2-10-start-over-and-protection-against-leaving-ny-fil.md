# Story 2.10 start over and protection against leaving (`Ny fil`)

## 2026-12-02 kl. 06:51 — Amma Kwaasi-Eide

> **Type of record:** a retrospective summary written by Claude Code at the end of the work. It is **not** a verbatim transcript; prompts are paraphrased. Claude Code ran the tests and the browser check; the manual smoke check is the developer's.

### Task
Deliver Story 2.10: the not-saved note, `Ny fil` with a native confirmation dialog, and the browser's leave/reload warning in real S4. The branch also carries the Story 2.9 closeout (log 953).

### Plan
- **Checkpoint 362 (Handover A):** PR #62 verified, `main` fast-forwarded; draft specification; normal review.
- **Checkpoint 363 (Handover B):** Q1–Q5, D1–D11 and the Code Map approved; freeze, implementation, tests, mutations, browser check, normal code review.
- Spec: [spec-2-10-start-over-and-protection-against-leaving.md](../../_bmad-output/implementation-artifacts/spec-2-10-start-over-and-protection-against-leaving.md).

### Result
- **Specification:** frozen, SHA-256 `994010d3ec67d858d256b14c8edf15034904901d1024b2ddb9db148431d2f8ca`, 22 rows. The Checkpoint 362 report had listed four whole-file hashes under the wrong file names; the files had not changed, the approved block hash matched, and the freeze comment records it.
- **Implementation (frontend only):** `NewFileControl` (the note, `Ny fil`, the native dialog, the `beforeunload` listener); `RealProvider.reset()` through `update()` with a `session` counter; the upload bar returns to the default settings on a new session, keeping its DOM nodes; CSS for the row, the note and the dialog.
- **Verification:** 18 new tests; full frontend suite 1,424 of 1,424 after the GR17 amendment (Checkpoint 363: 1,421, with 3 GR17 failures); lint, type check and production build pass; 30 browser checks pass; 20 of 22 mutations killed, 1 equivalent ("double confirm") and 1 survivor that exposes a test-evidence gap ("warning not requested": jsdom's plain `Event` treats `returnValue = ""` as a cancellation, a standards-following browser does not; corrected at Checkpoint 364).
- **GR17 (Checkpoint 364):** GR17 (Story 2.6) asserts the results area's exact children; the approved row is a new child. The developer approved a narrow amendment to CC-30: one expected child (`DIV`, the row) is inserted between the notices and the tab list, and every other assertion is unchanged. Recorded in the spec; the frozen block is unchanged.
- **Smoke check (Checkpoint 365, developer-reported):** six steps passed per the developer's screenshots and PowerShell transcript: exactly two POSTs (`min-forelesning.pdf`, `min-tekst.txt`); two `WinError 10053` exceptions on status `GET`s, trigger not established, no effect on generation. Not observed by Claude Code; keyboard focus rests on the automated and headless-browser evidence.
- **Review:** normal author review only; no independent review.
- **Isolation:** synthetic server and dummy files on loopback; no backend, key, AI call, `npx` or installation; temporary servers and browsers stopped.
- **Tracking:** Story 2.10 `review`; `done` only after the merge.

### Open items
- **New (Story 2.11):** the browser-dependent leave warning and the `preventDefault()` test-evidence gap, see `issues.md`.
- **Unchanged:** the Story 2.10 duties in `issues.md` (close at this story's closeout), R359-01, browser replay, G-5, CF-2 (documentation), the waiting state, the double click, own-PDF link limits, the UX documents, Console reconciliation, the local API key, the Story 2.11 items, the Story 3.1 duty and Epic 3 acceptance, Norwegian quality (3.5), the limits review, C2, U-1 and U-2.

## 2026-12-02 kl. 21:17 — Amma Kwaasi-Eide

### Task
Post-merge closeout of Story 2.10, carried on Story 2.11's branch (Checkpoint 366).

### Plan
- Verify PR #63 through the GitHub API and git, fast-forward `main`, and prepare the closeout lines.

### Result
- **PR [#63](https://github.com/IBE160-2026/G42-eide/pull/63)** merged 2026-12-02 20:06:29Z as `618bdc7867c077c84dff5bdf67eb3b6d36ed2419` (parents `8c5c42d`, `9aabfc2`; same tree as the approved head). CI run 46959179580: both checks success. `main` fast-forwarded; the story branch is kept.
- Story 2.10: `done`. Commits `7227ab8`, `bd8b2e0`, `a8ffcfc` and `9aabfc2`. Evidence unchanged (Checkpoints 363–365): automated and developer-reported; normal author review. Progress: 31 of 42 stories merged; one remains in Epic 2 (2.11).
- `issues.md`: the Story 2.6 hand-over and the Story 2.7 D9 duty are closed; nothing else.

### Open items
- Unchanged and carried to Story 2.11: the leave warning across browsers and the `preventDefault()` test-evidence gap, R359-01, browser replay, G-5, CF-2 (documentation), the waiting state, the double click, own-PDF link limits, Console reconciliation, the local API key and the rest (`issues.md`).
