---
title: 'Story 2.4: Real-mode start screen: privacy notice and settings'
type: 'feature'
created: '2026-11-30'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/EXPERIENCE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-15-demo-start-screen-and-vis-eksempel.md'
---

<!-- APPROVED and frozen at Checkpoint 343 (2026-11-30) by the developer, as reviewed at Checkpoint 342, with Q1-Q6 approved as recommended.
Freeze edits: status, the frozen markers and the "Decided questions" heading. One content change, required by the developer at Checkpoint 343: R342-06, rounding down (D6, RS7). Whole file as presented at Handover A: 78735538ab30f3a2adbf58b830711567c76a613704bffc2cb2306609a74c6a34.
Frozen-block SHA-256 (R235-01: CRLF to LF, the lines from "## Intent" through the last line matching ^\| RS\d+ , joined with LF, no trailing LF, UTF-8): 72cd35c9d9a81ea5325a0e9cf6233e135f85a408546a22bea04208738f8d081c; 20 rows (RS1-RS20). The marker lines are excluded. -->

> **Status:** approved and frozen at Checkpoint 343 (2026-11-30). Implemented as `b8318f9`; merged into `main` as `d85d46b` via PR #57 (2026-11-30); `status` is `done` since the closeout carried on Story 2.5's branch.

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** in real mode the page shows only the header. The student sees neither what happens to the document nor any settings.

**Approach:** three components that render only when `/api/status` reports `mode: "real"`: the external-AI notice, the upload bar with the settings, and the S1 guidance. Frontend only.

**Out of scope:** choosing a file, the file chip and the pre-check (2.5); generating, S3 and S4 (2.6); S5 (2.8); `Ny fil` and the leave warning (2.10); the README (2.11); every backend change.

## Verified facts

1. **Today** real mode renders two empty sections; a successful `Prøv igjen` focuses the `h1` (Story 1.15 rows F2, G1).
2. **`StatusResponse`** is validated before it is used: limits are positive integers and the option values and defaults are known values.
3. **Reusable:** `notice-info`, `upload-bar`, `settings-field`, `button-primary` with its `aria-disabled` style, `InfoIcon`, `UploadIcon`, `registerStartupFocusTarget`. Missing: a link style in a notice, a text-input style, a size formatter.
4. **Privacy page** (read 2026-11-30, documentation): `https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data` answers 200 without a redirect. It is Anthropic's Privacy Center page on commercial and API data: deletion within 30 days and the exceptions (agreed arrangements, Usage Policy, law, up to 2 years for flagged content), which is what AD-7 asks for. It is in English. Not chosen: `…/7996868-is-my-data-used-for-model-training` (training only), `https://privacy.claude.com/en/` (no such information itself), `platform.claude.com/docs/en/manage-claude/api-and-data-retention` (for developers).
5. **Prototype** (scratch copy, Vitest): with the Story 2.4 CSS placed before the Story 1.16 section, the 95 CSS tests pass unedited; appended at the end of the file, two of them fail, because the Story 1.21 section must be last. Exactly six other existing tests fail, all because they assert that real mode is empty (CC-24).
6. **Prototype layout** (headless Chrome 158, the rendered markup with the real CSS, no server): no horizontal overflow, nothing outside the viewport and nothing clipped at 320, 375, 480, 481, 640, 768 and 1280 CSS px, also with WCAG 1.4.12 text spacing; buttons, selects and the input are 44 px tall.
7. **Accessible name:** Chrome computes `Les mer om hvordan Anthropic behandler data , åpnes i ny fane`, with an extra space before the comma, as for every page link (Story 1.17 D6; accepted there as OQ7 (a), not audible in Narrator). jsdom computes the approved name.

## Requirements

| Source | Requirement | Covered by |
|---|---|---|
| AC 1, UX-DR-8, AR-8 | notice with the exact text, always visible in real mode | D1; RS1, RS2 |
| AC 1, UX-DR-7 | S1 text with the limit from status | D5, D6; RS7, RS8 |
| AC 2, D-6 | privacy link | D2; RS3 |
| AC 3, UX-DR-17 | settings from status, visible labels | D4; RS9–RS12 |
| AC 4, UX-DR-18 | `Generer` aria-disabled, focusable, guarded | D7; RS13, RS14 |
| G-2, UX-DR-6 | focus on `Last opp` after a successful `Prøv igjen` | D3; RS6 |
| UX-DR-2, UX-DR-38, G-4 | styles, reflow, targets | D8; RS17–RS19 |
| UX-DR-36, UX-DR-40 | names, banned patterns | D2, D4, D7; RS15, RS16 |
| Story 1.15 | demo unchanged | D9; RS5, RS20 |

## Decisions

- **D1 — notice:** `ExternalAiNotice`, inside `<main>` directly after `DemoBanner` and before the upload section; `div.notice-info[role="note"]`, the decorative `InfoIcon` and one `<p>` with the exact UX-DR-8 text. Rendered when `phase === "ready"` and `mode === "real"`, whatever later states the page gets; never in S0, S0x or demo (D-7). Not dismissible, not sticky, not announced.
- **D2 — link:** `<a class="notice-link" href="…7996866…" target="_blank" rel="noopener">Les mer om hvordan Anthropic behandler data<span aria-hidden="true"> ↗</span><span class="sr-only">, åpnes i ny fane</span></a>`, and the final full stop after the link. No `aria-label`. The page-link pattern and its accepted Chrome computation (fact 7). The address is a constant in the component (Q1). The browser requests it only when the student activates the link; nothing is prefetched.
- **D3 — `Last opp` (Q2):** the first control in the bar; `button-primary`, `UploadIcon`, `type="button"`, registered as the startup focus target with the same ref callback as `Vis eksempel` (G-2). Until Story 2.5 gives it its file input it is `aria-disabled="true"`, focusable and without any action, so it does not look usable. Story 2.5 removes that.
- **D4 — settings:** in this order: `Språk på resultatene` (select), `Detaljnivå` (select), `Emnekode (valgfritt)` (text input). Each has a visible `<label htmlFor>`; ids `real-output-language`, `real-detail-level`, `real-course-code`. The options are `status.options.*.values` in the given order with the labels `nb` Norsk bokmål, `en` Engelsk, `brief` Kort, `standard` Standard, `detailed` Detaljert; the initial value is the status default. The input is `type="text"` with placeholder `f.eks. LOG201`, `maxLength={100}` and `autoComplete="off"`, initially empty. Controlled local state; nothing is stored or sent. There is no `<form>`, so Enter does nothing (WCAG 3.2.2).
- **D5 — guidance:** `RealOutcome`, inside `Resultater`: `<p id="real-guidance">` with the exact EXPERIENCE.md S1 real text, in the demo guidance's style. Not announced.
- **D6 — number:** `formatUploadLimitMb(bytes)` in `lib/format.ts`: bytes ÷ 1,048,576, rounded **down** to one decimal, a trailing `,0` dropped, a decimal comma, no thousands separator, no locale API. Rounding down never shows a limit higher than the real one (R342-06); UX-DR-7, AD-14 and EXPERIENCE.md ask for at most one decimal and name no direction. The default (10) is exact. A limit below 0.1 MB shows `0`. Actual file sizes are Story 2.5's.
- **D7 — `Generer`:** the last control; `type="button"`, never natively disabled, `aria-describedby="real-guidance"` (allowed by EXPERIENCE.md). `RealControls` takes optional `fileReady` (default `false`) and `onGenerate`; the handler calls `onGenerate` only when `fileReady` is true, and `aria-disabled` follows it. `page.tsx` passes neither in this story, so nothing can be started.
- **D8 — CSS:** one new section, placed before the Story 1.16 section (fact 5): `.notice-link` (notice colour, underlined; the arrow keeps its space), `.settings-field input` (as the select), its placeholder (`--color-text-muted`, `opacity: 1`), `.real-guidance`. No token, media query or existing rule changes. The link is inline in a sentence, so the 24 px target rule does not apply (WCAG 2.5.8 inline exception).
- **D9 — demo:** `DemoBanner`, `DemoControls`, `DemoOutcome`, `DemoProvider` and `ResultNotices` are not edited. The new components return `null` in demo mode, S0 and S0x.
- **D10 — no request:** the only request in real mode is the existing `GET /api/status`.

### CC-24 — authorized changes to existing tests

1. `demo-start.test.tsx`: F2 expects focus on `Last opp`; G1 keeps "no banner, no demo controls, no `Vis eksempel`" and drops "both sections empty".
2. `results-shell.test.tsx`, "real mode: no tabs, notices or locked bar": keeps no tab list, no warning notice, no locked bar; expects no skipped-pages notice instead of no `notice-info`; drops the two empty-section lines.
3. `startup-check.test.tsx`: the three tests that end in real mode expect the guidance instead of an empty `Resultater`; the retry test expects focus on `Last opp`. The focus, request, timer and status-region assertions stay. The unregistered fallback to the `h1` stays covered in `focus-target.test.ts`.

### SV-24 — supersession

Story 1.15 rows F2 and G1, Story 1.16's real-mode row and Story 1.5's empty real-mode results described those stories and are superseded for real mode only. Their specs are not edited.

**Ask first:** any other file, text, dependency or existing rule.
**Never:** a provider or backend call, `backend/`, `.env`, other Norwegian copy, `aria-label`, native `disabled` on the new buttons, a locked bar, `localStorage`, new dependencies.

## I/O matrix

Tests: `frontend/__tests__/real-start.test.tsx` (the real `<Home />` with a faked `fetch`), `format.test.ts` and `real-start-css.test.ts`. No backend, provider or key.

| Row | Setup | Expected |
|---|---|---|
| RS1 | real S1 | the notice is the first child of `main`, `role="note"`, text content (without the hidden parts) exactly the UX-DR-8 text; icon `aria-hidden`, not focusable |
| RS2 | real mode: settings changed, buttons pressed | the notice stays, unchanged; no close control |
| RS3 | the link | `href` exactly fact 4's address; `target="_blank"`; `rel="noopener"`; visible text unchanged; accessible name (jsdom) `Les mer om hvordan Anthropic behandler data, åpnes i ny fane`; arrow `aria-hidden`; no `aria-label`, no `title`; the full stop is outside |
| RS4 | S0 pending, S0x, retrying | no notice, no bar, no guidance |
| RS5 | demo S1 | no notice, no real control, no real guidance |
| RS6 | S0x → `Prøv igjen` → real; first load; Strict Mode | focus on `Last opp`; first load moves no focus; the same in Strict Mode |
| RS7 | `formatUploadLimitMb`: 10,485,760; 10,485,759; 10,485,761; 2,516,583; 2,516,582; 1,572,864; 1,048,576; 104,858; 104,857; 1; 1,073,741,824; and every byte count in 0.1 MB steps ± 1 up to 20 MB | `10`; `9,9`; `10`; `2,4`; `2,3`; `1,5`; `1`; `0,1`; `0`; `0`; `1024`; the shown value × 1,048,576 never exceeds the limit, and is less than 0.1 MB below it |
| RS8 | guidance with limits 10,485,760; 2,621,440; 1,572,864 | the exact text with `10`, `2,5`, `1,5`; in `Resultater`; `id="real-guidance"` |
| RS9 | settings with the default status | three labels found by their visible text; order; options and values exactly; `nb` and `standard` selected; input empty |
| RS10 | status with other values, order and defaults (`["en","nb"]`/`en`; `["detailed","brief"]`/`brief`) | rendered from status |
| RS11 | the input | `type`, placeholder, `maxLength` 100, `autocomplete="off"`; typed and changed values are shown |
| RS12 | ids and labels | unique ids; every control has exactly one `<label for>` and no `aria-label` |
| RS13 | `Generer` without a file: click, Enter, Space | `aria-disabled="true"`, no `disabled`, focusable, focus kept; `onGenerate` not called; no request |
| RS14 | `RealControls` with `fileReady` and `onGenerate` | no `aria-disabled`; one call per click; described by the guidance |
| RS15 | `Last opp` | `aria-disabled="true"`, focusable, no `disabled`; click does nothing; no file input yet |
| RS16 | the whole page | tab order: notice link, `Last opp`, language, level, course code, `Generer`; no `<form>`; no live-region text; no drag-and-drop handler; Enter in the input does nothing |
| RS17 | CSS text | D8's rules and only those, before the Story 1.16 section; tokens only |
| RS18 | requests in real mode, through every interaction | exactly one, `GET …/api/status` |
| RS19 | automated browser check, headless Chrome, built page, every request answered by the check itself | no horizontal overflow, nothing outside the viewport or clipped at 320, 375, 480, 481, 640, 768 and 1280 CSS px, also with text spacing and at 200% (640 CSS px at scale 2); controls at least 44 px; a visible focus ring on every control; Chrome's names, roles and disabled states; no request except the page's own files and `/api/status`; demo S1 equal to `main` at the same widths |
| RS20 | the existing suite | passes; only CC-24's edits |

</frozen-after-approval>

## Code Map

| File | Change |
|---|---|
| `frontend/components/ExternalAiNotice.tsx` | new: D1, D2 |
| `frontend/components/RealControls.tsx` | new: D3, D4, D7 |
| `frontend/components/RealOutcome.tsx` | new: D5 |
| `frontend/lib/format.ts` | new: D6 |
| `frontend/app/page.tsx` | places the three components |
| `frontend/app/globals.css` | D8 |
| `frontend/__tests__/real-start.test.tsx`, `real-start-css.test.ts`, `format.test.ts` | new: RS1–RS18 |
| `frontend/__tests__/demo-start.test.tsx`, `results-shell.test.tsx`, `startup-check.test.tsx` | CC-24 only |
| this spec, session log 958, `issues.md` (G-2), `sprint-status.yaml` | documentation and tracking |
| **Story 2.3 closeout:** `spec-2-3-…md` (outside its frozen block), log 959, `issues.md`, `sprint-status.yaml` | `done`, merge, first real call, cleanup |

## Verification

- **Development:** the new tests and the three edited files. **Before the PR:** `npm test`, `npm run lint`, `npm run build`, once each on the final code. The backend is unchanged; CI runs it.
- **RS19** runs from the scratch folder against the built page on a spare port (Q3). The script answers `/api/status` itself, so no backend is started and `.env` is not read.
- **Short smoke check by the developer** (about five minutes, Chrome): a small status-only stub on port 8000 instead of the backend: notice and link visible, link opens Anthropic's page in a new tab, the three settings can be changed, `Tab` order, `Generer` does nothing, and `Prøv igjen` moves focus to `Last opp`. Then demo S1 unchanged.
- No mutation set is required (normal-risk story); Narrator and Lighthouse are at 2.11.

## Decided questions (Q1–Q6 approved as recommended by the developer at Checkpoint 343)

- **Q1 (D2):** the retention article as the link target? **Recommended: yes.** It is the page that states what AD-7 promises. It is English and may move; Story 2.11 checks it again.
- **Q2 (D3):** `Last opp` `aria-disabled` and focusable until Story 2.5? **Recommended: yes**, as an interim state only. A button that looks usable and does nothing is worse; a natively disabled one could not take the G-2 focus.
- **Q3 (RS19):** may Handover B build the frontend and serve it on a spare port (3100) from scratch for the browser check, with every API request answered by the check? **Recommended: yes.** No backend, no port 3000 or 8000.
- **Q4 (fact 7):** accept Chrome's extra space before the comma, as for page links? **Recommended: yes**; heard in Narrator at 2.11.
- **Q5 (D7):** `Generer` described by the guidance? **Recommended: yes**; it tells why the button is unavailable.
- **Q6:** CC-24 and SV-24 as listed? **Recommended: yes.**

## Review log

**Checkpoint 342, normal specification review** (by the author, with the prototype; an independent review is not required for this story):

| Finding | Severity | Disposition |
|---|---|---|
| R342-01: CSS at the end of the file breaks two frozen CSS rows | MAJOR | D8, RS17: placed before the Story 1.16 section |
| R342-02: three `startup-check.test.tsx` tests also assert an empty real mode | MINOR | CC-24 item 3 |
| R342-03: an active-looking `Last opp` without a function would mislead | MINOR | D3, Q2 |
| R342-04: Chrome's link name has an extra space | NOTE | fact 7, Q4 |
| R342-05: an expected value in RS7 was wrong (10,433,331 bytes is `9,9`) | MINOR | RS7 corrected, 10,433,332 added |
| R342-06: rounding can show a limit slightly too high | NOTE | Resolved at Checkpoint 343, before freezing: D6 and RS7 round down |

**Checkpoint 343, normal code review** (by the author; no independent review for this story):

| Finding | Severity | Disposition |
|---|---|---|
| R343-01: the browser check's isolation rule also blocked `localhost`, so it first measured nothing | MINOR (check only) | page served on 127.0.0.1; the check fails without its elements |
| R343-02: a layout check that finds nothing could be vacuous | MINOR (check only) | four negative controls added; all detected |
| R343-03: the handler guard of `Generer` would be untested through the page alone, because the page passes no handler | MINOR | tested on the component with a handler, without and with a file |

No product defect was found.

## Verification record (Checkpoint 343, 2026-11-30)

| Check | Result |
|---|---|
| RS1–RS18 | 44 new tests pass (26 + 12 + 6) |
| RS19, headless Chrome 158, built page | 64 checks pass, 0 fail, including four negative controls; demo S1 (DOM, positions and styles) identical to `main` at all seven widths |
| RS20, full frontend suite on the final code | 691 passed in 30 files (647 + 44); only CC-24's edits |
| Lint, type check with generated types, production build | pass |
| Dependencies | `package.json`, the lockfile and the installed modules unchanged (SHA-256) |
| Backend | unchanged, not run locally; CI runs it |
| Manual smoke check (status-only stub) | developer-reported: all passed; see below |

**Manual smoke check (developer-reported, 2026-11-30).** The developer reported that all smoke checks passed, with these details. Nothing in this table was observed by Claude Code.

| Check | Reported detail |
|---|---|
| SM2, SM4: notice and guidance | both visible |
| SM3: privacy link | opened in a separate tab |
| SM5: settings | language changed to `Engelsk`, detail level to `Detaljert`, course code `LOG 201` entered |
| SM7: guarded buttons | `Last opp` and `Generer` stayed guarded; no file picker and no generation |
| SM1: `Prøv igjen`; SM6: `Tab` order and focus rings; SM8: demo | covered by "all passed"; no detail given |

Automated evidence for the same points is separate: RS6, RS16 and RS19 (focus, tab order, rings, demo comparison), RS3 and RS13–RS15.

**Limits:** RS19 is headless Chrome 158 on Windows with an answered `/api/status`; other browsers, real zoom and screen readers are not covered (2.11, 3.6). Requests from a new tab opened by the link were stopped by name resolution, so the page itself was not loaded there.

## Closeout (Checkpoint 345, 2026-12-01)

- **Pull request:** [#57](https://github.com/IBE160-2026/G42-eide/pull/57), head `d1c69033e314f3492491641706075c658a6c6464`; 4 commits (`9920a20`, `503c496`, `b8318f9`, `d1c6903`), 18 files, 1,052 insertions, 25 deletions. Created and merged by the developer.
- **Merge:** `d85d46b923a016f0d4c5d3f4002bf57aef03fa0d`, parents `74d08d8` and `d1c6903`; the merged tree equals the approved head's tree. CI run 46489717141: Backend (pytest) and Frontend (Vitest) success.
- **Carried forward:** `Last opp` (Story 2.5), the privacy page and the development server's network binding (Story 2.11), all in `issues.md`.
- The frozen block (20 rows) is unchanged.
