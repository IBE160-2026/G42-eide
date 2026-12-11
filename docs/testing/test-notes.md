# Test notes

Manual test results for AI Study Buddy, kept per milestone. Requirements: UX-DR-39 (T-1 to T-3), AR-21 (network-off demo check) and Story 1.21 D5. WCAG 2.2 AA is a design and testing target; nothing here is a blanket compliance claim. No private document content is recorded (AR-19): every check uses the bundled sample lecture.

## Demo milestone (Story 1.21), 28–29 November 2026

**Result:** G1 PASS; G2 PASS with two approved exceptions (MB7, MB10); G3 PASS WITH FINDINGS, no open MAJOR finding. Approved by the developer at Checkpoint 322 (2026-11-29). Implementation commit: `9983dfd6f97eaf50517d4d04abca1abed01d9446`. Requirements and the MB1–MB10 wording: [Story 1.21 spec](../../_bmad-output/implementation-artifacts/spec-1-21-back-to-start-and-demo-acceptance.md).

### How to read the evidence

| Tag | Meaning |
|---|---|
| **[D]** | Reported by the developer, who performed the check. ChatGPT gave step-by-step guidance. |
| **[S]** | Captured in a screenshot that ChatGPT reviewed, or Console output or Network evidence the developer captured. Claude has not seen the screenshots. |
| **[A]** | Automated verification performed by Claude. It supports a manual result and never replaces an observation, except where an approved exception says so. |

Claude performed none of the manual checks. Announcements in MB7 are the developer's audio observations; no audio was captured.

### Environment and prerequisites

- Windows 11 26H2, build 26300.10075; Google Chrome 158.0.8127.88 (64-bit); Windows Narrator with Chrome.
- Backend and frontend running locally in demo mode (the default `AI_MODE`). No API key and no paid API call.
- T-3 in `EXPERIENCE.md:272` names "NVDA + Firefox or Chrome, or Windows Narrator + Edge". The approved MB7 permits Narrator with Chrome or Edge; Chrome was used, and Edge and NVDA were not tested.

### Online preparation and offline startup

By the approved interpretation of acceptance criterion 2 (G0-Q7), the dependencies are prepared online and only the application runs offline.

1. Online: `uv sync` in `backend/`, and `npm install` and `.env.local` (copied from `.env.example`) in `frontend/`.
2. Disconnect the network. Here, Wi-Fi was switched off and a connectivity check returned `False` [D].
3. In `backend/`: `uv run uvicorn app.main:app --host 127.0.0.1 --port 8000`.
4. In `frontend/`: `npm run dev`. Open `http://localhost:3000`.

For this session, `.env.local` was created and verified [D]; the installed dependencies were already in place, checked by Claude at Checkpoint 319 [A].

### Manual UI checklist: demo walkthrough

| Step | Expected |
|---|---|
| Open the app | Demo start screen: guidance text and an unlocked upload bar with disabled settings |
| `Vis eksempel` | `Henter eksempel …`, then the results under `Eksempelresultater (ikke generert nå)`; the bar shows `Låst` |
| Browse Sammendrag, Nøkkelbegreper, Flashkort and Quiz | Each panel shows its content; flashcards and quiz answers can be revealed |
| Open at least two `PDF-side N` links | The sample PDF opens at page N in a new tab |
| `Tilbake til start` | The start screen without a dialog; focus on `Vis eksempel` |
| `Vis eksempel` again | A fresh session: Sammendrag, card 1, every answer hidden |

**Result:** PASS with the network off [D], as the complete walkthrough of MB1. The steps were not itemized; see the limits under MB1.

**Only MB1 ran with the network off** (G3-320-10). No other MB row is claimed as an offline run.

### Automated tests

Accepted G1 results on the final files (Checkpoint 321A, 2026-11-29) [A]. Nothing was rerun for the commit, because the files were identical.

| Check | Result |
|---|---|
| `npm test`, three runs | 647/647 each (34.5 s, 36.3 s, 36.0 s) |
| `npx tsc --noEmit --incremental false` | no output, exit 0 |
| `npm run lint` | no findings, exit 0 |
| `npm run build` | compiled, 3 of 3 static pages, exit 0. Run in a scratch copy, because the developer's dev server was in use. |
| Backend pytest | 1,132 passed |

Mutation testing ran on scratch copies at Checkpoints 318, 320 and 321A; see the spec's Verification section.

### Final manual evidence matrix

| Row | Check | Result |
|---|---|---|
| MB1 | Key Flow 2, network off | **PASS** |
| MB2 | `Tilbake til start` with mouse, Enter and Space | **PASS** |
| MB3 | Reset in the browser | **PASS** |
| MB4 | T-1 keyboard walkthrough | **PASS** |
| MB5 | T-1 reflow and text spacing | **PASS** |
| MB6 | T-2 Lighthouse accessibility | **PASS** |
| MB7 | T-3 Windows Narrator | **PASS WITH APPROVED EXCEPTION** |
| MB8 | Reduced motion | **PASS** |
| MB9 | Story 1.16 M-2: backend unavailable | **PASS** |
| MB10 | Story 1.16 M-4: tab click in Safari, or Firefox on macOS | **NOT TESTED** (exception approved 29 November 2026) |

#### MB1: offline demo

- [D] Wi-Fi off, connectivity check `False`. Both servers started with the README commands, and the complete walkthrough passed: four result tabs, reset and rerun.
- [D] The links for pages 2 and 6 opened the correct pages in new tabs. Only local origins were used. The internet connection was restored afterwards.
- Limits: no exact PDF URL and no network trace were captured. The URL is supported by the code (`demoPdfSource()`) and its tests [A]. Flashcards and quiz are covered by the reported complete walkthrough, not itemized.

#### MB2: activation

- [D] Mouse, Enter and Space each returned to the start screen with no dialog. Reloading showed no leave warning.
- [D, S] After each, `document.activeElement` was the enabled `Vis eksempel`. The focus ring was visible after Enter and Space. The report says "manual testing and screenshots" without itemizing which observation each screenshot shows.

#### MB3: reset

- [D] Before: card 3 with its answer shown, quiz answers 2 and 5 shown, Quiz selected. After reset and rerun: Sammendrag selected, card 1 with its answer hidden, all five quiz answers hidden.

#### MB4: keyboard (T-1)

- [D] `Vis eksempel`, then `Tilbake til start`, then the selected tab. The tab list is one Tab stop; arrows (with wraparound), Home and End work. The flashcard boundary controls keep focus and do not change the card.
- [D] `document.activeElement === document.body` was used to check focus retention; the additional focus checks passed. Repeated activation of `Vis eksempel` during loading was tested, and no duplicate request was observed.
- [S] Console: the `Neste` button focused with `aria-disabled="true"` on the last card. Network (3G throttling, Fetch/XHR filter): exactly one demo fetch, HTTP 200, 2.10 s, initiated by `demo.ts:105`.
- Limit: which of click, Enter and Space was used for the repeated activation is not recorded.

#### MB5: responsive layout and text spacing (T-1)

- [D] At 320, 375, 480, 481, 768 and 1280 CSS px: no horizontal overflow, no clipping or overlap, `Tilbake til start` exactly 44 CSS px high, and visible focus outlines. At 320 and 768 the outline was reported as fully visible; at the other four widths the focus-outline checks were reported as passed.
- [D] WCAG 1.4.12 text spacing at 320 and 768: passed, including the overflow check. The injected styles were cleared by reloading.

#### MB6: Lighthouse accessibility (T-2)

A **navigation** report gives a score. A **snapshot** report gives a count of passed audits, which is not a score.

| State | Mode | Result |
|---|---|---|
| S1 | Navigation, Desktop | score 100/100 |
| S3 (3G throttling) | Snapshot | 25/25 audits |
| S4 Sammendrag | Snapshot | 25/25 audits |
| S4 Nøkkelbegreper | Snapshot | 27/27 audits |
| S4 Flashkort | Snapshot | 24/24 audits |
| S4 Quiz | Snapshot | 26/26 audits |
| S5 (`Mistet kontakten med serveren`) | Snapshot | 21/21 audits |

- [D] All results; no automated failure was reported. [S] The S5 error screen and its 21/21 result.
- Limits: the developer saw the loading indicator when starting the S3 snapshot, but the exact capture instant was not verified. The additional manual-check items in Lighthouse are not failed audits.

#### MB7: Windows Narrator (T-3)

| Item | Result |
|---|---|
| `Henter eksempel …` and `Resultatene er klare` | Each heard exactly once [D] |
| `Mistet kontakten med serveren` when the error appears | Heard exactly once during the repeated backend-failure test [D] |
| Tabs: name, selected state and count; Arrow, Home and End | Confirmed [D]. The announcement of the newly selected tab is accepted from this combined statement. |
| Entering a panel reads its visually hidden `h3` | **Approved exception**, below |
| `Låst` and the settings label/value pairs | Confirmed during the earlier MB7 checks [D]. Limit: the announcement of the region name (`Opplasting og innstillinger`) was not itemized in the report. |
| `Tilbake til start` announced as a button; `Vis eksempel` announced as a button after the focus move | Confirmed [D] |
| Headings of inactive panels | Not announced [D] |

**Approved exception (developer, Checkpoint 322, 2026-11-29):**

> MB7, hidden-heading clause only: accepted by approved alternative evidence. (1) Developer-reported: in Windows Narrator with Chrome, H in scan mode read the Sammendrag h3. (2) Automated: Chrome's accessibility tree and rows P3 and P4 show the correct level 3 heading first in each of the four panels. Down Arrow did not read it. The Nøkkelbegreper, Flashkort and Quiz headings were not heard with Narrator. The remaining Narrator navigation behaviour is listed as unresolved, with the developer's approval.

- [D] Entering each of the four panels announced the panel name followed by "kategoripanel, scan". In the repeated Sammendrag check, Down Arrow kept announcing "Sammendrag, kategoripanel, scan". The panel takes its name from its tab (`aria-labelledby`), so this announcement is not evidence that the `h3` was read.
- [A] Separate headless Chrome 158.0.8127.88 (temporary profile) on the running app, Checkpoint 321B: in each panel the first exposed child is a level 3 heading with the tab name, and no other `h3` is exposed. Control on Quiz: hiding the heading removed it from the tree. This shows what Chrome exposes, not what Narrator says.
- [A] P3 and P4 (Story 1.16 rows) prove the DOM structure and which `h3` is exposed by role.
- The cause of the Down Arrow behaviour was not established. It is not a confirmed product defect.
- The first attempt at the error check reloaded the page with the backend stopped and reached the startup error screen. The demo error check was then performed successfully [D].
- Not applicable in demo: English voice for English results (demo results are `nb`), and the file pre-check message (Epic 2).

**Earlier Narrator evidence, cited and not repeated** (each in Windows Narrator with Chrome; details in the story specs):

| Evidence | Implementation commit | Covers | Environment |
|---|---|---|---|
| 1.17-M4 | `12dee31` | Summary page links | versions not recorded in the Story 1.17 G2 entry |
| 1.18-M4 | `0864ce3` | Nøkkelbegreper list | Google Chrome on Windows; versions and Windows build not recorded |
| 1.19-M4 | `a490efe` | Flashcards, including the card position | Chrome 156.0.8078.82 (64-bit), Windows 11 Home 26H2, build 26300.10075 |
| 1.20-M4 | `ffa89e1` | Quiz list and toggles | Chrome 158.0.8127.37, Windows 11 build 26300.10075 |

#### MB8: reduced motion

- [D] 3G throttling; `matchMedia` returned true for reduced motion.
- [D] The first impression suggested possible movement; the retest found the indicator stationary and the loading text visible and readable.
- [S] An interval-based Console probe of `[prefers-reduced-motion, animationName, active animations]` returned `[false, "loading-indicator-turn", 1]` with normal motion and `[true, "none", 0]` with reduced-motion emulation. The control shows that the probe detects the animation, so the first impression is resolved.

#### MB9: error recovery (Story 1.16 M-2)

- [D] With the backend stopped (Ctrl+C) and the frontend running, `Vis eksempel` showed S5.
- [D, S] Headline `Mistet kontakten med serveren`, recovery instructions, `Vis eksempel` enabled, no `Låst`, and both selects shown in their normal disabled demo state.
- [D] The backend was restarted successfully.
- Limit: the absence of the `dl` was not inspected separately. In `DemoControls.tsx` the selects and the `dl` are mutually exclusive.

#### MB10: Story 1.16 M-4

**NOT TESTED.** No macOS environment was available. The developer approved the exception on 29 November 2026 and accepted the remaining platform risk. Automated row K11 shows that the click handler moves focus; it does not emulate Safari or Firefox on macOS and is mitigation only. Story 1.21 does not change `ResultTabs`.

### Browser cleanup

[D] After the main checks: no throttling, no reduced-motion emulation, device toolbar off, Narrator off, DevTools closed. Narrator was used again for the final MB7 observation; turning it off after that was not separately reported.

### Findings and independent review

G3 (independent reviewer who did not write the change; Checkpoints 320 and 321A): PASS WITH FINDINGS. No product defect was found.

| Finding | Severity | Disposition |
|---|---|---|
| G3-320-01 | MAJOR | Closed: gaps in the first G2 evidence, answered at Checkpoint 321B and, for MB7's heading clause, by the approved alternative acceptance method |
| G3-320-02 to 06 | MINOR | Corrected and independently verified: focus checks, second reset, announcement cancellation, `onbeforeunload`, one comment |
| R321-01 | MINOR | Corrected and independently verified: BS7 also detects short-lived leave-warning handlers |
| G3-320-07 | NOTE | Accepted: BS8–BS11 prove the whole S4→S1→S3→S4 cycle, not `reset()` alone |
| G3-320-08 | NOTE | Corrected and independently verified: BS13b region check, BS10 item 5 |
| G3-320-09 | NOTE | Accepted: the committed amendment text included edits (R318-01, R318-02) made after its Checkpoint 318 review; the G3 reviewer checked the difference |
| G3-320-10 | NOTE | Accepted: only MB1 ran offline |
| R321-02 to 04 | NOTE | Accepted without action: BS12 proves cancellation for a double activation only; a few contrived mutants fall outside the frozen rows; BS7 could report a leftover handler at an earlier line |

Also found and resolved during the story: G1-317-01, a backend test that pinned README wording replaced by Story 1.21 (amendment, Checkpoint 318).

The same reviewer checked these notes against the developer's reported results at Checkpoint 323: PASS WITH FINDINGS, no MAJOR finding (R323-01 to 09; dispositions in the spec).

### Unresolved items

1. **Narrator Down Arrow and the panel `h3`:** recheck at Story 3.6 with T-3. Not a confirmed product defect.
2. **M-4 (MB10):** not tested, exception approved; the Story 1.16 G2 entry stays open.
3. **Zoom and reflow (G-4):** the demo part is recorded; Story 3.6 remains.
4. **`DemoProvider` effect cleanup:** known Story 1.15 limitation, unchanged.

Each is listed in [issues.md](../../.logs/amma-kwaasi-eide/issues.md), together with U-1, R224-05, G3-283-01 and G3-283-02.

## Real-mode milestone (Story 2.11), from 2 December 2026

**Status:** acceptance complete at Checkpoint 379 (5 December 2026). Category A done at Checkpoint 367; category B at Checkpoint 372 with one unresolved finding (F1, RA14); category C performed on 5 December 2026, with the Console reconciliation pending and RA20 not concluded (G-C7). Open items are moved to named Epic 3 stories (summary below). Requirements and the RA1–RA25 wording: [Story 2.11 spec](../../_bmad-output/implementation-artifacts/spec-2-11-real-mode-setup-guide-and-real-mode-acceptance.md). Evidence tags as above: **[D]** developer-performed, **[S]** screenshot or transcript supplied by the developer, **[A]** automated by Claude Code. Claude Code performs no manual check.

### Category A: automated and synthetic (Checkpoint 367)

| Row | Check | Result |
|---|---|---|
| RA1–RA4, RA6, RA7 | README claims, tested against the settings and the frontend (`backend/tests/test_readme_real_mode.py`) | **PASS** [A]; the same tests fail on the previous README (negative control) |
| RA5 | the temporary-fixture sentences (`test_demo.py::test_readme`) | **PASS** [A] |
| RA8 | `preventDefault()` with a string `returnValue` (`new-file.test.tsx`) | **PASS** [A]; the Story 2.10 mutation "warning not requested" now fails exactly this test |
| RA10 | the real backend (scratch copy without `.env`; inherited `ANTHROPIC_*`/`AI_*` removed; `AI_MODE=real`, dummy key, `AI_CALL_CAP=0`, loaded settings checked first), the built page and headless Chrome 158 | **PASS** [A]: hard stop `Grensen for KI-kall er nådd` with `Generer` unavailable; 10,485,760 bytes → `file_too_large` (characters); one byte more → `file_too_large` (bytes, 413); 60 MB → the early 413; no `stage=ai` log line (no provider request); no key or content in the log |
| RA11 | listeners | **PASS** [A]: backend `127.0.0.1:8000`, built page `127.0.0.1:3100`; `npm run dev` (now `next dev -H localhost`) only on `[::1]` |
| RA9 | regression on the final code | **PASS** [A]: backend 2,013, frontend 1,425 in 41 files; lint, type check and production build |

**Limits:** synthetic and scratch environments; a dummy key with a cap of 0, so no provider behaviour is observed; headless Chrome only.

### Category B: manual checks (3 December 2026, Checkpoints 368–372)

**Status: done, with one unresolved finding (F1).** Gate B approved by the developer at Checkpoint 372 (decisions D1, D2, F1–F5 below). Claude Code performed no manual check; it inspected the saved Lighthouse reports (including the page screenshot stored in each) and the servers' state.

**Environment:** Windows 11 build 26300; Google Chrome 158.0.8127.89; Microsoft Edge 158.0.4370.45; Windows Narrator with Edge. Firefox is not installed (standard paths and the registry checked, Checkpoint 368), and nothing was installed. Real mode used a synthetic API stub in Claude Code's scratch folder (not committed) on `127.0.0.1:8000`, so **no request reached an external AI service**. Demo mode and the network-off check used the real backend (`AI_MODE=demo`; Claude Code read `GET /api/status` → `"mode":"demo"`). Frontend: `npm run dev` on `[::1]:3000`. Test files: a six-page dummy PDF with numbered, coloured pages (the `vent-` copy makes the stub wait 90 seconds; the `feil-` copy gives a temporary error), a short TXT and an invalid PNG.

| Row | Check | Result |
|---|---|---|
| RA12 (T-1, Chrome) | tabs: one `Tab` stop, arrows with wraparound, `Home`, `End` (real and demo) | **PASS** [D] |
| RA12 | after keyboard activation of `Generer` and the results, one `Tab` reaches `Ny fil` | **PASS** [D] |
| RA12 | double click on `Generer` with the waiting file: one new `POST /api/generate` in the stub's terminal | **PASS** [D], with the developer's screenshot (not seen by Claude Code) |
| RA12 | `Ny fil` dialog: focus kept inside; initial focus `Avbryt` (heard in Narrator); `Esc` and `Avbryt` keep the results and return focus to `Ny fil`; `Fortsett` clears file and results, restores the defaults and moves focus to `Last opp` | **PASS** [D] |
| RA12 | flashcards: each card starts hidden; `Forrige` and `Neste` aria-disabled at the deck ends; quiz and flashcard toggles with `Enter` and `Space` | **PASS** [D] |
| RA12 | focus kept on `Forrige`/`Neste` at the deck ends; focus never on `<body>` | **PASS by approved combined evidence (D2):** FC8 and FC9 [A] and visible focus throughout [D]. `document.activeElement` was **not** monitored continuously; this is indirect evidence, not a measurement |
| RA12 | demo: `Vis eksempel` by keyboard; tabs, flashcards and quiz; `Tilbake til start` returns to demo S1 with focus on `Vis eksempel` | **PASS** [D]; the focus clause by approved combined evidence (D1): the developer's screenshot of the focus ring (not seen by Claude Code) and BS4 [A] |
| RA12 | 320 CSS px (viewport 320, content 320, no horizontal overflow) on S1, S3 (visual), all four S4 tabs (flashcard collapsed and expanded, quiz answer expanded); WCAG 1.4.12 text spacing; both modes | **PASS** [D] |
| RA12 | error, retry and recovery: `feil-forelesning.pdf` → S5; `Generer` again; a new file without reloading | **PASS** [D] |
| RA13 (T-2) | Lighthouse snapshots, accessibility only (table below) | **PASS** [D], reports inspected [A]: 12 reports, 0 failed automated audits |
| RA14 (T-3, Narrator with Edge) | loading and `Resultatene er klare` each announced automatically exactly once; the error headline `KI-tjenesten svarte ikke` (level 2) read once; the four tabs, with name, count and selected state confirmed on `Flashkort (5)`; `Kort 2 av 5`; the answer reached after `Vis svar` and read as hidden again on the next card; the page link with page number and new-tab warning; the quiz answer's expanded and collapsed states; the dialog role, text and initial focus; the pre-check message for `ugyldig.png` (with `Generer` unavailable); the privacy link announced and opened by keyboard | **PASS** [D] for these items |
| RA14 | English results read with an English voice | **NOT MET, unresolved (F1)**. The page marks the language (`lang="nb"` on the page, `lang="en"` on the English text) [D], also GR19 and GR20 [A], but Narrator kept the Norwegian voice, also on Anthropic's English page. **RA14 is not passed.** |
| RA15 (Edge) | a page link opens the right page in a new tab (page 4, yellow, `#page=4`; the app tab stays) | **PASS** [D] |
| RA15 (Edge) | the leave warning appears in S4 after interaction, and cancelling keeps everything; after `Ny fil` → `Fortsett`, `Ctrl+R` shows the start screen with no warning; reloading the PDF tab opened before `Fortsett` gives `ERR_FILE_NOT_FOUND` | **PASS** [D] |
| RA15 (Chrome) | page links, the leave warning and revocation | **PASS**, reused: Story 2.7 (Checkpoint 355) and Story 2.10 (Checkpoint 365) [D], NF20 [A]; quiz link to page 2 again on 3 December [D] |
| RA15 (Firefox) | — | **NOT TESTED**: not installed (F4) |
| RA16 | manual UI checklist, real mode (synthetic API): file, settings, generation, results, page links, errors, `Ny fil`, a second session | **PASS** [D] (with the Stories 2.5–2.10 smoke checks [D]) |
| RA16 | demo mode and the network-off check (Wi-Fi off): the example results and `PDF-side 2` opening the example PDF | **PASS** [D] for the observed behaviour; no network-level evidence beyond that |

**Lighthouse reports** (Lighthouse 13.5.0, snapshot mode, accessibility only, run by the developer and kept in their Downloads folder, not committed; each also lists 10 manual audits that Lighthouse does not evaluate):

| State | Browser | Report | Passed |
|---|---|---|---|
| S1, real | Chrome | `chrome-start-accessibility.html`; also `checkpoint-367-chrome-desktop-accessibility.json` and `-mobile-` (the mobile setting at 412 px, not 320) | 25 of 25 each |
| S3 | Chrome | `chrome-real-loading-accessibility.html` | 24 of 24 |
| S4 Sammendrag | Chrome, Edge | `chrome-results-accessibility.html`, `checkpoint-368-edge-desktop-results-accessibility.json` | 26 of 26 each |
| S4 Nøkkelbegreper | Chrome | `chrome-keyterms-accessibility.html` | 28 of 28 |
| S4 Flashkort | Chrome | `chrome-flashcards-accessibility.html` | 26 of 26 |
| S4 Quiz (one answer shown) | Chrome | `chrome-quiz-accessibility.html` | 28 of 28 |
| S5 (`KI-tjenesten svarte ikke`) | Chrome | `chrome-real-error-accessibility.html` | 25 of 25 |
| Demo S1 | Chrome | `chrome-demo-start-accessibility.html` | 21 of 21 |
| Demo S4 (Flashkort) | Chrome | `chrome-demo-results-accessibility.html` | 24 of 24 |

No automated failure, so none needs explaining. Lighthouse results are not a WCAG compliance claim; the manual audits are covered by T-1 and T-3 above.

**Findings (RA24), approved dispositions:**

| ID | Finding | Disposition |
|---|---|---|
| F1 | Narrator with Edge read English results in the Norwegian voice, although the page marks them `lang="en"`; it also read Anthropic's English page in the Norwegian voice. The likely cause is the local voice set-up or Narrator's settings (inferred, not shown); not a confirmed app defect | **Unresolved**; RA14 not passed; recheck at Story 3.6 with an English voice or NVDA (`issues.md`). Not a waiver |
| F2 | The scratch stub logged `ConnectionAbortedError [WinError 10053]` while answering a status `GET`; later requests succeeded (as in the Stories 2.7–2.10 smoke checks) | Test-tool observation; the real backend was not involved; no app action |
| F3 | `favicon.ico` 404 in the console (Edge, earlier Chrome): there is no icon file | Known console noise; no criterion requires an icon; optional, outside Story 2.11 |
| F4 | Firefox not installed | RA15 records Firefox as not tested |
| F5 | A DevTools `SyntaxError` after typing `allow pasting`; the Next.js development indicator and DevTools' "Cache disabled" badge on screen | Caused by the developer's typing or by development tooling; not app behaviour, not findings |

The earlier observation of an expanded second flashcard is not a defect: each card keeps its own state (EXPERIENCE.md, Flashcard; FC10), and a later check confirmed that a card not yet revealed starts hidden.

**Limits:** real mode was synthetic (no provider behaviour); a development server, not a production build; one Windows machine; Narrator only (no NVDA); Claude Code saw no screenshot except the page images stored in the Lighthouse reports.

### Category C: real-AI session (5 December 2026, Checkpoints 373–378)

**Status: performed; three paid generations; Console reconciliation pending; RA20 not concluded (limitation, G-C7).** Gate C approved by the developer (Checkpoint 374), resumed twice with approval after authentication failures (Checkpoints 375–377); recording approved at Checkpoint 378. Claude Code made no AI request; it checked `/api/status` and the listening process before and during the session and computed the costs. The developer performed every manual step. No AI-generated text is recorded here.

**Set-up:** model `claude-haiku-5-5`, effort `low`; `AI_MODE=real`, `AI_CALL_CAP=3` (set by the developer in `backend/.env`, which Claude Code never read); one backend process without `--reload` (PID 101832, `mode:real` read at 08:45:58 and unchanged at 08:54, 09:22, 09:57 and 10:00) [A]; frontend `npm run dev`; Chrome 158. Prerequisites (RA17) [D]: balance USD 5.00, automatic top-up off, organization limit USD 5, workspace limit USD 2, December usage USD 0.00; the 30 November call reconciled (3,171 input, 1,798 output tokens, USD 0.0012161); the smallest purchase offered **not rechecked** (approved). Permission basis: the developer's own sample lecture (`samples/PROVENANCE.md`) [A]. Price: USD 0.10 / 0.50 per million input / output tokens; token counting free (re-read 5 December 2026) [A].

**Cost log** (log lines reported by the developer [S]; costs computed by Claude Code [A]; no reference is logged for a successful call, decision C-1 (a)):

| Pass | File and settings | Count | Generation | Cost (USD) | Running total |
|---|---|---|---|---|---|
| S1 | `samples/innkjop-og-lager.pdf`, Norsk bokmål, Standard, `LOG100` | 200, 5,822 tokens, 0.7 s | 200, 5,822 in, 2,301 out, `complete`, 10.7 s | 0.0017327 | 0.0017327 |
| S2 | the same PDF, Engelsk, Standard, no course code | 200, 5,789 tokens, 1.6 s | 200, 5,789 in, 1,672 out, `complete`, 7.2 s | 0.0014149 | 0.0031476 |
| S3 | `innkjop-og-lager.txt` (a byte copy of `samples/innkjop-og-lager.md`), Norsk bokmål, Detaljert | 200, 5,720 tokens, 0.3 s | 200, 5,720 in, 2,270 out, `complete`, 9.2 s | 0.0017070 | **0.0048546** |

Totals: 17,331 input and 6,243 output tokens; **USD 0.0048546**, within the approved limits (USD 0.015 per call, USD 0.045 in total) and the expected USD 0.004–0.008. Counted and billed input were equal in every pass. Exactly three `count` and three `generate` lines in PID 101832, one pair per pass; no retry and no restart within the session.

**Console reconciliation: pending.** At about 09:27 CET (data to 07:54 UTC) and after S3 the Console showed USD 0.00 for December and a balance of USD 5.00 [D]; the session's usage was not yet visible. This is reporting delay or rounding and **not evidence of zero cost**.

| Row | Check | Result |
|---|---|---|
| RA17 | prerequisites | **PASS** [D, A], the smallest purchase not rechecked (approved) |
| RA18 (S1) | four panels; 8 flashcards, 7 quiz questions, 7 key concepts; references only to pages 1, 2, 3, 5, 6 (every link in every tab checked); the skipped-pages notice for page 4; links open the own PDF at the cited pages; usable Norwegian Bokmål | **PASS** [D] |
| RA18 | `Ny fil` → `Fortsett` and a second session: the start screen without file or results, the defaults (Norsk bokmål, Standard, empty course code), `Generer` unavailable until a file was chosen; S2 then ran | **PASS** [D]. Limit: the dialog wording and keyboard focus are not established by the screenshots; they were checked in Phase B (RA12) on the same code |
| RA19 (S2) | English results, Norwegian interface; four panels; 7 key concepts, 7 flashcards, 7 quiz questions; terminology: reorder point (bestillingspunkt), safety stock (sikkerhetslager), lead time (ledetid), six rights of purchasing; page references valid; interactions passed | **PASS** [D], recovered from the developer's notes and screenshots (not seen by Claude Code) |
| RA20 (S3) | four panels (6 flashcards, 5 quiz questions); Norwegian Bokmål; no page references; interactions passed; comprehensive and usable | **PASS** [D] for these items |
| RA20 | detail visibly deeper than S1 | **NOT CONCLUDED.** The results are not saved and the developer cannot reliably compare from memory; token and item counts are not used as evidence either way. Verification limitation, follow-up **G-C7** (Story 3.5). Not a waiver |
| RA21 | citation tables (below) and the cost log | **PASS** for the tables and the cost log; **Console totals pending** |
| RA22 | at most three paid calls and one count per pass, no retry, no restart; Console agrees | **PASS** [A, S] except the Console clause (pending); two earlier count lines with HTTP 401 (G-C4) |
| RA23 | D-11 and D-12 observations | **Recorded:** inputs 5,720–5,822 tokens (ceiling 60,000), outputs 1,672–2,301 (16,000), no limit reached, generations 7–11 s; no quality issue noticed in S1–S3; RA20's depth not concluded (G-C7). No change proposed or made |

**Citation quality** (items fixed in advance; ratings and notes are the developer's own, no AI text) [D]:

| Pass | Item | Cited page | Rating | Developer's note |
|---|---|---|---|---|
| S1 | Nøkkelbegrep 1 | 1 | supports | consistent with the source's explanation |
| S1 | Nøkkelbegrep 3 | 2 | supports | reflects the source accurately |
| S1 | Flashkort 2 | 2 | supports | all relevant criteria covered |
| S1 | Quiz 1 | 2 | supports | reflects the supplier example |
| S1 | Quiz 4 | 3 | supports | all five points are in the source |
| S2 | Nøkkelbegrep 1 | 1 | supports | value chain |
| S2 | Nøkkelbegrep 3 | 2 | supports | total purchasing costs |
| S2 | Flashkort 2 | 2 | supports | supplier criteria beyond price |
| S2 | Quiz 1 | 2 | supports | supplier B and delivery reliability |
| S2 | Quiz 4 | 6 | supports | the page 6 calculation: expected demand and safety stock |

10 of 10 rated "supports"; a small fixed sample, not a measure of overall accuracy.

**Findings (RA24, category C):**

| ID | Finding | Disposition |
|---|---|---|
| G-C1 | Two S1 attempts (backend processes 101192 and 100264) failed at the free token count with HTTP 401 and showed `KI-tjenesten svarte ikke`; no paid call was counted or made, no retry. The cause is not established: a stored key that did not match a valid key, or a key no longer valid, are possible; the app and SDK were unchanged since the successful call of 30 November | Recorded; each process was stopped and replaced with approval |
| G-C2 | A backend was started from a window that still had `AI_MODE=demo` set; `/api/status` showed `demo` before S1 | Recorded; restarted from a checked window; no AI request |
| G-C3 | The app never sends `anthropic-workspace-id`, so an organization-scoped key would get HTTP 400 (Anthropic's API key documentation) | Known limitation; `issues.md`; no change now (D1) |
| G-C4 | Across processes the backend log has two count lines more than approved passes (the 401s) | Recorded deviation from RA22's "as many token counts"; no spending effect |
| G-C5 | No reference is logged for a successful call | Decision C-1 (a); calls are identified by time and token counts |
| G-C6 | Keys: the first key was exposed in a screenshot and deleted; later keys were replaced until v5; after the session v5 was revoked [D]. The Console lists no earlier key as active; that is not independently verified deletion. No secret is recorded | Recorded |
| G-C7 | RA20's comparative depth (Detaljert against Standard) not concluded | Follow-up in Story 3.5: compare both levels on the same document side by side with both results kept; own approval and budget; a prompt change (D-11) only after that |

**After the session** [D]: `backend/.env` set back to `AI_MODE=demo` and `AI_CALL_CAP=1`; v5 revoked. At the time of recording (10:08 CET) the session process PID 101832 was still listening with the settings loaded at its start (`mode:real`) [A]; its cap is used up, so it refuses any generation before the token count, and its key is revoked. Stopping it is left to the developer.

**Limits:** one run per setting; a small citation sample; S2 evidence recovered afterwards from the developer's notes and screenshots; Console totals not yet available; no saved results, so no side-by-side comparison.

### Acceptance summary (Checkpoint 379)

| Rows | Verdict |
|---|---|
| RA1–RA11 | passed [A] (category A) |
| RA12, RA13, RA16 | passed [D] (RA13 reports inspected [A]) |
| RA14 | **not passed**: F1, the English voice in Narrator; moved to Story 3.6 |
| RA15 | passed [D]; Firefox not tested (not installed) |
| RA17–RA19 | passed [D, A] |
| RA20 | **not concluded**: the comparative depth (G-C7); moved to Story 3.5; not a waiver |
| RA21, RA22 | passed except the Console totals: **reconciliation pending**, moved to Story 3.5; computed cost USD 0.0048546 |
| RA23 | observations recorded; no change proposed or made |
| RA24 | met: every finding is fixed or listed as unresolved here and in `issues.md` |
| RA25 | met: every Story 2.11 item in `issues.md` is closed with evidence, accepted by the developer (browser replay, D3), or moved to Story 3.2, 3.5, 3.6, 3.7 or 3.8 |

### UX documentation reconciliation (D8)

The planning documents are not edited (Q8). These decisions and approved deviations stand beside them and override them where they differ:

| Item | Source | Decision or deviation | Documents affected |
|---|---|---|---|
| CF-2 | Story 1.15 D10, D12; Story 2.9 D10, Q4 | Demo errors share the real table's texts, but demo codes outside Story 1.15's matrix (`insufficient_content`, the file codes, the AI and cost codes; none can normally occur in the demo) show `Noe gikk galt` (Reload-required). Accepted deviation from UX-DR-34 ("demo errors use the same table"). | EXPERIENCE.md error table, UX-DR-34 |
| Breakpoints | Story 1.19 D3a; amendment narrow-page-padding (`78a7f33`) | Two `@media (max-width: 480px)` rules: the flashcard's horizontal padding 16px; `.page` side padding 16px and `.app-header` 12px / 16px. "No breakpoints were decided" no longer holds. | DESIGN.md:356, EXPERIENCE.md:280 |
| D-3 | Story 2.5 | A valid file choice is announced as `Fil valgt: <filnavn>`. | EXPERIENCE.md OQ 10 |
| File chip | Story 2.5 | The file name always wraps, with no ellipsis; sizes are rounded up and the upload limit down. | UX-DR-15, DESIGN.md → File chip |
| D-1 | Story 2.6 | The real `h2` `Resultater` is visible; the panel `h3`s are visually hidden. | EXPERIENCE.md OQ 8 |
| D-2 | Story 2.6 | `Låst` also in real mode. | EXPERIENCE.md |
| Upload bar summary | Story 2.6 | The file name stays in the chip, outside the `<dl>`; an empty course code has no row (approved deviation from epic AC 1). | epics Story 2.6 AC 1 |
| Loading announcement | Story 2.6 | The whole loading text is announced (AF-6 names only its start). | EXPERIENCE.md AF-6 |

## Story 3.3: offline and keyless demo check (AC3), 11 December 2026

**Result:** AC3 **PASS** [D, S]: Key Flow 2 worked end to end with the network off, including two page links, and neither the main app tab nor the PDF viewer tab showed an external request. Requirements: [Story 3.3 spec](../../_bmad-output/implementation-artifacts/spec-3-3-regenerate-the-demo-envelope-and-prove-the-demo-is-offline-a.md) ("AC3 manual procedure" M0–M11 and "AC3 record"; frozen at G0, Checkpoint 437). Recorded at Checkpoint 440.

### Evidence tags and handling

Tags as in "How to read the evidence" above: **[D]** reported by the developer, who performed every step (communicating through a separate phone while the computer was offline); **[S]** seen in photographs that the developer took and that were reviewed in the developer's ChatGPT conversation (Claude Code has not seen them; they are not in the repository and are never committed, D2); **[A]** checked by Claude Code. Claude Code performed none of the manual steps and read no `.env` file.

### Run used as evidence, and a clarification

- **Evidence run:** 11 December 2026, about 23:15–23:40 CET, steps M2–M11 repeated in full, after the preparation steps M0 and M1.
- **Clarification (10 December 2026):** an earlier run of the checklist was made while the computer was still connected to the internet. It showed the functions working but does **not** establish offline operation, and it is not used as AC3 evidence.

### Environment

- **Commit tested:** `6d3a034` plus the uncommitted SR3 change (the `backend/app/connectors/demo.py` line 1 docstring only; working-copy SHA-256 `54f217cb…` unchanged since the Checkpoint 438 automated cycle) [A].
- **Browser:** Google Chrome; version at the time of the run not reported. Installed version when this record was written: 159.0.8154.58 [A].
- **OS:** Windows 11 26H2, build 26300.10251 at the time of this record [A].
- **Network:** laptop Wi-Fi switched off; no Ethernet cable connected [D]. Confirmed off before the servers started: Chrome showed `ERR_INTERNET_DISCONNECTED` for `https://example.com` [D, S].
- **Configuration:** `backend/.env` with `AI_MODE=demo` and an empty `ANTHROPIC_API_KEY` (no values recorded); no configuration change between the two runs [D].

### Steps

| Step | Result | Observation |
|---|---|---|
| M0 key and mode | PASS [D] | demo mode and an empty key confirmed (preparation) |
| M1 prepared online | PASS [D] | dependencies and `frontend/.env.local` in place; servers stopped before the repeat |
| M2 network off | PASS [D, S] | Wi-Fi off, no cable; `ERR_INTERNET_DISCONNECTED` before server start |
| M3 start offline (README) | PASS [D] | backend `uv run uvicorn app.main:app --host 127.0.0.1 --port 8000`: "Application startup complete"; frontend `npm run dev`: Next.js 16.4.6 (Turbopack) on `localhost:3000`, "Ready in 1384ms"; no installation command run |
| M4 DevTools | PASS [D, S] | Network panel with preserve log, Disable cache, All, no throttling; reload: 23 requests, one cancelled local status request followed by HTTP 200, the local hot-reload WebSocket (101), a Next.js development cache warning |
| M5 Key Flow 2 | PASS [D, S] | Vis eksempel: heading `Eksempelresultater (ikke generert nå)`, the AI notice and the PDF page 4 information notice, Norwegian standard-detail results |
| M6 four tabs | PASS [D] | Sammendrag, Nøkkelbegreper, Flashkort (7), Quiz (6) show content |
| M7 controls | PASS [D] | Flashkort: Vis svar, Skjul svar, Neste, Forrige; Quiz: Vis svar on the first two questions |
| M8 page links | PASS [D] | Sammendrag `PDF-side 2` opened in a new tab at page 2 of 6; Nøkkelbegreper `PDF-side 3` opened in a new tab at page 3 of 6 |
| M9 network evidence | PASS [D, S] | see the table below |
| M10 back to start | PASS [D] | Tilbake til start removed the results and restored the start screen; the filtered list stayed empty |
| M11 restore | PASS [D] | both servers stopped; Wi-Fi restored; `example.com` loads again |

### Network evidence (M9)

Filter `-domain:localhost -domain:127.0.0.1` in each tab:

| Tab | Requests | After the filter | Assessment |
|---|---|---|---|
| Main app (`localhost:3000`) | 24 | 0 | zero external requests [D, S] |
| PDF viewer (new tab) | 15 | 13 | the 13 remaining entries were Chrome's internal PDF viewer and browser resources, all status 200; no `http`, `https`, `ws` or `wss` request to another host, succeeded or failed [D, S] |

By the rule fixed in advance in the spec (an external request is an `http`, `https`, `ws` or `wss` request to a host other than `localhost` or `127.0.0.1`), no external request occurred in either tab. **Limit:** the 13 PDF-viewer entries were not itemised by scheme in this record; they are classified as browser-internal from the developer's report and the reviewed photographs, not from a list Claude Code has seen.

### Limits

- The browser version at the time of the run was not recorded; the version above is the installed one when the record was written.
- The photographs were reviewed outside this repository (ChatGPT); Claude Code relies on the developer's report of them.
- Chrome only; the check covers the README demo quickstart, not real mode.
