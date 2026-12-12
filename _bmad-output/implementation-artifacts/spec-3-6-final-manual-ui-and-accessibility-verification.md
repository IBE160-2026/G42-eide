---
title: 'Story 3.6: Final manual UI and accessibility verification'
type: 'verification'
created: '2026-12-12'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/EXPERIENCE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-11-real-mode-setup-guide-and-real-mode-acceptance.md'
  - '{project-root}/docs/testing/test-notes.md'
  - '{project-root}/.logs/amma-kwaasi-eide/issues.md'
---

<!-- Frozen at Checkpoint 473 (G0). The frozen block runs from "## Intent" up to, not including, the line "<!-- End of the proposed frozen block. -->"; SHA-256 1ccc7cad17c01ca68942c5d347e24b2e9a0b49f8ff0211cfce9ca1d422608eaf (LF-normalised lines joined with LF). Records go after the end marker. -->

> **Status:** revision 2 (Checkpoint 472, 2026-12-12), with the review findings R472-01 to R472-11 applied; approved and frozen at G0, Checkpoint 473. Decisions D1–D7 as recorded below. Base: branch `story/3-6-final-manual-ui-and-accessibility-verification` at `85920c2` (Story 3.5 closeout, documentation only, not pushed) on `main` `c8c6f9c`.

## Intent

**Problem:** Story 3.6 needs the final manual UI and accessibility evidence (AR-21 layer 5, UX-DR-35 to UX-DR-39) for both modes. Most of it exists from Story 2.11 category B (3 December 2026) and Story 3.3 (11 December 2026) on code that is still current. Four things are open:
- the English screen-reader voice (F1, RA14 not passed);
- the binding final zoom and reflow check (`issues.md:25`);
- where focus goes after a double click on `Generer` (`issues.md:109`);
- the demo results' layout and Lighthouse checks with the new demo fixture (Story 3.2).

**Approach:** reuse the evidence whose implementation and verification conditions are unchanged, and run one manual session for the remaining checks only, on the production build:
- demo mode on the real backend;
- real mode on a synthetic API stub, with no AI service and no paid call.

Claude Code adds automated headless probes [A] for the measurable items. Findings are recorded and listed; no fix is made in this story unless the developer separately decides that a finding blocks submission.

## Acceptance criteria (authoritative: `epics.md` Story 3.6)

- **B1:** in both modes, the manual UI checklist checks every state: S0, S0x, S1, S2, S3, S4, every S5 group, `Ny fil`, `Tilbake til start` and the leave warning (AR-21 layer 5).
- **B2:** on the final build, T-1 (keyboard and reflow), T-2 (Lighthouse) and T-3 (screen reader) run on Key Flows 1 and 2. The results are recorded, and the findings are fixed in linked fix branches or listed as unresolved (UX-DR-39).
- **B3:** documentation says "designed and tested against WCAG 2.2 AA", never "compliant" as a blanket claim.
- **Evidence (EV):** the UI and accessibility sections of `docs/testing/test-notes.md`.

## Code baseline for reuse

- Since `618bdc7` (the Story 2.10 merge, 2026-12-02), the frontend outside `frontend/__tests__/` changed only in `frontend/package.json`: `next dev -H localhost` (Story 2.11, loopback binding).
- The backend application changed only in an optional connector wrapper (`application.py`; used by the Story 3.1 recording script, never passed by `create_app`) and a docstring (`connectors/demo.py`).
- `samples/demo-ai-output.json` (what `DemoConnector` returns), `samples/demo-response.json` and `samples/PROVENANCE.md` changed in Story 3.2 (8 December): the new fixture has 7 flashcards, 6 quiz questions, 6 key concepts and cites pages 1, 2, 3, 5 and 6.
- Story 2.11 category B (3 December) and Story 3.3 (11 December) therefore ran on the current frontend.
- Story 1.21 (29 November) ran on earlier frontend code. It is reused only where Epic 2 did not change the component.
- All of this is re-verified at G-SESSION (SR1).

## Proposed decisions (for approval)

- **D1, build:** the session uses the production build, `npm run build`, then `npx next start -H localhost`. Plain `next start` would listen on every network interface. No script is changed. Earlier evidence came from the development server and is reused with that stated limit (B2 "final build"); a built page was already used for the automated RA10/RA11 checks. `NEXT_PUBLIC_API_BASE_URL` is read at build time, so the developer confirms it points to `http://127.0.0.1:8000` before the build (Claude Code does not read `frontend/.env.local`); P1 and P2 both use that address.
- **D2, English voice (F1):**
  - Windows has only the Norwegian OneCore voice (Microsoft Jon) [A]. The English voice that is present, Microsoft Zira Desktop, is a legacy SAPI voice that Narrator does not use.
  - Before the session, the developer adds a free Microsoft English voice for Narrator: Settings → Time and language → Speech → Add voices, English (United Kingdom) or (United States).
  - Alternatives: NVDA (a download), or leaving F1 unresolved.
- **D3, synthetic stub:**
  - One combined stub and dummy files in Claude Code's scratch folder, never committed. It is built from the Story 2.6–2.11 stubs.
  - It covers: `/api/status` real; results in `nb` and `en`; a 90-second wait; one code from each S5 group; a valid result for the page links.
  - No real backend in real mode, no key, no provider request.
- **D4, S5 groups:**
  - The Temporary group is reusable from category B, on the current code.
  - The other five groups were checked manually only in the Story 2.8 and 2.9 smoke checks (2 December), before Story 2.10 and on the development server.
  - A one-pass recheck of all six groups in the session (about 5 minutes) is recommended. Reuse with the stated limit is a defensible alternative if time is short: all five groups passed in those smoke checks, and RA16 passed the errors item on 3 December.
- **D5, panel heading under Narrator (`issues.md:86`):** a two-minute check during T-3 (Down Arrow and H in each panel), with the outcome recorded. The alternative is for the developer to decide that no further check is needed.
- **D6, automated probes [A]:** Claude Code runs headless Chrome against the running production build. The probes cover:
  - horizontal overflow at 320, 375, 768 and 1280 CSS px and at a 200% zoom emulation;
  - the same with WCAG 1.4.12 text spacing;
  - target and control sizes;
  - `lang` on generated text;
  - `document.activeElement` after scripted actions.

  These are emulation evidence that supplements the manual checks and does not replace them.
- **D7, findings:** findings are recorded with a disposition. Functionality is frozen for the 15 December submission, so a defect is fixed only after a separate developer decision that it blocks submission, in a linked fix branch. Otherwise it is listed as unresolved (UX-DR-39).

## Requirement matrix

Classes:
- **R**: already verified, with reusable evidence;
- **M**: targeted manual check in the session;
- **A**: automated probe in the session;
- **L**: outstanding limitation;
- **NA**: not applicable.

| Requirement | Mode | Class | Evidence or check |
|---|---|---|---|
| S0 Checking | both | M | one check covers both modes (the mode is known only after `/api/status`; EXPERIENCE demo variants): the `Starter …` text with network throttling on reload; no controls (EXPERIENCE "Real mode" table); automated RS4, FC21 |
| S0x server not reachable | both | M | backend stopped before load: headline, focus on the headline, `Prøv igjen`; after a restart, `Prøv igjen` → S1 with focus as in UX-DR-6; automated RS6. Not itemised manually in the final evidence; MB7 reached the startup error screen incidentally on earlier code |
| S1 Empty | both | R | category B RA16, RA13 (Lighthouse 25/25, demo 21/21); Story 3.3 M5 |
| S2 File ready, pre-check | real | R | category B RA14 (`ugyldig.png`, `Generer` unavailable); Story 2.8 smoke check |
| S2 | demo | NA | upload disabled (EXPERIENCE demo variants) |
| S3 Loading | both | R | category B RA12 (320 CSS px, both modes, current code) and RA13 (real, 24/24); MB4/MB6 (demo, earlier code). Reduced motion: MB8, demo, earlier code, shared indicator; limit stated |
| S4 Results, each tab | real | R | category B RA12, RA13 (26–28 of 28 each), RA16 |
| S4 Results, each tab | demo | R + M | functional: Story 3.3 M5–M8 on the new fixture [D]; layout and Lighthouse with the new fixture: M (below) |
| S5, Temporary group | real | R + M | category B RA12 (`feil-` → S5, retry); one-pass recheck (D4) |
| S5, Invalid file, Too big, Too little content | real | M | Story 2.8 smoke check (2 December, before Story 2.10, development server); recheck (D4) |
| S5, Hard stop, Reload required | real | M | Story 2.9 smoke check (as above); recheck (D4) |
| S5 | demo | M | backend stopped after S1 → `Vis eksempel` → `Mistet kontakten med serveren`: MB9 was on earlier code. Other demo S5 groups: NA (no upload, fixed settings), except `internal_error`, covered by automated tests only (L) |
| `Ny fil` dialog | real | R | category B RA12 (focus, `Esc`, `Avbryt`, `Fortsett`), RA15 |
| `Tilbake til start` | demo | R | category B RA12; Story 3.3 M10 |
| Leave warning | real | R | category B RA15 (Edge; Chrome reused); none in demo, by design |
| Network-off demo (AR-21) | demo | R | Story 3.3 AC3, 11 December, current code |
| T-1 keyboard, Key Flow 1 | real | R | category B RA12: tabs, `Ny fil`, flashcards, toggles, dialog, error and retry |
| T-1 double click on `Generer` | real | R + M | one POST: category B RA12. Where focus goes after the second click is **not observed** (`issues.md:109`): M, with `document.activeElement` read in the Console, plus A |
| T-1 keyboard and double click, Key Flow 2 | demo | R + M | keyboard: category B RA12 (demo row). Repeated `Vis eksempel` → one request: MB4 on earlier code; M (Network panel), with `document.activeElement` read after a double click (the demo side of `issues.md:109`) |
| T-1 focus never on `<body>` | both | R + A | category B D1/D2 (indirect evidence); A (scripted) |
| T-1 aria-disabled controls do nothing (Click, `Enter`, `Space`) | both | R + M | category B RA12 (deck ends); MB4; Story 2.8 smoke check step 2; automated SE5, SE9, SE10, SE21; M: on `Generer` after the Hard stop in P2 |
| T-1 reflow at 320 CSS px and text spacing | real | R + A | category B RA12, measured; A on the production build |
| T-1 reflow and text spacing, new demo fixture | demo | M + A | S4 all four tabs, flashcard and quiz answers expanded, at 320 CSS px and with WCAG 1.4.12 values |
| 200% zoom (UX-DR-38) | both | M + A | real browser zoom at 200% on S1 and S4 (one tab each mode); last manual measurement 2026-11-28 (amendment, earlier code) |
| Targets at least 24×24 px, controls at least 44 px (UX-DR-38) | both | A | Epic 2 controls (`Last opp`, `Generer`, `Ny fil`, dialog buttons, selects, `Prøv igjen`): no manual measurement recorded in the final evidence |
| T-2 Lighthouse, real S1, S3, S4 tabs, S5 | real | R | category B RA13, 0 failed audits (development server). With D1, an optional re-run on the production build |
| T-2 Lighthouse, demo S4 four tabs | demo | M | new fixture content; demo S1 R (unchanged) |
| T-3, announcements, tabs, cards, page link, dialog, pre-check | real | R | category B RA14, Narrator with Edge, PASS for these items |
| T-3, English results read with an English voice (F1) | real | M | after D2: English stub results, Norwegian labels in the Norwegian voice, English text in an English voice |
| T-3, Key Flow 2 (demo) | demo | M | `Henter eksempel …` and `Resultatene er klare` each heard once; tabs with name, selected state and count; `Kort N av M`; a demo page link read as `PDF-side N, åpnes i ny fane`. The only demo evidence is MB7 (Narrator with Chrome, 29 November, earlier code) |
| T-3, panel heading (`issues.md:86`) | both | M (D5) | Down Arrow and H in each panel |
| UX-DR-36 names, UX-DR-37 contrast | both | R | Lighthouse (category B, Story 1.21 MB6), automated label tests, the DESIGN token pairs; no blanket claim |
| Firefox, NVDA | both | L | not installed (category B F4); not installed now [A] |
| Safari or Firefox on macOS (Story 1.16 M-4) | both | L | approved exception (MB10, 29 November) |
| B3 wording | docs | A | `test-notes.md:3` says "a design and testing target", which makes no compliance claim but is not the required phrase; the new Story 3.6 section uses "designed and tested against WCAG 2.2 AA" (SR6); the README is Story 3.8 |

## Session plan (one session, about 70–85 minutes, developer-performed)

**Preparation (Claude Code, before the session, with approval):**
- the SR1 re-check;
- the stub and dummy files in the scratch folder;
- a checklist file outside the repository.

**Preparation (developer):**
- the D2 voice;
- `backend/.env` stays `AI_MODE=demo` with an empty key; Claude Code does not read it.

| Part | Set-up | Checks |
|---|---|---|
| P1 demo | real backend in demo mode; production frontend | S0 and S0x (stop and start the backend); S1; double click on `Vis eksempel` (Network: one request; `document.activeElement`); S4 four tabs at 320 CSS px, with text spacing and at 200% zoom; T-2 demo S4 four tabs; `Tilbake til start`; demo S5 (backend stopped after S1) |
| P2 real | stub on `127.0.0.1:8000`; production frontend | S0x real; S1 → S2 → S3 (`vent-`) → S4; double click on `Generer` with `document.activeElement`; the six S5 groups in one pass (including Click, `Enter` and `Space` on the aria-disabled `Generer` after a Hard stop); 200% zoom on S4 |
| P3 screen reader | P2 set-up, then P1 set-up; Narrator with Edge and the English voice | Key Flow 2 demo items (row T-3, Key Flow 2); English results (`en`) with an English voice and Norwegian labels in the Norwegian voice (F1); the panel heading (D5) |
| A | during P1 and P2, by Claude Code | the D6 probes against the running production build |

Claude Code checks `/api/status` and the listening processes before each part, starts nothing without approval, and performs no manual check.

## Requirements

| ID | Requirement | Covers |
|---|---|---|
| SR1 | Code baseline: before the session, verify that against `618bdc7` the frontend outside `frontend/__tests__/` changed only in `frontend/package.json`, the backend application only in `application.py` and `connectors/demo.py`, and `samples/` only in the three Story 3.2 files (no change since `fb310f2`), with `HEAD` and the working tree recorded. Any other change stops reuse for a decision | reuse |
| SR2 | Reuse: each R row cites its record and limits. Reused evidence is never presented as a session observation | B1, B2 |
| SR3 | No AI service: demo mode on the real backend with an empty key; real mode only on the stub; no key, `.env` change or provider request; Claude Code does not read `.env` | B1 |
| SR4 | Evidence tags [D] developer-performed, [S] developer-supplied screenshot, [A] automated by Claude Code; Claude Code performs no manual check and gives no judgement | NFR-6 |
| SR5 | Findings: each gets an ID, the observation, the class (defect, limitation, test-tool artefact) and a disposition (D7). Earlier findings and limitations stay as recorded: F1 until rechecked, CF-1 and G2-D5-01 (mid-word breaks at 320 CSS px, non-blocking), F3 (favicon), F4, MB10 | B2 |
| SR6 | Wording: "designed and tested against WCAG 2.2 AA"; no compliance claim; Lighthouse results are not a WCAG claim | B3 |
| SR7 | Privacy and hygiene: no screenshot, Lighthouse report, stub, dummy file or browser profile is committed; no personal path or email in the records | AR-20 |

## Allowlist

| Path | Change |
|---|---|
| this specification | records after the frozen block; front matter status |
| `_bmad-output/implementation-artifacts/sprint-status.yaml` | the Story 3.6 line only |
| `docs/testing/test-notes.md` | a Story 3.6 section: session evidence, the reuse table, findings and final status |
| `.logs/amma-kwaasi-eide/issues.md` | updates or closures with evidence: lines 25, 74, 86, 109, 115 and new findings |
| `.logs/amma-kwaasi-eide/945-…-story-3-6-final-manual-ui-and-accessibility-verification.md` | the session log |

Excluded: application code, tests, fixtures, `samples/`, dependencies, CI, the README (Story 3.8), `.env*`, canonical planning documents, stubs, dummy files, reports and screenshots, and the 30 protected entries (`_bmad/`, `.claude/skills/bmad-*`).

## Verification

| ID | Check | Pass |
|---|---|---|
| V1 | SR1 baseline | recorded before the session, with no other change |
| V2 | B1 checklist | every state in both modes is R with a cited record, M with a session result, or NA with its reason |
| V3 | T-1 | the double-click focus outcome recorded; reflow, text spacing and 200% zoom on the final build in both modes |
| V4 | T-2 | demo S4 four tabs recorded; no unexplained failure |
| V5 | T-3 | F1 rechecked with the outcome recorded (passed, or still unresolved with its cause); D5 recorded |
| V6 | findings | each with a disposition; no fix without a D7 decision |
| V7 | wording | no compliance claim in the changed files (SR6) |
| V8 | changed paths | only allowlisted paths; no application change; SR7 |
| V9 | pull-request CI | backend and frontend jobs green |

## Gates

1. **G0:** this specification, one focused review, corrections, freeze; sprint line → `ready-for-dev`; session log.
2. **G-PREP:** the SR1 re-check; Claude Code builds the stub, the dummy files and the checklist (scratch only); the developer adds the English voice (D2).
3. **G-SESSION:** the developer runs P1–P3 with Claude Code's status and process checks and the D6 probes. Servers are started only with approval.
4. **G-REV:** the developer's results and the finding dispositions (D7).
5. **Records → G-COMMIT → G-PR** (with CI) **→ G-MERGE → G-CLOSE**, each separately approved.

## Out of scope

- Application, CSS or test changes, unless D7 applies.
- Real-AI sessions (Story 3.5).
- Privacy, security and spending checks (Story 3.7).
- README wording (Story 3.8).
- Installing Firefox or NVDA, unless the developer chooses the D2 alternative.
- Re-running the whole Story 2.11 category B.

<!-- End of the proposed frozen block. -->

## Review log (Checkpoint 472)

One focused independent read-only review of revision 1: READY AFTER CORRECTIONS, no blocker. Each finding was re-checked by Claude Code against the files and corrected in revision 2.

| ID | Severity | Disposition |
|---|---|---|
| R472-01 | MAJOR | corrected: a T-3 row for Key Flow 2 (demo), checked in P3; MB7 was on earlier code |
| R472-02 | MINOR | corrected: a row for aria-disabled controls, with the reused evidence and a check after the Hard stop |
| R472-03 | MINOR | corrected: the three changed `samples/` files named, and `samples/` added to SR1 |
| R472-04 | MINOR | corrected: the wrapper is optional and used by the recording script |
| R472-05 | MINOR | corrected: `document.activeElement` after a demo double click (P1) |
| R472-06 | MINOR | corrected: the B3 row states what `test-notes.md:3` actually says |
| R472-07 | MINOR | corrected: `Ny fil` and the leave warning removed from P2 (R only); S0 covers both modes in one check |
| R472-08 | INFO | corrected: RA12 cited for S3 in both modes |
| R472-09 | INFO | corrected: the incidental MB7 S0x observation noted |
| R472-10 | INFO | corrected: D4 states reuse as a defensible alternative |
| R472-11 | INFO | corrected: the built-page precedent and the build-time `NEXT_PUBLIC_API_BASE_URL` noted in D1 |

Confirmed by the reviewer: the code baseline, the fixture counts and the dates; the R rows for S1, S2, S3 and S4 real, `Ny fil`, `Tilbake til start`, the leave warning, the network-off demo and T-3 real; safety and the allowlist. The D2 voice inventory was not checked by the reviewer; Claude Code read it with a read-only PowerShell query at Checkpoint 472 [A].

## Freeze record and decisions (Checkpoint 473) [D]

- **Approved decisions:**
  - D1: verification on the production build.
  - D2: installing a free Microsoft English Narrator voice.
  - D4: one focused pass of all six S5 groups.
  - D5: the targeted panel-heading check.
  - D7: verification only; any application fix needs separate approval.
- **Implied by the checkpoint's instructions:**
  - D3: a local synthetic stub with synthetic data, kept outside the repository; no external AI service reachable, no real key; isolation verified before any generation action.
  - D6: every reliable objective check is automated; developer interaction only for checks that need human observation.
- **F1 cause:** the OneCore-voice explanation in D2 is a **hypothesis** until the P3 recheck shows it.
- **Evidence labels:** P2 evidence is labelled **simulated real mode (synthetic stub)**, never provider-backed.
- **Frozen block:** SHA-256 `1ccc7cad17c01ca68942c5d347e24b2e9a0b49f8ff0211cfce9ca1d422608eaf`; `review_loop_iteration` 1; no further review cycle.
- **Sprint status:** `3-6-final-manual-ui-and-accessibility-verification: backlog` → `ready-for-dev`.


## G-SESSION record (Checkpoints 474–476)

Evidence tags as in SR4. P2 is **simulated real mode** (synthetic stub), not provider-backed. Details and the raw probe results are kept in Claude Code's scratch folder (not committed).

- **Set-up [A]:**
  - SR1 passed.
  - Production build (Next.js 16.4.6); the bundle's API base `http://127.0.0.1:8000`.
  - `next start -H localhost` on `[::1]:3000`.
  - P1: the real backend in demo mode, PID 36236, on `127.0.0.1:8000`, started by the developer.
  - P2: the real backend stopped by the developer; `python -I stub36.py` (loopback only, no outgoing network code, no key) on `127.0.0.1:8000`, reporting `real`.
  - Headless Chrome 159.0.8154.58. Every probe recorded only `localhost:3000` and `127.0.0.1:8000` as hosts.
- **Automated probes [A], 113 checks, 108 passed (demo 48/48, demo states 6/6, real 50/55, real states 4/4); the 5 failures are all F36-02:**
  - Reflow at 320, 375, 768 and 1280 CSS px, WCAG 1.4.12 text spacing at 320 and 768, and a 200% zoom emulation (640 CSS px at 2×): no horizontal overflow on S1 and on all four S4 tabs in both modes, including the new demo fixture with answers revealed.
  - Controls at least 44 px tall and links at least 24 px, except F36-02.
  - Keyboard: `Vis eksempel` by Enter → S4 with focus kept; `Tilbake til start` by Enter → focus on `Vis eksempel`.
  - S0, `Starter …`, with no controls.
  - S0x (backend blocked with CDP URL blocking instead of a restart): the headline focused; `Prøv igjen` by Enter → S1, focus on `Vis eksempel` (demo) or `Last opp` (real).
  - Demo S5 (backend lost after S1): `Mistet kontakten med serveren` focused; `Vis eksempel` available; a retry gives the results.
  - Real S5, all six groups: the headline focused. `Generer` is available only for Temporary (`ai_unavailable`, then results on retry; `internal_error` with a reference). It is aria-disabled for Invalid file, Too big, Too little content, Hard stop and Reload required; Click, `Enter` and `Space` on it sent 0 requests.
  - S2 pre-check (`ugyldig.png`): `Generer` aria-disabled, no request.
  - `lang`: the page is `nb`; 23 generated elements are `lang="en"` for English results; the tab labels inherit `nb`.
  - Double click: exactly one request for `Vis eksempel` and for `Generer` at 320, 768 and 1280 CSS px.
- **T-2 Lighthouse [D, S]:** Chrome, production build, demo S4, snapshot, accessibility, desktop: Sammendrag 25/25, Nøkkelbegreper 27/27, Flashkort 25/25 (answer revealed), Quiz 27/27 (first answer revealed); 0 failed automated audits. This is not a WCAG compliance claim.
- **F1 / RA14 [D]:** the English (United Kingdom) Narrator voice was attempted but did not appear among the installed voices. At the developer's decision, no Narrator testing was done in Story 3.6.
  - F1 stays **unresolved**; RA14 is not passed.
  - The OneCore-voice explanation stays an unverified hypothesis.
  - The automated `lang="en"` evidence shows the markup only, not voice switching.
- **Accepted deviations [D]:**
  - DV1: T-3 for Key Flow 2 (demo) not performed. Historical evidence reused: MB7 (Narrator with Chrome; the demo-specific components unchanged since `9983dfd`) and RA14 (the shared result components on current code). Limit: the new fixture content was not listened to.
  - DV2: the D5 panel-heading check not performed; `issues.md:86` stays open.

## G-REV record (Checkpoint 475) [D]

| Item | Decision |
|---|---|
| F36-01 | after a mouse double click, focus on `<body>` (both modes); non-blocking limitation, no fix; `issues.md:109` stays open |
| F36-02 | the inline notice link at about 20 px; WCAG 2.5.8 inline exception accepted, the difference from the project's 24 px target recorded; no change |
| DV3 | emulated 200% zoom and the earlier real-zoom evidence accepted as substitute evidence; limitation recorded |
| DV4 | the automated S0, S0x and demo S5 checks accepted in place of the manual ones |

- **Criteria:**
  - B1 met; the evidence sources are distinguished (R, [A], [D, S]; real mode simulated).
  - B2 partly met: T-3 is reused evidence only, and F1/RA14 is unresolved.
  - B3: the new section says "designed and tested against WCAG 2.2 AA", with no compliance claim.
- **Issues:**
  - Closed: `issues.md:25` and `:74`.
  - Updated and open: `:86`, `:109` and `:115`.
- **Status:** the spec and the sprint line are `review`.

## G-CLOSE record (Checkpoint 477)

- **Pull request:** PR #70, head `2b2ca01f87ef26f95d2632418015dfa263e9eefc` (commits `85920c2`, the Story 3.5 closeout, and `2b2ca01`).
- **CI (V9):** run 48951395106 passed [A].
  - Backend job 150559244678: 2,251 passed, 2 skipped (the known Linux skips).
  - Frontend job 150559245002: 1,441 tests passed, build succeeded.
- **Merge:** normal merge commit `a600e531f91f8cbff3a77d9b56a43b233e94c4b6` at 2026-12-12T08:21:03Z, pinned to the head; parents `c8c6f9c` and `2b2ca01`. The merged tree `110cff1a…` equals the head tree. Local `main` = `origin/main`; the Story 3.6 branch is kept.
- **Final status, unchanged from G-REV:**
  - B1 met; B2 partly met; F1/RA14 unresolved; DV1–DV4 accepted.
  - F36-01 and F36-02 as decided; the browser and screen-reader limitations stay.
  - Automated evidence: 113 checks, 108 passed; the five failures are all F36-02.
  - Real mode simulated.
- **Open issues:** `issues.md:86`, `:109` and `:115`.
- **Status:** `done` (spec and sprint line).
