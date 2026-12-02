---
title: 'Story 2.6: Generate and see my results'
type: 'feature'
created: '2026-12-01'
status: 'done'
route: 'dispatch'
review_loop_iteration: 2
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/EXPERIENCE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-5-choose-a-file.md'
---

<!-- APPROVED and frozen at Checkpoint 350 (2026-12-01) by the developer, with Q1-Q8 decided there, after an independent review (Checkpoint 349) and an independent re-review (Checkpoint 350).
Freeze edits since Handover A: the decisions' approved forms and limits, backend messages only for the 18 known codes (Q7), and RR-01 to RR-09. Whole file as presented at Handover A: 40326e9edd2b2a89ba4d679086f1ea2599006c79c824a67587638a8a9d34f884 (frozen block then 4e053ae08f709e9757148296e322c5d6382d5eb2443909e85e58d634db3e3697).
Frozen-block SHA-256 (R235-01: CRLF to LF, the lines from "## Intent" through the last line matching ^\| GR\d+ , joined with LF, no trailing LF, UTF-8): bb90e6451848bf8a4ee66d23f7ccd1062ec5723ab64cf1e805c1864357b929ed; 34 rows (GR1-GR34). The marker lines are excluded. -->

> **Status:** approved and frozen at Checkpoint 350 (2026-12-01). Implemented as `217ed6b`; merged into `main` as `daf6153` via PR #59 (2026-12-01); `status` is `done` since the closeout carried on Story 2.7's branch.

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** in real mode `Generer` is available with a valid file but starts nothing (Story 2.5 Q5), so the student gets no study material.

**Approach:** one press sends the file and settings once to `POST /api/generate`, locks the bar, shows the wait, and shows validated results with the Epic 1 components. Frontend only.

**Out of scope:** page links and object URLs (2.7); the texts, availability and exits per error code (2.8, 2.9); `Ny fil`, the not-saved note and the leave warning (2.10); setup guide and acceptance (2.11); a retry of any kind.

## Verified facts

1. **Backend** (`api/generate.py`): parts `file` (with a file name), `course_code`, `detail_level`, `output_language`; unknown or repeated parts → `invalid_request`; an empty text part is unset. Course code: control characters removed, trimmed, at most 100 characters. Success `{mode, results, skipped_pages}`. Success or failure is decided by `error_code`, never by the status (AD-11).
2. **Timeouts** are per network operation: counting 20 s, generation 90 s, both configurable without an upper bound and not exposed in `/api/status`. There is no hard bound on a pass. Aborting in the browser does not stop a pass that has started. Existing backend tests cover: the two timeouts and their connect limit reach the SDK (RC19), no SDK retry, and the pass lock is released after success, failures and unexpected exceptions. Simulated timeouts end the pass as `ai_unavailable` with one request and release the lock (RC8, RC20, RC21); a client that leaves does not stop the pass (CG22). No test lets a real timer expire, and there is no promise about a total duration.
3. **Reuse:** `isGenerationResponse` (exact keys, texts, pages), `isErrorEnvelope`, `ResultTabs` and its four panels, `ResultNotices`, `ErrorIcon`, `LockIcon`, `FileChip`, `announce`, and the CSS for the locked bar, loading, error state and results heading. `pdfSource={null}` renders no links.
4. **Prototype** (scratch): type check of product code, lint and build pass; 839 of 844 existing tests pass; the five failures, and one more test that no longer type-checks, all assert the Story 2.5 interim (CC-26).
5. **Prototype in Chrome 158** against a synthetic local server: eight held `Enter` presses and three synchronous clicks each give one POST; focus stays on `Generer`; a 307 is not followed; the four parts, read by the backend's own parser and `read_generation_inputs`, are correct for names with æøå, CJK, emoji, U+202E, `;`, `=`, quotes and `%22`, and for an empty file. No cookie is sent; nothing is stored or logged. No overflow at 320, 480 and 1280 px with a 130-character name and a 100-character course code. A file changed after it was chosen is sent with its new contents in this Chrome.
6. **Chrome can resend a POST by itself.** When a connection that was already open (kept alive, or opened in advance and unused) is closed before any reply byte, Chrome sends the same POST again without the page knowing. Measured: a resend at 0 and 3 s after `/api/status`, none at 6 and 12 s; in the independent review also after 30 s on an unused open connection, for instance after an aborted request, which is what React Strict Mode produces under `npm run dev`. While the first pass runs, a resend gets `generation_in_progress`. A duplicate paid pass needs a connection dropped without a reply **and** a restarted backend (whose call counter starts again) or an already finished pass. Other browsers are not tested.
7. **A backend `Connection: close` was tested and rejected** (R349-01, IR-01, IR-02): unconditional, it makes the operating system reset connections whose upload is unread, so early refusals (`demo_mode_no_uploads`, `file_too_large` and others) are lost: 0 of 20 replies arrived at 1.1 MB and more. Limited to fully read requests it is harmless, but unused open connections still allow a resend. Only a one-time token checked by the backend would be a full guarantee: a contract change.

## Requirements

| Source | Covered by |
|---|---|
| AC 1, UX-DR-13, 18, 19, AF-6 | D1–D5; GR1–GR16 |
| AC 2, AR-17, AD-16 | D6, D9; GR9–GR12, GR33 |
| AC 3, FR-5, FR-6, UX-DR-21 | D7; GR17, GR18 |
| AC 4, UX-DR-28, AF-5 | D8; GR19, GR20 |
| "And": no page links, no demo URL | D7; GR21 |
| AD-11, AD-18; UX-DR-33, UX-DR-34 (interim, Q7) | D4, D12; GR22–GR26, GR29, GR31 |
| AR-8, privacy | D10; GR27, GR28 |
| Stories 1.15–2.5 unchanged | D11; GR30–GR33 |

## Decisions

- **D1 — start:** `RealProvider` owns file, state and request. `start(settings)` is called only by `Generer`'s click handler (Enter and Space are native clicks). It checks synchronously, on refs: mounted; startup ready and `mode: "real"`; state `ready`; a file that passes `fileProblemText`. Only then does it set `loading`, before `fetch`. Otherwise it does nothing and returns `false`. `chooseFile` likewise decides on refs and returns whether it accepted the file; only an accepted choice is announced. After a start the handler focuses `Generer`, so focus is kept also where a mouse click does not focus a button. `onGenerate` is removed. No other code path sends, and nothing is retried.
- **D2 — request** (`lib/generate.ts`): `fetch(apiBaseUrl() + "/api/generate")` with `POST`, a `FormData` body, `cache: "no-store"`, `credentials: "omit"`, `redirect: "error"` and an abort signal; no headers are set (no preflight; the browser writes the boundary). Parts, in order and always all four: `file` (the same `File`, its name), `course_code` (trimmed; may be empty), `detail_level`, `output_language` (the values from `/api/status`). Settings are a snapshot taken at the press.
- **D3 — locked bar** (S3, S4): `upload-bar-locked`; `Låst` with the padlock [APPROVED, Q3]; `Last opp` natively disabled, as in demo (it is not one of UX-DR-18's five); the file input disabled and `chooseFile` refusing; the chip with a decorative padlock shows the file name; the settings, as sent (the course code in `<bdi>`), as a `<dl>` with the existing labels, without a course-code row when it is empty [APPROVED, Q4: an explicit deviation from AC 1, which puts the file name in the `<dl>`; the name stays real, readable text in the chip, in DOM order before the `<dl>`]; `Generer` aria-disabled, the same DOM node. The bar unlocks in S5 with file and settings kept.
- **D4 — reply:** the whole body as text, then JSON. A valid error envelope with one of the 18 codes of the closed list (AD-11) is a failure with its `message`; with any other code, without it; `isGenerationResponse` **and** `mode === "real"` is the only success; everything else, including a demo reply, any other JSON, a network error or an abort, is a failure without a message. No exception text, status text, raw body or other field is ever shown or logged. The known codes are a list in `lib/generate.ts` that the type checker keeps equal to `ErrorCode`. Nothing is shown before the whole reply has passed. The browser's UTF-8 decoding is used as it is: a byte order mark is removed, and bytes that are not UTF-8 become U+FFFD (the backend only emits UTF-8). Stories 2.8 and 2.9 extend the failure with code, `limit`, reference and network.
- **D5 — wait:** the loading indicator (moved unchanged from `DemoOutcome` to `LoadingIndicator`) and `Lager studiemateriell … Dette kan ta opptil to minutter.`, shown, and announced in full once per generation [APPROVED, Q5]. No progress bar, counter or cancel.
- **D6 — no client timeout** [APPROVED, Q2]: the page waits for a reply or a network error; nothing is retried. No fixed value can satisfy AR-17 for every allowed configuration (fact 2), and a timeout would throw away a paid result without stopping the pass. The browser's own limits remain (not tested). Remaining limit: if the backend neither replies nor closes the connection, S3 lasts until a reload, and a slow pass can last longer than the two minutes in the text.
- **D7 — S4:** `h2#results-heading` `Resultater`, visible, in the demo heading's style [APPROVED, Q6; the panel `h3`s stay visually hidden], which names the tab list; `ResultNotices`; `ResultTabs` with `pdfSource={null}`. `Resultatene er klare` is announced; focus is not moved. `Generer` stays unavailable until 2.10 or a reload. Until 2.10 there is no leave warning.
- **D8 — language:** an optional `textLang?: "en"` through `ResultTabs` to the four panels sets `lang` on exactly: summary text, term, explanation, card term, card answer text, question `h4`, quiz answer text. It comes from the submitted snapshot. For `nb`, and in demo, there is no `lang` attribute.
- **D9 — the browser's own resend** [APPROVED, Q1] is a documented limit; no backend or contract change. Two different things: **one application-initiated `fetch`** per page load (a development Fast Refresh remount aside, D11), which the page guarantees, and **one network-level POST**, which it cannot guarantee (fact 6). The pass lock and call cap reduce the risk but do **not** guarantee against every duplicate paid pass: the lock is free again when the first pass has finished, and a restart resets the counter. `issues.md` tracks the risk, its cost (a duplicate pass is paid as a normal one, from the prepaid balance), a possible solution (deduplication by a one-time token in the backend, a contract change) and, in Story 2.11, guidance for the user and the reassessment before the final real-service acceptance.
- **D10 — privacy:** the file goes only into the one request body; it is not read by the page's code. Results live in React state only. No storage, logging, object URL, URL parameter, analytics or extra request. Generated text, the file name and `message` are plain React text nodes.
- **D11 — stale and unmounted:** each request has an id; an outcome is applied only if the provider is mounted and the id is current. The effect cleanup invalidates the id, aborts the request and, if it was loading, sets the failure state, so a later effect setup (React `<Activity>`, Fast Refresh) never leaves an endless wait. Strict Mode's double effect changes nothing. The constants shared by components (loading text, id of the action text) live in `lib/generate.ts`. If the startup check itself runs again after such a cleanup and fails, S0x replaces the area; pre-existing, and unreachable with one route. Fast Refresh in development can also remount the provider and return to S2. 2.7 may rely on the file not changing in S3 and S4. An abort may not stop a pass that the backend has already begun.
- **D12 — interim failure state** [APPROVED, Q7, as an interim UX deviation only], until 2.8 and 2.9: every failure shows the approved fallback `Noe gikk galt` / `Last inn siden på nytt, og prøv igjen.` and, from a valid envelope with a known code (D4), the backend's `message` as the muted line. Focus moves to the headline; nothing is announced. The bar unlocks, file and settings stay, a new file can be chosen, but the error stays and `Generer` is aria-disabled until a reload. It is described by the file's problem if there is one, otherwise by the action text; `Last opp` by the file's problem. Page code never sends twice from one page load (D9); after a reload, a new press is the student's own choice and may be a new paid call. A failure happens at most once per page load; 2.9 needs an error id to move focus again. **Superseding duties** (`issues.md`): Story 2.8 replaces it for `unsupported_file_type`, `bad_text_encoding`, `unreadable_file`, `no_extractable_text`, `file_too_large` (per `limit`) and `insufficient_content`: own texts, problem chip, a new file clears the error and leads to S2, D-4. Story 2.9 replaces it for the Temporary, Hard-stop and Reload-required groups (the last with `invalid_request`, `demo_mode_no_uploads`, `demo_not_enabled`, `not_found`, `method_not_allowed` and unknown codes) and network failures: own texts, the reference, availability per group, and focus on every repeated error.
- **D13 — CSS:** no change. The classes `.demo-loading` and `.demo-results-heading` are reused as they are.

### CC-26 — authorized changes to existing tests [APPROVED, Q8]

Only tests whose subject was the interim. `real-start.test.tsx`: `renderControls` takes no props; RS13's guard test and RS14's two `onGenerate` tests (through `fetch` instead; the one without a handler has no meaning without the prop and is replaced by GR1). `choose-file.test.tsx`: FC15 (through `fetch`), FC17 (removed; replaced by GR1 and GR9), FC20 (`Generer` is not pressed with a valid file). Every other assertion stays.

### SV-26 — supersession [APPROVED, Q8]

Story 2.4's `onGenerate` (RS13 guard, RS14) and Story 2.5's D8 interim, FC17, the `onGenerate` part of FC15, the `Generer` press in FC20, D2's "never sent" and D8's description rule (S5 adds one). "Exactly one request" (2.4 RS18, 2.5 FC20) now holds only without a valid press. "No `lang`" (1.18 D6, 1.19, 1.20 D8) now holds when `textLang` is not given. Those specs are not edited. The open `issues.md` item "Story 2.6 must replace the interim `Generer`" closes; items for D12 and D9 open.

**Ask first:** any other file, text, dependency or rule; any backend change.
**Never:** a real provider call, backend startup or key; `.env`; automatic retry; `setTimeout` around the request; `localStorage` and the like; `createObjectURL`; `dangerouslySetInnerHTML`; native `disabled` on `Generer`; new Norwegian text.

## I/O matrix

Tests: `frontend/__tests__/generate.test.tsx` (the real `<Home />`, faked `fetch`), `generate-request.test.ts`. Synthetic replies (real `Response` objects in GR22–GR26 and GR29) and dummy files only. "Called directly" means a test component that uses `useRealFlow`.

| Row | Setup | Expected |
|---|---|---|
| GR1 | S2, `Generer` | one `POST http://127.0.0.1:8000/api/generate` (and with another base URL); options exactly D2; no headers |
| GR2 | the body | `FormData` with exactly `file`, `course_code`, `detail_level`, `output_language`, once each, in order; the same file name, size and bytes |
| GR3 | every language × detail level; defaults other than the usual from status | the chosen values; the status values |
| GR4 | course code: empty, spaces, `  LOG201 `, 100 characters, æøå, emoji, U+202E, markup | trimmed; the empty one sent as an empty part |
| GR5 | names: æøå, CJK, emoji, U+202E, quotes, `;`, 255 characters | sent unchanged; shown as text only |
| GR6 | no file; wrong type; too large; `start` called directly in each, in S0, S0x and demo mode | no POST, no state change |
| GR7 | a valid file replaced by an invalid one, and the reverse, then pressed in the same tick | the latest file decides |
| GR8 | the exact size limit; limit + 1; an empty file | sent; not sent; sent |
| GR9 | two and ten clicks in one tick; before a re-render; during S3; Enter and Space as native clicks with `detail: 0` (real and held keys in GR33) | exactly one POST |
| GR10 | activation in S3, S4 and S5; `start` called directly | no further POST |
| GR11 | Strict Mode | one POST per press; the outcome applies |
| GR12 | after every outcome, 10 minutes of fake time, `online`, `focus`, `visibilitychange`, `pageshow` (S3, S4) | no further request, no timer other than the status region's; a reply after 5 minutes is still shown |
| GR13 | S3 bar | `upload-bar-locked`, `Låst`, padlocks decorative, chip with name (exposed text, before the `<dl>`), `<dl>` pairs exact for all values, no course-code row when empty, no `select` or text input; `Last opp` disabled; `Generer` aria-disabled, not natively disabled, same node, no description |
| GR14 | S3 results area | the exact text and the decorative indicator; no progressbar, live region, button or percentage |
| GR15 | announcements | the region is cleared, then exactly the loading text, set once per generation; after success exactly `Resultatene er klare`; a pending `Fil valgt` is replaced; nothing for the failure itself in S5 (a file choice there is announced, GR31) |
| GR16 | focus on `Generer` at the press, or elsewhere; moved by the student during S3; a `change` event on the file input in S3 and S4, also before the re-render | on `Generer` after the press and in S4; where the student moved it; the event changes and announces nothing, and the loading announcement is kept |
| GR17 | a valid real reply, `skipped_pages` empty and not | `h2` `Resultater` names the tab list; the notices in order; four tabs with counts, Sammendrag selected; the panels' texts; the bar still locked |
| GR18 | S4 use: tabs, cards, quiz | works as in Epic 1; state kept across tabs; no demo heading, `Tilbake til start`, `Ny fil`, not-saved note or `beforeunload` |
| GR19 | submitted `en` | `lang="en"` on exactly D8's elements (every card and answer), on nothing else, on no ancestor; no Norwegian label, button, counter or notice inside one |
| GR20 | submitted `nb`; demo | no `lang` inside `main`; the submitted snapshot decides |
| GR21 | PDF and TXT, items with and without pages | no page link, no `/api/demo` text anywhere, no request to it |
| GR22 | success body with status 200, 201, 500 | success |
| GR23 | `mode: "demo"`; every missing, extra or wrong key; wrong page lists; blank texts; lone surrogates; `error_code` inside a success body; array, string, number, `null`; empty body; HTML; cut-off JSON | failure without a message; no part of the reply shown |
| GR24 | all 18 envelopes, all four `limit`s; an unknown code (also `toString`, `__proto__`); an empty `message` | D12; `message` shown for the 18 codes when not empty, never for an unknown code; status 200 changes nothing |
| GR25 | invalid envelopes (extra key, wrong `limit`, missing `reference_id`) | D12 without a message |
| GR26 | `fetch` rejects before headers, while reading the body, throws synchronously; the error's message is a marker text | D12; the marker appears nowhere; no unhandled rejection |
| GR27 | markup in every generated text, the file name, the course code and `message` | text only; no element created |
| GR28 | the whole flow, with spies on storage, IndexedDB, caches, cookies, console, `createObjectURL`, `sendBeacon`, `XMLHttpRequest`, `window.open`, history and `FileReader`; a file whose read methods throw | none used; title and URL unchanged; exactly two requests (not Strict Mode, page visible throughout) |
| GR29 | a byte order mark; bytes that are not UTF-8 in a text | success; U+FFFD shown as text |
| GR30 | unmount during S3; cleanup then setup (`<Activity>`) during S3; reply afterwards | aborted once; never applied or announced; after re-show and a successful status check the failure state, not loading; in S2 and S4 a cleanup keeps the state |
| GR31 | S5 (D12) | exact texts, one `h2`, focus on it, no `role="alert"`; the bar unlocked with file and settings; `Generer` aria-disabled and described; a new valid and a new invalid file: chip, announcement and D12's descriptions; error and availability unchanged; every description id exists; no POST |
| GR32 | demo mode: the whole Epic 1 flow | demo DOM and requests as before; no `/api/generate` |
| GR33 | automated browser check on the built page, synthetic API | fact 5's checks repeated on the final code; held keys; Tab order in S3, S4, S5; descriptions; focus ring; `lang`; controls ≥ 44 px; no overflow at seven widths, 200% and with text spacing, in S3, S4 and S5; captured bodies read by the backend's parser; a connection dropped without a reply: one POST on a fresh connection; on a kept-alive and on an unused open connection the resend is recorded, not judged (D9), and the page shows D12 once; demo S1 and demo S4 identical to `main`; negative controls |
| GR34 | existing suites | pass; only CC-26's edits |

</frozen-after-approval>

## Code Map

| File | Change |
|---|---|
| `frontend/lib/generate.ts` | new: D2, D4 |
| `frontend/components/RealProvider.tsx` | D1, D11 |
| `frontend/components/RealControls.tsx`, `FileChip.tsx` | D1, D3; header comments |
| `frontend/components/RealOutcome.tsx` | D5, D7, D12 |
| `frontend/components/LoadingIndicator.tsx` | new: D5 |
| `frontend/components/DemoOutcome.tsx` | uses `LoadingIndicator`; same DOM |
| `frontend/components/ResultTabs.tsx`, `SummaryContent.tsx`, `KeyConceptsContent.tsx`, `FlashcardDeck.tsx`, `QuizList.tsx` | D8 |
| `frontend/__tests__/generate.test.tsx`, `generate-request.test.ts` | new |
| `frontend/__tests__/real-start.test.tsx`, `choose-file.test.tsx` | CC-26 only |
| this spec, session log 956, `issues.md`, `sprint-status.yaml` | documentation and tracking |
| **Story 2.5 closeout:** `spec-2-5-…md` (outside its frozen block), log 957, `sprint-status.yaml` | `done`, merge record |

## Verification

- **Development:** the new tests and the directly affected ones. **Before the PR, once on the final code:** the full frontend suite, lint, type check and production build. The backend is unchanged; CI runs it.
- **Mutations** on scratch copies, about 30: each guard in `start`; state set after `fetch`; `busy` through state instead of a ref; each `fetch` option; each part dropped, renamed, repeated or untrimmed; live settings instead of the snapshot; `mode` check, shape check and envelope check off; status-based success; a retry; a timeout; id check, abort, cleanup and mounted removed; `chooseFile` guard; focus; each `lang` site, on a container, for `nb`; `pdfSource` demo URL; S5 `Generer` available; message from an invalid envelope; the `failed` effect or `announce("")` removed; `setFile` without the ref; the file input's `disabled` removed; announcing a refused choice. Each is killed, or listed with a reason.
- **Independent code review** in Handover B, scratch only, not by the author.
- **Short smoke check by the developer** (about five minutes) with a synthetic stub in the scratch folder, dummy files and no backend: generate once with a double click; the locked bar and the wait; results in all four tabs; English; a failure; demo unchanged. Narrator, Lighthouse and real-service acceptance stay at 2.11 and 3.6.

## Decided questions (Q1–Q8, decided by the developer at Checkpoint 350; D-entries hold the approved form)

- **Q1 (D9):** accept Chrome's own resend as a recorded limit, with guidance in 2.11, and no backend change? **Decided: yes.** The tested header hides error replies or only narrows the gap; the sure fix (a one-time token) is a contract change and can be a separate story. The likelihood is thought to be low (not measured). The lock and the cap are no guarantee (D9).
- **Q2 (D6):** no client timeout? **Decided: yes.** Alternative: 180 s, which can cut off a paid result.
- **Q3 (D-2):** the approved demo text `Låst` also in real mode? **Decided: yes.**
- **Q4 (D3):** AC 1 says a `<dl>` "with the file name"; there is no approved label for the file. Keep the name in the chip and the settings in the `<dl>`, as in the mockup, and omit an empty course code? **Decided: yes.** Alternative: a new label such as `Fil`.
- **Q5 (D5):** announce the whole loading text, as AC 1 says, although AF-6 names only `Lager studiemateriell …`? **Decided: yes**; it also tells how long to expect.
- **Q6 (D-1):** the real `h2` visible, the panel `h3`s hidden as in demo? **Decided: yes.**
- **Q7 (D12):** one interim failure state, reload only, until 2.8 and 2.9? **Decided: yes.** It reuses approved text and is the safest for paid calls; for two stories it departs from UX-DR-33 and UX-DR-34 (no headline or availability per code, no reference for `internal_error`, also for an already running pass) and from "a new file clears the error".
- **Q8:** CC-26 and SV-26 as listed? **Decided: yes.**

## Review log

**Checkpoint 349, by the author, with the prototype:**

| Finding | Severity | Disposition |
|---|---|---|
| R349-01: the browser resends a POST on a dropped connection (fact 6); the author's first answer, a backend header, was rejected after IR-01 and IR-02 | MAJOR | D9, Q1 |
| R349-02: no fixed client timeout satisfies AR-17 for every configuration | MAJOR | D6, Q2 |
| R349-03: no story before 2.8 defines a failure state, but failures arrive from 2.6 on | MAJOR | D12, Q7 |
| R349-04: AC 1's file name in a `<dl>` has no approved label | MINOR | Q4 |
| R349-05: AC 1 and AF-6 announce different texts | MINOR | Q5 |
| R349-06: the demo provider's known limitation (endless loading after a cleanup) must not be copied | MINOR | D11 |

**Checkpoint 349, independent specification review** (not the author; scratch only): 14 findings, none critical; approve with changes. The corrections below were made by the author and reviewed again at Checkpoint 350.

| Finding | Severity | Disposition |
|---|---|---|
| IR-01: the draft's `Connection: close` hides early refusals (0 of 20 replies arrived for files of 1.1 MB and more) | MAJOR | removed from the design; fact 7 |
| IR-02: the header does not prevent every resend; Strict Mode's aborted status request can leave an unused open connection | MAJOR | fact 6, D9 and Q1 rewritten; the claim of one POST in every case is withdrawn |
| IR-03: GR23's byte order mark and non-UTF-8 bytes are accepted in reality | MAJOR (test) | D4, GR29; real `Response` objects |
| IR-04: a refused file choice before the re-render replaced the loading announcement | MINOR | D1, GR16 |
| IR-05: S5 descriptions contradicted themselves | MINOR | D12, GR31 |
| IR-06: supersession list incomplete | MINOR | SV-26 |
| IR-07: imprecise rows | MINOR | GR6, GR12, GR16, GR20, GR28, GR30 |
| IR-08: the header's placement | MINOR | falls away with the header |
| IR-09: Q7's deviation understated | MINOR | Q7, requirements, D12 |
| IR-10, IR-11, IR-12: hand-over, constants, browser limits | NOTE | D4, D11, D6 |
| IR-13: U+202E in the course code | NOTE | D3, GR4 |
| IR-14: missing mutations and `pageshow` | NOTE | Verification, GR12 |

**Checkpoint 350, independent focused re-review before the freeze** (a second reviewer): approve with non-substantive corrections; no critical or major finding; all 14 dispositions confirmed (IR-01 and IR-02 by reading, not measured again).

| Finding | Severity | Disposition |
|---|---|---|
| RR-01: four codes without an owner in the superseding duties | MINOR | D12 |
| RR-02: still worded as undecided | MINOR | status, questions, CC-26, SV-26 |
| RR-03: GR15 and GR31 about announcements in S5 | MINOR | GR15 |
| RR-04, RR-05: tracking and the Fast Refresh reservation | MINOR | SV-26, D9, D12 |
| RR-06 to RR-09: evidence for timeouts, RS14, synthetic keys, a comment | NOTE | fact 2, CC-26, GR9, Code Map |

**Checkpoint 350, independent code review** (a third reviewer, not the author; scratch only): approve with changes; no critical or major finding. The corrections were made by the author and checked with tests and mutations, not by the reviewer again.

| Finding | Severity | Disposition |
|---|---|---|
| CR-01: `start` read the limit from a closure, not a ref (D1); unreachable from the page | MINOR | fixed; GR6 test |
| CR-02: four guard mutations survived | MINOR (test) | tests added; all four killed |
| CR-03: GR28 could not see a swallowed read or some storage calls | MINOR (test) | fixed; four mutations killed |
| CR-04: focus could be taken on every file choice in S5 | MINOR (test) | fixed; mutations killed |
| CR-05: presentation of S3, S5 and the indicator unpinned | MINOR (test) | fixed; nine mutations killed |
| CR-06: two comments | MINOR | corrected |
| CR-07, CR-08: S4's settings and the exact message unpinned | NOTE | tests added |
| CR-09: the explicit file name made a new `File` | NOTE | argument removed; GR33 repeated |
| CR-10: formatting | NOTE | corrected in `RealControls` |
| CR-11: a re-shown page refocuses an old failure; unreachable with one route | NOTE | recorded for 2.9 |

**Author's finding, R350-01 (MINOR, GR33):** a double click without moving the mouse loses focus, because the bar changes size at the first click and the second lands beside `Generer`. One request is sent. Existing demo behaviour is the same at most widths; a fix would need a layout or event change outside this story. Recorded in `issues.md`.

## Verification record (Checkpoint 350, 2026-12-01)

| Check | Result |
|---|---|
| GR1–GR32 | 280 new tests pass (`generate.test.tsx`, `generate-request.test.ts`) |
| GR33, headless Chrome 158, built page, synthetic API | 135 checks pass, 0 fail, including seven negative controls; 21 demo states (S1, S4 and panels) identical to `main`; seven captured bodies correct through the backend's parser |
| GR34, full frontend suite on the final code | 1,122 passed in 35 files; only CC-26's edits (844 − 1 removed in `choose-file` − 1 merged in `real-start` + 280 new) |
| Mutations | 141 on scratch copies: 139 killed. Two survive as equivalent: the outcome's `mounted` check (the request id is made stale by the same cleanup), and announcing before the state update (both in one task; the region is written on the next tick) |
| Backend timeout and lock release (Q2) | 90 existing targeted tests pass; simulated timeouts only |
| Lint, type check, production build | pass |
| Dependencies | `package.json`, the lockfile and the installed modules unchanged (SHA-256) |
| Backend | unchanged; CI runs its suite |
| Manual smoke check (synthetic stub) | developer-reported (Checkpoint 351); see below |

**Recorded by GR33, not judged (D9, fact 5):** a connection dropped on a kept-alive connection: two network POSTs, the failure state once. After an aborted request, with fresh connections: one POST in this run (the review measured two in some orders). A file changed after the choice is sent with its new contents. Back navigation restores S4 without a request.

**Limits:** synthetic replies and dummy files; headless Chrome 158 on Windows; no screen reader, real zoom, other browser, real `next dev`, real backend or real service. Nothing here says that one press can never cause two paid passes (D9).

**Manual smoke check (developer-reported, Checkpoint 351, 2026-12-01)**, with the synthetic stub and dummy files. Nothing in this table was observed by Claude Code.

| Check | Reported | Rows it supports |
|---|---|---|
| `ok.pdf` | Norwegian synthetic results; locked bar with the correct settings, `Resultater`, the AI warning, the PDF-side 2 notice and four tabs | GR13 (in S4), GR17 |
| `ok.txt` | English synthetic results, Norwegian interface | GR3, GR17 |
| Double click on `Generer` | one POST | GR9 |
| `feil.pdf` | heading, recovery instruction and server message; the bar unlocked; `Generer` unavailable | GR24, GR31 |
| `ok.txt` chosen after the error | the error and the unavailable `Generer` stay | GR31 |
| Terminal | exactly three POSTs (`ok.pdf` nb, `ok.txt` en, `feil.pdf` nb); none after the replacement | GR1, GR10 |
| Demo | the original example results; `Tilbake til start` returns to the start screen | GR32 |
| Demo link to PDF page 5 | the correct address, but raw PDF text instead of the viewer | a fault in the stub, see below |

**Not confirmed manually:** the loading screen and its controls, keyboard activation, the individual tabs, `Neste`, `Vis svar`, the absence of page links in real mode, and every accessibility check (announcements, focus, `lang`). These have automated evidence only.

**The PDF link (S351-01):** the stub sent the sample PDF, byte for byte, as `Content-Type: application/json`. The product route sends `application/pdf` with `Content-Disposition: inline` (seen in-process on the unchanged backend, and asserted by `test_demo_sample_pdf.py`: 53 tests pass). In headless Chrome the same bytes at the same kind of address become an `application/pdf` document with the product's two headers (from the corrected stub), and a text document starting with `%PDF-1.3` with the faulty stub's; the visible viewer itself was not checked. The stub is corrected; no product code is changed. **Retest with the corrected stub (developer-reported, Checkpoint 352, 2026-12-01): worked. S351-01 is closed.** The manual check used the synthetic stub throughout; it is no verification of the real backend or the real AI service.

## Closeout (Checkpoint 353, 2026-12-01)

- **Pull request:** [#59](https://github.com/IBE160-2026/G42-eide/pull/59), head `66a9e3b731dd81fb29b623df3be3d15698e047a2`; 4 commits (`8ece038`, `8f3a8fe`, `217ed6b`, `66a9e3b`), 22 files, 1,922 insertions, 170 deletions. Created and merged by the developer.
- **Merge:** `daf6153d2b0bad2a8adda3babad91b5acc4db483`, parents `efed24d` and `66a9e3b`; the merged tree equals the approved head's tree. CI run 46728091749: Backend (pytest) and Frontend (Vitest) success.
- **Evidence limits** are those recorded at Checkpoints 350–352: synthetic server only; the loading screen, keyboard, individual tabs and accessibility have automated evidence only; no real backend or AI verification.
- **Carried forward:** browser replay, the waiting state, the interim failure state (2.8, 2.9), hand-over to 2.10, the UX documents and the double click, all in `issues.md`.
- The frozen block (34 rows) is unchanged.
