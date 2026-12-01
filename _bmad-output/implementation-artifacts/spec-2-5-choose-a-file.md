---
title: 'Story 2.5: Choose a file: file chip and browser pre-check'
type: 'feature'
created: '2026-12-01'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/EXPERIENCE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-4-real-mode-start-screen.md'
---

<!-- APPROVED and frozen at Checkpoint 346 (2026-12-01) by the developer, as reviewed at Checkpoint 345, with Q1-Q7 approved as recommended.
Freeze edits: status, the frozen markers, the approval tags in D5-D8 and D10, the "Decided questions" heading, and three clarifications the developer asked for (D3 contents, D5 exact bytes, D8 the Story 2.6 obligation). No row or value changed. Whole file as presented at Handover A: b11cdd71cae469ce93e2af9a3c82e69da111237e9ba1567baec2fad3afd8c619.
Frozen-block SHA-256 (R235-01: CRLF to LF, the lines from "## Intent" through the last line matching ^\| FC\d+ , joined with LF, no trailing LF, UTF-8): ed28407616a999354ed92ac03a75b1198d83aa9d37c42ced251d73a9820d353f; 24 rows (FC1-FC24). The marker lines are excluded. -->

> **Status:** approved and frozen at Checkpoint 346 (2026-12-01). Implemented as `27f264c`; merged into `main` as `efed24d` via PR #58 (2026-12-01); `status` is `done` since the closeout carried on Story 2.6's branch.

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** in real mode the student cannot choose a file; `Last opp` is an interim, unavailable button (Story 2.4 Q2).

**Approach:** `Last opp` opens the browser's file picker. The chosen file is shown in a chip, checked by name and size, and announced. Frontend only; the file is kept as a reference in memory and is never read or sent.

**Out of scope:** sending the file, S3, S4 and locking (2.6); page links and object URLs (2.7); S5 and backend rejections (2.8, 2.9); `Ny fil` and the leave warning (2.10); removing a file without replacing it (no approved requirement); drag-and-drop (banned).

## Verified facts

1. **Backend rule** (`stage1_validate._extension`): the text after the last dot, lower-cased, when something precedes the dot. Content decides the rest. The byte cap is inclusive: 10,485,760 is accepted, 10,485,761 is not (Story 2.1).
2. **`/api/status`** gives `limits.max_upload_bytes` and `accepted_types` (MIME types only); the frontend adds `.pdf,.txt` (EXPERIENCE.md).
3. **Requirements found, and not found:** there is an approved text for each failed check. There is **no** approved text for a valid choice (D-3 is open), no KB unit, no remove button, and no rule for the order of the two checks or the direction of rounding a file's size.
4. **Prototype** (scratch, Vitest): 684 of 691 existing tests pass. Six tests in `real-start.test.tsx` fail because Story 2.4 asserted the interim (CC-25). One CSS test fails unless the new CSS section precedes the Story 2.4 section; placed there, all 101 CSS tests pass unedited.
5. **Prototype in Chrome 158** (headless, built page, picker intercepted, dummy files): Enter and Space open one single-file picker; `document.activeElement` stays `Last opp`; after the input's value is cleared, the same file can be chosen again and its announcement is repeated; a cancelled picker and an empty selection change nothing; the only request is `GET /api/status`. A 10,485,760-byte PDF passes, one byte more does not. A 200-character name wraps inside the chip, without overflow at seven widths, also with text spacing. Chrome gives `Last opp` and `Generer` the problem text as description.
6. **The existing status region** writes plain text and repeats identical messages.

## Requirements

| Source | Requirement | Covered by |
|---|---|---|
| AC 1, UX-DR-14 | hidden single-file input, `accept`, replacement, no drag-and-drop | D1, D2; FC1–FC6 |
| AC 2, UX-DR-15, UX-DR-7 | chip with name, type and actual size | D4, D5; FC7–FC10 |
| AC 3, UX-DR-16 | pre-check, message with `id`, descriptions, announcement, problem chip, `Generer` | D3, D6, D7, D8; FC11–FC16 |
| AC 4 | valid file: S2, `Generer` available | D8, D9; FC15, FC17 |
| "And": convenience only; D-3 | D3, D7 | FC12, FC13, FC20 |
| UX-DR-2, UX-DR-38, D-10 | styles, wrapping | D10; FC18, FC22, FC23 |
| Stories 1.15, 2.4 | demo, notice and settings unchanged | D9, D11; FC19, FC21, FC24 |

## Decisions

- **D1 — input:** a native `<input type="file">` directly after `Last opp`, `.sr-only`, `tabIndex={-1}`, `aria-hidden="true"`, without `multiple`, `accept` = `.pdf,.txt` followed by `status.accepted_types`, comma-separated. `Last opp` loses `aria-disabled` and its click handler calls `input.click()`; Enter and Space follow from the native button. The button stays the G-2 focus target. No focus is moved in code.
- **D2 — selection:** on `change`, the first file is taken and the input's value is cleared, so the same file can be chosen again. No file (cancelled picker, empty list) changes nothing and announces nothing. A new file replaces the old one, valid or not. The `File` is kept in memory in a new `RealProvider` (Story 2.6 extends it); it is never read, hashed, stored, sent or given an object URL. There is no removal without replacement.
- **D3 — pre-check** (`lib/file-check.ts`), for convenience only (AR-3): first the type, by fact 1's extension rule for `pdf` and `txt`; then `size > max_upload_bytes`. The browser's MIME type and the contents are not used: the first is unreliable, the second is the backend's. A passed check says nothing about the contents. An empty file passes; the backend answers it. Only one problem is shown.
- **D4 — chip** (`FileChip`), after `Last opp` in the bar, once a file is chosen: `FileIcon` (the mockup's file outline) or, with a problem, `ErrorIcon`, both decorative; the name; the meta line `PDF · 2,4 MB`; and the problem text. For an unsupported type the meta line is only the size. The name is a React text node inside `<bdi>`, so markup is inert and bidirectional characters cannot reorder the surrounding text. The chip is not interactive and not a live region.
- **D5 — file size** (`formatFileSizeMb`) [APPROVED, Q2], for display only (the check always uses exact bytes): bytes ÷ 1,048,576, at most one decimal, a decimal comma, rounded **up**. A non-empty file never shows `0 MB`, and with the default limit a file over it never looks allowed (10,485,761 → `10,1`).
- **D6 — message:** exactly the approved texts, with the limit from `formatUploadLimitMb` (rounded down, Story 2.4). It is shown once, visibly, inside the problem chip, as `<p id="real-file-problem">`: the same element is the inline message, the chip's problem text and the description (D-10) [APPROVED, Q4].
- **D7 — announcements:** through the existing status region: the message for a failed check; for a valid choice `Fil valgt: <filnavn>` [APPROVED, Q1: the resolution of D-3, new Norwegian text]. Every selection announces, also the same file again.
- **D8 — `Generer`:** unavailable without a file and with a problem; available after a valid choice. `aria-describedby`: the guidance in S1, the problem when there is one, nothing in S2 with a valid file. `Last opp` is described by the problem when there is one. Interim until Story 2.6 [APPROVED, Q5]: an available `Generer` does nothing, because the page passes no `onGenerate`; nothing is sent. **Story 2.6 must replace this** (`issues.md`).
- **D9 — states:** S1 (no file) shows the guidance. S2 (a file, valid or not) does not, as in demo mode (UX State Patterns). The notice stays. Language, detail level and course code keep their values through every selection.
- **D10 — CSS:** one new section, placed before the Story 2.4 section (fact 4): the chip and its problem variant from DESIGN.md's tokens. The name always wraps (`overflow-wrap: anywhere`) and is never cut off [APPROVED, Q6: a deviation from the ellipsis in UX-DR-15 and DESIGN.md, for this element only; those documents are not edited]. No new media query, token or changed rule.
- **D11 — demo:** no demo file is edited. `RealProvider` wraps the page inside `DemoProvider` and adds no DOM. In demo mode there is no file input.

### CC-25 — authorized changes to existing tests

Only `frontend/__tests__/real-start.test.tsx`, six tests whose subject was the interim: RS12 (the file input needs no `<label>`), RS13's guard (rendered inside `RealProvider`), RS14's two tests (a file is chosen instead of the removed `fileReady` prop), RS15 (`Last opp` is available and has a file input; a click opens it and nothing else), RS16 (the hidden input is not in the tab order). Every other assertion stays.

### SV-25 — supersession

Story 2.4's D3, D7's `fileReady` prop, RS15 and the interim parts of RS12–RS14 and RS16 described the interim (Q2 there) and are superseded. Its spec is not edited. The open `issues.md` item "Story 2.5: `Last opp`" closes.

**Ask first:** any other file, text, dependency or existing rule.
**Never:** `fetch`, `FileReader`, `Blob` reading, `URL.createObjectURL`, storage, drag-and-drop, a form, `multiple`, native `disabled` on the buttons, `aria-label`, a backend change, `.env`.

## I/O matrix

Tests: `frontend/__tests__/choose-file.test.tsx` (the real `<Home />`, faked `fetch`), `file-check.test.ts`, `choose-file-css.test.ts`, and additions to `format.test.ts`. No backend, provider, key or real document.

| Row | Setup | Expected |
|---|---|---|
| FC1 | real S1 | one `input[type=file]`, `.sr-only`, `tabindex="-1"`, `aria-hidden="true"`, no `multiple`; not in the tab order |
| FC2 | `accept` with the default status and with other `accepted_types` | `.pdf,.txt,application/pdf,text/plain`; follows status |
| FC3 | `Last opp`: click; Enter and Space (FC23 in Chrome) | `input.click()` once per activation; available, focusable; focus stays; G-2 still focuses it |
| FC4 | cancel: `cancel` event, `change` without files; before and after a choice | nothing changes, nothing announced |
| FC5 | replacement: valid → valid, valid → invalid, invalid → valid, invalid → other invalid | chip, message, descriptions, `Generer` and announcement follow the new file only |
| FC6 | the same file again; the same name with another size | handled and announced again; the input's value is empty after every choice |
| FC7 | chip for `a.pdf`, `B.TXT` | icon decorative, name, `PDF · …`, `TXT · …`; not focusable, no role, no live region |
| FC8 | `formatFileSizeMb`: 0; 1; 104,857; 104,858; 1,048,576; 1,048,577; 2,516,582; 10,485,760; 10,485,761; 1,073,741,824; 0.1 MB steps ± 1 up to 20 MB | `0`; `0,1`; `0,1`; `0,2`; `1`; `1,1`; `2,4`; `10`; `10,1`; `1024`; never below the real size, less than 0.1 MB above it |
| FC9 | names: `<img src=x onerror=alert(1)>.pdf`, `a&amp;b.txt`, æøå, CJK, emoji, U+202E, 255 characters, spaces, several dots | shown exactly, as one text node in `<bdi>`; no element created; title and status text plain |
| FC10 | an unsupported type | meta line is only the size |
| FC11 | `fileKind`: `a.pdf`, `a.PDF`, `a.txt`, `a.b.TxT`, `æ.pdf`; `.pdf`, `pdf`, `a.`, `a.pdf.`, `a.pdf.exe`, `a.docx`, `a.pdfx`, empty | `PDF`, `PDF`, `TXT`, `TXT`, `PDF`; none for the rest — the same as the backend's rule |
| FC12 | `checkFile` at limit − 1, limit, limit + 1, for limits 10,485,760, 1 and 10,485,759; wrong type and too large; MIME type missing, wrong or lying; empty file | valid, valid, `size`; `type` first; MIME type ignored; empty valid |
| FC13 | a wrong type, and a file over limits 10,485,760 and 2,621,440 | the exact approved text (`10`, `2,5`), visible, in `#real-file-problem` inside the problem chip, exactly once |
| FC14 | descriptions | `Last opp` and `Generer` described by the problem; removed after a valid choice |
| FC15 | `Generer` | `aria-disabled` without a file and with a problem; available after a valid choice; never natively disabled; a click on the unavailable one does nothing |
| FC16 | announcements: each problem, a repeated identical problem, valid, valid after invalid | the status region is cleared, then holds exactly the text, on the next tick; nothing announced on load; no second live region, no `role="alert"` |
| FC17 | `Generer` with a valid file on the page (interim) | available; activation does nothing; `onGenerate` is called once per activation when given (component) and receives nothing |
| FC18 | CSS text | D10's rules only, before the Story 2.4 section; tokens only |
| FC19 | settings changed before and after every kind of selection | language, detail level and course code unchanged; the notice unchanged and first in `main` |
| FC20 | every selection, with a `File` whose `arrayBuffer`, `text`, `stream`, `slice` and `bytes` throw, and spies on `FileReader`, `URL.createObjectURL`, `fetch`, `XMLHttpRequest`, `sendBeacon`, storage | none is called; exactly one request, `GET …/api/status` |
| FC21 | S0, S0x, demo S1 | no file input, no chip; demo DOM as before |
| FC22 | guidance | in S1 only; not with a file |
| FC23 | automated browser check on the built page (headless Chrome, the picker intercepted, dummy files, every API request answered by the check) | keyboard and mouse open one single-file picker; focus stays; cancel; same file; boundary sizes; names; descriptions; focus ring; no overflow or clipping at 320, 375, 480, 481, 640, 768, 1280, at 200% emulation and with text spacing, for a long name and both problems; controls ≥ 44 px; one request; demo S1 identical to `main`; negative controls |
| FC24 | existing suite | passes; only CC-25's edits |

</frozen-after-approval>

## Code Map

| File | Change |
|---|---|
| `frontend/components/RealProvider.tsx` | new: D2 |
| `frontend/components/FileChip.tsx`, `FileIcon.tsx` | new: D4, D6 |
| `frontend/lib/file-check.ts` | new: D3 |
| `frontend/lib/format.ts` | D5 |
| `frontend/components/RealControls.tsx` | D1, D2, D6–D8 |
| `frontend/components/RealOutcome.tsx` | D9 |
| `frontend/app/page.tsx` | places `RealProvider` |
| `frontend/app/globals.css` | D10 |
| `frontend/__tests__/choose-file.test.tsx`, `choose-file-css.test.ts`, `file-check.test.ts` | new |
| `frontend/__tests__/format.test.ts` | FC8 added |
| `frontend/__tests__/real-start.test.tsx` | CC-25 only |
| this spec, session log 957, `issues.md`, `sprint-status.yaml` | documentation and tracking |
| **Story 2.4 closeout:** `spec-2-4-…md` (outside its frozen block), log 958, `sprint-status.yaml` | `done`, merge record |

## Verification

- **Development:** the new tests, `real-start`, `format`, `startup-check`, the CSS tests. **Before the PR:** the full frontend suite, lint, type check and production build, once on the final code. The backend is unchanged; CI runs it. FC23 from the scratch folder on port 3100, as approved for Story 2.4.
- **Short smoke check by the developer** with the status-only stub (about five minutes): choose a PDF, a TXT, a wrong type and a file over 10 MB; cancel; choose the same file again; keyboard only once; demo unchanged. Any local files can be used: nothing is sent.
- Normal review; no mutation set. Narrator and Lighthouse at 2.11.

## Decided questions (Q1–Q7 approved as recommended by the developer at Checkpoint 346)

- **Q1 (D-3, D7):** announce a valid choice, with the new text `Fil valgt: <filnavn>`? **Recommended: yes.** Without it a screen reader hears nothing after the picker closes, while a failed choice is announced (WCAG 4.1.3). Name only; type and size are in the chip.
- **Q2 (D5):** file sizes rounded up, so that a small file shows `0,1 MB`? **Recommended: yes.** Rounding to nearest would show `0 MB` for most TXT files and `10 MB` for a file that is refused as larger than 10 MB. A KB unit would be a new requirement.
- **Q3 (D3):** decide the type by extension only, type before size? **Recommended: yes**; it is the backend's own name rule, and MIME types differ between computers.
- **Q4 (D6):** one visible message inside the chip instead of a separate line and a hidden copy? **Recommended: yes**; it meets UX-DR-15 and UX-DR-16 without saying the same thing twice.
- **Q5 (D8):** `Generer` available but without effect until Story 2.6, as AC 4 says? **Recommended: yes**, as an interim state on `main` between two stories. Keeping it unavailable would contradict the AC.
- **Q6 (D10):** always wrap the file name instead of an ellipsis at wide and wrapping at narrow widths (UX-DR-15, DESIGN.md)? **Recommended: yes**, as an approved deviation. Nothing is cut off, and the ellipsis variant needs a third media query, which would change frozen rows of three earlier stories.
- **Q7:** CC-25 and SV-25 as listed? **Recommended: yes.**

## Review log

**Checkpoint 345, normal specification review** (by the author, with the prototype):

| Finding | Severity | Disposition |
|---|---|---|
| R345-01: rounding a file's size to nearest contradicts the message at 10,485,761 bytes and shows `0 MB` for small files | MAJOR | D5, Q2 |
| R345-02: no approved text exists for a valid choice | MAJOR | D7, Q1; nothing is shipped without approval |
| R345-03: the CSS position breaks a Story 2.4 row unless it precedes that section | MINOR | D10 |
| R345-04: the approved ellipsis needs a third 480 px query, which frozen tests forbid | MINOR | Q6 |
| R345-05: a separate inline message plus the chip's own text would be read twice | MINOR | D6, Q4 |
| R345-06: choosing the same file again gives no event unless the value is cleared | MINOR | D2, FC6 |
| R345-07: names with U+202E can look reversed even inside `<bdi>`; the type shown beside the name comes from the real extension | NOTE | D4, FC9 |

**Checkpoint 346, normal code review** (by the author; no independent review for this story):

| Finding | Severity | Disposition |
|---|---|---|
| R346-01: a test that watched the input's value on the prototype saw nothing, because React tracks it on the element | MINOR (test only) | the element's own setter is watched |
| R346-02: the prototype repeated `overflow-wrap` on three rules | NOTE | simplified to one rule on the text container; no fault was observed |
| R346-03: the traps and the request log of the browser check could be vacuous | MINOR (check only) | controls: a real read and a real upload attempt are detected |

No product defect was found.

**Decisions recorded:** D-3 is resolved (Q1). Q6 is an approved deviation from UX-DR-15 and DESIGN.md, for the file name only; those documents are unchanged (`issues.md`). SV-25 and CC-25 were applied as approved: six tests in `real-start.test.tsx`, no other existing assertion. **Story 2.6 must replace the interim `Generer`.**

**Hash note:** the Checkpoint 346 message gave the draft's SHA-256 with six extra characters (70 instead of 64). The file matched the hash reported at Checkpoint 345, as the developer had allowed for.

## Verification record (Checkpoint 346, 2026-12-01)

| Check | Result |
|---|---|
| FC1–FC22 | 153 new tests pass |
| FC23, headless Chrome 158, built page on port 3100 | 169 checks pass, 0 fail, including four negative controls; demo S1 identical to `main` at seven widths |
| FC24, full frontend suite on the final code | 844 passed in 33 files (691 + 153); only CC-25's edits |
| Lint, type check, production build | pass |
| Dependencies | `package.json`, the lockfile and the installed modules unchanged (SHA-256) |
| Backend | unchanged, not run locally; CI runs it |
| Manual smoke check (status-only stub) | developer-reported (Checkpoint 347); see below |

**Manual smoke check (developer-reported, Checkpoint 347, 2026-12-01).** Real mode and demo mode with the status-only stub and the dummy files. Nothing in this table was observed by Claude Code.

| Check | Reported |
|---|---|
| Valid PDF | selected; name, type and size shown; `Generer` became available |
| Valid TXT | replaced the PDF |
| `for-stor.pdf` | `10,1 MB`, the approved message, `Generer` disabled |
| `akkurat.pdf` | accepted at the exact 10 MB limit |
| `dummy.docx` | the approved file-type message, `Generer` disabled |
| Long file name | shown in full, without visible truncation, at the tested desktop width |
| Settings | language, detail level and course code unchanged across selections |
| Cancel | the existing selection was kept |
| Same file again | the visible state stayed correct |
| Keyboard | worked |
| `Generer` with a valid file | no visible change, as intended until Story 2.6 |
| Demo mode | shown correctly after a full refresh; settings locked; clicking `Last opp` opened no picker |

**Not covered by the manual check:** screen-reader announcements, narrow widths, network activity and generation. Announcements in the DOM (FC16, FC23), narrow widths and text spacing (FC23) and the absence of requests, reads and storage (FC20, FC23) have automated evidence only.

**Limits:** synthetic files only (sparse files for the sizes). The native picker window itself is the browser's and was intercepted in FC23; the developer used it in the manual check. Headless Chrome 158 on Windows; other browsers, real zoom and screen readers come later (2.11, 3.6). The pre-check says nothing about a file's contents; the backend decides.

## Closeout (Checkpoint 349, 2026-12-01)

- **Pull request:** [#58](https://github.com/IBE160-2026/G42-eide/pull/58), head `b6690268b5617d56699448f17da0ef3e5b225b6a`; 4 commits (`7bc18e5`, `323f3c3`, `27f264c`, `b669026`), 20 files, 1,243 insertions, 47 deletions. Created and merged by the developer.
- **Merge:** `efed24d2df51a142202035a8f0cb803e0d698301`, parents `d85d46b` and `b669026`; the merged tree equals the approved head's tree. CI run 46695664128: Backend (pytest) and Frontend (Vitest) success.
- **Carried forward:** the interim `Generer` (Story 2.6) and the UX document follow-up, both in `issues.md`.
- The frozen block (24 rows) is unchanged.
