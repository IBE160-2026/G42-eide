---
title: 'Story 2.10: Start over and protection against leaving (`Ny fil`)'
type: 'feature'
created: '2026-12-02'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/EXPERIENCE.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/DESIGN.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-6-generate-and-see-my-results.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-7-page-links-to-my-own-pdf.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-21-back-to-start-and-demo-acceptance.md'
---

<!-- APPROVED and frozen at Checkpoint 363 (2026-12-02) by the developer, as presented at Checkpoint 362 (whole file 880a4dcd84db39755579d94db0d94090b5f58d050a639f8b5afa724020583926, frozen block then efcb5420174dc26a0767ea6b4705a1298e07ce6decd3a54d4923160e14f6efff, 22 rows), with Q1-Q5, D1-D11 and the Code Map approved as recommended.
The Checkpoint 362 report listed this file's whole-file hash wrongly as 3e458f4d... (that was issues.md's hash; four labels were shifted in the report). The file did not change after Handover A, and the approved frozen-block hash matched.
Freeze edits: status, this comment, the status line, the approval tags in CC-30 and SV-30, and the "Decided questions" section. No row or value changed.
Frozen-block SHA-256 (R235-01: CRLF to LF, the lines from "## Intent" through the last line matching ^\| NF\d+ , joined with LF, no trailing LF, UTF-8): 994010d3ec67d858d256b14c8edf15034904901d1024b2ddb9db148431d2f8ca; 22 rows (NF1-NF22). The marker lines are excluded. -->

> **Status:** approved and frozen at Checkpoint 363 (2026-12-02). Implemented as `a8ffcfc`; merged into `main` as `618bdc7` via PR #63 (2026-12-02); `status` is `done` since the closeout carried on Story 2.11's branch.

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** real-mode results can be lost without warning by a reload or by closing the tab, and once results are shown there is no way to start over except reloading the page.

**Approach:** in real S4, show the not-saved note and `Ny fil`, and register the browser's leave/reload warning. `Ny fil` opens a native confirmation dialog; `Avbryt` and `Esc` keep everything; `Fortsett` removes the warning first, then leaves S4 through the provider's one transition (which revokes the PDF's object URL), clears the file and the results, resets the settings and moves focus to `Last opp`. Frontend only.

**Out of scope:** any persistence or recovery of results; the browser's own warning text; `Ny fil` in S5 (a new file is chosen there directly, Stories 2.8, 2.9); any change to the demo, to the error handling or to the request path; cross-browser and screen-reader acceptance (Stories 2.11, 3.6).

## Verified facts

1. **Requirements** (`epics.md:1335-1366`): AC 1 real S4 shows the not-saved note `Resultatene lagres ikke. De forsvinner hvis du lukker eller laster inn siden på nytt.` and `Ny fil`, and the browser's leave/reload warning is on (UX-DR-12, UX-DR-31); AC 2 `Ny fil` opens a native `<dialog>` with `showModal()`, labelled by `Resultatene blir ikke lagret og vil forsvinne. Vil du fortsette?`, initial focus on `Avbryt` (UX-DR-29); AC 3 `Avbryt` or `Esc` keeps everything, focus to `Ny fil`; AC 4 `Fortsett` removes the leave warning first, then clears results, revealed answers and the in-memory PDF and revokes the object URL, S1 returns with the default settings, focus to `Last opp`; the warning is off in every other state and in demo; Vitest covers the dialog focus rules, `Esc`, clearing, and registering and removing the warning.
2. **UX** (EXPERIENCE.md lines 70, 103, 104, 176–178, 196, 225–227, 235–236): the texts above, `Ny fil`, `Avbryt`, `Fortsett`; S4 order `h2` `Resultater` → Verification Notice → skipped-pages notice → not-saved note → `Ny fil` → tabs; the note is "the accessible explanation for the browser's leave/reload warning (whose text the browser controls)"; `Esc` is handled through the `cancel` event as `Avbryt`; `Fortsett` "disables the leave/reload warning, then clears results (including revealed answers) and the in-memory PDF and returns to S1 with default settings (no double confirmation); focus moves to `Last opp` after S1 renders"; the listener is registered only in real S4 and removed on `Fortsett` "just before the page is cleared".
3. **Design** (DESIGN.md lines 137–139, 243–249, 297, 381, 385–386, 395, 359): `Ny fil` and `Avbryt` are secondary buttons, `Fortsett` primary; the not-saved note is plain `{colors.text-muted}` text in `{typography.small}`, "no box", on the same row as `Ny fil`, wrapping at narrow widths; the dialog is a card (`{colors.surface}`, 1px `{colors.border}`, `{rounded.lg}`, no shadow, body text), its button row wraps; `::backdrop` `{colors.backdrop}` (`rgb(42 40 35 / 0.55)`). The approved mockup (`direction-refined-rolig.html:254-257`) shows the note and `Ny fil` in one row after the notices, the note without an icon.
4. **Merged code** (`8c5c42d`): `RealProvider.update()` is the only transition and revokes the URL of a `success` state that is left (spec 2.7 D4); `chooseFile()` refuses in S4; the settings are local state of `RealUploadBar`; `Last opp` is natively disabled in S4 and is the registered startup focus target (`registerStartupFocusTarget`); `ResultTabs` keeps tab, card and revealed answers only while mounted. The demo's `Tilbake til start` (Story 1.21) has no dialog and no warning.
5. **Test environment:** jsdom 29.1.1 has no `HTMLDialogElement.showModal`; Vitest needs a small stub, so the native behaviour (top layer, inert background, `Esc` → `cancel`) is verified only in the browser check.
6. **Browsers:** the `beforeunload` warning's text and whether it appears are the browser's; current browsers show it only after the user has interacted with the page and may skip it on some platforms. A native modal dialog makes the rest of the page inert; it is not a strict focus trap (Chrome lets `Tab` reach the browser's own controls).
7. **Existing test asserting the interim:** `generate.test.tsx` GR18 asserts that real S4 has no `Ny fil`, no not-saved note and no `beforeunload` listener (spec 2.6 D7: "Until 2.10 there is no leave warning").

## Requirements

| Source | Covered by |
|---|---|
| AC 1, UX-DR-12, UX-DR-31 | D1, D2, D7; NF1, NF2 |
| AC 2, UX-DR-29 | D3; NF3, NF18, NF20 |
| AC 3 | D4; NF4, NF5, NF20 |
| AC 4, UX-DR-29 | D5, D6; NF6, NF8–NF10, NF20 |
| "off in every other state and in demo" | D7; NF2, NF12, NF14, NF15 |
| "Vitest covers …" | NF2–NF16 |
| UX-DR-35 (keyboard and focus) | D3–D5; NF3–NF6, NF20 |
| UX-DR-2 (not-saved-note, dialog) | D1, D11; NF19 |
| AR-8 (zero persistence), spec 2.7 D4/D9 duties | D5, D9; NF6, NF16 |
| Spending safeguards unchanged | D8; NF7 |
| Stories 1.21, 2.7–2.9 unchanged | D10; NF15, NF17, NF21, NF22 |

## Decisions

- **D1 — S4 layout** (fact 2, 3): `RealOutcome`'s S4 renders, in order, `h2` `Resultater`, `ResultNotices`, a row with the not-saved note (`p`, plain muted small text, no icon; Q1) and `Ny fil` (`button-secondary`, `type="button"`), then `ResultTabs`. The row wraps at narrow widths. Only in real S4: not in S1–S3, S5 or demo.
- **D2 — `Ny fil`**: a real button, never disabled; activating it opens the dialog with `showModal()` unless it is already open. It sends nothing and changes no state.
- **D3 — the dialog** (Q2, Q3): a native `<dialog>` next to `Ny fil`, closed until opened, containing the question `p` (its `id` is the dialog's `aria-labelledby`; no `aria-describedby`) and a button row `Avbryt` (`button-secondary`) then `Fortsett` (`button-primary`), both `type="button"`. After `showModal()`, focus is set explicitly on `Avbryt` (React's `autoFocus` does not apply to an opened dialog). The background is inert by the browser; no custom focus trap, no `role="alertdialog"`, no extra `aria-modal`.
- **D4 — `Avbryt` and `Esc`**: `Avbryt` closes the dialog; `Esc` raises `cancel`, which closes it the same way. On every close that is not a confirmation, focus moves explicitly to `Ny fil`. Nothing else changes: the results, the selected tab, the card, revealed answers, the object URL, the file, the locked settings and the leave warning stay.
- **D5 — `Fortsett`**, in this order, synchronously in its click handler: (1) remove the `beforeunload` listener; (2) close the dialog as a confirmation; (3) `reset()` on the provider, rendered at once (`flushSync`); (4) focus `Last opp` through the registered focus target. `reset()` acts only in `success`: `update({ phase: "ready" })` (which revokes the URL exactly once), the file cleared in state and ref, and the session counter increased. A second activation does nothing. No announcement: the focus move to `Last opp` is the cue (UX-DR-29 names none).
- **D6 — settings and the results session**: `RealUploadBar` resets language, detail level and course code to the `/api/status` defaults when the provider's session counter changes (state adjusted during render; `Last opp`, the fields and `Generer` keep their DOM nodes). `ResultTabs` unmounts with S4, so the next results start at Sammendrag, card 1, answers hidden (as Story 1.21).
- **D7 — the leave warning**: one `beforeunload` listener (`addEventListener`, never `window.onbeforeunload`), added while real S4 is mounted and shown, by the component that holds `Ny fil`; its handler calls `preventDefault()` and sets `returnValue = ""`. It is removed first by `Fortsett` (D5) and in every case by the component's effect cleanup (leaving S4, unmounting, `<Activity>` hiding). The warning's text and appearance are the browser's (fact 6); the app promises only that it asks for it in real S4.
- **D8 — no request, no counter**: opening, cancelling or confirming sends nothing. The backend's call cap counts per server start and is not reset by a new study session; the next pass goes through the unchanged `start()` (one press, refs, `loading` first) after a new file.
- **D9 — privacy and resources**: after `Fortsett` the page holds no reference to the old `File`, results or URL; nothing is stored; the open PDF tabs keep their contents (spec 2.7 Q5).
- **D10 — unchanged**: the demo (no dialog, no warning, `Tilbake til start`), Story 2.7's links and URL ownership, Story 2.8 and 2.9's error handling, the request path.
- **D11 — CSS**: new rules for the row, the note, the dialog, its `::backdrop` and button row, from existing tokens only; no new token.

### CC-30 — authorized changes to existing tests [APPROVED, Q4]

`generate.test.tsx` GR18: its assertions that real S4 has no `Ny fil`, no not-saved note and no `beforeunload` listener become assertions that they are present and registered once; the rest of GR18 (no demo heading, no `Tilbake til start`) stays. No other test changes.

### SV-30 — supersession [APPROVED, Q4]

Spec 2.6 D7's "Until 2.10 there is no leave warning" and "`Generer` stays unavailable until 2.10 or a reload" (S1 after `Fortsett` now also ends it), and GR18's absence of `Ny fil`, the note and the warning. The specs are not edited. `issues.md`: the Story 2.10 duty from spec 2.7 D9 and the Story 2.6 hand-over item close at this story's closeout.

**Ask first:** any other file, text, dependency or rule; any backend change; any change to the demo.
**Never:** a request from the dialog; storage or recovery of results; `window.onbeforeunload`; native `disabled` on `Generer`; new Norwegian text.

## I/O matrix

Tests: `frontend/__tests__/new-file.test.tsx` (the real `<Home />`, faked `fetch`, a stub for `showModal`/`close`/`cancel`, spies on `addEventListener`/`removeEventListener` and the object URL). Synthetic replies and dummy files only.

| Row | Setup | Expected |
|---|---|---|
| NF1 | real S4 (PDF and TXT) | after the notices and before the tab list: the note with the exact text (no icon) and `Ny fil` (`type="button"`, not disabled); absent in S1, S2, S3, S5 and demo |
| NF2 | entering real S4 | exactly one `beforeunload` listener added; a dispatched `beforeunload` event is cancelled; none in S1–S3, S5, demo; `window.onbeforeunload` never set |
| NF3 | `Ny fil` by click, Enter and Space | `showModal` once; the dialog open, named by the question (exact text), buttons `Avbryt` then `Fortsett` (exact); focus on `Avbryt`; no request |
| NF4 | `Avbryt` | dialog closed; focus on `Ny fil`; results, selected tab, card, revealed answers, URL (not revoked), file chip, locked settings and the listener unchanged |
| NF5 | `Esc` (`cancel`) | as NF4 |
| NF6 | `Fortsett` | the listener removed before any revocation or state change; the URL revoked exactly once; results and dialog gone; S1 guidance; no file chip; the fields at the status defaults (also non-default defaults); `Generer` aria-disabled and described by the guidance; `Last opp` enabled and focused; nothing announced |
| NF7 | open, cancel, `Esc`, confirm, repeated | no request of any kind; no timer |
| NF8 | after `Fortsett`: a new file, `Generer`, success; three sessions in a row, PDF and TXT mixed | one POST per press with the new file and default settings; each PDF success one new URL, each revoked once at its `Fortsett`; one listener per S4 |
| NF9 | TXT results, `Fortsett` | as NF6 without any URL |
| NF10 | a session with another tab, card and revealed answers, `Fortsett`, a new success | Sammendrag selected, card 1, answers hidden |
| NF11 | Strict Mode: NF3–NF6 | one listener while in S4; one URL; one revocation |
| NF12 | `<Activity>` hidden and shown in S4 | listener removed while hidden, one again when shown |
| NF13 | `Ny fil` twice before a re-render; `Fortsett` twice in one tick | `showModal` once; one reset, one revocation |
| NF14 | unmount in S4 | listener removed; URL revoked once (spec 2.7) |
| NF15 | demo: S4 and `Tilbake til start` | no `Ny fil`, note, dialog or listener; Story 1.21's rows pass unchanged |
| NF16 | the NF8 flow with spies as GR28 | no storage, console, `sendBeacon`, extra request or file read; title and URL unchanged |
| NF17 | S5 of every group | no `Ny fil`, note or listener; Story 2.8 and 2.9 rows pass unchanged |
| NF18 | markup | a native `dialog` element; `aria-labelledby` resolves to the question; no `role="alertdialog"`, `aria-describedby` or form submit |
| NF19 | browser: styles at 320 px and 1280 px | note muted small text; `Ny fil` secondary; dialog surface, 1px border, 12px radius, backdrop `rgb(42 40 35 / 0.55)`; the row and the dialog wrap without overflow |
| NF20 | browser (headless Chrome, built page, synthetic API, real keys and clicks) | `Ny fil` opens a modal dialog, `Avbryt` focused, the page behind inert; `Esc` closes, focus on `Ny fil`; before `Fortsett` a navigation raises the browser's `beforeunload` dialog, after it none; `Fortsett`: `Last opp` focused, the old URL no longer loads; negative controls |
| NF21 | demo snapshot | identical to the approved Story 2.6 snapshot in 21 states |
| NF22 | existing suites, lint, type check, production build | pass; only CC-30's edits |

</frozen-after-approval>

## Code Map

| File | Change |
|---|---|
| `frontend/components/NewFileControl.tsx` | new: D1–D5, D7: the note, `Ny fil`, the dialog, the leave warning |
| `frontend/components/RealOutcome.tsx` | D1: renders `NewFileControl` between the notices and the tabs |
| `frontend/components/RealProvider.tsx` | D5: `reset()` and a `session` counter in the flow; comments |
| `frontend/components/RealControls.tsx` | D6: resets the settings when `session` changes; comment |
| `frontend/app/globals.css` | D11: rules for the row, the note, the dialog and its backdrop |
| `frontend/__tests__/new-file.test.tsx` | new: NF1–NF18 |
| `frontend/__tests__/generate.test.tsx` | CC-30 only |

Not touched: the backend, dependencies, `lib/*`, the demo components, `ResultTabs`, the panels, `PageLinks`.

## Verification

- **Handover B:** targeted Vitest runs; about 15 mutations (the order in `Fortsett`, the listener's add/remove, revocation, `reset()` outside S4, the settings reset, the focus target, `Avbryt`/`Esc` keeping state, the `showModal` guard, demo and S5 absence); NF19–NF21 on the final bytes; one full frontend regression, lint, type check and build on the final bytes; dependencies and backend unchanged.
- **Developer smoke check (about three minutes, Story 2.7's stub `link_stub.py`, dummy files, no paid call):** results from `min-forelesning.pdf` show the note and `Ny fil`; a reload attempt shows the browser's warning (cancel it); `Ny fil` → `Avbryt` and `Ny fil` → `Esc` keep everything; `Ny fil` → `Fortsett` gives S1 with default settings and focus on `Last opp`; a reload now has no warning; `min-tekst.txt` → results → `Ny fil` → `Fortsett`.
- **Review:** normal review by the author; the risk is state and lifecycle, not spending (Q5).

## Decided questions (Q1–Q5 approved as recommended by the developer at Checkpoint 363)

The questions as presented at Checkpoint 362, each **Decided: as recommended**; D1–D11 and the Code Map approved. As the developer stated them:

- **Q1:** the plain muted not-saved note without an icon, following DESIGN.md and the mockup.
- **Q2:** the dialog named by the question, without a redundant description.
- **Q3:** the native modal dialog with `showModal()`, without a custom focus trap; verify that background application controls cannot be operated while it is open.
- **Q4:** CC-30 and SV-30 exactly as presented.
- **Q5:** normal focused author review; an independent review only if the implementation reveals a material new risk.

- **Q1 (D1):** the not-saved note as plain muted text without an icon? **Recommended: yes**, per DESIGN.md (`not-saved-note`: "no box") and the mockup. UX-DR-12's "each has icon + text" describes the `notice-*` components; the note is its own component in UX-DR-2.
- **Q2 (D3):** the dialog named by the question through `aria-labelledby`, with no separate `aria-describedby`? **Recommended: yes**; the question is the whole message, and a description would read it twice.
- **Q3 (D3):** rely on the native modal dialog for inertness and focus, without a custom focus trap? **Recommended: yes** (UX-DR-29 specifies the native dialog); Chrome lets `Tab` reach its own controls, which is the platform's behaviour.
- **Q4:** approve CC-30 and SV-30 as written.
- **Q5:** independent review? **Recommended: not required.** No request or spending path changes; the risks are focus and lifecycle, covered by NF2–NF14 with mutations and the browser check NF20.

## Review log

**Checkpoint 362, normal review by the author** (draft):

| Finding | Severity | Disposition |
|---|---|---|
| R362-01: "removes the leave warning first" cannot rely on an effect cleanup, which runs after the state change | MAJOR (requirements) | D5 removes it in the click handler first; NF6 checks the order |
| R362-02: `Last opp` is natively disabled in S4 and `Ny fil` unmounts, so focus could fall to `<body>` after `Fortsett` | MAJOR (accessibility) | D5: synchronous render, then focus the registered `Last opp`; NF6, NF20 |
| R362-03: the settings are local to `RealUploadBar`; a remount would change `Generer`'s DOM node | MINOR | D6: reset on a session counter, nodes kept |
| R362-04: jsdom has no `showModal` | MINOR (evidence) | a test stub; the native behaviour in NF20 |
| R362-05: UX-DR-12 "icon + text" versus DESIGN's plain note | MINOR | Q1 |
| R362-06: `beforeunload` depends on the browser and on prior interaction | NOTE | D7, fact 6; cross-browser in 2.11 |
| R362-07: React's `autoFocus` does not focus inside a dialog opened later | NOTE | D3: explicit focus |

**Checkpoint 363, normal code review** (by the author, Q5; no independent review):

| Finding | Severity | Disposition |
|---|---|---|
| R363-01: one over-long comment line in `RealOutcome` | NOTE | reflowed; comment only, the built static files are byte-identical to those the browser check used |
| R363-02: a double click on `Fortsett`: the dialog is gone after the first click, so a second click lands on whatever page content is under the pointer (at most opening the file picker) | NOTE | accepted; no second reset is possible (the equivalent mutation "double confirm") |
| R363-03: the same file chosen again after a reset | check, no defect | the file input's value is cleared at every choice; tested (row NF8) |
| R363-04: the CSS section could not be appended at the end (Story 1.21's section must stay last) nor placed inside the comment-delimited sections of Stories 2.4 and 2.5 | NOTE | placed before Story 2.5's section, with a comment; every CSS test passes unchanged |
| R363-05: **GR17** (`generate.test.tsx:578`, Story 2.6) asserts the exact list of the results area's children; D1's row is a new child, so GR17 fails with the approved layout. CC-30 names only GR18, and NF22 allows only CC-30's edits | MAJOR (frozen requirement) | **resolved in Checkpoint 364** by the developer-approved amendment to CC-30 below |

## Verification record (Checkpoint 363, 2026-12-02)

| Check | Result |
|---|---|
| Rows NF1–NF18 (Vitest, `new-file.test.tsx`) | 18 tests pass; jsdom has no `showModal`, so a stub opens and closes the dialog |
| Rows NF19–NF21 (headless Chrome 158, built page, synthetic API, real mouse and keys) | 30 checks pass, 0 fail, including negative and paired controls (a live object URL loads, the revoked one does not; the browser's `beforeunload` dialog appears before `Fortsett` and not after, nor in demo); demo identical to the approved Story 2.6 snapshot in 21 states |
| Row NF22 (full frontend suite on the final code) | Checkpoint 363: 1,421 of 1,424 (3 GR17 failures, R363-05). **Checkpoint 364, after the amendment: 1,424 of 1,424 passed in 41 files** |
| Mutations (order of `Fortsett`, the listener, revocation, the reset, the settings, focus, `Avbryt`/`Esc`, guards, markup, S5) | 22 on scratch copies: 20 killed by test failures (one first timed out under load and was killed by a failure when run alone); 1 equivalent survivor and 1 survivor that exposes a gap in the test evidence, see below |
| Lint, type check, production build | pass |
| Dependencies, backend | unchanged; CI runs the backend suite |
| Manual smoke check | developer-reported pass (Checkpoint 365), see below |

**Surviving mutations:** "double confirm" is equivalent: the first `Fortsett` renders the reset at once (`flushSync`), which unmounts the dialog before a second click can reach it, and `reset()` does nothing outside S4 anyway. "warning not requested" (removing `preventDefault()`) survives only because of the test environment: jsdom fires a plain `Event`, whose legacy `returnValue` is a boolean, so assigning `""` cancels it. In a browser, `returnValue` on a `BeforeUnloadEvent` is a string, and the HTML standard asks for the dialog only when the event is cancelled or `returnValue` is not empty. **Correction (Checkpoint 364):** this mutation is therefore not proven equivalent in browsers. It is a gap in the tests, not a defect in the code, which calls `preventDefault()` (the standard request; Chrome showed its dialog with the real code). Recorded as a test limitation.

**Browser evidence (Q3):** with the dialog open, a point over `Generer` hits the dialog's backdrop, a click on a tab behind it changes nothing, a background control cannot take focus, and `Tab` never reaches a page control. **Leave warning:** observed after a press of `Generer` (user activation); the browser decides whether and how it appears, and other browsers are not checked (Story 2.11).

**Limits:** synthetic replies and dummy files; headless Chrome 158 on Windows; no screen reader, other browser, real backend or real service.

**Checkpoint 364, approved amendment to CC-30 (GR17).** The developer approved a narrow amendment so that GR17 matches D1's approved layout. Reason: GR17 (Story 2.6) asserts the exact list of the results area's children; D1 adds one new child, the row holding the not-saved note and `Ny fil`, between the notices and the tab list. CC-30 had named only GR18. The edit is one expectation in `generate.test.tsx`: `"DIV"` (the row, which has no role) is inserted between the notes and `"tablist"`. Every other assertion in GR17 is unchanged, and so is the order of the heading, notices, tab list and four tab panels. The row's content is covered by NF1–NF3 and by GR18 as amended by CC-30. The frozen block is unchanged (SHA-256 `994010d3ec67d858d256b14c8edf15034904901d1024b2ddb9db148431d2f8ca`, 22 rows).

**Checkpoint 364 verification on the final code:** `generate.test.tsx` and `new-file.test.tsx` 99 of 99; full frontend suite 1,424 of 1,424; lint, type check and production build pass. Only `generate.test.tsx` changed since Checkpoint 363, so the other six implementation files are byte-identical and the earlier browser and mutation evidence still applies (30 of 30 browser checks; 20 of 22 mutations killed, 1 equivalent, 1 test-evidence gap).

**Checkpoint 365, manual smoke check (developer-reported).** The developer reports that all six steps passed with the synthetic API stub and dummy files, supported by their screenshots and the PowerShell transcript they supplied. Claude Code did not observe the run. Reported: `min-forelesning.pdf` generated with `Detaljert`; the not-saved note and `Ny fil` in the expected place; the browser's own reload warning while results were shown; the dialog with the expected Norwegian text; `Avbryt` and `Esc` both kept the session; `Fortsett` returned to S1 with no file, no results and the default settings; a reload after the reset gave no warning; `min-tekst.txt` generated with `Sammendrag` selected and no page references. The transcript shows exactly two `POST /api/generate` lines (`min-forelesning.pdf`, 2,858 bytes; `min-tekst.txt`, 501 bytes). It also shows two `WinError 10053` exceptions on the stub while it answered status `GET` requests; neither stopped a generation, and the trigger was not established (as in the Stories 2.7–2.9 smoke checks). Keyboard focus after `Avbryt`, `Esc` and `Fortsett` was not separately reported; that evidence is the automated tests (NF5, NF6, NF9) and the headless browser check (NF20). No real AI call was made; the developer closed the tab and stopped both servers.

**Carried to Story 2.11:** (a) the leave warning depends on the browser (whether it appears, its text, the need for prior user interaction); only Chrome 158 was checked; (b) the test-evidence gap from the surviving mutation "warning not requested": the jsdom tests do not prove that `preventDefault()` is called in a way a standards-following browser needs. Assess both in the cross-browser acceptance.

**Review:** normal author review only (Q5); no independent review was done for this story.

## Closeout (Checkpoint 366, 2026-12-02)

- **Pull request:** [#63](https://github.com/IBE160-2026/G42-eide/pull/63), head `9aabfc244efcbb3ce46115444c51bc368011ef96`; 4 commits (`7227ab8`, `bd8b2e0`, `a8ffcfc`, `9aabfc2`), 13 files, 897 insertions, 20 deletions. Created and merged by the developer.
- **Merge:** `618bdc7867c077c84dff5bdf67eb3b6d36ed2419` (2026-12-02 20:06:29Z), parents `8c5c42d` and `9aabfc2`; the merged tree equals the approved head's tree. CI run 46959179580 on the pull request: Backend (pytest) and Frontend (Vitest) success. No CI run on the merge commit (CI runs on pull requests only; C2).
- **Evidence** as recorded at Checkpoints 363–365: automated (18 new tests, 1,424 in the full suite, 30 headless Chrome checks, 22 mutations: 20 killed, 1 equivalent, 1 test-evidence gap) on synthetic replies and dummy files; the smoke check is developer-reported; the review was the author's normal review, not an independent one. No real AI service or real backend acceptance; no screen reader or other browser.
- **`issues.md`:** closed: the Story 2.6 hand-over and the Story 2.7 D9 duty for Story 2.10. Still open and carried to Story 2.11: the browser-dependent leave warning and the `preventDefault()` test-evidence gap, with the other Story 2.11 items.
- The frozen block (22 rows) is unchanged.
