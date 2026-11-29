---
title: 'Story 1.21: Back to start, and demo acceptance'
type: 'story'
created: '2026-11-28'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-20-quiz.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-amendment-narrow-page-padding.md'
---

<!-- APPROVED at Checkpoint 316 (G0) by the developer on 2026-11-28: Story 1.21, Back to start and demo acceptance.
History: drafted at Checkpoint 313; independently reviewed at Checkpoint 314 (R314, PASS WITH FINDINGS: 1 MAJOR, 13 MINOR, 3 NOTE); corrected at Checkpoint 315 (R314-01 to R314-17 applied) with a targeted independent verification (R315, PASS WITH FINDINGS: 1 MINOR, 2 NOTE); R315-01 and R315-02 applied at Checkpoint 316, R315-03 left unchanged by the developer's decision.
SHA-256 of the whole file as corrected at Checkpoint 315, before the approval and freeze edits: 21e8e289240eb459b76497f52645e836a578c8698329314655886e33d2ec48ff.
SHA-256 of the frozen normative text from "## Intent" through the last row (BC3) of the I/O & Edge-Case Matrix, after the approval edits listed in the Spec Change Log, by the R235-01 method: c05a9e2776d5d901868a1a9783bc5778d5618ba51c074ccef0394d884667906c.
Approved together:
- G0-Q1 to G0-Q7 (see "G0 decisions");
- D1–D8, including the heading row, the D2 rule, the click-handler focus through focusAfterStartupRecovery(), no announcement on reset, docs/testing/test-notes.md and the D6 README wording;
- CC-21 items 1–3 (item 3: Tilbake til start directly after Vis eksempel in the eight focus-order assertions; only K7, PS4 and KP4 renamed);
- SV-21 items 1–6;
- the 21 automated rows (BS1–BS14, BR1–BR4, BC1–BC3) and the manual checks MB1–MB10;
- the 15-file Code Map (4 new, 11 modified).
G0-Q4 does not grant an M-4 exception in advance and does not authorize recording M-4 as passed.
Freeze boundary: from "## Intent" through the last row (BC3) of "## I/O & Edge-Case Matrix", inclusive; the <frozen-after-approval> marker lines are excluded from the hash; "## Code Map" and everything after it are outside the block. The block below is frozen: any change to it requires explicit renewed approval by the developer. This approval authorizes no implementation, test change, push or merge; implementation needs a separate checkpoint. -->

<!-- AMENDED at Checkpoint 318 by the developer on 2026-11-28: G1-317-01 resolved by Option A. During G1 (Checkpoint 317), backend/tests/test_demo.py::test_readme failed. Its lines 858–860 pin the README line-13 wording that Story 1.13 D13 (spec-1-13-temporary-fixture-demo-connector-and-post-api-demo.md:94) set and that Story 1.21 D6 replaces; this cross-story test dependency was missed at Checkpoints 312–315.
Approved: the original Checkpoint 318 authorization (Option A: CC-21 item 4, the one-file, one-test backend exception, the 16-file Code Map, BC4 and the consistent updates), and the supplementary Checkpoint 318 approval of SV-21 item 7, which supersedes only Story 1.13 D13's README line-13 clause; D13's temporary-fixture note and its README row (:244) stay binding, and the Story 1.13 spec is not edited.
Targeted independent review (Checkpoint 318): PASS WITH FINDINGS, no blocking or major finding; R318-01 and R318-02 applied, R318-03 (this bookkeeping) done.
Frozen-block SHA-256 before the amendment (Checkpoint 316, 21 rows): c05a9e2776d5d901868a1a9783bc5778d5618ba51c074ccef0394d884667906c. Whole file before the amendment: d4a663d0fb868ded979edbdc2fd84228d264f35c4266d9d7e21fd5e3cccb9131.
Frozen-block SHA-256 after the amendment, by the same R235-01 method, from "## Intent" through the last row (BC4): 42d1e170c6dc32d8d1108d6875429ae9e1c97830ad50af3f4851ec7ac16bf408 (22 rows).
G0-Q1 to G0-Q7, BS1–BS14, BR1–BR4, BC1–BC3 and MB1–MB10 are unchanged. -->

> **Status:** G0 approved and frozen at Checkpoint 316 (2026-11-28); amended and re-frozen at Checkpoint 318 (22 rows, `7ad79bc`); implemented and committed as `9983dfd` (Checkpoint 322, 2026-11-29) after G1 PASS, G2 PASS with two approved exceptions (MB7, MB10) and G3 PASS WITH FINDINGS; documentation at Checkpoint 323 (`63c0a33`). Merged into `main` as `7b38ae4` via PR #52 (2026-11-29); `status` is `done` since the closeout at Checkpoint 325.

**How to read this spec.** Tags as in Stories 1.17–1.20 and amendment NP:
- **[BINDING]** — an approved requirement from `epics.md`, `EXPERIENCE.md`, `DESIGN.md`, the PRD or the **frozen block** of an earlier approved spec, with its source;
- **[DEV-DECIDED]** — a decision the developer made at Checkpoint 313 (D1–D8) for drafting. All were **approved at G0 (Checkpoint 316, 2026-11-28)** and are now tagged **[APPROVED]**;
- **[FOR-G0]** — a detail proposed by the author before G0. All were **approved at G0 (Checkpoint 316)** and are now tagged **[APPROVED]**;
- **[OPEN]** — a question the developer had to decide before G0. All seven (G0-Q1 to G0-Q7) were decided at G0 (Checkpoint 316). No [OPEN] question remains.

**Naming:** the matrix rows are **BS1–BS14** (page behaviour), **BR1–BR4** (CSS) and **BC1–BC4** (the authorized changes to existing tests). The compatibility list is **CC-21**, the supersession list **SV-21**, the manual checks **MB1–MB10**. Review findings will be cited as R*nnn*-*nn*.

**Freeze boundary and hash procedure (R235-01 method, as in amendment NP):** the frozen block runs from "## Intent" through the last row (BC4 since the Checkpoint 318 amendment; BC3 before it) of "## I/O & Edge-Case Matrix", inclusive. It was frozen at G0 (Checkpoint 316, 2026-11-28) and re-frozen after the Checkpoint 318 amendment; see the APPROVED comment and "Approval and freeze boundary". It is wrapped in `<frozen-after-approval>` markers, which lie outside the hashed range. Before hashing, every provisional marker inside the boundary was resolved (R314-16, R315-01):
- every [OPEN] marker, and every bare OPEN inside a combined bracket, was replaced by its G0 decision;
- each [FOR-G0] marker, and every bare FOR-G0 inside a combined bracket, became [APPROVED];
- each of the 11 [DEV-DECIDED] markers became [APPROVED];
- every "(subject to G0-Q1)" reference was replaced by the G0-Q1 decision;
- "(proposed)" was removed from the CC-21 and SV-21 headings and from the row-count line.

The hash is computed as follows:
1. Normalize CRLF to LF.
2. Take the lines from the line starting `## Intent` through the last line matching `^\| (BS|BR|BC)\d+ \|`.
3. Join them with LF, with no trailing LF.
4. Compute the SHA-256 of the UTF-8 bytes.

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** demo S4 has no way back to the start screen. Story 1.21 is the last Epic 1 story: it adds `Tilbake til start` and records the demo acceptance (Key Flow 2 offline, the manual UI checklist and T-1 to T-3 on the demo flow), which Epic 1 needs to be complete (`epics.md:353`).

**Approach:**
- A secondary `Tilbake til start` button on the same row as the demo results heading, only in demo S4.
- Pressing it returns the demo flow to S1 (`idle`) without a request, a dialog or a leave warning, clears the status region without announcing anything, and moves focus to `Vis eksempel`.
- The reset of the tabs, the flashcard position and the revealed answers follows from the existing unmount of `ResultTabs` when S4 ends; the tests prove it.
- A short factual README update, and a new `docs/testing/test-notes.md` with the recorded manual results.

**In scope:**
- `reset()` in the demo flow (success → idle only);
- the heading row and the button in `DemoOutcome`;
- one new CSS rule in a Story 1.21 section at the end of `globals.css`;
- new tests (BS, BR rows) and the CC-21 changes to existing tests;
- the README update (D6) and the test notes (D5);
- the manual G2 checks MB1–MB10, including M-2 from Story 1.16 (D7).

**Out of scope (non-goals):**
- any change to S1, S3, S5, the error map, the loading behaviour or the request lifecycle beyond `reset()`;
- real mode, `Ny fil`, its dialog, the leave warning or any upload behaviour (Epic 2);
- any backend, API, fixture or dependency change, except the `test_readme` assertions authorized by CC-21 item 4;
- the final demo fixture (Story 3.2) and the final README (Story 3.8);
- `DESIGN.md` and `EXPERIENCE.md` (R224-05 stays open);
- the optional G3-283-01/02 tests and the DemoProvider `<Activity>` limitation (`issues.md`), which this story does not reach;
- any edit to an earlier spec, including its frozen block, status or change log.

## Boundaries & Constraints

**Always:**
- **[BINDING] Back to start** (Story 1.21 AC 1, `epics.md:1000–1004`; UX-DR-30, `epics.md:264`; EXPERIENCE.md:179, 237, 255, 337): from demo S4, `Tilbake til start` returns directly to demo S1, with no confirmation dialog and no leave or reload warning; revealed answers and the card position reset; focus moves to `Vis eksempel`. A dialog on it is explicitly rejected (EXPERIENCE.md:286).
- **[BINDING] Placement and style** (EXPERIENCE.md:179, 219; DESIGN.md:386, 394, 359): the button replaces Ny fil in demo S4; it is a secondary button; it sits on the same row as the h2 `Eksempelresultater (ikke generert nå)`, and the row wraps at narrow widths. It introduces no live-generation option.
- **[BINDING] Demo acceptance** (Story 1.21 AC 2–3, `epics.md:1006–1012`; AR-14, AR-21, AR-23, UX-DR-39): Key Flow 2 works end to end with the network off when the README quickstart is followed, including the page links into the sample PDF; the manual UI checklist (demo mode, network off) and T-1 to T-3 on the demo flow are run, and the results are recorded in the test notes, with findings fixed or listed as unresolved.
- **[BINDING] C-2 and U-1** (Story 1.21 AC 4, `epics.md:1014–1015`; C-2, `epics.md:116–122`): the README makes no claim that the demo results come from a real AI run while the temporary fixture remains; U-1 stays open.
- **[BINDING] Unchanged Story 1.15 and 1.16 behaviour** (Story 1.15 D7, `spec-1-15…`; Story 1.16 D9, `spec-1-16…:167`): `start()` stays the only place a request begins, and `Vis eksempel` stays the only control that starts one. `Vis eksempel` keeps its DOM node across the state changes Story 1.16 D9 lists (S1→S3→S4, S3→S5, S5→S3). This story extends that guarantee to S4→S1 (SV-21 item 6; BS4).
- **[BINDING] Unchanged Story 1.16–1.20 behaviour** within each results session: tab selection, kept card position and kept revealed answers across tab switches (Story 1.19 AC 4, Story 1.20 AC 2), and the remount reset on a new results session (Story 1.16 D11; Story 1.19 and 1.20 notes in `ResultTabs.tsx:30–38`).
- **[BINDING] Zoom, reflow, text spacing and targets** (UX-DR-38, `epics.md:278`): the new row and button keep every criterion at 320 CSS px, at 200% zoom and with text spacing; the button is at least 44px tall.
- **[APPROVED] D1–D8** (decided at Checkpoint 313, approved at G0, Checkpoint 316), as recorded under "Decisions".

**Ask First:** any change to S1, S3 or S5 behaviour; any announcement on reset; any change to the request lifecycle; any token change; any CSS beyond BR2; any change to an existing test beyond CC-21; any change to `DESIGN.md` or `EXPERIENCE.md`; any change to the fixture or the backend (beyond the CC-21 item 4 exception below).

**Never:** changes to `backend/` (with exactly one exception: CC-21 item 4, the comment and assertions at `backend/tests/test_demo.py:858–860` inside `test_readme` (replaced by four lines: the comment and three assertions); no other line of that test, no other test or function in that file and no other backend file may change [APPROVED, Checkpoint 318]), `samples/`, `package.json`/lockfiles/configuration, the frozen blocks or status of earlier specs, `issues.md`/session logs/`sprint-status.yaml` (outside their own approved steps). `_bmad-output/planning-artifacts/architecture/technology.md` is not a source.

## Strings

| Where | Text | Source |
|---|---|---|
| Button | `Tilbake til start` | EXPERIENCE.md:105 [BINDING] |

No other user-visible text changes in the app. README and test-notes texts are under D5 and D6.

## Affected requirements (discovery, Checkpoints 312–313)

| Source | Statement | Effect |
|---|---|---|
| Story 1.16 D3 (frozen; `spec-1-16…:147`) | in demo S4 the heading, the notices and the tabs with their panels are direct children of `<section aria-label="Resultater">`, in that order | **renegotiated:** the h2 moves into a row wrapper `div.demo-results-header`, together with the button; the row is the first child; the order of everything else is unchanged (SV-21 1; CC-21 1). Story 1.16 CF-B (`:141, 210`) anticipated this: "Story 1.21 adds both". |
| Story 1.16 S1 (frozen; `spec-1-16…:244`; `results-shell.test.tsx:141–165`) | the element children of Resultater are `h2#results-heading`, `div.notice-warning`, `div.notice-info`, `div[role=tablist]`, four `div[role=tabpanel]` | **renegotiated** (CC-21 1; BC1) |
| Story 1.16 K7, K8 (frozen; `spec-1-16…:280–281`; `result-tabs.test.tsx:507–532`) | the computed S4 focus order starts `Vis eksempel` → the selected tab | **renegotiated:** `Tilbake til start` comes directly after `Vis eksempel` (CC-21 3; BC3) [APPROVED, G0-Q1, Checkpoint 316] |
| Story 1.17 PS4 (frozen; `spec-1-17…:193`; `summary.test.tsx:186–195`) | focus order `Vis eksempel`, the Sammendrag tab, the panel, its five links | as K7 (CC-21 3) [APPROVED, G0-Q1, Checkpoint 316] |
| Story 1.18 KP4 (frozen; `spec-1-18…:192`; `key-concepts.test.tsx:484–490`) | focus order `[Vis eksempel, Nøkkelbegreper tab, panel, …6 links]` | as K7 (CC-21 3) [APPROVED, G0-Q1, Checkpoint 316] |
| Story 1.19 FP4 (frozen; `spec-1-19…:225`; `flashcards.test.tsx:608–620`) | focus order `[Vis eksempel, Flashkort tab, panel, toggle, Forrige, Neste]`, and after `Vis svar` with the link | as K7, both assertions (CC-21 3) [APPROVED, G0-Q1, Checkpoint 316] |
| Story 1.20 QP4 (frozen; `spec-1-20-quiz.md:349`; `quiz.test.tsx:735–752`) | focus order `[Vis eksempel, Quiz tab, Quiz panel, toggle 1, …]`, and after revealing item 1 | as K7, both assertions (CC-21 3) [APPROVED, G0-Q1, Checkpoint 316] |
| Story 1.20 QR7 (frozen; `spec-1-20-quiz.md:362`; `quiz-css.test.ts:96–100`) | the Story 1.20 section runs to the end of the file, or to a later approved section's first rule | **used as written:** the end boundary moves to `.demo-results-header {` (CC-21 2; BC2); QR7's text already permits this |
| Story 1.20 QR8, QR9 (frozen; `spec-1-20-quiz.md:363–364`) | no at-rule in the Story 1.20 section; `.quiz-list {` after D3a, nothing after the last rule | unchanged; both use the same `section()`, so they follow the moved boundary (CC-21 2) |
| Story 1.16 R5, R7, R8 (`results-css.test.ts:37–41, 138–167`), Story 1.15 (`demo-css.test.ts:140–148`), Story 1.4 (`globals-css.test.ts:226–246`) | scans from their anchor to the end of the file: no width/height, raw colour, `outline: none`, custom colour property | **unaffected:** BR2 adds none of these (BR3) |
| Amendment NP, NP2 and NP9 (`page-padding-css.test.ts`) | the page-padding block before every story anchor; no at-rule from `.quiz-list {` to the end | **unaffected:** the new section is appended after the Story 1.20 section and has no at-rule |
| Story 1.13 D13 (frozen; `spec-1-13-temporary-fixture-demo-connector-and-post-api-demo.md:94`) and its README row (`:244`); `backend/tests/test_demo.py::test_readme` (`:846–866`) | D13: the temporary-fixture README note, and README line 13 "adjusted to say that the backend demo exists and the demo screen comes later"; the row: "contains the D13 note; no claim of a real AI run"; the test pins the line-13 wording at `:858–860` | **line-13 clause superseded** by D6, because the demo screen now exists (SV-21 7); the temporary-fixture note and the README row stay in force; the test's line-13 assertions change (CC-21 4; BC4). Discovered during G1 at Checkpoint 317 (G1-317-01), missed at Checkpoints 312–315. [APPROVED, Checkpoint 318] |
| Story 1.15 C1–C5 (`demo-start.test.tsx:806–`) | the S4 heading is found by role and has the class `demo-results-heading` | unaffected (the h2 keeps its id, class and text) |
| Story 1.16 D11 (frozen; `spec-1-16…:179`) | selection is local state, so it resets on every new mount; "Story 1.21 relies on this" | **relied on** (BS8, BS11) |
| `issues.md` "Story 1.21 remount reset" (Story 1.19 R211-07, R218-03; Story 1.20 PD2) | done when the Story 1.21 flow keeps the unmount and a test covers the reset of the deck and the quiz | **fulfilled by BS9–BS11** |
| Story 1.5 / 1.15 G-2 (`frontend/lib/focus-target.ts`) | `Vis eksempel` registers as the focus target after a startup retry | **reused** for the focus move (D3); the module is unchanged |

## Decisions

- **D1 — heading row [APPROVED, Checkpoint 316]:** in demo S4 the first child of `Resultater` is `<div className="demo-results-header">` holding, in order, the existing `h2#results-heading.demo-results-heading` (text, id and class unchanged) and `<button type="button" className="button-secondary">Tilbake til start</button>`. The button has no `aria-*` attribute, no `disabled` and no other class. The notices, the tab list and the panels follow as before.
- **D2 — CSS [APPROVED, G0-Q2, Checkpoint 316]:** a new Story 1.21 section appended at the end of `globals.css`, after the Story 1.20 section, with one rule:
  ```css
  /* --- Story 1.21: back to start (D1, D2; UX-DR-30; DESIGN.md demo results heading) --- */

  /* The demo results heading and Tilbake til start share one row that wraps at narrow widths. */
  .demo-results-header {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: var(--space-3) var(--space-4);
  }
  ```
  - `align-items: baseline` puts the button's text on the heading's baseline despite the heading's top margin (`.demo-results-heading`, unchanged). Under baseline alignment the margin moves the button down with the heading's text. The measured spacing is unchanged: the margin no longer collapses, but the gap above is still 16px and the notice below still sits 16px lower (R314-15).
  - `justify-content: space-between` puts the button at the row's end; when the row wraps, the button starts its own line. [APPROVED, G0-Q2]
  - `.demo-results-heading` and `.button-secondary` stay unchanged; the button uses the Story 1.19 secondary style as it is (DESIGN.md:386).
- **D3 — focus [APPROVED, G0-Q3, Checkpoint 316: reuse the registered target; focus in the click handler]:** the `Tilbake til start` click handler calls `reset()` and then `focusAfterStartupRecovery()` from `frontend/lib/focus-target.ts`, unchanged. That function focuses the registered `Vis eksempel` node (registered by `DemoControls` through its ref callback since Story 1.15) and falls back to the header `h1` only if no target is connected.
  - **Timing:** the focus moves in the handler, before React re-renders. `Vis eksempel` keeps its DOM node from S4 to S1 (Story 1.16 D9, extended by SV-21 item 6), so it is already in the document and focusable (it is `aria-disabled`, never natively disabled). When the re-render then removes `Tilbake til start`, focus is already elsewhere, so it never falls to `<body>`. BS4 proves this order: when `Vis eksempel` receives focus, `Tilbake til start` is still connected.
  - **Lifecycle:** `reset()` acts only in `success`, where no request is in flight (the guard `busy` is false and no timer runs), so it never interacts with an abort, a timer or a stale id. A second activation in the same tick finds `stateRef` already `idle` and returns at once. That second call has no observable difference: BS12 proves robustness against a double activation, not the guard. The guard itself is proved by BS13 in S3 and S5 (R314-02).
  - **Alternative (rejected at G0, G0-Q3):** moving focus in an effect after the S1 render. It would need state to tell the effect that a reset happened, and BS4 fails it.
- **D4 — status region [APPROVED]:** no announcement on reset. `reset()` calls `announce("")`, which clears the region at once and sets nothing, so the S4 text `Resultatene er klare` does not stay in the region after the return to S1. `announce("")` also cancels a pending `Resultatene er klare` write that has not been flushed yet (`StatusRegion.tsx:27–36`), so a reset immediately after the results arrive leaves the region empty too (R314-17). The next `Vis eksempel` announces `Henter eksempel …` and `Resultatene er klare` again as in Story 1.15.
- **D5 — test notes [APPROVED]:** a new `docs/testing/test-notes.md`, the location the Epic 3 rules name. Written at the documentation step from the developer's G2 results, never invented. It holds, for the demo milestone:
  - the environment;
  - the manual UI checklist (demo mode, network off);
  - T-1, T-2 and T-3 on the demo flow;
  - the reduced-motion check, M-2 and the M-4 disposition;
  - findings, and a list of unresolved items.

  It follows AR-19: no private document content.
- **D6 — README [APPROVED, G0-Q5, Checkpoint 316: minimal; the exact text below]:** two edits, nothing else.
  1. Replace the outdated second and third sentences of the paragraph at `README.md:13` with:
     > «I demomodus (standard) viser appen et ferdig eksempel basert på den medfølgende eksempelforelesningen, med Sammendrag, Nøkkelbegreper, Flashkort, Quiz og lenker til sidene i eksempel-PDF-en. Opplasting og generering av egne resultater kommer i senere stories.»

     The first and last sentences stay.
  2. Add after the "Frontend" subsection a subsection "### Prøve demoen":
     > 1. Start backend og frontend som beskrevet over.
     > 2. Åpne `http://localhost:3000`.
     > 3. Trykk **Vis eksempel**. Resultatene vises i fanene Sammendrag, Nøkkelbegreper, Flashkort og Quiz.
     > 4. Lenkene «PDF-side N» åpner eksempel-PDF-en på riktig side i en ny fane.
     > 5. **Tilbake til start** tar deg tilbake til startskjermen.
     >
     > Når avhengighetene er installert (`uv sync` og `npm install`), trenger demoen ingen internettforbindelse: frontend kjører på `localhost:3000` og backend, med eksempel-PDF-en, på `127.0.0.1:8000`.

     The earlier wording "alt hentes fra den lokale backenden" was inaccurate, because the frontend is served by the local Next.js dev server (R314-08).

  The "Demoresultater (midlertidige)" subsection (C-2) stays unchanged. The README's offline claim is verified by MB1 before the implementation commit.
- **D7 — Story 1.16 M-2 and M-4 [APPROVED; G0-Q4]:** M-2 is run in G2 (MB9). M-4 needs Safari or Firefox on macOS (MB10). If the developer has no macOS access, a formal exception is proposed at G2 for the developer's decision. M-4 is never marked as passed without that observation, and its `issues.md` entry is never closed silently.
- **D8 — compatibility changes [APPROVED, Checkpoint 316: CC-21 items 1–3; item 3 by G0-Q1]:** see CC-21.

**CC-21 — authorized changes to existing tests (approved at G0, Checkpoint 316):**

| # | File and test | Existing assertion | Why | Proposed replacement | Still protected |
|---|---|---|---|---|---|
| 1 | `results-shell.test.tsx`, **S1** "Resultater's element children in D3 order" (`:141–165`) [APPROVED, D8] | the children's tags are `h2` then seven `div`s; `children[0]` is `#results-heading` with the heading text | D1 puts the h2 in a row wrapper | the children's tags are eight `div`s. `children[0]` has the class `demo-results-header`, and its element children are exactly the h2 (`id="results-heading"`, the heading text) and the `Tilbake til start` button, in that order. `children[1]`–`children[7]` are checked exactly as before. The test name keeps "(S1)" and gains "Story 1.21 heading row". | the notices, the tab list and the four panels in order; the heading's id and text |
| 2 | `quiz-css.test.ts`, the `section()` helper (`:96–100`), used by QR7, QR8, QR9 [APPROVED, D8] | the Story 1.20 section runs from `.quiz-list {` to the end of the file | Story 1.21 appends a section; QR7's frozen text moves the boundary "to that section's first rule (its anchor), exactly as `flashcards-css.test.ts` moves its end boundary" | add `NEXT_SECTION_ANCHOR = ".demo-results-header {"`. `section()` ends at `rules.indexOf(NEXT_SECTION_ANCHOR)`, with an assertion that it exists after the start, as `flashcards-css.test.ts:108–114` does. The header comment (`:14–17`) and the helper comment (`:95`) are updated to name the new boundary. | QR1–QR9 unchanged: six flat rules in order, no at-rule, no custom property, nothing after the last rule, `.quiz-list {` once and after D3a |
| 3 | the S4 focus-order assertions: `result-tabs.test.tsx` K7 (`:511`) and K8 (`:526`); `summary.test.tsx` PS4 (`:188`); `key-concepts.test.tsx` KP4 (`:489`); `flashcards.test.tsx` FP4 (`:615`, `:619`); `quiz.test.tsx` QP4 (`:747`, `:751`) [APPROVED, G0-Q1, Checkpoint 316; newly discovered at Checkpoint 313, not covered by D8; confirmed complete by the independent reviews at Checkpoints 314 and 315] | each lists the exact focus order starting `[button, <tab>, …]`, where `button` is `Vis eksempel` | D1 puts a focusable button before the tab list | in each of the eight assertions, `screen.getByRole("button", { name: "Tilbake til start" })` is inserted directly after `button`; nothing else changes. Three test names change to match the new order (R314-13), and no other name changes: K7 "Vis eksempel, then the selected tab, …" becomes "Vis eksempel, then Tilbake til start, then the selected tab, …"; PS4 "focus order: Vis eksempel, the Sammendrag tab, …" becomes "focus order: Vis eksempel, Tilbake til start, the Sammendrag tab, …"; KP4 "focus order: Vis eksempel, the Nøkkelbegreper tab, …" becomes "focus order: Vis eksempel, Tilbake til start, the Nøkkelbegreper tab, …". | every other element of each order, and its order; the `not.toContain` checks (PS5, KP5, FP6, QP5) are unchanged and need no change |
| 4 | `backend/tests/test_demo.py`, **`test_readme`**, the comment and the two assertions at `:858–860` only [APPROVED, Checkpoint 318; G1-317-01] | `# The backend demo endpoint exists; the frontend demo screen does not yet.`, then `"demo-endepunkt (POST /api/demo)" in text` and `"Demoskjermen i frontend, opplasting og generering av egne resultater kommer i senere stories" in text` | D6 replaces exactly the README sentences these assertions pin; the second is no longer true, because the demo screen exists (SV-21 7) | the comment becomes `# The demo screen exists (Story 1.21, D6); uploads and own generation come later.`; the assertions become `"I demomodus (standard) viser appen et ferdig eksempel basert på den medfølgende eksempelforelesningen" in text`, `"Opplasting og generering av egne resultater kommer i senere stories" in text` and `"Demoskjermen i frontend" not in text`. Nothing else in the test or the file changes. | lines `:849–857` (the temporary-fixture note, `samples/demo-ai-output.json`, the Claude Code drafting, no real run through the app's AI integration, the replacement duty, `samples/PROVENANCE.md`), line `:861` (the outdated "appen har ingen funksjoner ennå" stays absent) and lines `:862–866` (no sentence claims a real AI run) |

Items 1 and 2 were approved for drafting at Checkpoint 313 (D8). Item 3 is the consequence of D1 for six frozen tests in five files. The only alternative that avoids it is to place the button after the panels, which contradicts DESIGN.md:394 and EXPERIENCE.md T-1 ("one `Tab` reaches the results area (Ny fil)"). Item 3 was approved at G0 (G0-Q1, Checkpoint 316). Item 4 was added by the Checkpoint 318 amendment, approved by the developer (Option A, with the explicit supersession of the Story 1.13 D13 line-13 clause, SV-21 item 7).

**SV-21 — supersession and clarifications (approved at G0, Checkpoint 316; no earlier spec is edited):**
1. **Story 1.16 D3** (`spec-1-16…:147`): in demo S4, the first direct child of `Resultater` is the row `div.demo-results-header` holding the h2 and `Tilbake til start`. The notices, the tab list and the panels follow as direct children in the D3 order.
2. **Story 1.16 S1** (`:244`): as CC-21 item 1.
3. **Story 1.16 K7, K8; Story 1.17 PS4; Story 1.18 KP4; Story 1.19 FP4; Story 1.20 QP4:** each S4 focus order has `Tilbake til start` directly after `Vis eksempel` (G0-Q1, approved at Checkpoint 316).
4. **Story 1.20 QR7–QR9:** the Story 1.20 section ends at `.demo-results-header {`, as QR7's frozen text provides.
5. **`ResultTabs.tsx` and Story 1.16 D11 notes:** "reset when a new results session mounts ResultTabs again" now includes the path S4 → `Tilbake til start` → S1 → `Vis eksempel` → S4.
6. **Story 1.16 D9** (`spec-1-16…:167`): the guarantee that `Vis eksempel` keeps its DOM node (and so its focus) extends to the transition S4 → S1 through `Tilbake til start`. BS4 proves it (R314-07).
7. **Story 1.13 D13** (`spec-1-13-temporary-fixture-demo-connector-and-post-api-demo.md:94`): the README line-13 clause, "the backend demo exists and the demo screen comes later", described the state at Story 1.13. Story 1.21 D6 replaces it because the demo screen now exists. D13's temporary-fixture note and the README row at line 244, "contains the D13 note; no claim of a real AI run", stay in force unchanged. The Story 1.13 specification is not edited. This supersedes only that historical clause; every other Story 1.13 requirement stays binding (CC-21 item 4; approved by the developer at Checkpoint 318).

## Acceptance criteria

1. In demo S4, the row shows the heading and `Tilbake til start`; the button appears in no other state and not in real mode (BS1, BS2).
2. Pressing it returns to demo S1, with the unlocked upload bar and the guidance, and sends no request (BS3, BS5).
3. Focus moves to the same `Vis eksempel` node and never falls to `<body>` (BS4).
4. There is no dialog and no `beforeunload` listener; the status region is cleared and nothing is announced (BS6, BS7).
5. After a new `Vis eksempel`, Sammendrag is selected, the deck is on card 1 with the answer hidden, and every quiz answer is hidden; the results components are new mounts (BS8–BS11).
6. The flow works repeatedly and under React Strict Mode. Reset is ignored in S3 and S5 (in S1 it has no observable effect) (BS12–BS14).
7. The CSS has exactly the approved rule in the approved place; everything existing is unchanged (BR1–BR4; the whole suite passes).
8. The existing tests change only as CC-21 allows (BC1–BC4).
9. The README has exactly the D6 edits; C-2 is unchanged; U-1 stays open.
10. With the network off, Key Flow 2 works end to end from the README (MB1). The manual checklist and T-1 to T-3 are run, and the results are recorded in `docs/testing/test-notes.md`, with findings fixed or listed as unresolved (MB2–MB10).

## Proposed design

- **PD1 — `DemoProvider.tsx`:** `DemoFlow` gains `reset: () => void`.
  - `reset()` returns at once unless `stateRef.current.phase === "success"`. In `success` it calls `update({ phase: "idle" })` and then `announce("")`.
  - It touches no ref other than `stateRef` (through `update`), and no request id, controller or timer.
  - `reset` is a `useCallback`, added to the `useMemo` value and to its dependencies.
  - It is called only from the `Tilbake til start` click handler, as `start()` is called only from `Vis eksempel`'s.
  - The DemoProvider header comment and the `DemoFlow` doc comment are updated to describe it (R314-14).
- **PD2 — `DemoOutcome.tsx`:** the `success` branch renders `<div className="demo-results-header">` with the h2 (unchanged) and the button, whose `onClick` calls `reset()` and then `focusAfterStartupRecovery()`. The header comment is updated.
- **PD3 — `globals.css`:** exactly D2, appended at the end of the file.
- **PD4 — tests:** a new `frontend/__tests__/back-to-start.test.tsx` (BS1–BS14) using the shared `demo-fixtures.ts` helpers (BS13 uses its own minimal harness, see the row), and a new `frontend/__tests__/back-to-start-css.test.ts` (BR1–BR4) in the plain-string style of `quiz-css.test.ts`. Plus the CC-21 changes.
- **PD5 — README and test notes:** D6 and D5.

## I/O & Edge-Case Matrix

The page rows render `<Home />` with the recorded demo reply through `demo-fixtures.ts`. jsdom does not apply CSS or perform Tab navigation; layout, wrapping, visible focus and real keyboard use are the MB rows.

| Row | Setup | Expected |
|---|---|---|
| BS1 | demo S4 | `Resultater`'s first element child is `div.demo-results-header`; its element children are exactly `h2#results-heading.demo-results-heading` with the text `Eksempelresultater (ikke generert nå)`, then a `button` with `type="button"`, class exactly `button-secondary`, text and accessible name exactly `Tilbake til start`, no `disabled`, no `aria-disabled` and no other `aria-*` attribute |
| BS2 | S0 (`Starter …`), demo S1, demo S3, demo S5 (one Temporary and one Reload-required error), real mode | no element with the text `Tilbake til start` and no `.demo-results-header` |
| BS3 | demo S4, then a click on `Tilbake til start` | demo S1: the guidance text is shown; no `h2`, notice, tab list, tab panel, `.demo-results-header` or `Tilbake til start` in `Resultater`; the upload bar is exactly the unlocked S1 bar (class `upload-bar`, both selects natively disabled, no `dl`, no `Låst`); `Last opp` natively disabled; `Vis eksempel` has no `aria-disabled` |
| BS4 | as BS3, with `Tilbake til start` focused before the click. Before the click, the `Vis eksempel` node (`showExample()`) and the upload-bar root are captured, and a `focus` listener is added to that `Vis eksempel` node; it records `tilbake.isConnected` (the `Tilbake til start` button captured before the click) each time it fires | after the click, the listener has fired exactly once and recorded `true`: focus reached `Vis eksempel` while `Tilbake til start` was still in the document, so it moved in the click handler before the re-render and never through `<body>`. A version that moves focus in an effect after the S1 render records `false` and fails (R314-01). `document.activeElement` is that same `Vis eksempel` node; `showExample()` returns that same node; the upload-bar root is the same node as before the click |
| BS5 | as BS3 | the fetch mock's call count and `demoRequests()` are unchanged by the click; no timer is pending afterwards (`vi.getTimerCount()` is 0 after flushing) |
| BS6 | demo S4 after the `Resultatene er klare` announcement has been flushed; a region watcher started; then the click | the region's text is `""` immediately after the click and after flushing timers; the watcher records no non-empty text |
| BS7 | the whole flow S1 → S4 → `Tilbake til start` → S1. Spies on `window.addEventListener` and `window.confirm`. jsdom has no native `showModal` (R314-04), so the test defines `HTMLDialogElement.prototype.showModal` as a `vi.fn()` and removes it again afterwards, restoring the original environment. | no `beforeunload` listener is ever added; `confirm` and the `showModal` mock are never called; no `dialog` element exists |
| BS8 | demo S4, the Quiz tab selected; `Tilbake til start`; `Vis eksempel` and the recorded reply again | Sammendrag is selected (`aria-selected="true"`, `tabIndex` 0), the other tabs are not; only the Sammendrag panel is visible |
| BS9 | demo S4, Flashkort selected, `Neste` twice, `Vis svar`; `Tilbake til start`; `Vis eksempel` and the reply again; Flashkort selected | the counter reads `Kort 1 av 5`; the toggle reads `Vis svar` with `aria-expanded="false"`; the answer is hidden; `Forrige` is `aria-disabled="true"` |
| BS10 | demo S4, Quiz selected, items 2 and 5 revealed; `Tilbake til start`; `Vis eksempel` and the reply again; Quiz selected | every toggle reads `Vis svar` with `aria-expanded="false"` and every answer is hidden |
| BS11 | as BS9, with the tab list, the Flashkort panel's `.flashcard-deck` and the Quiz panel's `ol.quiz-list` captured before `Tilbake til start` | after the second results, none of the three captured nodes is connected to the document, and the new ones are different nodes (the results components were unmounted and mounted again) |
| BS12 | demo S4; the `Tilbake til start` button captured; both clicks dispatched inside one `act()` callback (`act(() => { button.click(); button.click(); })`), so both reach the handler before the re-render (two separate `fireEvent.click` calls would not: the detached button no longer reaches React) (R314-02) | no error is thrown; S1 is shown once; focus is on `Vis eksempel`; no request is sent; the region's text is `""` |
| BS13 | a dedicated minimal harness, not `renderHome`: `<StatusRegion />` plus `<DemoProvider><Harness /></DemoProvider>`, where `Harness` renders the phase and two buttons that call `start()` and `reset()` from their click handlers. (a) **S3:** `start()`, then `reset()` before the `Henter eksempel …` write has been flushed, then flush; then the recorded reply. (b) **S5:** `start()`, an error reply, then `reset()`. A `reset()` in S1 is not tested, because it would change nothing observable (R314-03). | (a) the region shows `Henter eksempel …` after flushing; the phase stays `loading`; the reply still produces `success`. (b) the phase stays `error` with the same error; the region is unchanged. |
| BS14 | the flow under React Strict Mode: S1 → S4 → `Tilbake til start` → `Vis eksempel` → S4 | exactly two demo requests in total; focus on `Vis eksempel` after the reset; `Henter eksempel …` and `Resultatene er klare` are each written to the region again in the second cycle; the second S4 shows the row and the button again |
| BR1 | CSS | (comments removed) `.demo-results-header {` occurs exactly once; between the closing brace of the `.quiz-item__answer-text` rule and `.demo-results-header {` there is only whitespace; only whitespace follows the `.demo-results-header` rule's closing brace. (raw CSS, comments kept) `/* --- Story 1.21:` occurs exactly once, after `.quiz-item__answer-text {` and before `.demo-results-header {` (R314-06) |
| BR2 | CSS | the rule's declarations are exactly, in order: `display: flex`, `flex-wrap: wrap`, `align-items: baseline`, `justify-content: space-between`, `gap: var(--space-3) var(--space-4)`; both tokens are defined in `:root` |
| BR3 | CSS | the Story 1.21 section has no at-rule, no custom property, no `width`/`height` property (exact names), no raw colour (`#`, `rgb(`, `hsl(`), no `!important`, no `outline`. `.demo-results-heading {` and `.button-secondary {` each still occur exactly once. `.demo-results-heading`'s declarations are exactly, in order: `margin: var(--space-4) 0 0`, `color: var(--color-text)`, `font-size: var(--font-demo-heading-size)`, `font-weight: var(--font-demo-heading-weight)`, `line-height: var(--font-demo-heading-line-height)` (R314-05; `.button-secondary` is already pinned exactly by `flashcards-css.test.ts`) |
| BR4 | CSS | no other rule anywhere in the file has a selector containing `demo-results-header` |
| BC1 | `results-shell.test.tsx` S1, as amended by CC-21 item 1 | as CC-21 item 1 |
| BC2 | `quiz-css.test.ts` `section()`, as amended by CC-21 item 2 | the section ends at `.demo-results-header {`; QR1–QR9 pass unchanged otherwise |
| BC3 | the eight focus-order assertions, as amended by CC-21 item 3 | each has `Tilbake til start` directly after `Vis eksempel` and is otherwise unchanged (G0-Q1, approved at Checkpoint 316) |
| BC4 | `backend/tests/test_demo.py::test_readme`, as amended by CC-21 item 4, run against the D6 README | it passes; it fails if either new D6 sentence is removed, if the obsolete "Demoskjermen i frontend" statement is reintroduced, or if any C-2 statement checked at `:849–857` or `:862–866` is removed or turned into a real-run claim; the lines at `:849–857`, `:861` and `:862–866` before the change (`:849–857`, `:862` and `:863–867` after it) are byte-for-byte unchanged |

</frozen-after-approval>

**Row count:** 22 rows (BS1–BS14, BR1–BR4, BC1–BC4): 21 approved at G0 (Checkpoint 316), and BC4 added by the Checkpoint 318 amendment.

## Code Map [APPROVED]

| File | Change |
|---|---|
| `frontend/components/DemoProvider.tsx` | `reset()` (PD1) |
| `frontend/components/DemoOutcome.tsx` | the heading row and the button (PD2) |
| `frontend/app/globals.css` | the D2 section at the end of the file |
| `frontend/__tests__/back-to-start.test.tsx` | new: BS1–BS14 |
| `frontend/__tests__/back-to-start-css.test.ts` | new: BR1–BR4 |
| `frontend/__tests__/results-shell.test.tsx` | CC-21 item 1 only |
| `frontend/__tests__/quiz-css.test.ts` | CC-21 item 2 only |
| `frontend/__tests__/result-tabs.test.tsx`, `summary.test.tsx`, `key-concepts.test.tsx`, `flashcards.test.tsx`, `quiz.test.tsx` | CC-21 item 3 only (G0-Q1, approved at Checkpoint 316) |
| `README.md` | D6 only |
| `backend/tests/test_demo.py` | CC-21 item 4 only: the comment and assertions at `:858–860` in `test_readme` (replaced by four lines: the comment and three assertions; Checkpoint 318 amendment) |
| `docs/testing/test-notes.md` | new, at the documentation step (D5) |
| `_bmad-output/implementation-artifacts/spec-1-21-back-to-start-and-demo-acceptance.md` | this spec |

That is 16 files: 4 new (`back-to-start.test.tsx`, `back-to-start-css.test.ts`, `docs/testing/test-notes.md`, this spec) and 12 modified (`DemoProvider.tsx`, `DemoOutcome.tsx`, `globals.css`, `results-shell.test.tsx`, `quiz-css.test.ts`, `result-tabs.test.tsx`, `summary.test.tsx`, `key-concepts.test.tsx`, `flashcards.test.tsx`, `quiz.test.tsx`, `README.md`, `backend/tests/test_demo.py`) (R314-12; Checkpoint 318 amendment). Deliberately unchanged: `DemoControls.tsx`, `focus-target.ts`, `StatusRegion.tsx`, `ResultTabs.tsx`, `FlashcardDeck.tsx`, `QuizList.tsx`, every other test and every earlier spec. G0-Q1 was approved at Checkpoint 316, so the five files of CC-21 item 3 and row BC3 stay in scope.

## Verification plan

### G1 — automated
- **Focused:** the two new test files, the seven changed frontend test files, and `backend/tests/test_demo.py::test_readme` (CC-21 item 4).
- **Full:** `npm test` three consecutive runs, `npx tsc --noEmit --incremental false`, `npm run lint`, `npm run build`, backend `uv run --no-sync pytest -q` (backend changed only by CC-21 item 4; expected 1,132). Run from the uppercase `C:\Users\…\frontend` path with the existing `maxWorkers: 8`; no timeout, assertion or configuration change.
- **Independent mutation checks** (a reviewer agent; scratch copies only; a control run first). Each must be killed; survivors are findings.
  - **Behaviour:**
    - `reset()` allowed in S3 or S5 (in S1 the mutant is equivalent and is not run, R314-03);
    - `reset()` sends a request, or leaves the region uncleared;
    - `reset()` announces a text;
    - focus not moved, or moved to the `h1` or the button row;
    - focus moved in an effect after the render (killed by BS4's `isConnected` record, R314-01);
    - the button rendered in S3 or S5;
    - the button natively disabled or `aria-disabled`;
    - `confirm()` or a `<dialog>` added;
    - a `beforeunload` listener added;
    - `ResultTabs` kept mounted in S1 (rendered hidden) or keyed so it does not remount;
    - the h2 moved out of the row, or the button placed before the h2;
    - the button text changed;
    - `type="button"` removed.
  - **CSS:**
    - each BR2 declaration changed or removed;
    - an extra declaration;
    - an at-rule wrapper;
    - the rule moved into the Story 1.20 section;
    - a second `.demo-results-header` rule;
    - `.demo-results-heading` changed, for example `margin: 0` or an added `overflow-wrap` (killed by BR3, R314-05);
    - a rule inserted between `.quiz-item__answer-text` and `.demo-results-header`, or the section comment removed or duplicated (killed by BR1).
  - **CC-21:** each amended assertion reverted, to show it now fails against the new markup.
  - **BC4 (README, CC-21 item 4):** on a scratch copy of the README:
    - remove the first new D6 sentence;
    - remove "Opplasting og generering av egne resultater kommer i senere stories";
    - reintroduce "Demoskjermen i frontend, opplasting og generering av egne resultater kommer i senere stories";
    - remove one C-2 statement (for example the temporary-fixture note);
    - add a sentence claiming a real AI run.

    `test_readme` must fail on each.

### G2 — manual (developer-reported)
Record the Windows build and Chrome version. Use the DevTools device toolbar and Console as in amendment NP. Where a row says "developer-reported", the developer's own observation is the evidence.

| Row | Check | Acceptance |
|---|---|---|
| MB1 | **Key Flow 2 with the network off** (AC 2). **Interpretation of AC 2, approved at G0 (G0-Q7, Checkpoint 316; R314-09):** dependency preparation happens online beforehand (`uv sync` and `npm install`, including `.env.local`); only the application runs offline. Disconnect the network at the OS level (record how). With the network off, run only `uv run uvicorn app.main:app --host 127.0.0.1 --port 8000` and `npm run dev`. Then follow D6's "Prøve demoen" steps: S0 → S1 → `Vis eksempel` → S4; browse all four tabs, the flashcards and the quiz; open at least two `PDF-side N` links; press `Tilbake til start`; press `Vis eksempel` again. | Every step works. Each link opens the sample PDF at page N in a new tab from `http://127.0.0.1:8000/api/demo/sample.pdf`. No external request is needed (DevTools Network shows only `localhost:3000` and `127.0.0.1:8000`). |
| MB2 | `Tilbake til start` with mouse, Enter and Space | Demo S1 every time, with no dialog. After the reset, reloading shows no leave warning. After each of mouse, Enter and Space, `document.activeElement` is `Vis eksempel` (Console). After Enter and Space the focus ring is visible. After a mouse click the ring may be absent because of Chrome's `:focus-visible` heuristic, and that is not a failure (R314-10). |
| MB3 | Reset in the browser: move to card 3 and reveal its answer, reveal quiz items 2 and 5, select Quiz; press `Tilbake til start` and then `Vis eksempel` | Sammendrag selected, card 1 with the answer hidden, all quiz answers hidden |
| MB4 | **T-1 keyboard walkthrough of the demo flow**, using the EXPERIENCE.md:270 criteria that apply to demo | After each action `document.activeElement` is never `<body>`. From `Vis eksempel` in S4, one Tab reaches `Tilbake til start`, and the next Tab the selected tab. The tab list is one Tab stop; arrows, Home and End work. Forrige/Neste keep focus at the deck ends. Click, Enter or Space on an aria-disabled control does nothing and sends no duplicate request. |
| MB5 | **T-1 reflow and text spacing for the new row** at 320, 375, 480, 481, 768 and 1280 CSS px, and with the WCAG 1.4.12 override at 320 and 768 | Overflow false (the amendment's expression). The row wraps without clipping or overlap; the button is at least 44px tall and its focus ring is fully visible. The rest of the page relies on the amendment's MP evidence (unchanged layout). |
| MB6 | **T-2 Lighthouse accessibility** (Chrome DevTools) on demo S1, S3 (network throttling), S4 for each of the four tabs, and S5 (backend stopped → `Mistet kontakten med serveren`) | Each score and each failure recorded; no failure left unexplained. Fixed, or listed as unresolved with a reason. |
| MB7 | **T-3 Windows Narrator with Chrome or Edge** (record which) | Developer-reported:<br>• `Henter eksempel …` and `Resultatene er klare` each announced once;<br>• the S5 error headline read once when focus moves to it;<br>• tabs announce name, selected state and count;<br>• Arrow, Home and End move between the tabs, and the newly selected tab is announced;<br>• entering a panel reads its visually hidden `h3` tab name;<br>• the locked bar reads `Låst` (in the `Opplasting og innstillinger` region) and the `<dl>` label/value pairs;<br>• `Tilbake til start` is announced as a button, and after pressing it focus lands on `Vis eksempel` and is announced.<br><br>Not applicable in demo (recorded as such): English voice for English results (demo results are `nb`) and the file pre-check message (Epic 2).<br><br>Already covered and not repeated: page links, the Nøkkelbegreper list, flashcards and quiz. The test notes cite that earlier Narrator evidence with its commits and environments: 1.17-M4 (`12dee31`), 1.18-M4 (`0864ce3`), 1.19-M4 (`a490efe`) and 1.20-M4 (`ffa89e1`; Chrome 158.0.8127.37, Windows 11 build 26300.10075) (R314-11). |
| MB8 | **Reduced motion:** DevTools Rendering → `prefers-reduced-motion: reduce`, with network throttling so S3 is visible | The loading indicator is static; the text `Henter eksempel …` stays |
| MB9 | **Story 1.16 M-2:** stop the backend; from S1 press `Vis eksempel` | S5 `Mistet kontakten med serveren`, and the upload bar is unlocked (no `Låst`, selects shown, no `dl`) |
| MB10 | **Story 1.16 M-4:** in Safari, or Firefox on macOS, a mouse click on a result tab | Focus stays on the clicked tab. If no macOS access is available, this row is **NOT TESTED** and a formal exception is proposed for the developer's decision (D7); it is never marked as passed. |

**Pass rules:**
- A mandatory failure in MB1–MB9 fails G2. A defect is fixed under a separately approved amendment, or listed as unresolved with the developer's approval (AC 10).
- MB10 resolves only by its observation or an approved exception.

### G3 — independent review
An independent reviewer that did not write the change reviews the diff against the frozen spec. It checks:
- scope: exactly the Code Map;
- every row, and that CC-21 stays limited to what is authorized;
- the focus timing and the reset lifecycle;
- the CSS placement and the unchanged existing rules;
- the README edits against D6 and C-2;
- the test-notes content against the developer's reported G2 results;
- the mutation results, plus additional targeted mutations;
- a fresh `npm test`, tsc and lint.

The developer then approves the exact staging list.

## Approval gates

- **G0: done (Checkpoint 316, 2026-11-28).**
  - Independent spec review at Checkpoint 314: PASS WITH FINDINGS, with one MAJOR finding.
  - Corrections at Checkpoint 315, with a targeted independent verification: PASS WITH FINDINGS, no blocking or major finding.
  - At Checkpoint 316 the developer approved G0-Q1 to G0-Q7, D1–D8, CC-21, SV-21, the 21 rows, MB1–MB10 and the Code Map.
  - The block is frozen with its SHA-256 recorded (see "Approval and freeze boundary"); `status` is `ready-for-dev`.
- **G1, G2, G3:** as in "Verification plan".
- **Documentation and close-out:**
  - After G3: this spec's Implementation Notes and Verification, `docs/testing/test-notes.md`, `issues.md` and a session log. The documentation may be committed on the story branch together with, or directly after, the implementation commit, so that one PR carries both.
  - After the merge: a close-out sets this spec's `status` to `done` and `sprint-status.yaml` to `1-21-back-to-start-and-demo-acceptance: done` (G0-Q6).

## Approval and freeze boundary

- **G0 done:** the developer formally approved the spec at Checkpoint 316 on 2026-11-28: G0-Q1 to G0-Q7, D1–D8, CC-21 items 1–3, SV-21 items 1–6, the 21 automated rows, MB1–MB10 and the 15-file Code Map. `status` is `ready-for-dev`. The approval authorizes freezing and the local spec commit only; implementation needs separate authorization.
- **Frozen block:** the sections from "Intent" to the end of "I/O & Edge-Case Matrix" are wrapped in `<frozen-after-approval …>…</frozen-after-approval>`. They include Boundaries, Strings, the affected requirements, the Decisions with CC-21 and SV-21, the acceptance criteria, the proposed design and the matrix. The block is preceded by the `<!-- APPROVED … -->` comment, which records two hashes:
  - the whole-file SHA-256 as corrected at Checkpoint 315, before the approval edits (`21e8e289240eb459b76497f52645e836a578c8698329314655886e33d2ec48ff`);
  - the frozen-block SHA-256 (`c05a9e2776d5d901868a1a9783bc5778d5618ba51c074ccef0394d884667906c`).

  Only the developer can change the frozen block.
- **Amendment (Checkpoint 318):** the developer approved Option A for G1-317-01 and, in a supplementary approval, SV-21 item 7.
  - Inside the block:
    - the out-of-scope list, Ask First and Never gain the one-file, one-test backend exception;
    - a new "Affected requirements" row;
    - CC-21 item 4 and the closing sentence;
    - SV-21 item 7;
    - acceptance criterion 8 (BC1–BC4);
    - the new row BC4.
  - Outside the block: the naming line, the freeze paragraph, the row count, the Code Map, the G1 plan and the mutation plan.
  - The frozen-block SHA-256 changed from `c05a9e2776d5d901868a1a9783bc5778d5618ba51c074ccef0394d884667906c` (21 rows) to `42d1e170c6dc32d8d1108d6875429ae9e1c97830ad50af3f4851ec7ac16bf408` (22 rows), recorded in the AMENDED comment. The block now ends at the BC4 row.
- **Frozen-block hash method (R235-01):**
  1. Normalise CRLF to LF.
  2. Take the lines from the one starting with `## Intent` through the last line matching `^\| (BS|BR|BC)\d+ \|`, inclusive. The `frozen-after-approval` marker lines and the blank lines around them are excluded.
  3. Join them with LF, without a trailing LF.
  4. Compute SHA-256 over the UTF-8 bytes.

  The frozen-block hash is not the whole-file hash; the whole-file hash changes with every edit outside the block.
- **Approval edits before hashing (Checkpoint 316):**
  - the 11 [DEV-DECIDED] markers, the [FOR-G0] markers and the bare OPEN and FOR-G0 inside combined brackets became [APPROVED] forms with their G0 decision (R315-01);
  - the five `[OPEN, G0-Q1]` markers and the CC-21 item 3 marker became `[APPROVED, G0-Q1, Checkpoint 316]`;
  - every "(subject to G0-Q1)" became "(G0-Q1, approved at Checkpoint 316)";
  - "(proposed)" was removed from the CC-21 and SV-21 headings;
  - D3's alternative is recorded as rejected, and CC-21's closing sentence records item 3's approval;
  - acceptance criterion 6 was reworded to "Reset is ignored in S3 and S5 (in S1 it has no observable effect)" (R315-02).

  No requirement, row, value or test strategy changed. R315-03 (review-history wording inside the block) was left unchanged by the developer's decision.
- **Outside the frozen block:** the Code Map, the verification plan (including MB1–MB10), the approval gates, the follow-ups, the G0 decisions and the later sections.

## Follow-ups and closure criteria

- **"Story 1.21 remount reset" (`issues.md`):** closes when BS9–BS11 pass in the implementation commit.
- **G-4 (`issues.md`):** the demo-flow part of the binding T-1 check is recorded by MB4–MB5. G-4 stays open for Story 3.6 (Key Flow 1, real mode).
- **Screen-reader follow-up (`issues.md`, Story 1.15 and 1.16 parts):** closes only if every listed item is positive. MB7 covers:
  - the `Henter eksempel …` and `Resultatene er klare` announcements;
  - the focus move to the error headline;
  - the tab pattern (names with counts, selected state, Arrow/Home/End, the visually hidden panel `h3`s);
  - the locked upload bar (`Låst` and the `<dl>` pairs).

  MB8 covers the directly observed static loading indicator under reduced motion. The Story 1.17–1.20 parts are already done; MB7 cites them. If any item is not positive, it stays listed.
- **Story 1.16 G2 (`issues.md`):** M-2 closes on a positive MB9. M-4 closes only on MB10's observation or an approved exception. Until then the entry stays open.
- **U-1:** stays open (AC 9). **R224-05:** stays open. **G3-283-01/02:** separate optional follow-ups.
- **Epic 1:** complete when this story is merged and closed out (`epics.md:353`). By G0-Q6, Story 1.21 and `epic-1` are set to `done` in `sprint-status.yaml` only at the close-out, after every applicable acceptance criterion and gate has been satisfied or explicitly dispositioned.

## G0 decisions (Checkpoint 316)

The developer formally approved all seven at G0 (Checkpoint 316, 2026-11-28), as presented at Checkpoint 315. The Checkpoint 314 Phase B decisions on Q1–Q6 had been approved in principle only.

- **G0-Q1 — CC-21 item 3:** approved. `Tilbake til start` is inserted directly after `Vis eksempel` in the eight focus-order assertions (K7, K8, PS4, KP4, FP4 ×2, QP4 ×2). Only K7, PS4 and KP4 are renamed; every other existing test requirement is preserved.
- **G0-Q2 — CSS:** approved exactly as reviewed: `display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: var(--space-3) var(--space-4);`.
- **G0-Q3 — focus:** approved. Focus moves synchronously through `focusAfterStartupRecovery()` in the `Tilbake til start` click handler, before the reset's re-render removes the button. The effect-based alternative is rejected.
- **G0-Q4 — M-4:** Windows testing is approved. If macOS access is unavailable, the M-4 exception is presented separately at G2 for explicit approval. This decision does not grant that exception in advance and does not authorize recording M-4 as passed.
- **G0-Q5 — README:** the corrected D6 wording is approved; the C-2 section stays unchanged.
- **G0-Q6 — tracking:** Story 1.21 and Epic 1 are marked `done` only at the close-out, after every applicable acceptance criterion and gate has been satisfied or explicitly dispositioned.
- **G0-Q7 — offline interpretation of AC 2:** approved. `uv sync`, `npm install` and `.env.local` are prepared while online beforehand. With the network disconnected, only the approved local start commands run and the demo walkthrough is completed (MB1).

## Implementation Notes

- **Implementation commit:** `9983dfd6f97eaf50517d4d04abca1abed01d9446` — feat(story-1.21): add Back to Start and demo acceptance, Checkpoint 322, 2026-11-29; parent `7ad79bc23257dd28c1fef26e0d851543f0c737f3` (the Checkpoint 318 amendment). 14 files, 702 insertions, 35 deletions: the Code Map without this spec and `docs/testing/test-notes.md`, which belong to the documentation step.
- **Design as approved:** `reset()` in `DemoProvider.tsx` (PD1), the heading row and the synchronous focus move in the click handler in `DemoOutcome.tsx` (PD2, D3), the exact D2 rule at the end of `globals.css`, D6 in `README.md` and CC-21 items 1–4. No deviation.
- **Spec history:** frozen at Checkpoint 316 (`f59e109`, 21 rows); amended and re-frozen at Checkpoint 318 (`7ad79bc`, 22 rows). The frozen block is unchanged by implementation and documentation.
- **Corrections after G3 (Checkpoint 321A):** only `back-to-start.test.tsx` and one comment in `DemoOutcome.tsx`; the compiled component code is identical. See G3 below.
- **Coverage limits:**
  - BS8–BS11 prove the complete S4→S1→S3→S4 cycle, not `reset()` in isolation: either the S1 or the S3 unmount alone satisfies them (G3-320-07).
  - BS12 proves that a pending announcement is cancelled for a double activation only (R321-02).
  - "Focus before reset" in the click handler is observably equivalent and survives.
- **Corrections to earlier records:**
  - The Checkpoint 318 report said that each of the 22 rows was backed by a caught mutation. That was wrong for BS8–BS11 (killed there only by general button mutants), and the focus checks in BS12 and BS14 were vacuous. Checkpoints 320 and 321A corrected both, with mutants that retain real state.
  - The amendment text committed as `7ad79bc` included the R318-01 and R318-02 edits, applied after the Checkpoint 318 review. The Checkpoint 320 reviewer checked the difference (G3-320-09).
  - The Checkpoint 317 report said that no Story 1.13 requirement was affected; corrected at Checkpoint 318 before the amendment (SV-21 item 7).

## Spec Change Log

- **2026-11-28 — draft (Checkpoint 313):** first draft on branch `story/1-21-back-to-start` (from `main` at `c60aa33`), from the Checkpoint 312 discovery and the developer's decisions D1–D8. Discovery for the draft found that D1 also changes the exact S4 focus order in six frozen tests (Story 1.16 K7 and K8, Story 1.17 PS4, Story 1.18 KP4, Story 1.19 FP4, Story 1.20 QP4), which CP312 had not listed. It is proposed as CC-21 item 3 and left [OPEN] (G0-Q1). Not reviewed, not approved, not committed.
- **2026-11-28 — independent spec review (Checkpoint 314):** a reviewer agent that did not write the draft reviewed it read-only, including implementing the design on a scratch copy and running the suite.
  - Verdict: **PASS WITH FINDINGS**: 1 MAJOR (R314-01), 13 MINOR (R314-02 to R314-14) and 3 NOTE (R314-15 to R314-17).
  - It confirmed the CC-21 list is complete: with the design applied, exactly 8 of 626 tests fail, all in the CC-21 items.
  - Under the draft's own rule, the MAJOR finding prevented combining the review with G0.
  - Draft SHA-256 at review: `f10a9d4f4b341d70bc0d810b23e99943456d31f1a11e37d752f89e90debc4c99`.
- **2026-11-28 — review findings applied (Checkpoint 315):** the developer accepted R314-01 to R314-17.
  - **BS4** records `Tilbake til start`'s connection when `Vis eksempel` receives focus (R314-01).
  - **BS12** dispatches both clicks in one `act()` (R314-02).
  - **BS13** uses a dedicated harness and timed S3 and S5 cases; the S1 mutant is dropped (R314-03).
  - **BS7** defines `showModal` as a mock (R314-04).
  - **BR3** pins `.demo-results-heading` (R314-05), and **BR1** checks placement by whitespace and the section comment (R314-06).
  - **Citation:** the same-node rule is Story 1.16 D9, now covered by SV-21 item 6 (R314-07).
  - **README:** the offline sentence is corrected (R314-08).
  - **Manual rows:** MB1 splits online preparation from the offline run and adds G0-Q7 (R314-09); MB2 makes the focus-ring rule realistic (R314-10); MB7 completes the screen-reader items and cites the earlier evidence (R314-11).
  - **Code Map:** the count is now 15 files (R314-12).
  - **CC-21 item 3:** the PS4 and KP4 test-name changes are authorized (R314-13).
  - **Wording:** PD1 (R314-14), D2 (R314-15), the freeze-marker list (R314-16) and D4 (R314-17) are clarified.

  The functional design is unchanged. Still a draft: not approved, not frozen, not committed. Whole-file SHA-256 after the corrections: `21e8e289240eb459b76497f52645e836a578c8698329314655886e33d2ec48ff`.
- **2026-11-28 — targeted independent verification (Checkpoint 315):** the Checkpoint 314 reviewer checked only the corrected areas on a scratch implementation. Verdict: **PASS WITH FINDINGS**, no blocking or major finding.
  - BS4 passes with the click-handler focus and fails the effect-based mutant (`expected [ false ] to deeply equal [ true ]`).
  - BS12's handler ran twice; BS13 kills the S3 and S5 guard mutants; BS7 runs in jsdom and restores the environment.
  - BR3 kills the `.demo-results-heading` mutants, and BR1 kills five invalid placements.
  - CC-21 is still complete: 8 known failures before it, 633/633 passing after it on the copy.
  - New findings: R315-01 (MINOR, freeze-marker coverage), R315-02 (NOTE, AC 6 wording), R315-03 (NOTE, optional).
- **2026-11-28 — Checkpoint 316: APPROVED by the developer (G0) and frozen.**
  - `status` changed from `draft` to `ready-for-dev`.
  - The DRAFT and REVISED comments were replaced by the APPROVED comment and a status line.
  - R315-01 and R315-02 were applied as listed under "Approval and freeze boundary"; R315-03 was left unchanged.
  - The `<frozen-after-approval>` markers were inserted.
  - Outside the block: the tag legend, the freeze paragraph, the row-count line, the Code Map heading and its item-3 row, the MB1 interpretation, the G0 bullet and the Epic 1 follow-up were updated; "G0 decisions" replaced the open questions, and "Approval and freeze boundary" was added.
  - Frozen-block SHA-256: `c05a9e2776d5d901868a1a9783bc5778d5618ba51c074ccef0394d884667906c` (21 rows).

  No requirement, row, value or test strategy changed. Committed alone at Checkpoint 316; no implementation.
- **2026-11-28 — Checkpoint 317 (implementation and G1, not committed):** the 13 implementation files were implemented. The frontend passed (647/647 three times; tsc, lint and build). Backend pytest failed 1 test, `test_demo.py::test_readme` (G1-317-01): a cross-story test dependency on Story 1.13 D13's README line-13 wording, missed at Checkpoints 312–315. G1 stopped for an amendment.
- **2026-11-28 — Checkpoint 318: amendment approved by the developer and re-frozen.**
  - **The root-cause assessment was corrected before amending:** the pinned wording comes from Story 1.13's frozen D13, not only from the test.
  - **Approved:** Option A (the original Checkpoint 318 authorization), and in a supplementary approval SV-21 item 7, superseding only D13's line-13 clause.
  - **Added:**
    - CC-21 item 4;
    - the one-file, one-test backend exception (out-of-scope list, Ask First, Never);
    - an "Affected requirements" row;
    - BC4 (22 rows);
    - the 16-file Code Map (4 new, 12 modified);
    - the G1 and mutation-plan wording.
  - **Targeted independent review:** PASS WITH FINDINGS.
    - R318-01: the out-of-scope list exception, applied.
    - R318-02: the line numbers after the change, applied.
    - R318-03: the re-freeze bookkeeping, done.

    On a scratch copy it showed:
    - the amended `test_readme` passes against the D6 README;
    - it fails when either new sentence is removed, when the obsolete sentence is reintroduced, when the temporary-fixture note is removed, or when a real-run claim is added;
    - the original test fails against the D6 README.
  - **Frozen-block SHA-256:** `c05a9e2776d5d901868a1a9783bc5778d5618ba51c074ccef0394d884667906c` → `42d1e170c6dc32d8d1108d6875429ae9e1c97830ad50af3f4851ec7ac16bf408`.

  Committed alone at Checkpoint 318; the implementation is not committed.

- **2026-11-29 — Checkpoint 322: gates accepted, implementation committed.** The developer approved G2 (PASS with two approved exceptions), G3 (PASS WITH FINDINGS) and MB7's alternative acceptance method. Implementation committed as `9983dfd`.
- **2026-11-29 — Checkpoint 323: documentation.** Outside the frozen block only: the status line, "Implementation Notes", this log and "Verification". `docs/testing/test-notes.md` created, `issues.md` updated, session log 963 written. `status` stays `ready-for-dev` until the closeout. No requirement, row, MB wording or hash changed.
- **2026-11-29 — Checkpoint 325 (closeout, administrative only):** PR #52 merged as `7b38ae4`. `status` `ready-for-dev` → `done`; the status line and the "Closeout" record under "Verification" updated. The frozen block, the 22 rows, the MB wording, the gate results, both approved exceptions and the follow-ups are unchanged. `sprint-status.yaml`: Story 1.21 and `epic-1` `done` (G0-Q6).

## Verification

### G0 (Checkpoint 316, 2026-11-28; amended at Checkpoint 318)
Approved and frozen at Checkpoint 316 with frozen-block SHA-256 `c05a9e2776d5d901868a1a9783bc5778d5618ba51c074ccef0394d884667906c` and 21 rows. Amended and re-frozen at Checkpoint 318: frozen-block SHA-256 `42d1e170c6dc32d8d1108d6875429ae9e1c97830ad50af3f4851ec7ac16bf408`, 22 rows.

### G1, automated (Checkpoints 317–321A): PASS
- **Checkpoint 317 (2026-11-28):** frontend passed; backend 1 failed, 1,131 passed (`test_readme`, G1-317-01). Resolved by the Checkpoint 318 amendment.
- **Checkpoint 318 (2026-11-28):** PASS.
- **Checkpoint 321A (2026-11-29):** full rerun on the final files, and the accepted evidence for the commit. Checkpoint 322 confirmed that the 14 files were identical and reran nothing.

| Check (Checkpoint 321A) | Result | Exit |
|---|---|---|
| `npm test`, three runs | 647/647 each (34.5 s, 36.3 s, 36.0 s); 626 before plus 21 new tests | 0 |
| `npx tsc --noEmit --incremental false` | no output | 0 |
| `npm run lint` | no findings | 0 |
| `npm run build` | compiled; 3/3 static pages; run in a scratch copy because the developer's dev server was in use | 0 |
| backend `uv run --no-sync pytest -q` | 1,132 passed | 0 |

**Mutation evidence** (scratch copies only):
- **Checkpoint 318, independent reviewer:** 71 mutations: 69 killed and 2 equivalent (reset in S1; a `ResultTabs` key only on the success branch). Its frontend control passed 647/647. The claim derived from it for BS8–BS11 is corrected under "Implementation Notes".
- **Checkpoint 320, G3 reviewer:** one mutant that only BS4 caught showed that the focus checks in BS12 and BS14 were vacuous (G3-320-02). Further non-equivalent mutants survived (G3-320-03 to 05), three of them all 647 tests: reset working only once, a pending announcement not cancelled, and an `onbeforeunload` handler in S4.
- **Checkpoint 321A:** every non-equivalent mutant that had survived, or been missed by its intended row, at Checkpoint 320 is killed by the intended rows. Keeping `ResultTabs` mounted through the cycle fails BS8–BS11; keeping only the tab, deck or quiz state fails exactly BS8, BS9 or BS10. The reviewer's first pass found R321-01, and its second pass verified the fix.
- **BC4:** `test_readme` fails on every planned README mutation; the original test fails against the D6 README.

### G2, manual (Checkpoints 319–322): PASS with two approved exceptions
Performed and reported by the developer, with ChatGPT's step-by-step guidance; Claude performed no manual check and has not seen the screenshots ChatGPT reviewed. Environment: Windows 11 26H2, build 26300.10075; Chrome 158.0.8127.88 (64-bit). The full evidence, its sources and its limits are in the [test notes](../../docs/testing/test-notes.md).

| Row | Disposition |
|---|---|
| MB1–MB6 | PASS |
| MB7 | **PASS WITH APPROVED EXCEPTION** |
| MB8, MB9 | PASS |
| MB10 | **NOT TESTED**: no macOS access; exception approved by the developer on 29 November 2026. Never recorded as passed. |

**MB7, exception approved by the developer at Checkpoint 322 (2026-11-29):**

> MB7, hidden-heading clause only: accepted by approved alternative evidence. (1) Developer-reported: in Windows Narrator with Chrome, H in scan mode read the Sammendrag h3. (2) Automated: Chrome's accessibility tree and rows P3 and P4 show the correct level 3 heading first in each of the four panels. Down Arrow did not read it. The Nøkkelbegreper, Flashkort and Quiz headings were not heard with Narrator. The remaining Narrator navigation behaviour is listed as unresolved, with the developer's approval.

- **Sources kept apart:** the Narrator observations are the developer's. The accessibility tree was read by Claude in a separate headless Chrome 158.0.8127.88 (Checkpoint 321B). P3 and P4 are Story 1.16 rows.
- **Basis:** acceptance criterion 10 and the G2 pass rule allow a finding to be listed as unresolved with the developer's approval. No frozen text changed.
- The follow-up criterion for the screen-reader item says that an item that is not positive stays listed. By the developer's decision the old entry is closed and this item stays listed as its own open issue (Story 3.6, T-3). It is not a confirmed product defect.

### G3, independent review (Checkpoints 320 and 321A): PASS WITH FINDINGS
A reviewer agent that did not write the change reviewed it against the frozen spec; it found no product defect. Its fresh runs at Checkpoint 320: Vitest 647/647 on a scratch copy; tsc and lint exit 0. Accepted by the developer at Checkpoint 322 with no open MAJOR finding. The test notes did not exist yet. The same reviewer checked them, with the other documentation, against the developer's reported results at Checkpoint 323: PASS WITH FINDINGS, no MAJOR (4 MINOR, R323-01 to 04; 5 NOTE, R323-05 to 09). R323-01 to 07 and 09 (earlier environments, mutation and log wording, the region-name limit, the checklist result, preparation, MB8 details, this paragraph) were applied. R323-08 (an optional reference to the WCAG 2.2 notes at `EXPERIENCE.md:274`) was not applied; D5 does not require it.

| Finding | Severity | Final disposition |
|---|---|---|
| G3-320-01 | MAJOR | Closed: the G2 evidence gaps were answered at Checkpoint 321B, and the last one (MB7's hidden heading) through the approved alternative acceptance method. |
| G3-320-02 | MINOR | Corrected, verified: BS12 and BS14 focus `Tilbake til start` before the reset. |
| G3-320-03 | MINOR | Corrected, verified: BS14 resets a second time. |
| G3-320-04 | MINOR | Corrected, verified: BS12 clicks before the announcement is written. |
| G3-320-05 | MINOR | Corrected, verified: BS7 checks `window.onbeforeunload`. |
| R321-01 | MINOR | Corrected, verified: BS7 also records every assignment of the handler (part of 05). |
| G3-320-06 | MINOR | Corrected, verified: a comment in `DemoOutcome.tsx`. |
| G3-320-08 | NOTE | Corrected, verified: BS13b marker; BS10 item 5. |
| G3-320-07, 09, 10 | NOTE | Accepted: 07 and 09 under "Implementation Notes"; 10 (only MB1 ran offline) in the test notes. |
| R321-02, 03, 04 | NOTE | Accepted without action: 02 under "Implementation Notes"; 03, a few contrived mutants fall outside the frozen rows; 04, BS7 could report a leftover handler at an earlier line. |

### Final acceptance (Checkpoint 322, 2026-11-29)
The developer approved G2, G3, both exceptions and the issue dispositions; the implementation was committed as `9983dfd`. Remaining: push, pull request, merge verification and closeout (`status: done`, `1-21-back-to-start-and-demo-acceptance: done` and `epic-1: done`; G0-Q6).

### Closeout (Checkpoint 325, 2026-11-29)
- **Pull request:** [#52](https://github.com/IBE160-2026/G42-eide/pull/52) "Story 1.21: Back to start and demo acceptance". Base `main` at `c60aa33`, head `story/1-21-back-to-start` at `63c0a332e9719ca1d71d39cb5218315118ac4f16`; 4 commits (`f59e109`, `7ad79bc`, `9983dfd`, `63c0a33`), 18 changed files, 1,526 insertions, 39 deletions. Created and merged by the developer in the GitHub web interface.
- **CI:** workflow run 46250105241 (`CI`, event `pull_request`, on `63c0a33`): Backend (pytest) success; Frontend (Vitest, including the production build) success.
- **Merge:** 2026-11-29 at 10:01:49Z as `7b38ae4b635898ed61568870b71fcd4a62836cdd`; first parent `c60aa33c7dca1b8d49c1ab84178a72f47d814902`, second parent the approved head. The merged tree equals the approved head's tree.
- **Epic 1:** complete per `epics.md:353` (approved sample PDF, Story 1.12; working offline demo, this story); all 21 stories are `done`. The retrospective stays `optional` and has not been performed.
- **Carried forward, open:** the Narrator Down Arrow follow-up (Story 3.6, T-3), Story 1.16 G2 (M-4), G-4, U-1, R224-05, the `DemoProvider` effect cleanup, G3-283-01 and G3-283-02.
