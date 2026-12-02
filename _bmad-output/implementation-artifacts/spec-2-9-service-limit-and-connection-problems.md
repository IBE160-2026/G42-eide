---
title: 'Story 2.9: Service, limit and connection problems (S5: other groups)'
type: 'feature'
created: '2026-12-02'
status: 'planning-draft'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/EXPERIENCE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-8-problems-with-my-file.md'
---

> **Status:** PLANNING DRAFT, written with Story 2.8 at Checkpoint 356. Not a specification: no frozen block, no acceptance matrix to approve yet. It becomes Story 2.9's draft specification at its own Handover A, after Story 2.8 is merged, with the facts checked again against the code as merged.

## Scope

**Requirements** (`epics.md:1306-1333`; FR-7, AR-16, UX-DR-32 to UX-DR-34): the Temporary group (`ai_unavailable`, `ai_rate_limited`, `ai_output_invalid`, `generation_in_progress`, `internal_error` with `<reference_id>`, a network failure during generation → `Mistet kontakten med serveren`) with `Generer` **available**; the Hard-stop group (`ai_credits_exhausted`, `session_call_limit_reached`), no cap number, `Generer` aria-disabled until the page is reloaded; the Reload-required group (`invalid_request`, unknown codes), `Generer` aria-disabled; file and settings kept; no automatic retries anywhere (frontend, backend, SDK `max_retries=0`); a user-triggered retry starts a new pass that may make another paid call and counts toward the call cap; the texts unchanged, never claiming or implying that a retry is free or costs money; the README clause (Story 2.11, G-5); Vitest covers every code's text and `Generer` per group.

**Texts and behaviour:** the shared decision table in spec 2.8 (its "Shared error-handling decision table"), rows marked 2.9.

## What Story 2.8 establishes for 2.9 (to avoid rework)

- **Outcome** (spec 2.8 D1): `success` | `error` (code, message, `limit`, `referenceId`) | `network` | `invalid`; the provider's interruption as its own failure kind.
- **Texts** (spec 2.8 D2): `realErrorView` and one text table; 2.9 replaces the `"interim"` group by `"temporary"`, `"hardstop"` and `"reload"` and adds the 12 remaining rows.
- **State and focus** (spec 2.8 D3, D6): `errorId` and focus once per error, so a repeated identical error moves focus again and a re-shown page does not (the `issues.md` duty "focus on every repeated error", CR-11).
- **The S5 → S2 exit** through `update()` (spec 2.8 D5), which 2.9 widens or not per group (P1).

## Proposed decisions (for Story 2.9's Handover A)

- **P1 — a new file in Hard stop and Reload required:** UX-DR-32 says a new file returns to S2; Story 2.9's AC says `Generer` stays aria-disabled until the page is reloaded. **Recommended: the file is accepted and the error stays** (as spec 2.6 D12 today), so the reload instruction stays visible and no new pass can start before the reload. Temporary: a new file clears the error → S2 (UX-DR-32).
- **P2 — retry from Temporary:** `start()` also accepts `error` when the group is Temporary, with the same refs, guard and one request; it sends the current file and the current field values (a setting changed in S5 is used). The texts stay as approved; no added wording about cost (EXPERIENCE.md Voice and Tone).
- **P3 — network versus invalid:** `network` (rejected `fetch`, or the body broke off) → `Mistet kontakten med serveren`, Temporary. Note: when the body broke off, the backend may have finished a paid pass; a retry is then a new paid pass (as the AC allows). `invalid` (any reply that is neither a valid result nor a valid envelope, a demo reply, an unknown code) → `Noe gikk galt`, Reload required, no detail.
- **P4 — the provider's interruption** (cleanup during S3, spec 2.6 D11, `<Activity>`): **recommended: Reload required** (`Noe gikk galt`), because the pass may still run in the backend, and a retry would meet `generation_in_progress`.
- **P5 — CF-2 (demo):** **recommended:** the demo uses the shared text table, so every code reachable from `POST /api/demo` gets its EXPERIENCE.md text and group, with `Vis eksempel` in `Generer`'s place, which closes CF-2 with an approved behaviour change in the demo. Alternative: keep the deviation and record it in EXPERIENCE.md at its next revision. Either way, approved separately, and the demo regression is part of the evidence.
- **P6 — `internal_error`:** the reference comes only from a validated envelope (eight lowercase hexadecimal characters); without it, the envelope is invalid (P3).
- **P7 — no automatic retry, AR-16:** the backend sets `max_retries=0` (`backend/app/connectors/real.py:104`) and `backend/tests/test_real_connector.py` refers to it; 2.9 cites that test (checked again then) instead of any real call. The frontend adds no retry, timer or reconnect.
- **P8 — the bar in Reload required, "kept when safe":** recommended: kept, as no Reload-required cause depends on the file.

## Coverage to plan (rows to be written at 2.9's Handover A)

Every code's exact texts; the `<reference_id>`; `Generer` per group (click, Enter, Space, `start` called directly); request counts (one per user-triggered retry, none otherwise, none in Hard stop and Reload required); focus on every repeated error and not on re-show; the new-file rule per group (P1); a setting changed in S5 and used by a retry (P2); network before headers and while reading the body; invalid replies; the interruption (P4); the demo per P5; Story 2.7's URL pairing after a retry that succeeds; privacy and plain text as GR27, GR28; a short browser check; a smoke check with a stub that answers each group, no paid call.

## Kept visible, not changed in scope

- **Browser replay** (spec 2.6 D9, `issues.md:103`): a retry is a new application-initiated request; the browser's own resend stays an accepted limit, reassessed in 2.11.
- **Indefinite waiting** (spec 2.6 D6): no client timeout; unchanged.
- **Double-click focus** (GR33, `issues.md:109`): unchanged; assessed in 2.11 or 3.6.
- **G-5** (`issues.md:26`): Story 2.9's README clause is verified in Story 2.11.

## Open questions for later

P1–P8 above; whether 2.9 needs a browser check beyond focus and request counts.
