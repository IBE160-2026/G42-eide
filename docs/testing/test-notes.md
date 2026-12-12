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

## Automated test traceability (Story 3.4), from 12 December 2026

**Status:** Phase 1 draft (Checkpoint 447), written from the tests' own assertions. G-GAP decisions recorded at Checkpoint 448 (FR-2.6 and FR-7.2 listed as unresolved; one test added for FR-4.5). Final local cycle and passing-status check done at Checkpoint 449; pull-request CI passed and the work is merged into `main` (see "Pull-request CI and merge" below, Checkpoint 454). Requirements: [Story 3.4 spec](../../_bmad-output/implementation-artifacts/spec-3-4-final-automated-verification-and-test-traceability.md) (SR1, D1–D5; frozen at G0, Checkpoint 446).

### How to read the table

- **Requirement:** the `epics.md` traceability ID first (C-6), then the architecture decision. Row IDs are local keys of this table.
- **Layer:** AR-21 layer 1 (pytest per stage, error codes, gate chain, Norwegian characters, sample-PDF route), 2 (fixture contracts) or 3 (focused frontend tests). Layers 1–3 never use a real key.
- **Tests:** backend IDs as `file::test[case]` under `backend/tests/`; frontend tests as `file:line` (the `test(` line, as listed by `vitest list`) under `frontend/__tests__/`. A parametrised backend test is cited with the relevant cases, or without a case when every case is relevant.
- **Class:** **Direct**, a named assertion checks the requirement part; **Construction**, the requirement holds by a structure the cited test or code pins; **Partial**, only the stated part is tested; **Manual**, verified manually by design (NFR-6, NFR-7, AD-20), the automated part stated; **Gap**, no test.
- **Notes:** *W* a test-quality weakness, *L* an accepted product limitation, each with its `issues.md` line.

### FR-1 to FR-7

| Row | Requirement | Layer | Tests | Assertion basis | Class |
|---|---|---|---|---|---|
| FR-1.0 | FR-1 upload one Document (PDF or plain text); AD-2, AD-14 | 1, 3 | `test_generate.py::test_ur1_success`; `test_generate.py::test_ur11_form_rules`; `generate-request.test.ts:62` | a multipart upload with one file part returns 200 with the success envelope (`:263`); malformed forms are `invalid_request` and never reach the pass (`:581`); the frontend sends the same file and bytes once (GR2) | Direct |
| FR-1.1 | accepts PDF and plain text; AD-14 | 1 | `test_stage1_validate.py::test_valid_pdf_gives_its_page_count`; `test_stage1_validate.py::test_valid_utf8_text_keeps_norwegian_characters`; `test_stage1_validate.py::test_capital_text_extension_is_accepted`; `test_stage1_validate.py::test_capital_pdf_extension_is_accepted` | stage 1 accepts a valid PDF (page count returned) and valid UTF-8 text, with either extension case | Direct |
| FR-1.2 | rejects unsupported types with a clear message; AD-11 | 1, 3 | `test_stage1_validate.py::test_missing_or_wrong_extension_is_rejected`; `test_stage1_validate.py::test_binary_signatures_are_rejected`; `test_errors.py::test_app_error_reply[unsupported_file_type]`; `real-errors.test.ts:93`; `file-check.test.ts:39` | wrong or missing extensions and binary signatures give `unsupported_file_type`; the reply is 400 with the approved Norwegian message; the frontend shows «Filtypen støttes ikke» with «Velg en PDF- eller TXT-fil.» (FE1 table); the pre-check checks the type first | Direct |
| FR-1.3 | rejects oversized Documents with a message asking for a smaller file; AR-15, AD-14 | 1, 3 | `test_generate.py::test_ur5_one_byte_more`; `test_stage1_validate.py::test_more_pages_than_the_limit_is_too_large`; `test_stage2_extract.py::test_text_one_over_the_limit_is_too_large`; `real-errors.test.ts:67`; `file-check.test.ts:32` | one byte, one page or one character over the limit gives `file_too_large` with its `limit`; the frontend headline «Dokumentet er for stort» with the limit-specific text and «Prøv med én forelesning om gangen.» for bytes, pages, characters and tokens; the client pre-check limit is inclusive | Direct |
| FR-1.4 | validates the content signature, not the extension; AD-14 | 1 | `test_stage1_validate.py::test_pdf_renamed_to_txt_is_not_opened`; `test_stage1_validate.py::test_text_renamed_to_pdf_is_rejected`; `test_stage1_validate.py::test_stray_byte_before_pdf_signature_is_unsupported` | a PDF named `.txt` is not opened as PDF; text named `.pdf` is rejected; a stray byte before `%PDF-` is unsupported | Direct |
| FR-1.5 | UTF-8 checked; other encodings rejected; AD-14 | 1 | `test_stage1_validate.py::test_latin1_text_is_bad_encoding`; `test_stage1_validate.py::test_utf16_and_utf32_with_bom_are_bad_encoding`; `real-errors.test.ts:93` | Latin-1, UTF-16 and UTF-32 text give `bad_text_encoding`; the frontend shows «Tekstfilen kan ikke leses» | Direct |
| FR-1.6 | Norwegian characters extracted from PDF and UTF-8 text; C-3 | 1 | `test_stage2_extract.py::test_norwegian_characters_in_pdf_are_preserved`; `test_stage2_extract.py::test_norwegian_characters_in_text_are_preserved` (rows NO-1 to NO-3) | `æøå ÆØÅ` survive PDF and text extraction and the sample PDF | Direct |
| FR-2.0 | FR-2 optional Generation Inputs; AD-17 | 1, 3 | `test_generate.py::test_ur2_exact_arguments`; `generate-request.test.ts:62` | the route passes exactly the course code, detail level and output language to the pass; the frontend sends the settings once each, in order | Direct |
| FR-2.1 | course code optional, blank when unset, no default; AD-17 | 1 | `test_stage3_prompt.py::test_defaults_when_absent`; `test_stage3_prompt.py::test_course_code_empty_after_sanitising_is_omitted`; `test_generate.py::test_ur3_defaults` | an absent course code is `""` and is omitted from the prompt; the route's defaults equal `DEFAULT_INPUTS` | Direct |
| FR-2.2 | detail level Brief, Standard, Detailed, default Standard; AD-17 | 1 | `test_stage3_prompt.py::test_defaults_when_absent`; `test_stage3_prompt.py::test_detail_levels`; `test_generate.py::test_ur3_defaults` | default `standard`; each of the three levels selects only its own guidance text | Direct |
| FR-2.3 | output language nb or en, default nb; AD-17 | 1 | `test_stage3_prompt.py::test_defaults_when_absent`; `test_stage3_prompt.py::test_norwegian_output`; `test_stage3_prompt.py::test_english_output` | default `nb`; each value selects only its own language sentence | Direct |
| FR-2.4 | the output language applies to all four Result types, whatever the source language; NFR-7 | 1 | `test_stage3_prompt.py::test_norwegian_output`; `test_stage3_prompt.py::test_english_output`; `test_stage3_prompt.py::test_exact_wording_text` | the instruction names the language for the summary, the flashcards, the quiz and the key concepts; whether the model follows it is checked manually (Story 2.11 category C; Story 3.5) | Manual |
| FR-2.5 | invalid detail level or language falls back or is rejected; AD-17 | 1 | `test_stage3_prompt.py::test_invalid_detail_level_falls_back_with_one_log_line`; `test_stage3_prompt.py::test_invalid_output_language_falls_back_with_one_log_line`; `test_stage3_prompt.py::test_both_invalid_log_exactly_two_lines` | an invalid value becomes the default with one log line that names the field, never the value | Direct |
| FR-2.6 | course code sanitised and delimited before the prompt; AD-8 | 1 | `test_stage3_prompt.py::test_course_code_control_characters_are_removed`; `test_stage3_prompt.py::test_course_code_is_cut_to_100_characters`; `test_stage3_prompt.py::test_course_code_injection_stays_in_the_data_block`; `test_stage3_prompt.py::test_fake_delimiters_in_course_code_are_neutralised`; `test_stage3_prompt.py::test_untrusted_data` | control characters removed, trimmed, cut to 100; injection text stays inside the delimited data block; fake delimiters neutralised; the prompt declares the block untrusted. *L* `issues.md:57` (Unicode lookalike delimiters and format characters not neutralised). *W* `issues.md:55` (stage 3 tests import stage 2 helpers) **G-GAP (Checkpoint 448):** listed as unresolved under `issues.md:57`; no test, no application change | Partial |
| FR-3.0 | FR-3 one Generation Pass, four types, one LLM call; AD-7 | 1 | `test_pass_runner.py::test_stage_arguments`; `test_pass_runner.py::test_order_pdf_success`; `test_cost_gate.py::test_cg1_order` | exactly one `generate` call per pass, with its own request; the stage order is fixed and `count` then `generate` run once in real mode | Direct |
| FR-3.1 | all four types always together; no subset; AD-9 | 1 | `test_stage5_gates.py::test_gate2_missing_result_type`; `test_connector_contracts.py::test_ai_output_missing_field`; `test_generate.py::test_ur2_exact_arguments` | a reply missing any of the four types fails with `ai_output_invalid`; the AI output model requires every field; the route takes no type selection | Direct |
| FR-3.2 | the LLM is told to use only the Document's text; NFR-5 | 1 | `test_stage3_prompt.py::test_grounding` (both cases) | the system prompt requires every statement to be supported by the text and forbids outside knowledge, for PDF and text; output faithfulness is manual (AD-20) | Manual |
| FR-3.3 | one pass at a time; generate disabled while in flight; AD-16, C-5 | 1, 3 | `test_generate.py::test_ur16_one_pass_at_a_time`; `test_pass_runner.py::test_lock_busy`; `test_pass_runner.py::test_lock_concurrent_threads`; `generate.test.tsx:363` | a second pass during a pass gets `generation_in_progress` (409); concurrent threads run one pass; in the frontend, repeated activations before a re-render and in S3 send one POST | Direct |
| FR-3.4 | ≥ 5 flashcards, quiz items and key concepts for genuine material; NFR-11 | 1 | `test_stage5_gates.py::test_gate3_counts_boundary`; `test_stage5_gates.py::test_gate3_counts_met`; `test_stage3_prompt.py::test_detail_levels` | Gate 3 rejects 4 and accepts 5 items per list; the prompt asks for at least 5; whether genuine documents produce them is the manual real-AI check (AR-21 layer 4) | Manual |
| FR-3.5 | never invent items to reach the minimums; FR-7 | 1 | `test_stage3_prompt.py::test_insufficient_content_priority` (both cases) | the prompt forbids padding and makes `insufficient_content` take priority over the minimums; the model's behaviour is manual (NFR-6) | Manual |
| FR-3.6 | terminology preserved; original term in brackets across languages; NFR-7 | 1 | `test_stage3_prompt.py::test_instruction_content` (both cases) | the prompt requires the original term in brackets and forbids inaccurate forced translation; terminology quality is manual (NFR-7) | Manual |
| FR-4.0 | FR-4 Page References where practical; AD-8, AD-10 | 1 | `test_demo.py::test_no_silent_removal_end_to_end`; `test_generate.py::test_ur1_success` | the demo pass returns every fixture page reference through stage 5 unchanged; a real upload returns validated `pages` on the items; the bullets are rows FR-4.1 to FR-4.5 (FR-4.5 Partial) | Direct |
| FR-4.1 | real page markers preserved and carried to the LLM; AD-8 | 1 | `test_stage2_extract.py::test_exact_layout`; `test_stage2_extract.py::test_real_positions_are_kept`; `test_stage2_extract.py::test_mixed_pages_mark_only_pages_with_text`; `test_stage3_prompt.py::test_stage2_pdf_compatibility` | text is wrapped in `<page number="n">` with the real page positions; image-only pages get no marker; stage 3 takes stage 2's output unchanged into the document block | Direct |
| FR-4.2 | the LLM is told to cite only supplied page numbers; AD-8 | 1 | `test_stage3_prompt.py::test_pdf_pages_are_listed`; `test_stage3_prompt.py::test_pdf_pages_are_listed_in_ascending_order` | the prompt lists the supplied pages in ascending order and says «Never use any other page number.» | Direct |
| FR-4.3 | every reference validated against the supplied markers; not a semantic check; AR-11, AD-10 | 1 | `test_stage5_gates.py::test_gate3_pdf_filtering`; `test_stage5_gates.py::test_gate3_pdf_item_left_empty_fails`; `test_stage5_gates.py::test_gate3_page_marker_limit_unrelated_supplied_page_passes` (rows GT-3, GT-D9) | unsupplied pages removed, items left without pages fail; the D9 test documents the limit | Direct |
| FR-4.4 | no Page Reference fabricated for plain text; AD-10 | 1 | `test_stage5_gates.py::test_gate3_plain_text_without_pages`; `test_stage5_gates.py::test_gate3_plain_text_with_a_page_fails`; `test_stage3_prompt.py::test_plain_text_pages_stay_empty` | plain text passes only with empty `pages`; any page number fails the pass; the prompt says every `pages` array stays empty | Direct |
| FR-4.5 | Page References work the same whatever the language of Document or Results; AD-10 | 1 | `test_stage3_prompt.py::test_pdf_page_rules_are_the_same_in_both_output_languages`; `test_stage3_prompt.py::test_pdf_pages_are_listed`; `test_stage3_prompt.py::test_exact_wording_pdf`; `test_pass_runner.py::test_stage_arguments` | Results language: one extracted PDF (pages 1, 3, 4) is prompted with `output_language` `nb` and `en`; in both, the "Page references" section equals a hard-coded expected section (page list "1, 3, 4" and the fixed rules), each fixed rule fragment occurs once, and the document block equals a hard-coded page-marked literal; each prompt names its own language and not the other, and the `nb` prompt with the language name replaced equals the `en` prompt, so nothing else in the prompt depends on the language (added at G-GAP, Checkpoint 448). Supporting: stage 5 receives only the reply and the extracted document (`validate_output(reply, extracted)`, `backend/app/pipeline/stage5_gates.py:153`; `test_pass_runner.py:249-251`). **Not covered:** no test compares page handling across Document languages, and the stage 5 signature is not pinned (a signature test was not approved at G-GAP); the Document-language part holds by construction only (neither `extract_document` nor `validate_output` takes a language input). **G-GAP:** the remaining part is listed as unresolved, as a test-coverage limitation (not a confirmed defect), under `issues.md:124` | Partial |
| FR-5.0 | FR-5 Summary, Flashcards, Quiz, Key Concepts shown after success; AR-25 | 3 | `generate.test.tsx:578`; `results-shell.test.tsx:202`; `summary.test.tsx:139`; `result-tabs.test.tsx:145` | real S4: the four tabs `Sammendrag`, `Nøkkelbegreper`, `Flashkort (n)`, `Quiz (n)` with the summary text and the key-concept terms of the reply; demo S4 renders the summary, key concepts, first flashcard and the quiz. *W* `issues.md:84`, `issues.md:85` (QuizList keying and reset on a new `items` identity untested) | Direct |
| FR-5.1 | Results shown only on success; FR-7 state otherwise; AD-11 | 1, 3 | `results-shell.test.tsx:189`; `test_pass_runner.py::test_stop_at_stage5`; `test_pass_runner.py::test_stage6_accepts_only_validated_results` | no tabs, panels or notices in S1, S3 or S5; a stage-5 failure stops the pass; stage 6 accepts only `ValidatedResults` | Direct |
| FR-6.0 | FR-6 Verification Notice with Results; AR-25, UX-DR-10 | 3 | `results-shell.test.tsx:121`; `result-tabs.test.tsx:145`; `generate.test.tsx:578` | the notice is rendered with Results in demo and real mode (details in FR-6.1) | Direct |
| FR-6.1 | notice visible without extra clicks whenever Results are shown | 3 | `results-shell.test.tsx:121`; `result-tabs.test.tsx:145`; `generate.test.tsx:578` | demo: the first note in Resultater is the `notice-warning` with the exact Verification text; the shared `ResultNotices` renders it as plain text before the tabs; real S4: the first `note` after the heading is `notice-warning`, before the tablist (element order asserted), for 0, 1 and 2 skipped pages | Direct |
| FR-7.0 | FR-7 clear failure state, no crash or fabricated content; AD-11 | 3 | `service-errors.test.tsx:236`; `file-errors.test.tsx:251`; `demo-start.test.tsx:864` | each failure shows one `h2` headline, its action text and the message as plain text; focus moves to the headline; no results are shown | Direct |
| FR-7.1 | LLM call failure or timeout → error, not results; AD-15 | 1, 3 | `test_real_connector.py::test_rc8_no_retry_on_fault[read timeout-generate]`; `test_real_connector.py::test_rc20_rc22_failures`; `test_pass_runner.py::test_stop_at_stage4`; `service-errors.test.tsx:236` | a timeout or connection fault is `ai_unavailable` (502) after one request; the pass stops at stage 4; the frontend shows «KI-tjenesten svarte ikke» | Direct |
| FR-7.2 | no extractable text detected before the LLM, with a specific message; AD-14 | 1, 3 | `test_stage2_extract.py::test_pdf_without_text_has_no_extractable_text`; `test_stage2_extract.py::test_empty_plain_text_has_no_extractable_text`; `test_pass_runner.py::test_stop_at_stage2`; `real-errors.test.ts:93` | image-only PDFs and empty text give `no_extractable_text`; the pass stops after stage 2 with zero count and generate calls; the frontend shows «Fant ingen lesbar tekst». *L* `issues.md:49` (text of only invisible characters passes the no-text check) **G-GAP (Checkpoint 448):** listed as unresolved under `issues.md:49`; no test, no application change | Partial |
| FR-7.3 | malformed, incomplete or partial LLM response → failed pass; AR-11 | 1 | `test_stage5_gates.py::test_gate1_not_complete`; `test_stage5_gates.py::test_gate2_malformed_json`; `test_stage5_gates.py::test_gate2_missing_result_type` (rows GT-1, GT-2) | truncated, malformed and missing-type replies give `ai_output_invalid` | Direct |
| FR-7.4 | rate-limit or quota error distinguished from a generic failure; AD-11 | 1, 3 | `test_real_connector.py::test_rc11_generate_failures[429]`; `test_real_connector.py::test_rc11_generate_failures[402]`; `real-errors.test.ts:111` | provider 429 → `ai_rate_limited`, 402 billing → `ai_credits_exhausted`; the frontend headlines «For mange forespørsler» and «KI-kreditten er brukt opp» differ from «KI-tjenesten svarte ikke» | Direct |
| FR-7.5 | too little genuine content reported, not padded; AD-9, AD-10 | 1, 3 | `test_stage5_gates.py::test_gate2_insufficient_content`; `test_stage3_prompt.py::test_insufficient_content_priority`; `real-errors.test.ts:93` | a reply with `status: insufficient_content` stops with that code (422), ignoring other fields; the prompt makes it the priority; the frontend shows «For lite innhold»; detection itself is best-effort by the model (manual, Story 3.5) | Direct |

### AD-11 error codes and contract

Backend: `test_errors.py::test_app_error_reply` (one case per raisable code, 16 cases) asserts the HTTP status, the JSON content type, the CORS header, the exact Norwegian message, the envelope keys, `limit` only for `file_too_large` and an 8-hex `reference_id` only for `internal_error` (`:263`, `_assert_envelope` `:168`). Each row adds the test where the code arises. Frontend: `real-errors.test.ts:93` (file codes) and `:111` (every other code) assert the exact headline, action, detail and group against literal expected texts (`:17-46`). «Generic fallback by design» means the code shows the interim texts `Noe gikk galt` / `Last inn siden på nytt, og prøv igjen.` (`OTHER`, `:19-22`), as AD-11 allows (EC-C1).

| Row | Code (HTTP) | Layer | Backend tests (where it arises) | Frontend | Class |
|---|---|---|---|---|---|
| EC-01 | `unsupported_file_type` (400) | 1, 3 | `test_errors.py::test_app_error_reply[unsupported_file_type]`; `test_stage1_validate.py::test_binary_signatures_are_rejected` | `real-errors.test.ts:93` «Filtypen støttes ikke» | Direct |
| EC-02 | `bad_text_encoding` (400) | 1, 3 | `test_errors.py::test_app_error_reply[bad_text_encoding]`; `test_stage1_validate.py::test_latin1_text_is_bad_encoding` | `real-errors.test.ts:93` «Tekstfilen kan ikke leses» | Direct |
| EC-03 | `unreadable_file` (400) | 1, 3 | `test_errors.py::test_app_error_reply[unreadable_file]`; `test_stage1_validate.py::test_corrupt_or_truncated_pdf_is_unreadable`; `test_stage1_validate.py::test_pdf_needing_a_password_is_unreadable` | `real-errors.test.ts:93` «Filen kan ikke åpnes» | Direct |
| EC-04 | `no_extractable_text` (400) | 1, 3 | `test_errors.py::test_app_error_reply[no_extractable_text]`; `test_stage2_extract.py::test_pdf_without_text_has_no_extractable_text` | `real-errors.test.ts:93` «Fant ingen lesbar tekst» | Direct |
| EC-05 | `invalid_request` (400) | 1, 3 | `test_errors.py::test_app_error_reply[invalid_request]`; `test_errors.py::test_invalid_parameter_type`; `test_errors.py::test_malformed_or_invalid_json_body`; `test_generate.py::test_ur11_form_rules` | `real-errors.test.ts:111` «Forespørselen var ugyldig»; `demo-start.test.tsx:364` | Direct |
| EC-06 | `demo_mode_no_uploads` (403) | 1, 3 | `test_errors.py::test_app_error_reply[demo_mode_no_uploads]`; `test_generate.py::test_ur9_demo_refusal_before_the_lock` | `real-errors.test.ts:111`: generic fallback by design | Direct |
| EC-07 | `demo_not_enabled` (403) | 1, 3 | `test_errors.py::test_app_error_reply[demo_not_enabled]`; `test_demo.py::test_real_mode_refused`; `test_demo_sample_pdf.py::test_r1_real_mode_refused` | `real-errors.test.ts:111`: generic fallback by design; `demo-start.test.tsx:374` | Direct |
| EC-08 | `not_found` (404) | 1, 3 | `test_errors.py::test_unknown_path_is_not_found` (all cases); `test_demo_sample_pdf.py::test_p1_near_miss_paths` | `real-errors.test.ts:111`: generic fallback by design | Direct |
| EC-09 | `method_not_allowed` (405, `Allow`) | 1, 3 | `test_errors.py::test_unsupported_method` (all cases); `test_demo_sample_pdf.py::test_m1_other_methods` | `real-errors.test.ts:111`: generic fallback by design | Direct |
| EC-10 | `generation_in_progress` (409) | 1, 3 | `test_errors.py::test_app_error_reply[generation_in_progress]`; `test_generate.py::test_ur16_one_pass_at_a_time`; `test_pass_runner.py::test_lock_busy` | `real-errors.test.ts:111` «En generering pågår allerede»; `demo-request.test.ts:350` | Direct |
| EC-11 | `file_too_large` (413, `limit`) | 1, 3 | `test_errors.py::test_app_error_reply[file_too_large]`; `test_errors.py::test_app_error_requires_limit_for_file_too_large`; see GT-L1a to GT-L4 | `real-errors.test.ts:67` (all four limits) «Dokumentet er for stort» | Direct |
| EC-12 | `insufficient_content` (422) | 1, 3 | `test_errors.py::test_app_error_reply[insufficient_content]`; `test_stage5_gates.py::test_gate2_insufficient_content` | `real-errors.test.ts:93` «For lite innhold» | Direct |
| EC-13 | `ai_rate_limited` (429) | 1, 3 | `test_errors.py::test_app_error_reply[ai_rate_limited]`; `test_real_connector.py::test_rc11_generate_failures[429]` | `real-errors.test.ts:111` «For mange forespørsler» | Direct |
| EC-14 | `internal_error` (500, `reference_id`) | 1, 3 | `test_errors.py::test_app_error_reply[internal_error]`; `test_errors.py::test_unexpected_errors_are_internal`; `test_errors.py::test_each_internal_error_gets_a_fresh_reference_id` | `real-errors.test.ts:197` «Noe gikk uventet galt» with the reference; `demo-request.test.ts:341` | Direct |
| EC-15 | `ai_unavailable` (502) | 1, 3 | `test_errors.py::test_app_error_reply[ai_unavailable]`; `test_real_connector.py::test_rc8_no_retry_on_fault[read timeout-generate]`; `test_cost_gate.py::test_cg9_counting_failure` | `real-errors.test.ts:111` «KI-tjenesten svarte ikke» | Direct |
| EC-16 | `ai_output_invalid` (502) | 1, 3 | `test_errors.py::test_app_error_reply[ai_output_invalid]`; `test_stage5_gates.py::test_gate1_not_complete`; `test_stage5_gates.py::test_gate3_pdf_item_left_empty_fails` | `real-errors.test.ts:111` «Svaret besto ikke kvalitetskontrollen»; `demo-request.test.ts:359` | Direct |
| EC-17 | `ai_credits_exhausted` (503) | 1, 3 | `test_errors.py::test_app_error_reply[ai_credits_exhausted]`; `test_real_connector.py::test_rc11_generate_failures[402]` | `real-errors.test.ts:111` «KI-kreditten er brukt opp»; `real-errors.test.ts:219` (no number) | Direct |
| EC-18 | `session_call_limit_reached` (503) | 1, 3 | `test_errors.py::test_app_error_reply[session_call_limit_reached]`; `test_cost_gate.py::test_cg2_cap_zero` | `real-errors.test.ts:111` «Grensen for KI-kall er nådd»; `real-errors.test.ts:219` (no number) | Direct |
| EC-C1 | closed list; backend enum, TS union and headlines agree; generic fallback; AR-12 | 1, 3 | `test_errors.py::test_contract_matches_the_decisions_table`; `test_connector_contracts.py::test_error_codes_subset` | `generate-request.test.ts:193` (18 codes); `demo-request.test.ts:425` (every code mapped or fallback); `real-errors.test.ts:215` (unknown code → reload) | Direct |
| EC-C2 | error envelope; `limit` only for `file_too_large`; `reference_id` only for `internal_error`; AR-12 | 1, 3 | `test_errors.py::test_error_response_limit_exactly_for_file_too_large`; `test_errors.py::test_error_response_reference_id_exactly_for_internal_error`; `test_errors.py::test_app_error_refuses_limit_on_other_codes`; `test_pass_runner.py::test_http_mapping` | `demo-request.test.ts:312`; `demo-request.test.ts:326` | Direct |
| EC-C3 | `HEAD`, CORS preflight and framework errors; AR-12 | 1 | `test_errors.py::test_head_gets_headers_only` (both cases); `test_errors.py::test_head_sends_no_body_bytes`; `test_errors.py::test_allowed_preflight_is_unchanged`; `test_errors.py::test_rejected_preflight_is_unchanged`; `test_errors.py::test_framework_400_is_invalid_request` | — | Direct |

### Gates (D1)

| Row | Requirement | Layer | Tests | Assertion basis | Class |
|---|---|---|---|---|---|
| GT-1 | Gate 1 completeness: `stop` must be `complete`; AR-11, AD-10 | 1 | `test_stage5_gates.py::test_gate1_complete_passes`; `test_stage5_gates.py::test_gate1_not_complete`; `test_stage5_gates.py::test_gate1_runs_before_gate2` | any other stop reason is `ai_output_invalid`, before the JSON is parsed | Direct |
| GT-2 | Gate 2 shape: `status` first; full parse; no empty text; AR-11 | 1 | `test_stage5_gates.py::test_gate2_malformed_json`; `test_stage5_gates.py::test_gate2_status_missing_or_invalid`; `test_stage5_gates.py::test_gate2_insufficient_content`; `test_stage5_gates.py::test_gate2_missing_result_type`; `test_stage5_gates.py::test_gate2_wrong_types`; `test_stage5_gates.py::test_gate2_text_rule` | malformed JSON, bad status, missing types or fields, wrong types and empty text fail; `insufficient_content` is read first and wins | Direct |
| GT-3 | Gate 3 rules: ≥ 5 per list; unsupplied pages removed; zero pages fails; plain text has no pages; AR-11 | 1 | `test_stage5_gates.py::test_gate3_counts_boundary`; `test_stage5_gates.py::test_gate3_pdf_filtering`; `test_stage5_gates.py::test_gate3_pdf_skipped_page_is_removed`; `test_stage5_gates.py::test_gate3_pdf_item_left_empty_fails`; `test_stage5_gates.py::test_gate3_pdf_summary_may_be_empty`; `test_stage5_gates.py::test_gate3_plain_text_with_a_page_fails`; `test_stage5_gates.py::test_output_pages_normalised` | 4 items fail and 5 pass; pages outside the supplied set (including skipped page 4) are removed; an item left with no page fails; the summary may be empty; output pages sorted and de-duplicated | Direct |
| GT-D9 | the limit: page-marker validation, not semantic verification; AR-11; `epics.md:164` | 1 | `test_stage5_gates.py::test_gate3_page_marker_limit_unrelated_supplied_page_passes`; `test_stage5_gates.py::test_wording_page_marker_validation` | a key concept about photosynthesis citing supplied page 3 passes (`:428`); the module docstring must say "page-marker validation" and "does not check that the page supports the item" (`:784`) | Direct |
| GT-L1a | byte limit: conservative declared-length check; AR-15; `epics.md:166` | 1 | `test_generate.py::test_ur13_declared_oversized_body_is_413`; `test_generate.py::test_ur6_overhead_boundary` | a declared oversized body is refused with 413 before any read (`reads == 0`); the declared check allows multipart overhead | Direct |
| GT-L1b | byte limit: counted bytes authoritative, exactly 10,485,760 accepted; AR-15 | 1 | `test_generate.py::test_ur4_exact_limit`; `test_generate.py::test_ur5_one_byte_more`; `test_generate.py::test_ur7_far_above` | a file of exactly `MAX` bytes reaches the pass byte for byte; one byte more is `file_too_large` (`bytes`) | Direct |
| GT-L2 | 80 PDF pages (total count); AR-15 | 1 | `test_stage1_validate.py::test_page_limit_is_inclusive`; `test_stage1_validate.py::test_more_pages_than_the_limit_is_too_large`; `test_stage1_validate.py::test_page_limit_comes_from_the_caller` | at the limit accepted, one over is `file_too_large` (`pages`); the limit comes from settings | Direct |
| GT-L3 | 200,000 characters before markers; AR-15 | 1 | `test_stage2_extract.py::test_pdf_at_the_limit_is_accepted`; `test_stage2_extract.py::test_pdf_one_over_the_limit_is_too_large`; `test_stage2_extract.py::test_text_one_over_the_limit_is_too_large`; `test_stage2_extract.py::test_limit_is_counted_before_markers_and_trimming` | boundary for PDF and text; counted before markers, trimming and neutralising | Direct |
| GT-L4 | 60,000 input tokens with margin (cost gate); AR-15, AR-16 | 1 | `test_cost_gate.py::test_cg5_cg6_token_boundaries` (all cases) | 59,000 passes, 59,001 is refused with `file_too_large` (`tokens`) at the default margin; custom ceilings and margins at their boundaries | Direct |
| GT-L5 | the fixed order of the limits; AR-15 | 1 | `test_generate.py::test_d2_order_of_refusals`; `test_stage2_extract.py::test_no_extractable_text_comes_before_the_character_limit`; `test_cost_gate.py::test_cg1_order`; `test_cost_gate.py::test_cg8_earlier_refusals` | api checks (origin, length, type) in order; `no_extractable_text` before the character limit; the token count only after stages 1–3; earlier refusals never count | Direct |
| GT-C1 | call-cap check first; AR-16, AD-15 | 1 | `test_cost_gate.py::test_cg7_the_cap_comes_first`; `test_cost_gate.py::test_cg2_cap_zero`; `test_cost_gate.py::test_cg3_exact_and_exhausted_cap` | at the cap the pass is refused with `session_call_limit_reached` before any count (`counts=0`) | Direct |
| GT-C2 | free token count plus margin against the ceiling; AR-16 | 1 | `test_cost_gate.py::test_cg5_cg6_token_boundaries`; `test_cost_gate.py::test_cg11_counted_immediately_before_generate` | see GT-L4; the counted request is the generated one, with nothing in between | Direct |
| GT-C3 | counting failure → `ai_unavailable`, no paid call; AR-16 | 1 | `test_cost_gate.py::test_cg9_counting_failure`; `test_cost_gate.py::test_cg10_malformed_count` | a raising or malformed count gives `ai_unavailable`, one count and no paid call | Direct |
| GT-C4 | zero automatic retries (`max_retries=0`); AR-16 | 1 | `test_real_connector.py::test_rc8_no_retry_on_status`; `test_real_connector.py::test_rc8_no_retry_on_fault` | after an error status or a fault, exactly one request reached the server. *W* `issues.md:121` (proxy isolation of the connector tests) | Direct |
| GT-C5 | AI timeout 90 s → `ai_unavailable`; AR-16 | 1 | `test_real_connector.py::test_rc19_default_timeouts`; `test_real_connector.py::test_rc19_timeouts`; `test_real_connector.py::test_rc8_no_retry_on_fault[read timeout-generate]` | default read timeouts 20 s (count) and 90 s (generate); configured timeouts reach the transport; a read timeout is `ai_unavailable` | Direct |
| GT-C6 | output capped by `max_tokens` (16,000); AR-16 | 1 | `test_config.py::test_defaults`; `test_real_connector.py::test_rc6_generate_request` | the default `ai_max_tokens` is 16000 (`test_config.py:37`); the generate payload carries `max_tokens: 16000` (`test_real_connector.py:397`) | Direct |

### Norwegian characters, fixture contracts, sample-PDF route, frontend focus set

| Row | Requirement | Layer | Tests | Assertion basis | Class |
|---|---|---|---|---|---|
| NO-1 | æ, ø, å survive PDF extraction; AR-21, C-3, FR-1.6 | 1 | `test_stage2_extract.py::test_norwegian_characters_in_pdf_are_preserved` | the extracted text of a PDF with «Lagerstyring æøå ÆØÅ» equals the expected marked text exactly (`:175`) | Direct |
| NO-2 | æ, ø, å survive UTF-8 text; AR-21, FR-1.6 | 1 | `test_stage1_validate.py::test_valid_utf8_text_keeps_norwegian_characters`; `test_stage2_extract.py::test_norwegian_characters_in_text_are_preserved` | stage 1 decodes and stage 2 keeps the characters unchanged | Direct |
| NO-3 | the sample PDF's Norwegian characters; C-3 | 1 | `test_sample_pdf.py::test_sample_norwegian_characters`; `test_sample_pdf.py::test_sample_no_mis_decoding` | the extracted sample contains the source's æ, ø, å and no mis-decoded sequences | Direct |
| FX-1 | `samples/demo-ai-output.json` (backend contract); AR-13, AD-12 | 2 | `test_demo.py::test_fixture_shape`; `test_demo.py::test_fixture_pages`; `test_demo.py::test_no_silent_removal_end_to_end`; `test_demo.py::test_provenance` | the fixture parses into the AD-9 model, cites only the sample's supplied pages, passes stage 5 with nothing removed, and its hash is in `PROVENANCE.md`. *W* `issues.md:123` (R428-03: `test_st15_a4_negative` asserts some A4 error, not the named one) | Direct |
| FX-2 | `samples/demo-response.json` (backend, regenerated and asserted); AR-13 | 2 | `test_demo.py::test_response_fixture`; `test_demo.py::test_render_is_deterministic`; `test_demo.py::test_response_fixture_shape` | the in-memory rendering equals the committed envelope and the live `POST /api/demo` reply (Story 3.3) | Direct |
| FX-3 | `samples/demo-response.json` (frontend, runtime shape check); AR-13 | 2 | `generation.test.ts:35`; `demo-request.test.ts:210` | `isGenerationResponse` accepts the recorded reply; the demo classifier returns it unchanged as success | Direct |
| FX-4 | `frontend/__tests__/status-response.json`; AR-13 | 2 | `test_demo.py::test_status_fixture`; `status-fixture.test.ts:12`; `status-fixture.test.ts:16` | the backend writes and asserts the status fixture; the frontend's `validStatus()` equals it and `isStatusResponse` accepts it | Direct |
| SP-1 | identical bytes as `application/pdf`; AR-14, AD-13 | 1 | `test_demo_sample_pdf.py::test_s1_demo_success`; `test_demo_sample_pdf.py::test_s2_same_bytes_as_demo_pass` | 200, `application/pdf`, `inline`, bytes equal to the file and to the bytes the demo pass processes | Direct |
| SP-2 | 403 `demo_not_enabled` in real mode | 1 | `test_demo_sample_pdf.py::test_r1_real_mode_refused`; `test_demo_sample_pdf.py::test_r2_real_mode_reads_nothing` | real mode refuses with the envelope and reads no file | Direct |
| SP-3 | missing file → `internal_error` | 1 | `test_demo_sample_pdf.py::test_f1_f2_sample_fault` | a missing file or a directory in its place gives 500 `internal_error` | Direct |
| SP-4 | query ignored; no other file | 1 | `test_demo_sample_pdf.py::test_q1_query_ignored`; `test_demo_sample_pdf.py::test_route_declares_no_request_inputs`; `test_demo_sample_pdf.py::test_p1_near_miss_paths` | a query changes nothing; the route has no inputs; near-miss paths to other sample files are 404 | Direct |
| SP-5 | other paths 404 `not_found` | 1 | `test_demo_sample_pdf.py::test_p1_near_miss_paths` (all cases); `test_demo_sample_pdf.py::test_p2_unnormalised_paths_raw_asgi` | every near-miss and unnormalised path is 404 `not_found` | Direct |
| SP-6 | other methods, including `HEAD`, 405 with `Allow: GET` | 1 | `test_demo_sample_pdf.py::test_m1_other_methods` (all cases); `test_demo_sample_pdf.py::test_m2_head_headers_only` (both cases) | POST, PUT, PATCH, DELETE and `HEAD` get 405 `method_not_allowed` with `Allow: GET`; `HEAD` without a body | Direct |
| UI-1 | demo banner; AR-25, UX-DR-9 | 3 | `demo-start.test.tsx:680`; `demo-start.test.tsx:974` | exact banner text, decorative icon, `role="note"`, first child of `main`; absent in real mode | Direct |
| UI-2 | skipped-pages notice; AR-25, UX-DR-11 | 3 | `skipped-pages.test.ts:12`; `skipped-pages.test.ts:37`; `skipped-pages.test.ts:16`; `skipped-pages.test.ts:22`; `results-shell.test.tsx:130`; `result-tabs.test.tsx:154` | no notice for no pages; exact singular, two-item and list wording; placed between the Verification Notice and the tabs as one plain text node | Direct |
| UI-3 | error headlines; UX-DR-32 | 3 | `real-errors.test.ts:93`; `real-errors.test.ts:111`; `service-errors.test.tsx:236`; `demo-request.test.ts:425` | see EC-01 to EC-18 and EC-C1: one `h2` headline per code, exact texts, focus on the headline | Direct |
| UI-4 | plain-text rendering; UX-DR-23, UX-DR-24 | 3 | `summary-css.test.ts:142`; `key-concepts.test.tsx:189`; `key-concepts.test.tsx:212`; `service-errors.test.tsx:469`; `demo-start.test.tsx:888` | summary text keeps line breaks (`white-space: pre-line`); HTML-like text is rendered literally and line breaks kept; backend messages are exact text, never HTML | Direct |

### Notes not tied to a requirement row

`issues.md` lines 45 and 48 (error pickling; the hidden exception context) concern error handling internals that no AC2 row requires; they stay open and are not cited (spec SR7).

### Final local verification (Checkpoint 449, 12 December 2026)

One fresh local cycle on the final Story 3.4 test baseline (branch at `a93fb03` plus the FR-4.5 test), Windows 11, run without a key (spec SR4, SR5):

- **Keyless execution:** the presence-only check (`if [ -n "${ANTHROPIC_API_KEY+x}" ]; then echo set; else echo unset; fi`, likewise `AI_MODE`) reported `unset` for both in the shell and inside the child environment; the backend suite ran under `env -u ANTHROPIC_API_KEY -u AI_MODE`. No credential value was read or shown. Further isolation by construction: the autouse fixtures in `backend/tests/conftest.py` (`_main_never_imported`, `_isolate_settings`, which removes every settings and `ANTHROPIC_*` variable and points the env file to an absent file, and `live_network_refusals`, which refuses every real HTTP transport call); the CI workflow uses no secret; the frontend reads only `NEXT_PUBLIC_API_BASE_URL`.
- **Backend** (`uv run --no-sync pytest`, Python 3.13.7, pytest 9.1.1): 2,253 collected, 2,249 passed, 4 skipped, 0 failed. The skips are the known Windows symbolic-link skips from `test_record_fixture.py:1374`: `test_t37_recordings_folder_symlink`, `test_t37_samples_folder_linked[symlink]`, `test_t37_candidate_symlink`, `test_t37_fixture_symlink`.
- **Frontend** (`vitest run`, Vitest 5.0.5): 41 files, 1,441 tests passed, 0 failed, 0 skipped or todo. The production build is checked in CI, not locally.
- **New FR-4.5 test:** `test_stage3_prompt.py::test_pdf_page_rules_are_the_same_in_both_output_languages` passed.
- **Passing status of the table (SR2):** a script outside the repository matched every citation in this table against the two reports: 218 backend citations (814 result cases, counting every case of a test cited without a case) and 78 frontend citations (576 result cases, `each` templates expanded): all present and passed; no cited test was skipped; 0 problems.

### Verification status (Checkpoint 450, 12 December 2026)

- **Completed locally:** the table (AC2: 91 rows, every `epics.md` ID group); the G-GAP decisions (AC3); one fresh keyless local cycle with every cited test passed (backend 2,249 passed and 4 known Windows skips of 2,253; frontend 1,441 of 1,441; 218 backend and 78 frontend citations, 296 in all).
- **Completed in CI and merged (Checkpoints 452–454):** the pull-request CI run passed (backend, frontend and the production build) and PR #68 is merged into `main`; AC1 is met. See below.
- **Partial (3), each with a G-GAP decision:** FR-2.6 (unresolved, `issues.md:57`), FR-4.5 (Results-language part tested; Document-language part unresolved, `issues.md:124`), FR-7.2 (unresolved, `issues.md:49`).
- **Manual by design (5):** FR-2.4, FR-3.2, FR-3.4, FR-3.5, FR-3.6: the prompt instruction is tested automatically; the quality of real model output is the manual real-AI check (Story 3.5), not automated evidence.
- **Test-quality weaknesses kept open (D4):** `issues.md` lines 55, 84, 85, 121 and 123; none is a coverage gap.

### Pull-request CI and merge (Checkpoint 454, 12 December 2026)

- **Pull request:** [PR #68](https://github.com/IBE160-2026/G42-eide/pull/68), head `d8d4dab`, base `77b459e`; two commits (`a93fb03`, Story 3.3 closeout; `d8d4dab`, Story 3.4); merged with a normal merge commit `d6d450d` (parents `77b459e` and `d8d4dab`) at 2026-12-11 23:43:58 UTC; the merge tree equals the head tree.
- **CI run:** [48899646548](https://github.com/IBE160-2026/G42-eide/actions/runs/48899646548) (`pull_request`, head `d8d4dab`, checked out as the test merge `5245ab6` of `d8d4dab` into `77b459e`; ubuntu-26.04; no secret or key).
  - [Backend (pytest)](https://github.com/IBE160-2026/G42-eide/actions/runs/48899646548/job/150387080860): Python 3.13.7, pytest 9.1.1: 2,253 collected, 2,251 passed, 2 skipped, 0 failed.
  - [Frontend (Vitest)](https://github.com/IBE160-2026/G42-eide/actions/runs/48899646548/job/150387080191): 41 files, 1,441 passed, 0 failed; `npm run build` (Next.js 16.4.6) compiled successfully, the TypeScript check finished without errors, and the static pages were generated.
- **Linux skips:** CI does not print skip reasons (no `-rs`). The two skips are identified from their positions in the `test_record_fixture.py` progress output and the established platform evidence: the Windows-only junction tests (`test_record_fixture.py:1386` and the `junction` case at `:1437`, both `skipif(sys.platform != "win32")`), as in earlier CI runs. The four local Windows skips (symbolic links) do not occur on Linux.
- **Outstanding security assessment (Story 3.7):** `npm ci` in the frontend job reported 8 npm audit findings (7 moderate, 1 critical). A green CI run does not resolve or assess them. They are listed as open in `issues.md` for Story 3.7; Story 3.4 changed no dependency and did not run `npm audit fix`.

## Story 3.5: final real-mode quality session, 12 December 2026

- **Runs:** three approved paid generations through the app (R1 English PDF → Norsk, R2 Norwegian PDF → Norsk, R3 the sample PDF in Detaljert), one attempt each, no retry; calculated USD 0.004537.
- **Results:**
  - citation ratings, language and terminology checks and the Standard-versus-Detaljert observation (G-C7: PARTLY, limited) are in [citation-quality.md](citation-quality.md);
  - the cost rows and the Console reconciliation (5 and 8 December: token totals match; 12 December pending for Story 3.7) are in [cost-log.md](cost-log.md).
- **Manual judgement only:** every rating and judgement is the developer's own (NFR-6), and the rows FR-2.4, FR-3.2, FR-3.4, FR-3.5 and FR-3.6 above remain manual by design.
- **Excerpt rule:** the epic cites AR-19 for the excerpt rule in Story 3.5; the applicable rule is AR-20 (excerpts only from documents that may be committed). The planning documents are not changed.

- **Pull request, CI and merge (Checkpoint 470):**
  - PR #69; CI run 48943908498 passed: backend 2,251 passed and 2 skipped, frontend 1,441 passed, build succeeded.
  - Merged as `c8c6f9c` on 2026-12-12; the merged tree equals the head tree.
  - Story 3.5 is done, with A1 qualified, A2 partly met and G-C7 PARTLY. The 12 December Console reconciliation, the billing deductions and the `not_found` entry are carried to Story 3.7.

## Final UI and accessibility verification (Story 3.6), 12 December 2026

**Result:** B1 (every state, both modes) **met**; B2 (T-1, T-2, T-3) **partly met**, because T-3 rests on earlier evidence and the English-voice finding F1 (RA14) is still **unresolved**; no application change. The app is designed and tested against WCAG 2.2 AA, as a design and testing target; this is not a compliance claim, and automated checks and Lighthouse results are not one either. Requirements: [Story 3.6 spec](../../_bmad-output/implementation-artifacts/spec-3-6-final-manual-ui-and-accessibility-verification.md).

### Evidence sources

- **Evidence tags:**
  - **[D]**: done by the developer.
  - **[S]**: the developer's screenshots (not seen by Claude Code).
  - **[A]**: automated checks by Claude Code in headless Chrome 159.0.8154.58. They are emulation and DOM measurements, not human accessibility verification.
  - **R**: earlier evidence reused because the code it covers is unchanged.
- **Code base:** since `618bdc7` (2 December), the frontend outside the tests changed only in the dev script, so Story 2.11 category B (3 December) and Story 3.3 (11 December) ran on today's interface. The demo-specific components are also unchanged since Story 1.21 (`9983dfd`). The demo fixture changed in Story 3.2, which is why the demo results were rechecked.
- **Build:** the production build (`npm run build`, then `next start -H localhost`), API base `http://127.0.0.1:8000`.
- **Modes:**
  - **Demo:** the real backend in demo mode, with no key.
  - **Real:** a synthetic local stub on `127.0.0.1:8000`, with synthetic results and no key or AI service. This is **simulated real mode**, not evidence of provider-backed behaviour; that is covered by Story 2.11 category C and Story 3.5.
- **Requests:** every automated run requested only `localhost:3000` and `127.0.0.1:8000`.

### B1: manual UI checklist, both modes

| State | Demo | Real (simulated) |
|---|---|---|
| S0 `Starter …`, no controls | [A] | [A] |
| S0x headline focused; `Prøv igjen` → S1 with focus on `Vis eksempel` / `Last opp` | [A] (backend blocked in the browser, DV4) | [A] |
| S1 | R (RA16, RA13); [A] reflow and targets | R (RA16, RA13); [A] |
| S2 file ready and pre-check | not applicable (no upload) | R (RA14); [A] `ugyldig.png`: `Generer` aria-disabled, no request |
| S3 loading | R (RA12, MB4, MB6) | R (RA12, RA13) |
| S4, four tabs | R (Story 3.3 M5–M8, new fixture); [A] layout; [D, S] Lighthouse | R (RA12, RA13, RA16); [A] layout and `lang` |
| S5 | [A] `Mistet kontakten med serveren` focused, `Vis eksempel` available, retry → results (DV4); other groups not applicable in demo | [A] all six groups: headline focused; `Generer` available only for Temporary (with retry → results, and with a reference); aria-disabled for Invalid file, Too big, Too little content, Hard stop and Reload required, where Click, `Enter` and `Space` sent no request |
| `Ny fil`, leave warning | not applicable (none in demo) | R (RA12, RA15) |
| `Tilbake til start` | R (RA12, Story 3.3 M10); [A] Enter → focus on `Vis eksempel` | not applicable |
| Network-off demo (AR-21) | R (Story 3.3 AC3) | not applicable |

### B2: T-1, T-2, T-3

| Test | Result |
|---|---|
| T-1 keyboard | R (RA12: tabs, dialog, flashcards, toggles, error and retry; MB4). [A]: focus kept after `Vis eksempel` and `Tilbake til start` by Enter |
| T-1 double click | [A] exactly one request for `Vis eksempel` and for `Generer` (waiting file) at 320, 768 and 1280 CSS px. **F36-01:** after a mouse double click, focus ends on `<body>` in both modes at all three widths; non-blocking limitation, no fix (`issues.md:109`) |
| T-1 reflow, text spacing, zoom | [A] no horizontal overflow at 320, 375, 768 and 1280 CSS px, with WCAG 1.4.12 text spacing at 320 and 768, and with a 200% zoom emulation (640 CSS px at 2×), on S1 and all four S4 tabs in both modes, answers revealed. **DV3:** real browser zoom at 200% was not repeated; substitute evidence is the emulation plus the earlier real-zoom checks (to 28 November, earlier code). Clipping rests on the overflow measurements and RA12's visual check on today's code |
| T-1 target sizes | [A] controls at least 44 px tall, links at least 24 px, except **F36-02**: the external-AI notice link (`Les mer om hvordan Anthropic behandler data`) is about 20 px tall on one line. It sits inside a sentence, so WCAG 2.5.8's inline exception applies; it differs from the project's own 24 px target (UX-DR-38). Accepted, no change |
| T-2 Lighthouse | [D, S] production build, demo S4, snapshot, accessibility, desktop: Sammendrag 25/25, Nøkkelbegreper 27/27, Flashkort 25/25 (answer revealed), Quiz 27/27 (first answer revealed); 0 failed. Real-mode states R (RA13, 12 reports, 0 failed, development server) |
| T-3 screen reader | R only: RA14 (Narrator with Edge, current code, all items except the English voice) and MB7 (Narrator with Chrome, demo). **No Narrator testing in Story 3.6** (developer decision). **DV1:** the demo T-3 items were not re-heard with the new fixture. **DV2:** the panel-heading check (`issues.md:86`) was not performed |
| T-3 English voice (F1, RA14) | **Unresolved.** An English (United Kingdom) Narrator voice was attempted, but it did not appear among the installed voices. [A] the page is `lang="nb"`, and 23 generated elements are `lang="en"` for English results. This shows the markup only, not voice switching. The missing OneCore English voice remains an unverified hypothesis |

### Limitations

- Firefox and NVDA are not installed (F4).
- Safari or Firefox on macOS were not tested (MB10, approved exception).
- One Windows machine, Chrome and Edge only.
- Real-mode Lighthouse results are from the development server.
- Real mode was simulated.
- Mid-word breaks at 320 CSS px (CF-1, G2-D5-01) and the missing favicon (F3) stay non-blocking observations.

### Decisions

- **G-REV (developer):** F36-01 accepted as a non-blocking limitation; F36-02 accepted under the inline exception; DV3 and DV4 accepted as substitute evidence.
- **Earlier:** DV1 and DV2 accepted when the developer decided to skip the remaining Narrator testing.
- **No fixes:** none was made or proposed (D7).

- **Pull request, CI and merge (Story 3.6 closeout):** PR #70; CI run 48951395106 passed (backend 2,251 passed and 2 skipped; frontend 1,441 passed; build succeeded); merged as `a600e53` on 2026-12-12, with the merged tree equal to the head tree. Story 3.6 is done, with B1 met, B2 partly met and F1/RA14 unresolved.

## Final privacy, security and spending-safeguard verification (Story 3.7), 12 December 2026

**Result:**
- **C1 (privacy and secrets): met.**
- **C2 (free spending checks): met.** The low-token-ceiling refusal is verified by automated tests only (accepted limitation).
- **C3 (wording and outer limits): met.**
- **Scope:** no application change, no key, no provider request. The only change is the lockfile update (issue 125).
- The safeguards are **spending safeguards, not budget guarantees**; the Console spend limits and prepaid credit with automatic top-up off are the outer limits. Requirements: [Story 3.7 spec](../../_bmad-output/implementation-artifacts/spec-3-7-final-privacy-security-and-spending-safeguard-verification.md).

### Evidence

| Check | Result | Basis |
|---|---|---|
| `backend/.env`, `frontend/.env.local` ignored; only `.env.example` files ever tracked | met | [A] `git check-ignore`, `git log --all` |
| No key pattern in any commit or in the built frontend; `NEXT_PUBLIC_API_BASE_URL` is the only public variable | met | [A] full-history and `frontend/.next` search (0 hits) |
| Logs hold no document text, AI output or key | met | [A] keyless run; R: `test_cg18_gate_and_counter_never_log_or_keep`, `test_key_never_shown_when_printed_or_logged`, the Story 2.11 RA10 run |
| No upload or result files remain | met | [A] keyless run (empty temp folder, unchanged copy); R: `test_ur14_no_temp_file` |
| External-AI notice in real mode; plain-text rendering | met | R: Story 2.4 tests, Story 2.11 RA16, the Story 3.6 probe; Story 3.4 traceability |
| Call cap 0 → `session_call_limit_reached`, no paid call | met | [A] keyless run (PDF and TXT, no `stage=ai` line); R: `test_cg2_cap_zero`, `test_cg7_the_cap_comes_first` |
| Low token ceiling → `file_too_large`, `limit: "tokens"` | met by automated tests only | R: `test_cg5_cg6_token_boundaries`, `test_cg1_order`; not observed live (needs a key) |
| Oversize, unsupported and no-text files refused before any AI call | met | [A] keyless run; R: `test_cg8_earlier_refusals` |
| No automatic retry | met | [A] `max_retries=0`; R: `test_rc8_no_retry_on_status`, `test_rc8_no_retry_on_fault`, the Story 3.5 log lines |
| Console controls and session-day reconciliation | met within the Console's precision | [S] D4; [cost-log.md](cost-log.md) |
| Key revocation | met | [S] `API-nøkler: 0` (Story 3.5 G-CLOSE); [D] `.env` back to demo |

### Keyless real-backend run (D2)

- **Setup:**
  - a scratch copy of the backend without `.env`;
  - `AI_MODE=real` with a dummy non-key value and `AI_CALL_CAP=0`;
  - the README Uvicorn command on `127.0.0.1:8000` only, with a dedicated temp folder.
- **Outbound block:** independently of the cap, a harness audit hook refused and recorded every non-loopback DNS lookup and connection. It was self-tested against the provider host and confirmed loaded in the server process.
- **Synthetic requests:**
  - marker PDF and TXT → 503 `session_call_limit_reached`;
  - a PNG renamed `.pdf`, and a `.png` file → 400 `unsupported_file_type`;
  - a text-free PDF → 400 `no_extractable_text`;
  - 10,485,760 bytes → 413 `characters`; one byte more → 413 `bytes`;
  - a declared 60 MB body → early 413;
  - an unknown address → 404 `not_found`.
- **Log:** 9 `stage=api` lines and the start lines only.
  - No `stage=ai` line.
  - No marker text, dummy value, `sk-ant` pattern, or pypdf or python-multipart record.
- **No outbound attempt** was recorded.
- **Files:** the temp folder stayed empty, the copy and the repository status were unchanged, and the copy was deleted.
- **Result:** 30 of 30 checks.
- **First attempt:** 20 of 30, from harness faults only: the wrong JSON field name, a path compared with a trailing newline, and the venv launcher's PID checked instead of the server's. The same statuses and log lines were seen, with no outbound attempt. Corrected and rerun once.

### npm audit (issue 125)

- **Before:**
  - 1 critical: `cross-spawn` 7.0.6 via `eslint`, three advisories including Windows command or argument injection;
  - 7 moderate: `minimatch` 10.2.6 via the `typescript-eslint` chain from `eslint-config-next`;
  - all transitive and development-only, with no exposure in the built or running app.
- **Fix:** approved lockfile-only `npm audit fix`, without `--force`. 16 development entries changed, including:
  - `cross-spawn` 7.1.2;
  - `minimatch` 11.0.12;
  - `typescript-eslint` 8.75.0.
- **Unchanged:**
  - `package.json` (byte-identical);
  - the 55 production lockfile entries and the `npm ls --omit=dev` tree.
- **After:** `npm audit` 0 findings. Lint passed before and after, with no pre-existing failures. 41 test files with 1,441 tests passed, and the production build succeeded.

### Limitations (accepted by the developer, D3)

- The low-token-ceiling refusal and the empty-balance answer (`ai_credits_exhausted`) were **not observed live**; they rest on automated tests.
- The logging limit (issue 90) holds for the README command. If a root logging handler were ever configured, pypdf and python-multipart records could reach it.
- **No Python dependency audit was performed;** no audit tool is installed.
- Billing is reconciled to the Console's displayed precision only. Exact unrounded deductions and per-request billing are not reconciled.
- The trigger of the Story 3.5 `not_found` entry is unknown. The code shows it was not a provider request.

- **Pull request, CI and merge (Story 3.7 closeout):** PR #71; CI run 48955352932 passed (`npm ci` on the updated lockfile: 430 packages, 0 vulnerabilities; frontend 1,441 passed; build succeeded; backend 2,251 passed and 2 skipped); merged as `a2e4ec4` on 2026-12-12, with the merged tree equal to the head tree. Story 3.7 is done, with C1 and C3 met, C2 met (token ceiling by automated tests only) and the D3 limitations accepted.

## Evidence index (Story 3.9), 12 December 2026

The evidence index for assessment is a separate file, [`docs/EVIDENCE-INDEX.md`](../EVIDENCE-INDEX.md) (developer decision D2, Story 3.9). It links each theme (development process, use of AI and saved prompts, technical decisions, testing and quality, challenges and learning) and SM-1 to SM-3 to the evidence in this file and elsewhere. Requirements: [Story 3.9 spec](../../_bmad-output/implementation-artifacts/spec-3-9-evidence-index-and-reflection-report-preparation.md).

## Final submission check (Story 3.10), 12 December 2026

Spec: `_bmad-output/implementation-artifacts/spec-3-10-final-submission-check-u-1-repository-push-and-lecturer-acce.md`. Nothing in the application changed. No server was started and no paid call was made.

### U-1 final gate (S1)

Passed on 2026-12-12 on the developer's confirmation (D1); recorded in `samples/PROVENANCE.md` ("Final check (Story 3.10, 2026-12-12)") and in `issues.md` (U-1, closed).

### Repository hygiene (S2)

Scan of the tracked files (`git ls-files`, `git grep`) on 2026-12-12:
- env files: only `backend/.env.example` and `frontend/.env.example`;
- PDFs: only `samples/innkjop-og-lager.pdf`, the developer's approved sample with provenance;
- no transcript files (`.jsonl`) and no Anthropic key pattern (`sk-ant-…`);
- `.gitignore` excludes the private BMAD configuration and `.claude/settings.local.json`.

**Tool folders (D2):**
- `_bmad/` and the `.claude/skills/bmad-*` folders are not committed.
- The tracked `.claude/skills/sesjonslogg/` skill stays.
- The prompt evidence already in the repository is preserved, as indexed in [`docs/EVIDENCE-INDEX.md`](../EVIDENCE-INDEX.md).
- Private transcripts are never committed. Selected, redacted prompt excerpts are handled separately with Del 2.
- This decision does not claim that the course's prompt-submission requirements are fully resolved.

### CI on `main` (issue 88)

`.github/workflows/ci.yml` now also runs on pushes to `main` (`push: branches: [main]`); the jobs are unchanged (D3). The hash of the final substantive `main` commit and its push-run CI link are recorded in the Story 3.10 closeout.

### Access (S4, amended by D4)

**Public access check (2026-12-12):**
- `https://github.com/IBE160-2026/G42-eide` returned HTTP 200 without signing in.
- The unauthenticated GitHub API reports `visibility: public`, `private: false`.

**Supporting evidence:**
- the repository is in the course organisation `IBE160-2026`;
- three collaborators: two admin accounts and one write account;
- the lecturer's six earlier commits to this repository.

**Limits:**
- This record does not claim that the lecturer has personally verified current access.
- Secret-scanning settings are not visible to a non-admin account and are not a submission blocker.
- No permission or visibility change was made.

### Reflection report (S5)

- **Confirmed (developer-reported):** 3000–5000 words; saved prompts and development steps requested.
- **Unknown:** language, file format, deadline and submission channel.
- There is no evidence that Del 2 is submitted through the repository, so it is not checked on GitHub. Del 2 is prepared separately with ChatGPT. U-2 stays open in `issues.md`.

### Developer Checklist, D-12 and open issues (S6)

| Item | Status |
|---|---|
| Anthropic Console: workspace, spend limit, prepaid credit, auto-reload off | done (Story 3.7 Console check) |
| GitHub secret scanning | not confirmed: not visible without admin rights; not a blocker (D4) |
| Source and permission logged before each real-AI session | done (Stories 3.2 and 3.5) |
| Manual real-AI sessions: citation table and cost log, one Norwegian document in both output languages | done (Story 3.5) |
| Approved real run for the final fixture | done (Story 3.2, `samples/PROVENANCE.md`) |
| Manual UI checklist in both modes, network-off demo check, T-1 to T-3 | done (Story 3.6) |
| Sample PDF authorship and U-1 | done (Story 3.2; final check above) |
| Reflection report instructions (U-2) | open: format, deadline and channel unknown (S5) |
| Final fixture replaced the temporary one; README checked against AR-23 | done (Story 3.2; pinned by `test_readme_real_mode.py` and `test_demo.py`) |
| Session log per work session | done (`.logs/amma-kwaasi-eide/`) |
| Later decisions: tool folders | done (D2) |
| Later decisions: uv update | open: not done; uv stays at 0.8.15, as pinned in CI. Not a blocker |
| D-12 limit values and call cap | observations recorded (RA23): no limit reached; no change proposed or made |

**Open issues:** the items that remain open in `issues.md` stay open, each with its recorded reason. They are documented limitations or future work, not submission blockers. None was force-closed.

**Future work (MVP exclusions):**
- D-14, a Gemini paid-tier connector;
- D-15, the Phase 2 interactive quiz with scoring;
- the PRD §6.2 exclusions (multiple uploads or a document library, chunking, structured tables and figures, saving or exporting flashcards, accounts and sharing, finer-grained citations, deployment).

**NFR-2 holds:** the app has no accounts, login or saved history. There is no authentication code in `backend/app`, and no browser storage or cookie use in the tracked frontend files outside `frontend/__tests__/` (`git grep`, 2026-12-12).

### Final `main` commit and CI (Story 3.10 closeout)

- **PR #74** (Story 3.10, head `2857287`): merged as `cf6eb6d4c4616e1b125692fe08d4f5aead77b751` on 2026-12-12. This is the final substantive `main` commit; its tree equals the PR head tree.
- **PR CI:** run 48989132242 passed.
- **Push CI on `main`:** run [48989536099](https://github.com/IBE160-2026/G42-eide/actions/runs/48989536099) on `cf6eb6d` passed. It is the first push-triggered run, so issue 88 is resolved.
  - Backend job 150680643983: 2,251 passed, 2 skipped.
  - Frontend job 150680644282: `npm ci` found 0 vulnerabilities, 1,441 tests passed, and the production build succeeded.
- **Records-only closeout PR:** this record arrives in that PR. Its merge commit becomes the last commit on `main` and differs from `cf6eb6d` only in records. It has its own push CI run on GitHub Actions, which cannot be recorded inside the commit itself.
- **Project status:** all stories in Epics 1 to 3 are done, and Epic 3 is done. The optional Epic 3 retrospective was skipped by decision. The open items in `issues.md` remain open with their recorded reasons, as documented limitations or future work. Del 2 (the reflection report) is prepared and submitted separately by the developer.
