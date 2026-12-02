---
title: 'Story 2.9: Service, limit and connection problems (S5: other groups)'
type: 'feature'
created: '2026-12-02'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/EXPERIENCE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-6-generate-and-see-my-results.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-8-problems-with-my-file.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-15-demo-start-screen-and-vis-eksempel.md'
---

<!-- APPROVED and frozen at Checkpoint 360 (2026-12-02) by the developer, as presented at Checkpoint 359 (whole file b19a55f5fba5178447600f50b8c78a42969516568b31b5659353d723f2873e6a, frozen block then 7b32bf51ddd7d519da704ae1323d6d4074f6e67846e8a4db97f4649d82606939, 22 rows), with Q1-Q6 approved as recommended.
Freeze edits: status, this comment, the status line, the approval tags in CC-29 and SV-29, and the "Decided questions" section. No row or value changed.
Frozen-block SHA-256 (R235-01: CRLF to LF, the lines from "## Intent" through the last line matching ^\| SE\d+ , joined with LF, no trailing LF, UTF-8): a2c9e9eec9634f2c791e4d8bd22bd57e2380f37db37868123c12c6026ace05c1; 22 rows (SE1-SE22). The marker lines are excluded. -->

> **Status:** approved and frozen at Checkpoint 360 (2026-12-02). Implemented as `13b83e0`; merged into `main` as `8c5c42d` via PR #62 (2026-12-02); `status` is `done` since the closeout carried on Story 2.10's branch. Built from the planning draft of Checkpoint 356 (SHA-256 `236a9f5f35e647e52d21d9762be2a186fd6ac7f6fa8ecb657cfcf3db277d39bd`), with P1–P8 checked again against the code merged with Story 2.8 (`64718a5`).

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** after Story 2.8, every failure that is not about the file still shows Story 2.6's interim `Noe gikk galt` / `Last inn siden på nytt, og prøv igjen.`, and `Generer` stays unavailable until a reload, even when waiting and trying again is the right advice.

**Approach:** give the Temporary, Hard-stop and Reload-required groups (UX-DR-34) their approved texts, and make `Generer` available again only after a Temporary error, as one explicit, guarded press. Frontend only; the request guard, the pass lock and the call cap stay as they are.

**Out of scope:** any automatic retry, timer or reconnect; deduplication of the browser's own POST replay (spec 2.6 D9; Story 2.11); a client timeout (spec 2.6 D6); `Ny fil` (2.10); the README clause (2.11, G-5); any backend, contract or CSS change; changing the demo's behaviour (Q4).

## Verified facts

1. **Requirements** (`epics.md:1306-1333`): Temporary (`ai_unavailable`, `ai_rate_limited`, `ai_output_invalid`, `generation_in_progress`, `internal_error` with `<reference_id>`, a network failure → `Mistet kontakten med serveren`): exact texts, `Generer` **available**; Hard stop (`ai_credits_exhausted`, `session_call_limit_reached`): exact texts, no cap number, `Generer` aria-disabled until the page is reloaded; Reload required (`invalid_request`, unknown codes): exact texts, `Generer` aria-disabled; file and settings kept; no automatic retries anywhere (AR-16); a user-triggered retry is a new pass that may make another paid call and counts toward the cap; texts unchanged, never claiming or implying that a retry is free or costs money; Vitest covers every code's text and `Generer` per group.
2. **Texts** (EXPERIENCE.md lines 122-131): the 2.9 rows of spec 2.8's shared decision table, quoted exactly; `Noe gikk galt` also covers `demo_mode_no_uploads`, `demo_not_enabled`, `not_found` and `method_not_allowed`.
3. **UX** (EXPERIENCE.md S5, lines 197-210; UX-DR-32): "choosing a new file clears the error state and returns to S2"; "Generer is available after an error only when retrying is known to be safe (the Temporary group)"; Hard stop: "The needed action, then reload the page (the app cannot detect resolution)"; Reload required: file and settings "Kept when safe".
4. **Merged code** (`64718a5`): `GenerateOutcome` is `success` | `error` (code, `message`, `limit`, `referenceId`) | `network` | `invalid`; `RealFailure` adds `interrupted`; `realErrorView` has groups `file` and `interim`; `RealProvider` exits S5 to `ready` only on a file failure; `start()` accepts only `ready`; `RealOutcome` focuses once per `errorId`; `Generer` is described by `real-error-action` in every S5.
5. **Envelope** (`isErrorEnvelope`): `reference_id` exactly for `internal_error`, eight lowercase hexadecimal characters; otherwise the reply is `invalid`. So `internal_error` always has its reference.
6. **Spending safeguards** (backend, unchanged): the pass lock answers `generation_in_progress` before any paid call; the call cap answers `session_call_limit_reached`; `max_retries=0` (`backend/app/connectors/real.py:104`, asserted by `backend/tests/test_real_connector.py:479`). `ai_unavailable`, `ai_rate_limited` and `ai_output_invalid` can follow a paid call; `network` after the request was sent may also hide a finished paid pass.
7. **Demo** (`lib/demo-errors.ts`, Story 1.15 D10, D12, CF-2): own texts for `generation_in_progress`, `internal_error`, `ai_output_invalid`, `invalid_request` and the network failure, `Noe gikk galt` for every other code; `Vis eksempel` available after Temporary. The strings are character-for-character the same as EXPERIENCE.md's.
8. **Existing tests asserting the interim for 2.9's failures:** `generate.test.tsx` GR24 (`ai_unavailable`), GR26 (network), GR27 (`invalid_request` message), GR28 (`internal_error`), GR31 (`ai_rate_limited`); `own-pdf-links.test.tsx` OP7 (one row, `ai_unavailable`); `file-errors.test.tsx` FE14; `real-errors.test.ts` (the interim cases). The interruption tests (GR30, OP10) and the invalid-reply rows stay valid under D3.

## Requirements

| Source | Covered by |
|---|---|
| AC 1 Temporary, UX-DR-33, UX-DR-34 | D1, D4, D5; SE1, SE2, SE5–SE8 |
| AC 2 Hard stop | D1, D4, D6; SE3, SE5, SE9, SE10 |
| AC 3 Reload required | D1, D3, D4, D6; SE4, SE5, SE10 |
| "file and settings kept" | D6, D7; SE10, SE11 |
| AR-16, no automatic retry | D5, D8; SE7, SE18 |
| User-triggered retry, may be paid | D5; SE6–SE9 |
| Texts unchanged, no cost claim | D1; SE1–SE4 |
| "Vitest covers every code's text and `Generer` per group" | SE1–SE5, SE14 |
| UX-DR-32 focus, repeated errors | D9; SE8, SE15, SE16 |
| Story 2.8, 2.7, demo preserved | D2, D10, D11; SE12, SE19, SE20 |
| AR-8, AD-18 (privacy, plain text) | D11; SE13, SE17 |

## Decisions

- **D1 — texts and groups** (`lib/real-errors.ts`): the `interim` group is replaced by `temporary`, `hardstop` and `reload`, with the decision table's exact texts. Temporary: the five codes and `network`. Hard stop: the two codes. Reload required: `invalid_request` (`Forespørselen var ugyldig`), the other known codes (`Noe gikk galt`), `invalid` and `interrupted` (`Noe gikk galt`). The detail rule stays (spec 2.8 Q5): the `message` of a known code when not empty; never for `network`, `invalid` or `interrupted`. `internal_error`'s action carries its validated reference.
- **D2 — Story 2.8 unchanged:** the six file codes keep their texts, chip, exit and D-4.
- **D3 — network, invalid, interrupted** (P3, P4; Q3): `network` → Temporary; `invalid` and the provider's interruption → Reload required, because a pass may still be running in the backend and its state is unknown.
- **D4 — `Generer`**: available exactly in S2 and after a Temporary error; aria-disabled after file, Hard-stop and Reload-required errors. In every S5 it is described by the action text (`real-error-action`), unless the current file fails the pre-check (then by the file's problem).
- **D5 — the explicit retry** (P2; Q2): `start()` also accepts `error` when `canRetry(failure)` (Temporary only), decided on refs as today: one request per press, `loading` set before `fetch`, `Generer` focused after the press, the loading text announced. It sends the current file and the current settings fields. No other path sends; nothing retries by itself.
- **D6 — new file per group** (P1; Q1): after a Temporary error, an accepted file leaves the error for S2, as after a file error (UX-DR-32). After a Hard-stop or Reload-required error, the file is accepted and shown (with the pre-check), but the error stays and `Generer` stays aria-disabled until a reload (AC 2, AC 3).
- **D7 — settings only:** in every group, changing a setting keeps the error (spec 2.8 D-4, extended); after a Temporary error, a retry sends the changed values.
- **D8 — no automatic action:** no retry, timer, reconnect or listener on `online`, `focus`, `visibilitychange` or `pageshow`.
- **D9 — focus and announcements:** as spec 2.8 D6: focus to the headline once per `errorId`, so a repeated identical error after a retry is focused again; nothing announced for an error; the loading text announced at a retry.
- **D10 — CF-2** (P5; Q4): the demo's behaviour is unchanged. `lib/demo-errors.ts` takes its headline and action strings from `lib/real-errors.ts`'s table, so demo and real mode cannot drift apart; the demo's mapping of codes to groups, its fallback for the other codes (CF-2) and its DOM stay exactly as approved in Story 1.15. CF-2 stays open as a documentation item: the demo deviation is accepted and recorded, to be reflected in EXPERIENCE.md at its next revision.
- **D11 — privacy and the reference**: as spec 2.6 D10. The reference is shown only from a validated envelope; `message` and the reference are text nodes; nothing is logged or stored.
- **D12 — no backend or CSS change; P6–P8:** P6 (the reference, fact 5) and P7 (`max_retries=0`, fact 6) are facts, not decisions; P8 is D6/D1: the bar is kept in Reload required.

### CC-29 — authorized changes to existing tests [APPROVED, Q5]

Only tests whose subject is the interim for 2.9's failures: `generate.test.tsx` GR24 (`ai_unavailable` row: its texts and focus text), GR26 (network: `Mistet kontakten med serveren`), GR27 (message test: `Forespørselen var ugyldig`), GR28 (failure case: `internal_error` texts with the reference), GR31 (the reply becomes `invalid_request`, so the test keeps its subject: an unavailable `Generer` and a kept error after a new file; its texts follow); `expectFailed` takes the expected headline and action. `own-pdf-links.test.tsx` OP7: the `ai_unavailable` row's expected heading. `file-errors.test.tsx` FE14 and `real-errors.test.ts`: the interim cases' expected texts, groups and new-file behaviour per D1, D6. No input or other assertion changes, except GR31's reply code as stated.

### SV-29 — supersession [APPROVED, Q5]

Spec 2.6 D12 entirely, and its rows GR24, GR26, GR27, GR28 and GR31 for those parts. Spec 2.8 D2's `interim` group, D5's "With group `interim` a choice is accepted and the error stays", FE14 and Q3 (which limited the exit until 2.9). Spec 2.7 OP7 for the `ai_unavailable` row's heading. The specs are not edited. `issues.md`: "Story 2.9 **must** replace the interim failure state" and the planning-draft item close at Story 2.9's closeout; browser replay, the waiting state, the double click and CF-2 (as a documentation item) stay open.

**Ask first:** any other file, text, dependency or rule; any backend or CSS change; any change to the demo's behaviour.
**Never:** a real provider call, backend startup or key; `.env`; an automatic retry; a timer around the request; storage; `dangerouslySetInnerHTML`; native `disabled` on `Generer`; new Norwegian text.

## I/O matrix

Tests: `frontend/__tests__/service-errors.test.tsx` (the real `<Home />`, faked `fetch`) and `real-errors.test.ts` (pure). Synthetic replies and dummy files only.

| Row | Setup | Expected |
|---|---|---|
| SE1 | each Temporary code with `message` (`internal_error` with `0123abcd`) | exact headline, action (with the reference) and detail; one `h2` focused; no `role="alert"`; nothing announced |
| SE2 | `fetch` rejects; throws; the body breaks off; with a marker text | `Mistet kontakten med serveren` / `Sjekk at serveren kjører, og prøv igjen.`, no detail, no marker; Temporary |
| SE3 | each Hard-stop code | exact texts and detail; no digit in headline or action |
| SE4 | `invalid_request`; `demo_mode_no_uploads`, `demo_not_enabled`, `not_found`, `method_not_allowed`; an unknown code, an invalid envelope (also a malformed reference), a demo reply, HTML, an empty body; the interruption | `Forespørselen var ugyldig` / its action with detail; `Noe gikk galt` with detail; `Noe gikk galt` without detail; Reload required |
| SE5 | `Generer` per group | Temporary: no `aria-disabled`, described by the action text; Hard stop and Reload required: aria-disabled, described; click, `detail: 0` and `start` called directly send nothing there |
| SE6 | Temporary, then a press (settings changed in S5 first) | exactly one more POST with the current file and the changed settings; S3 with the locked bar; loading text announced; focus on `Generer` |
| SE7 | after a Temporary error: two and ten clicks in one tick, Enter and Space as native clicks; a press during the new S3 | exactly one more POST; none during S3 |
| SE8 | Temporary → retry → the same code → retry → another Temporary code → retry → success (PDF) | each new error focused; texts of the latest; then results, `Resultatene er klare`, exactly one object URL; POSTs counted exactly (four) |
| SE9 | Temporary → retry → `session_call_limit_reached` | Hard stop; aria-disabled; no further POST from any activation |
| SE10 | new file per group: valid, wrong type, too large | Temporary: S2 as in spec 2.8 FE7/FE8; Hard stop and Reload required: chip shows the new file (pre-check problem when invalid), error and texts kept, `Generer` aria-disabled (described by the file's problem when invalid), no POST |
| SE11 | settings only, each group | error kept, focus not moved, nothing announced, no POST |
| SE12 | Story 2.8: a file error, then S2, then a Temporary error, then retry | each behaves by its own group; the file group's rows FE1–FE13 pass unchanged |
| SE13 | empty `message` for each 2.9 code; markup and line breaks in `message`; an unknown code's message | texts without detail; exact text, no element; never shown |
| SE14 | `realErrorView`, `canRetry`, `isFileFailure` for all 18 codes, all four `limit`s, `network`, `invalid`, `interrupted` | the group, texts and retry rule of D1, D3–D6 |
| SE15 | Strict Mode: SE6, SE8 | one POST per press; one focus per error |
| SE16 | `<Activity>` hidden → shown in a Temporary S5, then a press | no focus back to an old error; the retry sends one POST |
| SE17 | the SE8 flow with spies as GR28 | no storage, console, `sendBeacon`, extra request or file read; title and URL unchanged; the reference nowhere but the action text |
| SE18 | after each group's error: 10 minutes of fake time, `online`, `focus`, `visibilitychange`, `pageshow` | no request, no timer other than the status region's |
| SE19 | demo: the whole Epic 1 flow and its error matrix | demo DOM, texts and requests as on `main`; the strings come from the shared table |
| SE20 | Story 2.7 in every 2.9 path | no object URL in any S5; after a retry's success exactly one, revoked once on unmount |
| SE21 | automated browser check, built page, synthetic API, headless Chrome | SE1, SE3, SE5–SE8, SE10 with real keys and clicks; focus ring; no overflow in S5 at 320 px; request counts; demo identical to the approved snapshot; negative controls |
| SE22 | existing suites, lint, type check, production build | pass; only CC-29's edits |

</frozen-after-approval>

## Code Map

| File | Change |
|---|---|
| `frontend/lib/real-errors.ts` | D1, D3, D5: groups `temporary`, `hardstop`, `reload`; the 2.9 texts; `canRetry()`; one exported text table |
| `frontend/lib/demo-errors.ts` | D10: its strings from the shared table; no behaviour change |
| `frontend/components/RealProvider.tsx` | D5, D6: `start()` also from a Temporary error; `chooseFile()` leaves a Temporary error too; comments |
| `frontend/components/RealControls.tsx` | D4: `Generer` available after a Temporary error; comment |
| `frontend/components/RealOutcome.tsx` | comment only (texts already come from `realErrorView`) |
| `frontend/__tests__/service-errors.test.tsx` | new: SE1–SE20 |
| `frontend/__tests__/real-errors.test.ts`, `file-errors.test.tsx`, `generate.test.tsx`, `own-pdf-links.test.tsx` | CC-29 only (plus SE14 cases in `real-errors.test.ts`) |

Not touched: the backend, CSS, dependencies, `lib/generate.ts`, `FileChip`, `PageLinks`, the panels, `DemoProvider`, `DemoOutcome`.

## Verification

- **Handover B:** targeted Vitest runs; about 18 mutations, weighted to the spending path (the retry guard, `canRetry`, the group of each code, the new-file rule per group, the detail rule, focus, the 2.7 pairing, the demo strings); SE21 on the final bytes; one full frontend regression, lint, type check and build on the final bytes; dependencies and backend unchanged (CI runs the backend suite).
- **Developer smoke check (about four minutes, synthetic stub, dummy files, no paid call):** a stub that answers by file name and by attempt: `travel.pdf` → `ai_unavailable` first, a result on the next press; `grense.pdf` → `session_call_limit_reached`; `ugyldig.pdf` → `invalid_request`; `feil-ref.pdf` → `internal_error` with a reference. Check the texts, that `Generer` is available only after the Temporary error, that one press sends one request (the stub prints each), and that a new file after the Hard stop keeps the error.
- **Review:** normal review by the author. The retry is a new way into a possibly paid call, so the mutations concentrate there; an independent review is offered as Q6.

## Decided questions (Q1–Q6 approved as recommended by the developer at Checkpoint 360)

The questions as presented at Checkpoint 359, each **Decided: as recommended**. As the developer stated them:

- **Q1 — UX-DR-32 versus AC 2, resolved:** after a Hard-stop or Reload-required error, an accepted replacement file does not clear the error and does not make `Generer` available; after a Temporary error, an accepted replacement returns to S2. AC 2 ("aria-disabled until the page is reloaded") and AC 3 take precedence over UX-DR-32's general exit for those two groups; UX-DR-32 applies to the file group (Story 2.8) and the Temporary group.
- **Q2:** an explicit retry from a Temporary error, with the current file and settings and the existing synchronous request guard.
- **Q3:** network failures are Temporary; invalid replies and interrupted requests are Reload required.
- **Q4:** the error text table is shared without changing the demo's behaviour; CF-2 stays open as a documentation item.
- **Q5:** CC-29 and SV-29 exactly as proposed.
- **Q6:** normal code review, with additional attention to retry safety (R359-01); no independent review.

- **Q1 (P1, D6):** a new file after a Hard-stop or Reload-required error: **recommended: accepted and shown, but the error stays and `Generer` stays aria-disabled until a reload** (AC 2 "until the page is reloaded"; AC 3; EXPERIENCE "the app cannot detect resolution"). After a Temporary error a new file leads to S2 (UX-DR-32). Alternative: S2 for every group, which would let a new pass start after a Hard stop without a reload.
- **Q2 (P2, D5):** the Temporary retry sends the current file and the current settings fields, and `Generer` stays described by the action text while available. **Recommended: yes.**
- **Q3 (P3, P4, D3):** `network` Temporary; `invalid` and the interruption Reload required. **Recommended: yes**; an unrecognised reply or an interrupted pass gives no basis for "safe to retry".
- **Q4 (P5, D10, CF-2):** **recommended: keep the demo's behaviour, share the strings**, and keep CF-2 open as a documentation item. Alternative: map every demo code by the full table (a behaviour change in the demo, for codes the demo cannot normally produce).
- **Q5:** approve CC-29 and SV-29 as written.
- **Q6:** an independent review of the retry path? **Recommended: not required.** The change reuses the existing guard and adds one condition; it is covered by request-count tests, the mutations and the browser check, and the backend's lock and cap are unchanged. Worth it if the developer wants a second view before the final real-service acceptance in 2.11.

## Review log

**Checkpoint 359, normal review by the author** (draft):

| Finding | Severity | Disposition |
|---|---|---|
| R359-01: a retry after `network` may follow a finished paid pass whose result was lost, so it may be a second paid pass | MAJOR (spending, accepted by AC) | user-triggered only (D5); texts make no cost claim; recorded with the browser replay item for 2.11; Q6 |
| R359-02: UX-DR-32's "a new file returns to S2" conflicts with AC 2's "until the page is reloaded" | MAJOR (requirements) | Q1 |
| R359-03: `invalid` could be read as "unknown code" only; it also covers a demo reply and malformed bodies | MINOR | D1, D3; SE4 |
| R359-04: the demo and real texts are two copies today | MINOR | D10 shares the strings; SE19 |
| R359-05: GR31 asserts the interim with a code that becomes Temporary | NOTE | CC-29 changes its reply to `invalid_request`, keeping its subject |

**Checkpoint 360, normal code review** (by the author, with attention to retry safety, Q6):

| Finding | Severity | Disposition |
|---|---|---|
| R360-01: the retry path. `start()` still sets `loading` synchronously before `fetch`, checks mounted, the limit and the file's pre-check; the only new condition is `canRetry` (Temporary only), on refs. Hard stop and Reload required cannot reach it, also not through a new file (the error stays) or a setting | check, no defect | SE5, SE7, SE9–SE11; 22 mutations |
| R360-02: one header comment in `RealOutcome` over-long | NOTE | reflowed; comment only, the built static files are byte-identical to those SE21 checked |
| R360-03: `lib/demo-errors.ts` reads the shared table with a non-null assertion at module load | NOTE | the four codes exist; SE19 and the demo suites cover it |
| R360-04: `expectFailed` (GR24, GR26, GR28) also asserted `aria-disabled`; for the Temporary rows the approved value is "available" | NOTE | the helper takes the expected availability (part of CC-29's expected values); GR31 still asserts aria-disabled with `invalid_request` |

No product defect was found; no defect in the retry guard or the spending protections. The backend (pass lock, call cap, `max_retries=0`) is unchanged.

## Verification record (Checkpoint 360, 2026-12-02)

| Check | Result |
|---|---|
| SE1–SE13, SE15–SE20 | 99 new tests pass (`service-errors.test.tsx`) |
| Row SE14 | 28 new cases in `real-errors.test.ts` pass |
| SE21, headless Chrome 158, built page, synthetic API, real mouse and keys | 20 checks pass, 0 fail, including two negative controls (overflow, the POST counter); demo identical to the approved Story 2.6 snapshot in 21 states |
| SE22, full frontend suite on the final code | 1,406 passed in 40 files (1,279 + 28 + 99); only CC-29's edits |
| Mutations (retry eligibility, groups, new-file rule, guard, timers, `online`, texts, demo strings and CF-2) | 22 on scratch copies, all killed; control passes |
| Lint, type check, production build | pass |
| Dependencies, backend, CSS | unchanged; CI runs the backend suite |
| Manual smoke check | developer-reported pass at Checkpoint 361, see below |

**GR31 (CC-29):** its reply is now `invalid_request`, a Reload-required code, so it still tests its original subject: after a failure, a new valid or invalid file is taken, the error stays, `Generer` stays aria-disabled and described, and nothing is sent. The newly permitted Temporary retry is covered separately (SE5–SE9, SE15, SE16).

**Retry and spending evidence:** no request after 10 minutes of fake time, `online`, `focus`, `pageshow` or `visibilitychange`, in every group (SE18); a setting changes nothing (SE11, SE21); one POST per permitted press, also for ten clicks in one tick, a real double click and keys during S3 (SE7, SE21); Hard stop and Reload required send nothing from any activation or after a new file (SE5, SE9, SE10, SE21). These are application-initiated requests only; they do not prove exactly-once execution in the backend (R359-01, `issues.md`). In SE21, a reply whose body broke off was not resent by Chrome (one POST); the browser's replay of a POST on a connection closed before any reply stays open (spec 2.6 D9).

**Limits:** synthetic replies and dummy files; headless Chrome 158 on Windows; no screen reader, other browser, real backend or real service; no 2.9 error came from a real pass.

## Developer smoke check (Checkpoint 361, 2026-12-02)

**Developer-reported**, with screenshots of the visible outcomes and of the stub's terminal, on the synthetic stub (`retry_stub.py`) and dummy files, with `npm run dev`; not repeated or observed by Claude Code. No real backend or AI service; no screen-reader or cross-browser check.

| # | Step | Reported result |
|---|---|---|
| 1 | `travel.pdf`, `Generer` | `KI-tjenesten svarte ikke`; `Generer` available; normal file chip |
| 2 | Detaljnivå `Standard` → `Detaljert`, one press | results, with the locked bar and PDF page links |
| 3 | `feil-ref.pdf`, `Generer` | `Noe gikk uventet galt` with reference `a1b2c3d4`; `Generer` available |
| 4 | `grense.pdf`, `Generer`; then `ugyldig.pdf` chosen | `Grensen for KI-kall er nådd`, `Generer` unavailable; the chip showed `ugyldig.pdf`, the Hard-stop error and the unavailable `Generer` stayed; no POST |
| 5 | `ugyldig.pdf`, `Generer` | `Forespørselen var ugyldig` with the reload instruction; `Generer` unavailable |

The stub's terminal showed exactly six POSTs: `travel.pdf` attempt 1 (`nb`, `standard`); `travel.pdf` attempt 2 (`nb`, `detailed`); `feil-ref.pdf` attempt 1 and attempt 2 (`nb`, `standard`); `grense.pdf` attempt 1; `ugyldig.pdf` attempt 1. The instructions expected five: the developer also pressed the available `Generer` once after the `internal_error`, a permitted Temporary retry that the stub answered with the same error; what the page showed after it was not reported separately. No POST during the Hard-stop file replacement. Both servers were stopped by the developer.

**Observation, synthetic server only:** a `ConnectionAbortedError: [WinError 10053]` while the stub wrote a `GET /api/status` reply, consistent with the interruption reproduced at Checkpoint 355 (a client closing before the reply); the exact trigger was not established; all six POSTs reached the stub afterwards. No product defect.

**Review record:** the findings above (R360-01 to R360-04) are from the normal code review by the author (Q6); no independent review was made.

**Evidence limits unchanged:** synthetic replies and dummy files only; no real AI service or real backend acceptance; no screen reader or other browser; request counts are application-initiated requests and do not prove exactly-once execution in the backend; a retry after a lost reply may duplicate a paid pass (R359-01, open for Story 2.11); browser replay stays open (spec 2.6 D9).

## Closeout (Checkpoint 362, 2026-12-02)

- **Pull request:** [#62](https://github.com/IBE160-2026/G42-eide/pull/62), head `93ecd3a4e83e285eaca1c4c427a249fe8e561812`; 4 commits (`cbd8ccf`, `be1b985`, `13b83e0`, `93ecd3a`), 16 files, 1,171 insertions, 147 deletions. Created and merged by the developer (title as GitHub proposed it from the branch name).
- **Merge:** `8c5c42d19c8dfbe682f864305fa1a25cdc362b25` (2026-12-02 04:51:57Z), parents `64718a5` and `93ecd3a`; the merged tree equals the approved head's tree. CI run 46812717053: Backend (pytest) and Frontend (Vitest) success.
- **Evidence** as recorded at Checkpoints 360–361: automated (127 new tests and cases, 1,406 in the full suite, 22 of 22 mutations, 20 headless Chrome checks) on synthetic replies and dummy files; the smoke check is developer-reported; the review was the author's normal review, not an independent one. No real AI service or real backend acceptance; no screen reader or other browser; request counts do not prove exactly-once execution in the backend.
- **`issues.md`:** closed: "Story 2.9 **must** replace the interim failure state" and the planning-draft item (P1–P8 decided at Q1–Q6 and frozen). Still open: R359-01 (user-triggered retry and duplicate spending), browser replay, G-5, CF-2 (documentation), the waiting state, the double click, Story 2.10's duties, own-PDF link limits and the rest.
- The frozen block (22 rows) is unchanged.
