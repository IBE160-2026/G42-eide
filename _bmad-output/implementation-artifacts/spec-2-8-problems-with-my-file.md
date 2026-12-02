---
title: 'Story 2.8: Problems with my file (S5: invalid, too big, too little content)'
type: 'feature'
created: '2026-12-02'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/EXPERIENCE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-6-generate-and-see-my-results.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-7-page-links-to-my-own-pdf.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-9-service-limit-and-connection-problems.md'
---

<!-- APPROVED and frozen at Checkpoint 357 (2026-12-02) by the developer, as presented at Checkpoint 356, with Q1-Q6 approved as recommended.
Freeze edits: status, this comment, the status line, the approval tags in CC-28 and SV-28, and the "Decided questions" section. No row or value changed. Whole file as presented at Handover A: 0bc8e3a18b8a3b1968e45e9b658bf6ea4d38c258a0f0bb1228fb50074069b6cf (frozen block then bd3eb740cdf3919b733c67a1f846729d5238abab7093d586ed2c5c261aea5ac9).
Frozen-block SHA-256 (R235-01: CRLF to LF, the lines from "## Intent" through the last line matching ^\| FE\d+ , joined with LF, no trailing LF, UTF-8): 4ef5810ac629ccd12aa753921b337dd37ea01747d86a65a546b82b8d836b024a; 23 rows (FE1-FE23). The marker lines are excluded. -->

> **Status:** approved and frozen at Checkpoint 357 (2026-12-02). Implemented as `bfef0db`; merged into `main` as `64718a5` via PR #61 (2026-12-02); `status` is `done` since the closeout carried on Story 2.9's branch. Planned together with Story 2.9 (its own planning draft, not approved); separate branch, freeze, commits and pull request.

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** every real-mode failure shows Story 2.6's interim `Noe gikk galt` / `Last inn siden på nytt, og prøv igjen.`, and the student is stuck until a reload, even when the only problem is the file.

**Approach:** for the six file-related codes, show the approved headline and action text, mark the file chip, keep the file and the settings, and let a newly chosen file clear the error and return to S2. Establish the failure contract that Story 2.9 extends. Frontend only.

**Out of scope:** the Temporary, Hard-stop and Reload-required groups, network failures and invalid replies (Story 2.9; they keep spec 2.6 D12 until then); any retry of the same submission; the demo error mapping (CF-2, Story 2.9); `Ny fil` and leave protection (2.10); any backend, contract or CSS-token change.

## Verified facts

1. **Requirements** (`epics.md:1275-1304`): AC 1 the six codes with the exact headline and action text and the `message` as a muted detail line, focus to the headline; AC 2 `file_too_large` per `limit`; AC 3 file and settings kept, problem chip, bar unlocked, `Generer` aria-disabled until the file is replaced (UX-DR-34); AC 4 a new file clears the error and shows S2, with the pre-check run again; D-4 decided here; Vitest covers every code's text, all four `limit` variants, the problem chip and the S5 → S2 exit.
2. **Texts** (EXPERIENCE.md → Error headline + action per code, lines 116-121): quoted exactly in the decision table below. `file_too_large`: `bytes` → `Filen er større enn <max_upload_mb> MB.`, `pages` → `PDF-en har mer enn <max_pdf_pages> sider.`, `characters` and `tokens` → `Dokumentet inneholder for mye tekst.`, each followed by `Prøv med én forelesning om gangen.` UX-DR-7: `<max_upload_mb>` from `limits.max_upload_bytes` (÷ 1,048,576, at most one decimal, decimal comma; `formatUploadLimitMb`), `<max_pdf_pages>` from `limits.max_pdf_pages`; no number for characters or tokens.
3. **Groups** (EXPERIENCE.md S5 error groups, UX-DR-34): Invalid file (`unsupported_file_type`, `bad_text_encoding`, `unreadable_file`, `no_extractable_text`), Too big (`file_too_large`), Too little content (`insufficient_content`): file kept and marked, `Generer` aria-disabled until the file is replaced. S5 exit (EXPERIENCE.md S5, UX-DR-32): choosing a new file clears the error and returns to S2, with the pre-check as usual.
4. **Problem chip** (UX-DR-15, EXPERIENCE.md → File chip): the problem variant also for invalid, too-big and too-little-content rejections; it states the problem in text, "visually hidden if not shown": the pre-check message, or the S5 error headline. The approved mockup's error frame (`direction-refined-rolig.html:318-334`) shows the S5 chip with the error icon, name and meta, and no visible problem text.
5. **Backend** (`backend/app`): the envelope carries `limit` exactly for `file_too_large` and `reference_id` exactly for `internal_error`; `isErrorEnvelope` enforces both. `limit` is `bytes` at the route, `pages` in validation, `characters` in extraction and `tokens` at the cost gate, all before any AI call. `insufficient_content` comes from the AI's own reply, so it follows a paid call.
6. **Today** (spec 2.6 D4, D12; `lib/generate.ts`, `RealProvider`, `RealOutcome`, `RealControls`): the outcome keeps only a `message`, and only for a known code with a non-empty message; the code, `limit`, reference and the difference between a network failure and an invalid reply are dropped. In S5 the bar is unlocked and the settings fields keep their values (local state of the bar); a new file is accepted, but the error stays and `start()` refuses outside `ready`.
7. **Existing tests**: of the tests that assert the interim, `generate.test.tsx` (GR24, GR26, GR27, GR31) and `own-pdf-links.test.tsx` (OP7, OP10) use only 2.9 codes, invalid bodies or network failures and stay valid. `generate-request.test.ts` GR23–GR26 assert the outcome's shape and must change with D1 (CC-28).
8. **Demo** (`lib/demo-errors.ts`, Story 1.15 D10, D12, CF-2): its own matrix, an `errorId` that moves focus on every error, unchanged here.

## Requirements

| Source | Covered by |
|---|---|
| AC 1, UX-DR-32, UX-DR-33 | D2, D4, D6; FE1–FE3, FE13, FE19 |
| AC 2, UX-DR-7 | D2; FE2 |
| AC 3, UX-DR-15, UX-DR-34 | D4, D5; FE4–FE6 |
| AC 4, UX-DR-16 | D5; FE7–FE10 |
| D-4 | D5 (Q1); FE6 |
| "Vitest covers …" | FE1–FE18 |
| FR-1, FR-7 | D1–D5 |
| AR-16, AD-16 (no automatic retry, one pass) | D7; FE5, FE11, FE16 |
| AR-8, AD-18 (privacy, plain text) | D9; FE13, FE20 |
| Story 2.7 URL ownership | D8; FE17 |
| Demo unchanged | D10; FE21 |

## Shared error-handling decision table (Stories 2.8 and 2.9)

Exact texts, from EXPERIENCE.md lines 115-131; nothing new. "Detail" is the backend `message` as the muted line, plain text, only from a valid envelope with a known code, and only when not empty (Q5).

| Category | Codes / cause | Headline | Action text |
|---|---|---|---|
| Invalid file | `unsupported_file_type` | `Filtypen støttes ikke` | `Velg en PDF- eller TXT-fil.` |
| Invalid file | `bad_text_encoding` | `Tekstfilen kan ikke leses` | `Lagre filen som UTF-8, eller velg en annen fil.` |
| Invalid file | `unreadable_file` | `Filen kan ikke åpnes` | `PDF-en kan være skadet eller passordbeskyttet. Velg en annen fil.` |
| Invalid file | `no_extractable_text` | `Fant ingen lesbar tekst` | `Skannede PDF-er og sider med bare bilder støttes ikke. Velg en PDF med tekst du kan markere.` |
| Too big | `file_too_large`, `limit: bytes` | `Dokumentet er for stort` | `Filen er større enn <max_upload_mb> MB. Prøv med én forelesning om gangen.` |
| Too big | `file_too_large`, `limit: pages` | `Dokumentet er for stort` | `PDF-en har mer enn <max_pdf_pages> sider. Prøv med én forelesning om gangen.` |
| Too big | `file_too_large`, `limit: characters` or `tokens` | `Dokumentet er for stort` | `Dokumentet inneholder for mye tekst. Prøv med én forelesning om gangen.` |
| Too little content | `insufficient_content` | `For lite innhold` | `Dokumentet har for lite fagstoff til et fullt studiesett. Velg et dokument med mer innhold.` |
| Temporary (2.9) | `generation_in_progress` | `En generering pågår allerede` | `Vent til den er ferdig – den kan være startet i en annen fane – og prøv igjen.` |
| Temporary (2.9) | `ai_unavailable` | `KI-tjenesten svarte ikke` | `Tjenesten kan være treg eller utilgjengelig akkurat nå. Vent litt, og prøv igjen.` |
| Temporary (2.9) | `ai_rate_limited` | `For mange forespørsler` | `Du har sendt for mange forespørsler på kort tid. Vent litt før du prøver igjen.` |
| Temporary (2.9) | `ai_output_invalid` | `Svaret besto ikke kvalitetskontrollen` | `KI-svaret var ufullstendig eller manglet gyldige sidehenvisninger, så det vises ikke. Du kan prøve igjen.` |
| Temporary (2.9) | `internal_error` | `Noe gikk uventet galt` | `Prøv igjen. Hvis feilen gjentar seg, oppgi referansen: <reference_id>.` |
| Temporary (2.9) | network failure during generation | `Mistet kontakten med serveren` | `Sjekk at serveren kjører, og prøv igjen.` |
| Hard stop (2.9) | `ai_credits_exhausted` | `KI-kreditten er brukt opp` | `Det må fylles på kreditt i Anthropic-kontoen. Last deretter inn siden på nytt. Demoen fungerer fortsatt.` |
| Hard stop (2.9) | `session_call_limit_reached` | `Grensen for KI-kall er nådd` | `Appen har en grense for antall KI-kall per oppstart for å beskytte budsjettet. Start serveren på nytt, og last inn siden på nytt.` |
| Reload required (2.9) | `invalid_request` | `Forespørselen var ugyldig` | `Last inn siden på nytt, og prøv igjen.` |
| Reload required (2.9) | `demo_mode_no_uploads`, `demo_not_enabled`, `not_found`, `method_not_allowed`, an invalid envelope or reply, an unknown code | `Noe gikk galt` | `Last inn siden på nytt, og prøv igjen.` |
| Not S5 (unchanged) | `/api/status` fails (S0x, Story 1.5) | `Får ikke kontakt med appens server` | `Sjekk at serveren er startet, og trykk «Prøv igjen».` |

Behaviour per group. "Kept" = the bar is unlocked and shows the submitted file and the settings fields with their values. All errors: `<h2 tabindex="-1">` headline → action text → detail; focus moves to the headline once per error; no `role="alert"`, nothing announced for the error itself; `Generer` is never natively disabled.

| Group | Chip | Upload, settings | `Generer` | New file | Setting only (D-4) | Same submission again | Story | Evidence |
|---|---|---|---|---|---|---|---|---|
| Invalid file, Too big, Too little content | problem variant; headline as visually hidden text | available; kept | aria-disabled, described by the action text | clears the error → S2, pre-check again | keeps the error (Q1) | no; only after a file is chosen (Q4: any accepted choice, also the same file) | 2.8 | Vitest FE1–FE19; browser FE22; developer smoke |
| Temporary | normal | available; kept | **available** (a user-triggered pass, may be a new paid call, counts toward the cap) | clears the error → S2 (UX-DR-32) | keeps the error; a retry sends the current values (2.9 P2) | yes, by pressing `Generer` | 2.9 | Vitest per code; request counts |
| Hard stop | normal | available; kept | aria-disabled until a reload | 2.9 P1 (recommended: the error stays) | keeps the error | no | 2.9 | Vitest per code |
| Reload required | normal | available; kept "when safe" | aria-disabled | 2.9 P1 (recommended: the error stays) | keeps the error | no | 2.9 | Vitest per code |
| Until 2.9: every non-2.8 failure | normal | available; kept | aria-disabled (spec 2.6 D12) | accepted, error stays (D12) | keeps the error | no | 2.6 D12 | GR24, GR26, GR31 unchanged |

**Reconciled:**
- **D-3** (`epics.md:292`, decided in 2.5): a valid choice is announced `Fil valgt: <filnavn>`. Unchanged; it also applies to a choice in S5 (D6).
- **D-4** (`epics.md:293`, EXPERIENCE OQ 11): decided here, Q1.
- **Spec 2.6 D3** (locked bar): unchanged in S3 and S4; S5 stays unlocked. **Spec 2.6 D4** (reply): extended by D1, as D4 itself foresaw ("Stories 2.8 and 2.9 extend the failure with code, `limit`, reference and network").
- **CF-2** (Story 1.15, `issues.md:71`): the demo keeps its approved deviation in 2.8. Demo uploads are impossible, so the demo route cannot send the 2.8 codes except `insufficient_content` from a fixture. Planned for 2.9 (P5), because the demo's remaining codes are 2.9's groups.

## Decisions

- **D1 — outcome** (`lib/generate.ts`): `GenerateOutcome` becomes `success` | `error` (a valid envelope with a code of the closed list: `code`, `message` as sent, `limit` and `referenceId` when present) | `network` (`fetch` rejects or throws, or the body cannot be read) | `invalid` (anything else, including an unknown code or an invalid envelope). Nothing of an exception, status or unrecognised body is kept, as before. The provider's own interruption (cleanup during S3, spec 2.6 D11) is a failure of its own kind in the state, not an outcome. Story 2.9 maps all of them; Story 2.8 maps only `error` with the six codes.
- **D2 — texts** (`lib/real-errors.ts`, new, pure): `realErrorView(failure, limits)` returns `{ headline, action, detail, group }`. The six codes give the decision table's texts and group `"file"`; every other failure gives spec 2.6 D12's texts and group `"interim"`, with the detail only for a known code (as today). The `file_too_large` action is the variant, one space, then `Prøv med én forelesning om gangen.`; without a valid `limit` there is no envelope (fact 5). The texts are kept in one table that Story 2.9 completes; the code list stays checked against `ErrorCode` by the type checker.
- **D3 — state**: `{ phase: "error"; failure; errorId }`. `errorId` grows with every applied failure; it is the key for focus (D6). No object URL is part of it (D8).
- **D4 — S5 view and bar**: `RealOutcome` renders the error state as today (`error-state`, icon, `h2`, `p#real-error-action`, `p.error-state__detail` only with a detail). For group `"file"`, `FileChip` gets the problem variant (error icon, `file-chip-problem`) with the headline as visually hidden text (Q2), without the pre-check's `id`; `Last opp` and the settings stay available with their values; `Generer` is aria-disabled and described by `real-error-action`, as in D12. For `"interim"` nothing changes from D12.
- **D5 — exits** (Q1, Q3, Q4): in S5 with group `"file"`, every accepted file choice (`chooseFile`, refs, as today) moves the state to `ready` through `update()`: the error disappears, S2 shows with the pre-check of the new file, and `Generer` follows S2's rules. A cancelled picker changes nothing. Changing only a setting changes no state. With group `"interim"` a choice is accepted and the error stays (D12).
- **D6 — focus and announcements**: focus moves to the headline when an error with a new `errorId` is shown, also after S5 → S2 → S3 → S5 with the same code; a re-render, a setting change or the page being hidden and shown (`<Activity>`) does not move it again (a ref keeps the last focused id; this also covers the real-mode part of CR-11). Nothing is announced for an error; the status region is cleared at the failure (as today). A file choice in S5 is announced exactly as in S2 (`Fil valgt: <filnavn>` or the pre-check message).
- **D7 — no new way to send**: `start()` is unchanged (ready only, refs, one request; spec 2.6 D1). S5 → S2 is the only new transition, and it starts nothing. No retry, timer or automatic action. After S5 → S2 a press is a new pass with the new file, which may be a new paid call; the same file chosen again counts as a new choice (Q4).
- **D8 — Story 2.7**: `update()` remains the only transition and revokes only when leaving `success`; `error` and `ready` carry no URL, so no URL is created or revoked on any 2.8 path. A success after S5 → S2 creates exactly one URL, as in 2.7.
- **D9 — privacy and safety**: as spec 2.6 D10. `message`, the file name and the course code are React text nodes; no `dangerouslySetInnerHTML`, logging, storage or extra request; the file is not read.
- **D10 — demo**: `DemoProvider`, `DemoOutcome` and `lib/demo-errors.ts` unchanged; demo DOM and requests as on `main`.
- **D11 — CSS**: none expected: `sr-only`, `file-chip-problem` and `error-state` exist. Any change is asked first.

### CC-28 — authorized changes to existing tests [APPROVED, Q6]

`generate-request.test.ts` GR23–GR26: only the expected outcome values (the `FAILURE` constant and `{ kind: "failure", message }`) change to D1's shapes. The known-code-with-empty-message line in GR24 becomes an `error` with `message: ""` (Q5). Every input and every other assertion stays. No change in any other test file.

### SV-28 — supersession [APPROVED, Q6]

Spec 2.6 D12 for the six codes (texts, chip, the new-file exit), and in D4 the failure's shape and the rule "a known code with an empty message is a failure without one" (Q5). Spec 2.5 D4/D6: the problem chip now also marks an S5 file rejection, with a hidden text. The specs are not edited. `issues.md`: the item "Story 2.8 **must** replace the interim failure state" closes at Story 2.8's closeout; the 2.9 item, browser replay, the waiting state and the double click stay open unchanged.

**Ask first:** any other file, text, dependency or rule; any backend or CSS change.
**Never:** a real provider call, backend startup or key; `.env`; an automatic retry; a timer around the request; storage; `dangerouslySetInnerHTML`; native `disabled` on `Generer`; new Norwegian text; a change to the demo.

## I/O matrix

Tests: `frontend/__tests__/file-errors.test.tsx` (the real `<Home />`, faked `fetch`, as `generate.test.tsx`) and `real-errors.test.ts` (pure). Synthetic replies and dummy files only. "Settings" = `en`, `Detaljert`, course code `  LOG201 ` unless stated.

| Row | Setup | Expected |
|---|---|---|
| FE1 | each Invalid-file code, `message` `Melding.` | exact headline, action, detail; one `h2` (`tabindex="-1"`) focused; no `role="alert"`; the region cleared, nothing announced |
| FE2 | `file_too_large` × `bytes`, `pages`, `characters`, `tokens`; status limits 10485760 / 80, and 11010048 / 3 | `Filen er større enn 10 MB. …`, `… 10,5 MB. …`; `PDF-en har mer enn 80 sider. …`, `… 3 sider. …`; the text without a digit for characters and tokens; each ends with ` Prøv med én forelesning om gangen.` |
| FE3 | `insufficient_content` | exact texts and detail |
| FE4 | FE1–FE3 bar | `upload-bar` not locked; `Last opp` and the input enabled; the chip with name and meta, `file-chip-problem`, error icon decorative, the headline as its visually hidden text and no `#real-file-problem`; the three fields with the values chosen before the press |
| FE5 | FE1–FE3 `Generer` | aria-disabled, not natively disabled, same node, described by `real-error-action` (which exists once); click, `detail: 0`, Enter, Space and `start` called directly: no POST, no state change |
| FE6 | in S5, change each setting, several times, also back (D-4, Q1) | error, texts, chip and `Generer` unchanged; focus not moved; nothing announced; no POST |
| FE7 | in S5, a new valid file | error gone; S2: normal chip with the new name, `Fil valgt: <name>` announced, `Generer` available without description; settings unchanged; focus on `Last opp`; one press → exactly one POST with the new file and the current settings |
| FE8 | in S5, a new file of the wrong type, and one over the size limit | error gone; S2 with the pre-check message visible in the chip (`#real-file-problem`), announced; `Generer` aria-disabled and described by it; no POST |
| FE9 | in S5, the same `File` chosen again (Q4) | as FE7 |
| FE10 | in S5, the picker cancelled (no file) | nothing changes; nothing announced |
| FE11 | S5 → new file → press → S5 with the same code, then with another 2.8 code | each new error focused once; texts of the latest; exactly two, then three POSTs in all |
| FE12 | S5, then re-render, setting change, `<Activity>` hidden → visible, Strict Mode | focus not moved back to the headline after the first time; state kept |
| FE13 | 2.8 codes with an empty `message` (Q5), with markup, with line breaks and spaces | texts without detail line; the message as exact text, no element created |
| FE14 | every non-2.8 failure: the 12 other codes, network, invalid bodies, invalid envelopes (also `file_too_large` without or with a wrong `limit`), interruption | spec 2.6 D12 exactly: texts, detail rule, a new file accepted but the error kept, `Generer` aria-disabled, no POST |
| FE15 | `classifyGenerateReply`, `requestGenerate` | D1 for every code with every `limit` and the reference; network for reject, throw and body error; invalid for the rest; no marker text kept |
| FE16 | after S5 → S2: two and ten clicks in one tick, before a re-render; a choice during the new S3 | exactly one POST; the choice refused |
| FE17 | PDF: S5 → S2 → success; and every 2.8 path | no `createObjectURL` before the success; then exactly one, revoked once on unmount; no page link in S5 |
| FE18 | Strict Mode: FE1, FE7 | one POST per press; one focus per error; S5 → S2 works |
| FE19 | heading outline and ids in S5 and after the exit | one `h2` in the results area; no dangling `aria-describedby`; no duplicate id |
| FE20 | the whole FE flow with spies as GR28 | no storage, console, `sendBeacon`, extra request or file read; title and URL unchanged |
| FE21 | demo: the whole Epic 1 flow and its error matrix | demo DOM, texts and requests as on `main`; no `/api/generate` |
| FE22 | automated browser check, built page, synthetic API, headless Chrome | FE1, FE4–FE8, FE11 with real keys and clicks; focus ring on the headline; the chip's hidden text not visible but in the accessibility tree; no overflow in S5 at 320 px and 200 %; request counts; negative controls |
| FE23 | existing suites, lint, type check, production build | pass; only CC-28's edits |

</frozen-after-approval>

## Code Map

| File | Change |
|---|---|
| `frontend/lib/generate.ts` | D1: outcome union; `classifyGenerateReply`, `requestGenerate`; header comment |
| `frontend/lib/real-errors.ts` | new: D2 |
| `frontend/components/RealProvider.tsx` | D3, D5, D7: error state with `failure` and `errorId`; `chooseFile` in S5 (file group) → `ready` through `update()`; cleanup's interruption; comments |
| `frontend/components/RealOutcome.tsx` | D4, D6: texts from `realErrorView`, focus once per `errorId` |
| `frontend/components/RealControls.tsx` | D4: the chip's problem and `Generer`'s description in S5; comment |
| `frontend/components/FileChip.tsx` | D4: an optional hidden problem text without `id` (Q2) |
| `frontend/__tests__/file-errors.test.tsx`, `real-errors.test.ts` | new: FE1–FE21 |
| `frontend/__tests__/generate-request.test.ts` | CC-28 only |

Not touched: the backend, CSS, dependencies, `PageLinks`, `ResultTabs`, the panels, the demo components and `lib/demo*.ts`, `lib/file-check.ts`.

## Verification

- **Handover B:** targeted Vitest runs while developing; about 15 mutations (each group's text, a `limit` variant, the chip, the exit, D-4, the guard, the focus key, the empty message, the 2.7 pairing); FE22 on the final bytes; one full frontend regression, lint, type check and build on the final bytes; dependencies and backend unchanged (CI runs the backend suite).
- **Developer smoke check (about three minutes, synthetic stub, dummy files, no paid call):** a stub that answers by file name: `skannet.pdf` → `no_extractable_text`, `for-lang.pdf` → `file_too_large` `pages`, `for-lite.txt` → `insufficient_content`, anything else → a valid reply. Check the texts, the marked chip, that a setting change keeps the error, that a new valid file gives S2 and results.
- **Review:** normal review by the author (risk: moderate, frontend state only); no independent review unless the developer asks.

## Decided questions (Q1–Q6 approved as recommended by the developer at Checkpoint 357)

The questions as presented at Checkpoint 356, each **Decided: as recommended**. Q4 as the developer confirmed it: every accepted choice counts as a replacement, also the same file; a pass still needs an explicit press of `Generer`.

- **Q1 (D-4, D5):** does changing only a setting in S5 keep the error? **Recommended: yes, keep it.** The file is the problem; the approved texts all ask for another file; clearing it would leave the student in a state with no message and an unavailable `Generer`. Alternative: clear the error but keep `Generer` aria-disabled (a state the UX does not describe).
- **Q2 (D4, UX-DR-15):** the chip's problem text in S5: **Recommended: the S5 headline, visually hidden**, as the mockup shows no text and the headline is visible in the results area. Alternative: visible, as in the pre-check.
- **Q3 (D5):** the new-file exit only for the 2.8 groups, with every other failure keeping spec 2.6 D12 until 2.9? **Recommended: yes**; no new path to a paid call opens before Story 2.9 decides its groups (P1).
- **Q4 (D5, D7):** does any accepted choice count as replacing the file, also the same file chosen again? **Recommended: yes**; the page cannot tell a fixed file from an unchanged one, and the choice is the student's. After `insufficient_content` a re-sent file may be a new paid call, user-triggered (AR-16).
- **Q5 (D1, D2):** a known code with an empty `message`: today a generic failure without detail. **Recommended: the code's own texts without a detail line**, as in demo (Story 1.15 D12).
- **Q6:** approve CC-28 and SV-28 as written.

## Review log

**Checkpoint 356, normal review by the author** (draft):

| Finding | Severity | Disposition |
|---|---|---|
| R356-01: UX-DR-32's "choosing a new file returns to S2" contradicts Story 2.9's "`Generer` aria-disabled until the page is reloaded" for Hard stop | MAJOR (requirements) | 2.8 scope limited to the file groups (Q3); decision moved to 2.9 (P1) |
| R356-02: the outcome drops `code`, `limit`, reference and network, so 2.8 cannot render its texts without changing it | MAJOR (design) | D1 extends it once for 2.8 and 2.9; CC-28 |
| R356-03: re-showing the page (`<Activity>`) would focus an old error again (CR-11) | MINOR | D6 focuses once per `errorId`; FE12 |
| R356-04: re-choosing the same file after `insufficient_content` may cost another paid call | NOTE | Q4; user-triggered, consistent with AR-16 |
| R356-05: `file_too_large` with `limit: bytes` normally cannot pass the pre-check | NOTE | still tested (FE2); the file may change on disk, and the limits could differ |

**Checkpoint 357, normal code review** (by the author; no independent review for this story):

| Finding | Severity | Disposition |
|---|---|---|
| R357-01: two header comments (`RealOutcome`, `RealProvider`) wrapped badly, and one long JSX line in `RealControls` | NOTE | reflowed; comments and formatting only, the built static files are byte-identical to those FE22 checked |
| R357-02: `focusedError` lives in `RealOutcome`; if that component were ever remounted (not reachable with one route), an old error could be focused once more | NOTE | accepted; recorded here |
| R357-03: the provider's interruption is now its own failure kind; it keeps spec 2.6 D12 | NOTE | as D1, D2; FE14 |

No product defect was found.

## Verification record (Checkpoint 357, 2026-12-02)

| Check | Result |
|---|---|
| FE1–FE21 | 89 new tests pass (`file-errors.test.tsx` 50, `real-errors.test.ts` 39) |
| FE22, headless Chrome 158, built page, synthetic API, real mouse and keys | 25 checks pass, 0 fail, including three negative controls; demo identical to the approved Story 2.6 snapshot in 21 states |
| FE23, full frontend suite on the final code | 1,279 passed in 39 files (1,190 + 89); only CC-28's edits (`generate-request.test.ts`); every other existing test unchanged and passing |
| Mutations | 21 on scratch copies, all killed; control passes |
| Lint, type check, production build | pass |
| Dependencies, backend, CSS | unchanged; CI runs the backend suite |
| Manual smoke check | developer-reported pass at Checkpoint 358, see below |

**Limits:** synthetic replies and dummy files; headless Chrome 158 on Windows; no screen reader (the hidden chip text was checked in Chrome's accessibility tree only), other browser, real backend or real service. `insufficient_content` and the `characters`/`tokens` limits were never produced by a real pass here.

## Developer smoke check (Checkpoint 358, 2026-12-02)

**Developer-reported**, on the synthetic stub (`file_stub.py`) and the dummy files, with `npm run dev`; not repeated or observed by Claude Code. No real backend or AI service.

| # | Step | Reported result |
|---|---|---|
| 1 | Detaljnivå `Detaljert`, Emnekode `LOG201`, `skannet.pdf`, `Generer` | `Fant ingen lesbar tekst`, the action text and the detail line; the red problem chip; `Generer` unavailable; `Detaljert` and `LOG201` kept |
| 2 | Språk på resultatene changed to `Engelsk` | the error, the red chip and the unavailable `Generer` stayed; no POST was sent |
| 3 | `for-lang.pdf`, `Generer` | `Dokumentet er for stort` with the 80-page action text |
| 4 | `for-lite.txt`, `Generer` | `For lite innhold`, the action text and the detail line |
| 5 | `min-forelesning.pdf`, `Generer` | results: the locked settings, English synthetic results, four tabs and PDF page links |

The stub's terminal showed exactly four POSTs: `skannet.pdf` (`nb`, 2,856 bytes), `for-lang.pdf` (`en`, 2,857), `for-lite.txt` (`en`, 506), `min-forelesning.pdf` (`en`, 2,864); no traceback. Both servers were stopped with Ctrl+C by the developer.

**Reported final states only:** the intermediate S2 state after each new file (the error gone and a normal chip before the press) and the focus position were not reported separately; they rest on FE7, FE11 and FE22. Whether `Generer` was pressed in step 2 was not reported separately; the reported count of four POSTs shows that nothing was sent after the language change.

**Evidence limits unchanged:** synthetic replies and dummy files only; no real AI service or real backend acceptance; no screen reader or other browser; `insufficient_content` and the `characters`/`tokens` limits never came from a real pass. All open items in `issues.md` stay open.

## Closeout (Checkpoint 359, 2026-12-02)

- **Pull request:** [#61](https://github.com/IBE160-2026/G42-eide/pull/61), head `e8838c5d2d4163d18cfd228bfcbf9bbb4405adfa`; 4 commits (`2e04a21`, `934ec50`, `bfef0db`, `e8838c5`), 16 files, 1,229 insertions, 48 deletions. Created and merged by the developer, with the developer's own description.
- **Merge:** `64718a5ef761a3dc7b519fbfea24e276c53e2833` (2026-12-02 03:56:06Z), parents `fcd9067` and `e8838c5`; the merged tree equals the approved head's tree. CI run 46805902528: Backend (pytest) and Frontend (Vitest) success.
- **Evidence limits** are those recorded at Checkpoints 357–358: automated evidence (89 new tests, 1,279 in the full suite, 21 of 21 mutations, 25 headless Chrome checks) on synthetic replies and dummy files; the smoke check is developer-reported (final states; the intermediate S2 states and focus rest on the automated evidence); no real AI service or real backend acceptance; no screen reader or other browser; `insufficient_content` and the `characters`/`tokens` limits never came from a real pass.
- **`issues.md`:** the item "Story 2.8 **must** replace the interim failure state" is closed. Still open: Story 2.9's superseding item and its planning draft (P1–P8), browser replay, the waiting state, the double click, CF-2, Story 2.10's duties, own-PDF link limits and the rest.
- The frozen block (23 rows) is unchanged.
