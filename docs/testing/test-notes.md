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
