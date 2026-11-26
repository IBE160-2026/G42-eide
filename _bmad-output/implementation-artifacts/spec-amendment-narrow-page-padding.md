---
title: 'Cross-story amendment: narrow-viewport page padding'
type: 'amendment'
created: '2026-11-25'
status: 'ready-for-dev'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-20-quiz.md'
---

<!-- APPROVED at Checkpoint 297 (G0) by the developer on 2026-11-26: the cross-story narrow-page-padding amendment (NP). History: drafted at Checkpoint 294 from the developer's design decisions; independently reviewed at Checkpoint 295 (R295, PASS WITH FINDINGS); corrected at Checkpoint 296 (R295-01 to R295-09 applied, R295-10 accepted without change, G0-Q1 to G0-Q5 decided).
SHA-256 of the whole file as corrected at Checkpoint 296, before the approval and freeze edits: 959ebe089d29e1ea58cf103136052165edc3fe74ac3fb811feb8d2132c0c18ed.
SHA-256 of the frozen normative text from "## Intent" through the last row (NPC2) of the I/O & Edge-Case Matrix, after the approval edits listed in the Spec Change Log, by the R235-01 method: 8e11cd13ad139fd38371e7b55c768354312e805947cf7165029217dcede1b1cc.
Approved together:
- mechanism M-a1, a separate global @media (max-width: 480px) block placed directly after the base .page rule;
- the existing 480 CSS px breakpoint;
- page and header side padding of 16px (--space-4) at 480 CSS px or less, with the header's vertical padding kept at 12px (--space-3);
- the desktop layout, the base rules and the tokens unchanged;
- the Story 1.19 D3a block and FR11 unchanged, and Story 1.20 QR7 and QR8 unchanged;
- SV-NP 1–5;
- CC-NP 1–3, using rules.lastIndexOf(MEDIA_QUERY) as the D3a anchor;
- the 12 automated rows (NP1–NP9, NPF13, NPC1, NPC2);
- the manual checks MP1–MP8, with MP5's 167px ±1px width-calculation check kept separate from the developer's readability judgement;
- G0-Q1 to G0-Q5 as decided at Checkpoint 296;
- the five-entry Code Map (four implementation files, one new and three modified, plus this spec).
Freeze boundary: from "## Intent" through the last row (NPC2) of "## I/O & Edge-Case Matrix", inclusive; the <frozen-after-approval> marker lines are excluded from the hash; "## Code Map" and everything after it are outside the block. The block below is frozen: any change to it requires explicit renewed approval by the developer. This approval authorizes no implementation, test change, commit or push; those need separate checkpoints. -->

> **Status:** G0 approved and frozen at Checkpoint 297 (2026-11-26); `status: ready-for-dev`. Not yet committed; no implementation has started.

**How to read this spec.** Tags as in Stories 1.17–1.20:
- **[BINDING]** — an approved requirement from `epics.md`, `EXPERIENCE.md`, `DESIGN.md`, the PRD or the **frozen block** of an earlier approved spec, with its source;
- **[DEV-DECIDED]** — a design decision the developer made at Checkpoint 294 for drafting; **approved by the developer at G0 (Checkpoint 297, 2026-11-26) and now binding**;
- **[FOR-G0]** — a detail proposed by the author before G0; every such detail was **approved by the developer at G0 (Checkpoint 297, 2026-11-26)** and is now tagged **[APPROVED]**;
- **[OPEN]** — a question the developer had to decide before G0; all five (G0-Q1 to G0-Q5) were decided at Checkpoint 296 and approved at G0 (Checkpoint 297). No [OPEN] question remains.

**Naming:** this amendment is **NP** (narrow page padding). Its matrix rows are **NP1–NP9** (CSS) and **NPF13** / **NPC1–NPC2** (the authorized changes to existing tests). Its compatibility list is **CC-NP**, its supersession list **SV-NP**. Review findings will be cited as R*nnn*-*nn*.

**Freeze boundary and hash procedure (R235-01 method; R295-09):** the frozen block runs from "## Intent" through the last row (NPC2) of "## I/O & Edge-Case Matrix", inclusive. It was frozen at G0 (Checkpoint 297, 2026-11-26); see the APPROVED comment and "Approval and freeze boundary". It is wrapped in `<frozen-after-approval>` markers, as in Story 1.20 (`spec-1-20-quiz.md:491`); the marker lines lie outside the hashed range and are not part of the hash. Before hashing, every unresolved decision and provisional marker inside the boundary was resolved: no [OPEN] marker remains, each [FOR-G0] marker became [APPROVED], and "(proposed)" was removed from the CC-NP and SV-NP headings and from the row-count line. The hash is computed as follows:
1. Normalize CRLF to LF.
2. Take the lines from the line starting `## Intent` through the last line matching `^\| (NP|NPF|NPC)\d+ \|`.
3. Join them with LF, with no trailing LF.
4. Compute the SHA-256 of the UTF-8 bytes.

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem (Story 1.20 G2-D5-01, `issues.md`; Story 1.20 D5, `spec-1-20-quiz.md:163–202`):** at 320 CSS px the page's 48px side padding (Story 1.4 D-9) takes 96px, 30% of the viewport. With the result panel's 16px padding, the quiz list's 24px indent and the quiz card's 24px side padding, the quiz answer text is about **103px** wide; the developer recorded at Story 1.20 G2 (1.20-M2, Checkpoints 278–280, Chrome 158 on Windows 11) that at 320 CSS px the answer column is narrow, with several mid-word breaks, heavier with WCAG text spacing, and better from 375 CSS px (G2-D5-01). All mandatory reflow, zoom, text-spacing and target criteria passed; the problem is readability, not reflow. Story 1.19 found the same for the flashcard (about 94px), which D3a lifted to about 158px by narrowing the card padding only. Story 1.20 D5 option 2, approved at G0 (Checkpoint 259), chose to fix the cause, the page padding, in a separate cross-story amendment after the Story 1.20 merge and before Story 1.21.

**Approach:** one global narrow-viewport rule. At viewport widths of 480 CSS px or less, the page frame (`.page`) and the header band (`.app-header`) use 16px side padding instead of 48px; the header keeps its 12px vertical padding. Above 480 CSS px nothing changes. The rule reuses Story 1.19's 480 CSS px breakpoint and existing tokens only, and is placed directly after the base `.page` rule.

**Expected effect at 320 CSS px (estimates from the D5 width chain, box-sizing `border-box`):** the page content grows from 224px to 288px; a result panel's content from 192px to 256px (Sammendrag, Nøkkelbegreper); the quiz answer text from about 103px to about **167px**, the quiz question and toggle area from about 118px to about 182px; the flashcard text area (with D3a) from about 158px to about 222px. At 375 CSS px: panel content 311px, quiz answer about 222px, flashcard about 277px. These are estimates, recomputed from the CSS and confirmed by the independent review (Checkpoint 295); the manual checks measure.

**In scope:**
- one `@media (max-width: 480px)` block in `frontend/app/globals.css`, directly after the base `.page` rule, holding exactly the two rules of the CSS contract (D2);
- a new CSS test file for rows NP1–NP9;
- the authorized changes to existing tests in CC-NP (Story 1.19 FR13 renegotiated; FR12 and Story 1.20 QR9 test anchors made precise);
- the supersession and clarification list SV-NP, without editing any earlier spec.

**Out of scope (non-goals):**
- any change to a token value or a new token (`--padding-page-inline: 48px`, `--padding-header: 12px 48px` stay; D1);
- any other breakpoint, `clamp()`/`min()`/`vw`, container query or responsive variant; any change to the D3a block, the Story 1.19 or Story 1.20 sections, the quiz, flashcard, summary, key-concept, notice, upload-bar or tab CSS;
- any JavaScript, component, backend, API, fixture, dependency or configuration change;
- `DESIGN.md` and `EXPERIENCE.md` (the R224-05 follow-up records both breakpoint rules later);
- any edit to an earlier spec, including its frozen block, status or change log;
- `issues.md`, the session logs and `sprint-status.yaml` until the documentation and close-out steps;
- Story 1.21, the G3-283-01/02 test follow-ups and the final repository history audit.

## Boundaries & Constraints

**Always:**
- **[BINDING] Zoom, reflow, text spacing and targets** (UX-DR-38, `epics.md:278`; AF-11, AF-12, `EXPERIENCE.md:262–263`; `DESIGN.md:346, 356–359`): no two-dimensional scrolling at 320 CSS px; usable at 200% zoom; nothing clipped under the WCAG 1.4.12 text-spacing override; targets at least 24×24px and controls at least 44px tall. The amendment must keep every one of these at every listed width.
- **[BINDING] Story 1.19 D3a and FR11 stay exactly as approved** (`spec-1-19-flashkort.md:116–124, 241`): the D3a block `@media (max-width: 480px) { .flashcard { padding: var(--space-7) var(--space-4); } }` remains the last item of the Story 1.19 section, unchanged, and `flashcards-css.test.ts` FR11 passes unchanged. [DEV-DECIDED, Checkpoint 294, decision 7.]
- **[BINDING] Story 1.20 QR7 and QR8 stay unchanged** (`spec-1-20-quiz.md:362–363`): nothing is added to or after the Story 1.20 section; QR7/QR8 do not block an amendment implemented outside that section (Story 1.20 D5 consequences).
- **[BINDING] Base tokens and base rules unchanged:** `--padding-page-inline: 48px` and `--padding-header: 12px 48px` keep their values and their single definitions in `:root` (`globals-css.test.ts:10–14, 94–95`); the base `.page` rule keeps `padding-inline: var(--padding-page-inline)` and the base `.app-header` rule keeps `padding: var(--padding-header)` (`globals-css.test.ts:142–156`), so every width above 480 CSS px renders exactly as before.
- **[DEV-DECIDED] Mechanism M-a1** (Story 1.20 D5 "L6 mechanisms"): a separate global media query, not a shared block with D3a, not `clamp()`, not a token redefinition, not another breakpoint.
- **[DEV-DECIDED] Breakpoint:** exactly `(max-width: 480px)`, the existing D3a breakpoint; no new breakpoint value.
- **[DEV-DECIDED] Narrow padding:** 16px (`--space-4`) for the page and header side padding; the header's vertical padding stays 12px (`--space-3`, the value inside `--padding-header`).
- **[APPROVED] Existing tokens only;** no `!important`; no `width`/`height`; no raw colour.
- **[APPROVED] No other rule** anywhere in `globals.css` sets any `padding` property (shorthand or longhand) through a selector that contains the class `.page` or `.app-header`, so the base rules and this block are the only sources of those paddings (NP6).

**Ask First:** any change to a token; any breakpoint other than `(max-width: 480px)`; any padding value other than `--space-4` (side) and `--space-3` (header top/bottom); any additional selector in the block; any change to D3a, the Story 1.19 or 1.20 sections, or any other existing CSS rule; any change to an existing test beyond CC-NP; any change to `DESIGN.md` or `EXPERIENCE.md`.

**Never:** changes to `backend/`, `samples/`, `frontend/lib/*`, any component or page file, `package.json`/lockfiles/configuration, the frozen blocks or status of earlier specs, `issues.md`/session logs/`sprint-status.yaml` (outside their own approved steps). `_bmad-output/planning-artifacts/architecture/technology.md` is not a source.

## Strings

No user-visible text changes.

## Affected requirements (discovery, Checkpoint 294)

| Source | Statement | Effect of this amendment |
|---|---|---|
| Story 1.4 D-9 (frozen; `spec-1-4-page-shell-and-visual-foundation.md:42`) | "page side padding 48px (header 12px / 48px)" | **narrowed** at ≤ 480 CSS px to 16px side padding (header 12px / 16px); unchanged above 480 CSS px and as token values (SV-NP 1) |
| Story 1.4 triage item 13 (not frozen; `spec-1-4…:116`) | rejected narrow-screen handling because 320 px reflow held | historical; reversed for readability by D5 option 2 (SV-NP 4) |
| Story 1.19 FR13 (frozen; `spec-1-19-flashkort.md:243`) | "`@media (max-width: 480px)` occurs exactly once in `globals.css`" (implemented as `count(rules, MEDIA_QUERY) === 1` and `widthQueries480()` equal to one query, `flashcards-css.test.ts:388, 393`) | **renegotiated** to "exactly twice: this amendment's page-padding block and the D3a block"; every other FR13 clause unchanged (SV-NP 2; CC-NP 1) |
| Story 1.19 FR13, "it comes after the `.flashcard-nav` rule" (implemented as `rules.indexOf(MEDIA_QUERY) > navAt`, `flashcards-css.test.ts:397`) | position of D3a | **unchanged requirement, test anchor made precise:** `indexOf` would find the new, earlier block and fail; the test locates the D3a block (CC-NP 1) |
| Story 1.19 FR12 (frozen; `spec-1-19…:242`; CC-20 item 9 addition `flashcards-css.test.ts:383`) | `.quiz-list {` after the D3a block (`indexOf(".quiz-list {") > indexOf(MEDIA_QUERY)`) | **unchanged requirement;** with two blocks `indexOf(MEDIA_QUERY)` resolves to the new block, so the check still passes but no longer measures D3a; anchor made precise (CC-NP 2; G0-Q2 decided at Checkpoint 296) |
| Story 1.19 FR11 (frozen; `spec-1-19…:241`) | the Story 1.19 section ends with exactly one at-rule, D3a | **unchanged and still true:** the new block is outside the Story 1.19 section (`section()` runs from `.button-secondary {` to `.quiz-list {`) |
| Story 1.19 D3a and "No breakpoints decided, except D3a" (frozen; `spec-1-19…:60, 116–124`) | "this story adds exactly one width-based media query" | **unchanged** (a statement about what Story 1.19 adds); D3a's width estimates (94px → 158px at 320 CSS px) become historical (SV-NP 3) |
| Story 1.19 1.19-M2 (not frozen; `spec-1-19…:272–280`) | expected widths with D3a (about 158px at 320, 213px at 375); the 480/481 step of the card padding | re-run under this amendment (MP rows); the expected widths become about 222px / 277px |
| Story 1.20 D5 option 2 and its G0 approval (frozen; `spec-1-20-quiz.md:177–201`) | the amendment must renegotiate every affected frozen requirement and test (incl. D-9 and FR11/FR13 where applicable), verify header alignment and re-run 1.19-M2 and 1.20-M2 | **fulfilled by this spec** (SV-NP, CC-NP, MP rows) |
| Story 1.20 QR7, QR8 (frozen; `spec-1-20-quiz.md:362–363`) | Story 1.20 section: no at-rule; ends at the file end or a later approved anchor | **unaffected:** the new block lies before every story section |
| Story 1.20 QR9 (frozen; `spec-1-20-quiz.md:364`; `quiz-css.test.ts:242–257`) | `.quiz-list {` "after the D3a block's `@media (max-width: 480px)`" (`rules.indexOf(MEDIA_QUERY)`) | **unchanged requirement;** same anchor drift as FR12; test anchor made precise (CC-NP 3; G0-Q2 decided at Checkpoint 296) |
| Story 1.16 / 1.17 / 1.18 section scans (`results-css.test.ts` R7/R8 from `.notice-info {`; `demo-css.test.ts:140–148` from `.demo-banner {`; `summary-css.test.ts` and `key-concepts-css.test.ts` sections) | no width/height, raw colour, at-rule in their sections | **unaffected:** the block lies before `.notice-info {`, `.demo-banner {`, `.summary-text {` and `.key-concepts {` (verified by NP2) |
| `globals-css.test.ts` (Story 1.4) | tokens defined once (`:10–14`), exact values (`:94–95`), `.page` and `.app-header` base rules (`:142–156`; `ruleBody` matches the **first** `selector {`), whole-file forbidden patterns (`:234–246`) | **unaffected:** no token is declared in the block; the base rules precede the nested ones; no forbidden pattern is added |
| `demo-css.test.ts:41` | the reduced-motion block's exact text | unaffected |
| Story 1.16 G-4 note (`issues.md:25`) | at 320 px the result tab list wraps onto three rows "caused by the 48 px page padding" | expected to improve; recorded, not required (MP7) |
| `DESIGN.md:356`, `EXPERIENCE.md:280` (R224-05, `issues.md:75`) | "no breakpoints were decided" | still outdated; the R224-05 follow-up now covers both breakpoint rules (not edited here) |

**Consumers of the page and header padding** (`frontend/`): `--padding-page-inline` is used only by `.page` (`globals.css:191`, the `max-width` calc, and `:193`, `padding-inline`); `--padding-header` only by `.app-header` (`:165`). `.page` is the `<main>` element (`app/page.tsx:23`), holding the demo banner, the upload-and-settings section and the results section (notices, tab list, panels). `.app-header` is the `<header>` (`app/page.tsx:13`), whose `.app-header__inner` is centred at `--content-max-width` (`globals.css:168–174`). No other rule offsets these paddings (no negative margins or full-bleed elements). The `.page` `max-width` calc still uses the 48px token at ≤ 480 CSS px; it has no effect there, because the viewport is narrower than `960px + 96px`.

## Decisions

- **D1 — mechanism and tokens [DEV-DECIDED, Checkpoint 294]:** M-a1, a separate global `@media (max-width: 480px)` block overriding the two base rules with existing spacing tokens; no token value changes (the alternatives M-a2, M-b, M-c and M-d and their costs are in Story 1.20 D5's "L6 mechanisms" table).
- **D2 — CSS contract and placement [DEV-DECIDED; comment text decided at Checkpoint 296 (G0-Q4), in the style of the D3a comment `globals.css:782–783`]:**
  ```css
  /* Narrow viewports (480 CSS px or less): page and header side padding 16px
   * (cross-story amendment NP; Story 1.4 D-9 narrowed; Story 1.20 D5 option 2). */
  @media (max-width: 480px) {
    .page {
      padding-inline: var(--space-4);
    }

    .app-header {
      padding: var(--space-3) var(--space-4);
    }
  }
  ```
  - **Placement:** directly after the base `.page { … }` rule (`globals.css:190–194`) and its following blank line, before the comment `/* Form controls inherit the font (deferred from Story 1.4). */` and the `button, input, select, textarea` rule (comment and rule `:196–202`). This is the Story 1.4 page-frame area, before every later story section.
  - **Cascade (verified):** the overrides have the same specificity as the base rules (one class each, 0-1-0) and come later in the source than both base rules (`.app-header` at `:161`, `.page` at `:190`), so inside the query they win; outside it the base rules apply. No `!important`. No later rule in the file sets `padding` or `padding-inline` on `.page` or `.app-header` (discovery; guarded by NP6).
  - **Values (verified):** `--space-3: 12px` and `--space-4: 16px` (`globals.css:91–92`; `globals-css.test.ts:75–76`); `--padding-header: 12px 48px`, so the header's vertical padding stays 12px and only its side padding changes. The `.page` rule sets only `padding-inline`, so the page's block padding stays as it is (none).
  - **Header alignment:** at ≤ 480 CSS px both the header and the page content start 16px from the viewport edge; above 480 CSS px both keep 48px, as today.
  - **Boundary:** a viewport of exactly 480 CSS px uses 16px; 481 CSS px uses 48px, the same step as D3a. At 480 CSS px the result panel content is 416px; at 481 CSS px 353px (the step is expected and recorded, MP2).
- **D3 — test strategy [APPROVED]:** a new file `frontend/__tests__/page-padding-css.test.ts` for NP1–NP9, following the plain-string conventions of `flashcards-css.test.ts` and `quiz-css.test.ts` (comments stripped first; no escaped regular expressions; CRLF normalized); plus the CC-NP changes. jsdom does not apply CSS, so these rows prove the CSS text only; the computed padding, alignment, reflow and readability are the manual MP rows. NP6 is a structural text check of `globals.css` (selector lists and declaration names), not a complete CSS semantic analyzer. It does not evaluate attribute selectors such as `[class~="page"]`, element-only selectors, inline styles or other stylesheets; none of these exists today, and adding one needs the Ask First approval.
- **D4 — compatibility changes to existing tests [APPROVED; G0-Q2 decided at Checkpoint 296: CC-NP items 1–3 all apply]:** see CC-NP below.

**CC-NP — authorized changes to existing tests (approved at G0, Checkpoint 297):**

| # | File and test | Existing assertion | Why | Approved replacement | Still protected |
|---|---|---|---|---|---|
| 1 | `flashcards-css.test.ts`, **FR13** (lines 386–415) | `count(rules, MEDIA_QUERY)` is 1 (`:388`); `widthQueries480()` equals `[MEDIA_QUERY]` (`:393`); `rules.indexOf(MEDIA_QUERY) > navAt` (`:397`) | the file now holds two approved 480px blocks; `indexOf` finds the earlier page-padding block, before `.flashcard-nav` | `count(rules, MEDIA_QUERY)` is **2**; `widthQueries480()` equals `[MEDIA_QUERY, MEDIA_QUERY]` (exactly two 480px max-width queries in any spelling); the D3a position is taken as `rules.lastIndexOf(MEDIA_QUERY)` and must be after `navAt`; the first occurrence (`rules.indexOf(MEDIA_QUERY)`) must lie **before** `.notice-info {` (the page-padding block, NP2 cross-check). The test name (`:386`) changes "once" to "the D3a block (one of the two approved 480px queries)". The comments and assertion messages at `:387`, `:388` and `:391–393` ("occurs exactly once", "occurs once in globals.css", "no other media query … has a 480px max-width", "exactly one 480px max-width media query") are updated to say that exactly two approved 480px blocks exist: the page-padding block and D3a. Nothing else in FR13 changes | every other FR13 clause unchanged: exactly `(max-width: 480px)`; one nested `.flashcard` rule with exactly `padding: var(--space-7) var(--space-4)`; `--space-7`, `--space-4`, `--padding-flashcard` values; the base `.flashcard` padding; FR11 and `mediaBlock()` unchanged |
| 2 | `flashcards-css.test.ts`, **FR12** (line 383, the CC-20 item 9 addition) | `rules.indexOf(NEXT_SECTION_ANCHOR) > rules.indexOf(MEDIA_QUERY)` | with two blocks, `indexOf(MEDIA_QUERY)` resolves to the page-padding block, so the check no longer measures D3a (it still passes) | compare with `rules.lastIndexOf(MEDIA_QUERY)` (the D3a block) | the `.quiz-list {` single-occurrence check; `mediaBlock()` remains the precise guard |
| 3 | `quiz-css.test.ts`, **QR9** (line 245) | `const media = rules.indexOf(MEDIA_QUERY)` ("the D3a media block exists"), then `start > media` and balanced braces between them | as item 2: the anchor drifts to the page-padding block, and the check still passes without measuring D3a | `rules.lastIndexOf(MEDIA_QUERY)`; the comment says it is the D3a block | QR9's row text is unchanged; `.quiz-list {` once, after D3a, braces balanced, no quiz class before it |

Items 2 and 3 change no requirement: without them both tests keep passing, but they would no longer test what their frozen rows say. G0-Q2 was decided at Checkpoint 296: both are approved. All three items use `rules.lastIndexOf(MEDIA_QUERY)` as the one D3a anchor. This is robust:
- FR13's count of exactly two rules out a third block;
- FR13's "first occurrence before `.notice-info {`" catches the page-padding block being moved after D3a;
- FR11's `mediaBlock()` catches anything entering the Story 1.19 section.

**SV-NP — supersession and clarifications (approved at G0, Checkpoint 297; no earlier spec is edited):**
1. **Story 1.4 D-9** (`spec-1-4…:42`): the page side padding 48px and the header 12px / 48px apply above 480 CSS px; at 480 CSS px or less, the page side padding is 16px and the header 12px / 16px (this amendment). The D-9 token values are unchanged.
2. **Story 1.19 FR13** (`spec-1-19…:243`): "`@media (max-width: 480px)` occurs exactly once in `globals.css`" is replaced by "occurs exactly twice in `globals.css`: this amendment's page-padding block (after `.page`, before the story sections) and the D3a block (the last item of the Story 1.19 section)"; "the section has no second media block and no other at-rule" stays true for the Story 1.19 section. All other FR13 clauses and all of FR11 stay in force.
3. **Story 1.19 D3a width estimates** (`spec-1-19…:116, 124`, about 94px → 158px at 320 CSS px; 1.19-M2 `:274–275`): historical. With this amendment the expected widths are about 222px at 320 and 277px at 375 CSS px; D3a itself is unchanged and still needed (without it the flashcard would be about 158px at 320 CSS px).
4. **Story 1.4 triage item 13** (not frozen) and Story 1.16's G-4 note (`issues.md:25`): historical observations about the 48px padding at 320 CSS px.
5. **Story 1.20 D5**: option 2's "separate page-padding amendment" is this amendment; D5 and G2-D5-01 are not edited, and G2-D5-01 closes only under "Follow-ups and closure criteria".

## Acceptance criteria

1. At viewport widths of 480 CSS px or less, `main.page` has 16px left and right padding and `.app-header` has 16px left and right and 12px top and bottom padding (computed styles; MP2).
2. At viewport widths above 480 CSS px, both paddings are exactly as before (48px side; header 12px / 48px) (MP2, MP3; NP4, NP5).
3. The header content and the page content start at the same horizontal position at every tested width (MP4).
4. No horizontal overflow, clipping, overlap or lost content; visible focus; toggles and buttons at least 44px tall; links at least 24px; at every listed width, at 200% zoom and with text spacing (MP1–MP6; the 1.19-M2 and 1.20-M2 mandatory criteria).
5. The CSS contains exactly the approved block, in the approved place, with no other responsive override; D3a, FR11, the base rules and the tokens are unchanged (NP1–NP9, NPF13, NPC1–NPC2; the whole existing suite passes).
6. The developer judges the quiz and flashcard text readable at 320 and 375 CSS px, with and without the text-spacing override, under the G2-D5-01 criterion (MP5). MP5 also has a separate measurement: the quiz answer text is 167px ±1px wide at 320 CSS px with default text spacing. That measurement only verifies the width calculation; it is not evidence of readability.

## Proposed design

- **PD1 — CSS:** exactly D2, in one place; nothing else in `globals.css` changes.
- **PD2 — tests:** `page-padding-css.test.ts` (NP1–NP9) and CC-NP items 1–3. Helpers copied locally, as in the existing CSS tests (no shared module): comment stripping, `parseRules`, `declarations`, `count`, a 480px query finder equivalent to `widthQueries480()`.

## I/O & Edge-Case Matrix

All rows read `globals.css` as text with comments removed first; they prove nothing about computed styles, layout, wrapping or readability (MP rows).

| Row | Setup | Expected |
|---|---|---|
| NP1 | CSS | the file holds exactly **two** media queries with a `max-width` of 480px in any spelling (whitespace, case, numeric form; as `widthQueries480()`), and both are exactly `@media (max-width: 480px)`; the file holds exactly three `@media` at-rules (matched case-insensitively): these two and the existing `@media (prefers-reduced-motion: reduce)` block, whose text is unchanged; besides them, the only at-rule in the file (any `@` followed by a letter, case-insensitive) is the existing `@keyframes loading-indicator-turn` |
| NP2 | CSS | the **first** `@media (max-width: 480px)` (the page-padding block) comes after the base `.page {` rule's closing brace and before the first `button,` in the file (the form-control rule), and therefore before `.notice-info {`, `.demo-banner {`, `.summary-text {`, `.key-concepts {`, `.button-secondary {` and `.quiz-list {`; only whitespace lies between the end of the base `.page` rule and the block |
| NP3 | CSS | the block holds exactly two nested rules, in order: `.page` with exactly one declaration `padding-inline: var(--space-4)`, then `.app-header` with exactly one declaration `padding: var(--space-3) var(--space-4)`; no other nested rule, selector, at-rule or declaration; braces balanced and nothing after the second nested rule |
| NP4 | CSS | in the comment-stripped file, the substrings `.page {` and `.app-header {` each occur exactly **twice** (the base rule and the NP3 nested rule), the first occurrence being the base rule; the base `.page` rule's declarations are exactly `max-width: calc(var(--content-max-width) + 2 * var(--padding-page-inline))`, `margin: 0 auto`, `padding-inline: var(--padding-page-inline)`; the base `.app-header` rule's are exactly `background: var(--color-surface)`, `color: var(--color-text)`, `border-bottom: var(--border-header-rule) solid var(--color-primary)`, `padding: var(--padding-header)` |
| NP5 | CSS | `:root` defines `--padding-page-inline: 48px`, `--padding-header: 12px 48px`, `--space-3: 12px` and `--space-4: 16px`, each once; the block declares no custom property and uses only tokens defined in `:root` |
| NP6 | CSS | over every rule in the comment-stripped file (nested rules included; a rule's selector is the text after the last `{`, `}` or `;` before the rule's own `{`, trimmed), with each selector list split at commas and trimmed: exactly four rules have a selector containing `.page` or `.app-header` as a whole class token (not followed by `-`, `_`, a letter or a digit) **and** a declaration whose property starts with `padding` (shorthand or any longhand). Those four are the base `.app-header` rule, the base `.page` rule and the two NP3 nested rules. There is no `!important` anywhere in `globals.css`. (This is a structural text check, not a complete CSS semantic analyzer; D3) |
| NP7 | CSS | the D3a block is the **last** `@media (max-width: 480px)`, inside the Story 1.19 section (between `.button-secondary {` and `.quiz-list {`), and its text is unchanged: exactly one nested `.flashcard` rule with exactly `padding: var(--space-7) var(--space-4)` |
| NP8 | CSS | the block contains no `width`/`height` property (exact property name), no `#`, `rgb(`, `hsl(`, `vw`, `clamp(` or `min(`, no `.result-panel`, `:focus-visible` or `outline` |
| NP9 | CSS | the Story 1.20 section (from `.quiz-list {` to the end of the file) still holds no at-rule and the page-padding block is not inside the Story 1.17, 1.18, 1.19 or 1.20 sections (positions relative to their anchors) |
| NPF13 | `flashcards-css.test.ts` FR13, as amended by CC-NP 1 | exactly two `@media (max-width: 480px)`; `widthQueries480()` equals two copies; the D3a block (`rules.lastIndexOf(MEDIA_QUERY)`) after `.flashcard-nav`; the first occurrence before `.notice-info {`; all other FR13 assertions unchanged |
| NPC1 | `flashcards-css.test.ts` FR12, as amended by CC-NP 2 | `.quiz-list {` after the **last** `@media (max-width: 480px)` (D3a) |
| NPC2 | `quiz-css.test.ts` QR9, as amended by CC-NP 3 | `.quiz-list {` once, after the **last** `@media (max-width: 480px)` (D3a), braces balanced between them, no quiz class before it |

</frozen-after-approval>

**Row count:** 12 rows (NP1–NP9, NPF13, NPC1, NPC2), approved at G0 (Checkpoint 297).

## Code Map [APPROVED]

| File | Change |
|---|---|
| `frontend/app/globals.css` | add the D2 block (with its comment) directly after the base `.page` rule; nothing else |
| `frontend/__tests__/page-padding-css.test.ts` | new: rows NP1–NP9 |
| `frontend/__tests__/flashcards-css.test.ts` | CC-NP items 1–2 only: FR13, including its test name, comments and assertion messages (CC-NP 1), and FR12's anchor line `:383`; FR1–FR11 unchanged otherwise |
| `frontend/__tests__/quiz-css.test.ts` | CC-NP item 3 only (QR9's anchor); QR1–QR8 unchanged |
| `_bmad-output/implementation-artifacts/spec-amendment-narrow-page-padding.md` | this spec (frozen at G0; documentation later) |

Four implementation files (1 new, 3 modified) plus this spec. Deliberately unchanged: `globals-css.test.ts`, `results-css.test.ts`, `demo-css.test.ts`, `summary-css.test.ts`, `key-concepts-css.test.ts`, every component and page file, every earlier spec. G0-Q2 was decided at Checkpoint 296 (both anchor corrections approved), so `quiz-css.test.ts` stays in the map and all 12 rows apply. A "no" would have removed `quiz-css.test.ts` from the map and dropped CC-NP items 2 and 3, leaving 10 rows without NPC1 and NPC2.

## Verification plan

### G1 — automated
- **Focused:** `page-padding-css.test.ts`, `flashcards-css.test.ts`, `quiz-css.test.ts`, `globals-css.test.ts` and the other four CSS test files.
- **Full:** `npm test` **three consecutive runs**, `npx tsc --noEmit --incremental false`, `npm run lint`, `npm run build`, backend `uv run --no-sync pytest -q` (unchanged backend; expected 1,132). Vitest from the uppercase `C:\Users\…\frontend` path; the existing `maxWorkers: 8` configuration; no timeout, assertion or configuration change.
- **Independent mutation checks** (scratch copies outside the repository only; a control run first): breakpoint changed (479px, 481px, `30em`, `min-width`); header override removed; page override removed; `--space-3` used for the page or `--space-4` for the header's vertical padding; an extra declaration (for example `padding-block`, `margin`) or extra selector in the block; `!important` added; block moved after D3a, into the Story 1.20 section, or before the base `.page` rule; a second page-padding block; D3a altered (selector, value, removed); base `.page` or `.app-header` changed to the narrow value; a token value changed; a token redefined inside the block; a later rule overriding `.page` padding. Each must be killed by at least one NP/NPF/NPC row or an existing row; survivors are findings.
  - **Competing-override mutations (R295-01), each a later rule with a padding declaration:**
    - grouped selectors: `.page, .x { padding: 0 }` and `.x, .page { padding: 0 }`;
    - functional pseudo-classes: `:is(.page) { padding-inline: 0 }` and `.page:not(.x) { padding-inline: 0 }`;
    - compound and descendant selectors: `main.page { … }`, `.page.page { … }` and `body .app-header { padding: 0 }`;
    - `.page{ padding: 0 }`, with no space before the brace;
    - longhands: `.page { padding-left: 0 }` and `.app-header { padding-inline-start: 0 }`;
    - `!important` added to any declaration elsewhere in the file.
  - **Wrapper mutations (R295-05):**
    - the page-padding block wrapped in `@supports (display: block) { … }`;
    - a `.page` padding override inside `@supports` or `@container`;
    - `@MEDIA (max-width: 480px)` in upper case;
    - `@media screen and (max-width: 480px)`;
    - a padding override inside the reduced-motion block. This is also killed by `demo-css.test.ts:41`.

### G2 — manual (Chrome on Windows; developer-reported)
Record the Windows build and Chrome version. Widths with the DevTools device toolbar; console expressions:
- overflow: `({innerWidth, overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth})`
- paddings: `(() => { const p = getComputedStyle(document.querySelector('main.page')); const h = getComputedStyle(document.querySelector('.app-header')); return {page: [p.paddingLeft, p.paddingRight], header: [h.paddingTop, h.paddingRight, h.paddingBottom, h.paddingLeft], query: matchMedia('(max-width: 480px)').matches}; })()`
- alignment: `(() => { const page = document.querySelector('main.page'); const left = page.getBoundingClientRect().left + parseFloat(getComputedStyle(page).paddingLeft); return {header: Math.round(document.querySelector('.app-header__inner').getBoundingClientRect().left), page: Math.round(left)}; })()`
- quiz answer text width: `[...document.querySelectorAll('.quiz-item__answer-text')].filter(e => e.offsetParent).map(e => Math.round(e.getBoundingClientRect().width - 15))` (minus the 3px rule and 12px indent)

| Row | Check | Measurable acceptance | Developer-reported |
|---|---|---|---|
| MP1 | demo S4 at 320, 375, 480, 481, 768, 1280 CSS px | `overflow` false at each width | — |
| MP2 | paddings at 480 and 481 (and 320, 768) | ≤ 480: page `16px 16px`, header `12px 16px 12px 16px`, query `true`; ≥ 481: page `48px 48px`, header `12px 48px 12px 48px`, query `false` | the 480/481 step looks as expected (recorded, not failed) |
| MP3 | 768 and 1280 CSS px | paddings as before the amendment | the layout looks as before |
| MP4 | header and content alignment at 320, 375, 480, 481, 768 and 1280 CSS px | `header` equals `page` (±1px) at each width; expected left edge 16px at 320, 375 and 480; 48px at 481 and 768; 160px at 1280 (where the `.page` max-width centring applies) | logo and title visually aligned with the content edge |
| MP5 | **readability (G2-D5-01)** at 320 and 375 CSS px, all five quiz answers revealed, flashcards 1 and 5 revealed, with and without text spacing | **width check, default text spacing:** quiz answer text width at 320 CSS px is 167px ±1px. This verifies the width calculation only; it is not evidence of readability. | the developer judges the quiz questions and answers and the flashcard term and answer readable as continuous text at 320 and 375 CSS px, with and without the text-spacing override; mid-word breaks of the longest compound words may remain and are recorded, not failed |
| MP6 | 1.20-M2 and 1.19-M2 mandatory criteria at all six widths, at 200% zoom (record window width and `innerWidth`) and with the WCAG 1.4.12 text-spacing override at 320 and 768 CSS px. Add one **real-browser zoom case** where the query matches: browser zoom 400% on a window that should give about 320 CSS px (about 1280px wide). Record the actual window width and `innerWidth`, `matchMedia('(max-width: 480px)').matches`, the overflow result and visual observations. Do not assume the physical window width gives an exact CSS viewport width; the media query width includes the scrollbar, the layout width does not. | no overflow, no clipping/overlap/lost content (including list numbers), toggles and nav buttons ≥ 44px, links ≥ 24px, visible focus on a toggle, a nav button and a revealed link. In the 400% case, `matches` is true and `overflow` is false; if `innerWidth` is above 480, the window is adjusted and the case repeated | visual observations in the 400% case |
| MP7 | other content at 320 and 375 CSS px: demo banner, upload bar (S1 and locked S3/S4), notices, result tab list, Sammendrag, Nøkkelbegreper | `overflow` false; tabs and buttons ≥ 44px | nothing clipped or overlapping; the tab list wraps as needed (its number of rows is recorded, not required); Sammendrag and Nøkkelbegreper look as before apart from the wider column |
| MP8 | keyboard sanity at 320 CSS px | — | Tab order unchanged; focus ring fully visible at the narrower page edge (16px from the viewport, 2px offset) |

A mandatory criterion failing in MP1–MP4, MP6 or MP7 fails G2. If MP5's width check gives a value outside 167px ±1px, the width calculation is wrong: work stops to investigate the discrepancy before the readability judgement is used. That result says nothing about readability either way. MP5's judgement decides G2-D5-01: if the developer judges the text still not readable, G2-D5-01 stays open and work stops for a new developer decision; no ad-hoc CSS.

### G3 — independent review
An independent reviewer that did not write the change reviews the diff against the frozen spec: scope (exactly the Code Map), every row, CC-NP limited to what is authorized, the cascade and placement, the unchanged tokens, D3a and base rules, the mutation results (and additional targeted mutations), and a fresh `npm test`, tsc and lint. Then the developer approves the exact staging list.

## Approval gates

- **G0: done (Checkpoint 297, 2026-11-26).** An independent spec review came first (Checkpoint 295, PASS WITH FINDINGS), with corrections applied at Checkpoint 296, where the open questions were also decided. At Checkpoint 297 the developer approved the CSS contract, CC-NP, SV-NP, the 12 rows, MP1–MP8 and the Code Map. The block is frozen with its SHA-256 recorded (see "Approval and freeze boundary"); `status` is `ready-for-dev`.
- **G1, G2, G3:** as in "Verification plan".
- **Documentation and close-out:** after G3 and the implementation commit: this spec's Implementation Notes and Verification; `issues.md` (G2-D5-01, G-4, R224-05) and a session log; then PR, merge and a close-out (`sprint-status.yaml` stays unchanged: it has no entry for this amendment; G0-Q5, Checkpoint 296).

## Approval and freeze boundary

- **G0 done:** the developer formally approved the corrected spec at Checkpoint 297 on 2026-11-26, covering:
  - mechanism M-a1 and the existing 480 CSS px breakpoint;
  - page and header side padding of 16px at 480 CSS px or less, with the header's vertical padding at 12px;
  - the desktop layout and the base tokens unchanged, and the Story 1.19 D3a block unchanged;
  - SV-NP 1–5 and CC-NP 1–3;
  - the 12 automated rows and the manual checks MP1–MP8;
  - G0-Q1 to G0-Q5 as decided at Checkpoint 296;
  - the five-entry Code Map;
  - the corrections R295-01 to R295-09, with R295-10 accepted without change.

  `status` is `ready-for-dev`. The approval authorizes freezing only; committing and implementation need separate authorization.
- **Frozen block:** the sections from "Intent" to the end of "I/O & Edge-Case Matrix" are wrapped in `<frozen-after-approval …>…</frozen-after-approval>`. They include Boundaries, Strings, the affected requirements, the Decisions with the CSS contract, CC-NP and SV-NP, the acceptance criteria, the proposed design and the matrix. The block is preceded by the `<!-- APPROVED … -->` comment, which records two hashes:
  - the whole-file SHA-256 as corrected at Checkpoint 296, before the approval edits (`959ebe089d29e1ea58cf103136052165edc3fe74ac3fb811feb8d2132c0c18ed`);
  - the frozen-block SHA-256 (`8e11cd13ad139fd38371e7b55c768354312e805947cf7165029217dcede1b1cc`).

  Only the developer can change the frozen block.
- **Frozen-block hash method (R235-01, R295-09):**
  1. Normalise CRLF to LF.
  2. Take the lines from the one starting with `## Intent` through the last line matching `^\| (NP|NPF|NPC)\d+ \|`, inclusive. The `frozen-after-approval` marker lines and the blank lines around them are excluded.
  3. Join them with LF, without a trailing LF.
  4. Compute SHA-256 over the UTF-8 bytes.

  The frozen-block hash is not the whole-file hash; the whole-file hash changes with every edit outside the block.
- **Approval edits before hashing (Checkpoint 297):**
  - each [FOR-G0] marker inside the block became [APPROVED];
  - "(proposed)" was removed from the CC-NP and SV-NP headings and from the row-count line;
  - the CC-NP column "Proposed replacement" became "Approved replacement";
  - the tag legend and the freeze-boundary paragraph above the block were updated.

  No requirement, row, value or test strategy changed.
- **Outside the frozen block:** the Code Map, the verification plan (including MP1–MP8), the approval gates, the follow-ups, the G0 decisions and the later sections.

## Follow-ups and closure criteria

- **G2-D5-01:** closes only when all of the following hold, recorded at the documentation step:
  - the approved implementation passes G1;
  - the mandatory criteria of MP1–MP4 and MP6–MP8 pass;
  - MP5's width check is 167px ±1px, which verifies the calculation only;
  - the developer's MP5 readability judgement is positive, with and without text spacing.
- **G-4 (`issues.md:25`):** receives the MP evidence; stays open for the binding T-1 checks in Stories 1.21 and 3.6.
- **R224-05 (`issues.md:75`):** stays open; `DESIGN.md:356` and `EXPERIENCE.md:280` must record both breakpoint rules (D3a and this amendment) at their next approved revision.
- **G3-283-01, G3-283-02:** separate optional follow-ups; not touched.
- **Screen-reader follow-up, Story 1.16 G2, Story 1.21 remount reset:** unchanged and open.
- **Story 1.21** stays `backlog` until this amendment is merged and closed out.
- **Final repository history audit:** a separate pre-submission task.

## G0 decisions (Checkpoint 296)

The developer decided all five questions at Checkpoint 296, after the independent review (Checkpoint 295). At Checkpoint 296 these decisions authorized draft corrections only. All five were then formally approved at G0 (Checkpoint 297).

- **G0-Q1 — spec location and naming:** this standalone file `spec-amendment-narrow-page-padding.md`; no earlier spec is edited.
- **G0-Q2 — FR12 and QR9 anchors:** both anchor corrections (CC-NP items 2 and 3) are approved, with `rules.lastIndexOf(MEDIA_QUERY)` used consistently in CC-NP items 1–3.
- **G0-Q3 — MP5:** the earlier 160px minimum is withdrawn as arbitrary (R295). It is replaced by a measured quiz answer text width of 167px ±1px at 320 CSS px with default text spacing. That measurement verifies the width calculation, not readability. The developer's readability judgement, with and without text spacing, is kept as a separate criterion.
- **G0-Q4 — comment text:** the reviewer's revised comment in the style of D3a (D2).
- **G0-Q5 — tracking:** `sprint-status.yaml` stays unchanged; the amendment is recorded in this spec and the session log.

## Spec Change Log

- **2026-11-25 — draft (Checkpoint 294):** first draft on branch `amendment/narrow-page-padding` (from `main` at `e272825`), from the developer's Checkpoint 294 decisions, Story 1.20 D5 (option 2 and its L6 mechanisms), G2-D5-01, Story 1.4 D-9, Story 1.19 D3a/FR11/FR12/FR13, Story 1.20 QR7–QR9, `globals.css`, the CSS tests and `issues.md` (G-4, R224-05). Discovery found that, besides FR13's count, FR13's position check (`indexOf`) would fail and that FR12 and QR9 would keep passing but drift to the new block (CC-NP 1–3). Not reviewed, not approved, not committed.
- **2026-11-25 — independent spec review (Checkpoint 295):** an independent reviewer agent that did not write the draft reviewed it read-only. Verdict **PASS WITH FINDINGS**: no blocking findings; R295-01 to R295-04 should be fixed, R295-05 to R295-07 are optional, R295-08 to R295-10 are notes. It confirmed the line references, the cascade, the 480/481 boundary, the header/page alignment at all six widths and the width calculations. Draft SHA-256 at review: `2cda23fb0203162448356c0b5bb02a5a402eb8b9eeb47b553e338bebc78bc3f9`.
- **2026-11-25 — review findings resolved (Checkpoint 296):** the developer accepted R295-01 to R295-09 (R295-10: no change) and decided G0-Q1 to Q5:
  - **NP6** became a structural selector-list check covering grouped, compound, functional pseudo-class and nested selectors, whole class tokens, all padding properties, and no `!important` anywhere in the file (R295-01).
  - **NP4** now counts each base-rule selector string exactly twice in the comment-stripped file (R295-02).
  - **CC-NP 1** uses only `rules.lastIndexOf(MEDIA_QUERY)` and authorizes the FR13 test-name, comment and message updates (R295-03).
  - **The Code Map conditional** was corrected (R295-04).
  - **NP1** now counts exactly three `@media` rules case-insensitively, with `@keyframes loading-indicator-turn` as the only other at-rule (R295-05).
  - **MP4** checks six widths with their expected left edges (R295-06).
  - **MP6** has a real-browser 400% zoom case (R295-07).
  - **The form-control reference** is now `:196–202` (R295-08).
  - **The freeze procedure** was spelled out (R295-09).
  - **MP5's 160px minimum** became a 167px ±1px width-calculation check, with the readability judgement kept separate (G0-Q3).
  - **The CSS comment** follows the D3a style (G0-Q4).
  - **Mutation plan:** the competing-override and wrapper mutations were added.

  The CSS rules themselves are unchanged. Still a draft: not approved, not frozen, not committed. Whole-file SHA-256 after the corrections: `959ebe089d29e1ea58cf103136052165edc3fe74ac3fb811feb8d2132c0c18ed`.
- **2026-11-26 — Checkpoint 297: APPROVED by the developer (G0) and frozen.**
  - `status` changed from `draft` to `ready-for-dev`.
  - The DRAFT and REVISED comments were replaced by the APPROVED comment and a status line.
  - Inside the frozen block, the approval edits listed under "Approval and freeze boundary" were made: [FOR-G0] became [APPROVED], "(proposed)" was removed, and the CC-NP column was renamed.
  - The `<frozen-after-approval>` markers were inserted.
  - Outside the block: the tag legend, the freeze-boundary paragraph, the Code Map tag and the G0 bullet were updated, and "Approval and freeze boundary" was added.
  - Frozen-block SHA-256: `8e11cd13ad139fd38371e7b55c768354312e805947cf7165029217dcede1b1cc` (12 rows).

  No requirement, row, value or test strategy changed. Not committed; no implementation.

## Verification

- **G0 (Checkpoint 297, 2026-11-26):** approved and frozen. Frozen-block SHA-256 `8e11cd13ad139fd38371e7b55c768354312e805947cf7165029217dcede1b1cc`; 12 rows. Not yet committed.
- **G1, G2, G3:** no result yet; implementation has not started.
