---
title: 'Story 3.5: Final real-mode quality session: citations, languages and cost log'
type: 'verification'
created: '2026-12-12'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/ARCHITECTURE-SPINE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-11-real-mode-setup-guide-and-real-mode-acceptance.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-3-2-record-and-review-the-final-demo-fixture.md'
  - '{project-root}/docs/testing/citation-quality.md'
  - '{project-root}/docs/testing/cost-log.md'
  - '{project-root}/docs/testing/test-notes.md'
  - '{project-root}/.logs/amma-kwaasi-eide/issues.md'
---

<!-- Frozen at Checkpoint 456 (G0). The frozen block runs from "## Intent" up to, not including, the line "<!-- End of the proposed frozen block. -->"; SHA-256 2edb4cf32c12b7c52bab7fc2f713017bcc61b4178836529ce2901f9499e486b2 (LF-normalised lines joined with LF). Records go after the end marker. -->

> **Status:** revision 2 (Checkpoint 456, 2026-12-12), with the review findings R456-01 to R456-09 applied, approved and frozen at G0, Checkpoint 456. Decisions D1–D10 approved at Checkpoint 455 (planning only; no paid execution is approved by this specification). Base: `main` at `d6d450d` (Story 3.4 merged, PR #68); branch `story/3-5-final-real-mode-quality-session-citations-languages-and-cost` at `63984cb` (Story 3.4 closeout, documentation only, not pushed).

## Intent

**Problem:** citation quality and language handling of real AI output must be judged by a person and recorded honestly (NFR-6, NFR-7, NFR-11, NFR-15; AR-21 layer 4). Earlier real-mode runs cover one document (the developer's own sample lecture), one TXT run and one Norwegian document in both output languages; no English-language source document has been run, fewer than three PDFs have citation ratings, the Standard-versus-Detaljert depth comparison (G-C7) is not concluded, and the Console reconciliation of earlier paid calls is pending.

**Approach:** documentation and a small, approved real-mode session through the app's normal interface. Reuse the valid historical evidence on the unchanged real-mode code path; run three separately approved paid generations (R1–R3) for the confirmed gaps; record manual ratings, language and terminology checks, the G-C7 observation and every paid call; reconcile costs by token counts with the provider's records. No application, prompt, test, fixture or sample change.

## Acceptance criteria (authoritative: `epics.md` Story 3.5)

- **A1** — Given 3–5 permitted test PDFs (own or openly licensed; course PDFs only with confirmed permission, never committed) and the developer's explicit approval of the session, when each runs in real mode, then `docs/testing/citation-quality.md` records about 5 items per PDF as supports / partly / doesn't, with page numbers, and content excerpts appear only for documents that may be committed (the epic cites AR-19 here; see D9).
- **A2** — Given at least one Norwegian document, when it runs with both `nb` and `en` output, then the terminology rule (the original term in brackets on first use) and the page references are checked by hand and recorded (NFR-7, NFR-11).
- **A3** — Given at least one permitted English-language source document, when it runs in real mode, then its output and, where the document is a PDF, its page references are checked by hand and recorded (NFR-15).
- **A4** — Given one TXT document, when it runs, then the results have no page references.
- **A5** — Given every paid call in the session, when it completes, then `docs/testing/cost-log.md` records the date, document ID, source and permission basis, inputs, token counts, estimated cost and outcome.
- **A6** — Citation quality is reported as a manual judgement, never as automated verification (NFR-6); no paid call is made without the developer's explicit approval, and there are no automatic retries (AR-16).
- **Evidence (EV)** — `docs/testing/citation-quality.md` and `docs/testing/cost-log.md`, with a short cross-reference in `docs/testing/test-notes.md`.

## Decisions (approved at Checkpoint 455)

- **D1 — runs:** R1, R2 and R3 are the planned matrix. Planning only; each paid run needs its own approval (D6).
- **D2 — R1:** an English-language PDF, Norwegian output, Standard, no course code.
- **D3 — R2:** a Norwegian-language PDF, Norwegian output, Standard, no course code.
- **D4 — historical evidence:** S1/S2 (Story 2.11) for A2, S3 (Story 2.11) for A4, and S1/S2/3.2-A1 for document D1 under A1, each verified against its record (SR2) and always labelled historical; no record implies that a historical generation was made in this session.
- **D5 — spending:** planning budget USD 0.02 (a planning figure, not an enforced limit) and `AI_CALL_CAP=3`. USD 0.042 is a provisional calculated exposure estimate (SR6), conditional on verified prices and the enforced token limits; it is not a monetary cap. The offline size check is a screening measure, not an enforced token limit; because counting and generation run in one pass, the 20,000-token threshold cannot stop the current paid call; if a completed call exceeds it, the session stops before any further call is approved. `max_retries=0` and every stop condition (SR8) stay.
- **D6 — approval:** each paid generation needs separate explicit approval at G-RUN-1, G-RUN-2 and G-RUN-3; no automatic retry and no replacement attempt.
- **D7 — reconciliation:** token counts are the primary check, with whatever billing evidence the provider shows. Calculated cost, reported usage, displayed billing and the actual charged amount are kept apart; a rounded USD 0.00 is never read as a free call. Any reconciliation still delayed at G-CLOSE stays explicitly pending for Story 3.7.
- **D8 — key:** a temporary, workspace-scoped key per SR9 at G-KEY; `issues.md:97` stays open for Story 3.7. Credentials are never read, displayed, logged or committed.
- **D9 — AR-20:** the repository-hygiene and excerpt rule is applied as AR-20 (AD-19). The epic's Story 3.5 text cites AR-19, which is the plain-text rendering rule (AD-18); the discrepancy is recorded here and in the test notes; canonical planning documents are not edited.
- **D10 — test notes:** a short Story 3.5 cross-reference section in `docs/testing/test-notes.md` is allowed.

## Documents and test matrix

| ID | Document | Language | Permission basis | Use |
|---|---|---|---|---|
| D1 | `samples/innkjop-og-lager.pdf` | Norwegian | the developer's own (`samples/PROVENANCE.md`) | historical evidence; R3 |
| D2 | an English-language PDF chosen at G-DOCS | English | own or openly licensed, recorded at G-DOCS | R1 |
| D3 | a Norwegian-language PDF chosen at G-DOCS | Norwegian | own or openly licensed, recorded at G-DOCS | R2 |

| Run | Document | Output | Detail | Course code | Covers | Evidence |
|---|---|---|---|---|---|---|
| R1 | D2 | `nb` | Standard | none | A1 (document 2), A3, A5; cross-language terminology (FR-2.4, FR-3.6, NFR-7); item counts (FR-3.4) | ratings of the fixed items (SR4); every page link checked; English terms in brackets on first use, or their absence recorded; item counts; cost row |
| R2 | D3 | `nb` | Standard | none | A1 (document 3), A5; Norwegian output quality (`issues.md:7`); item counts | as R1, with a Norwegian language assessment instead of the cross-language check |
| R3 | D1 | `nb` | Detaljert | none | G-C7 (`issues.md:117`), A5; page references | results kept outside the repository and compared side by side with the committed demo fixture, the Standard result of the same document, language, model (`claude-haiku-5-5`), effort (`low`) and course-code setting (SR5) |

Historical evidence reused (D4), recorded as historical with its source:

| Requirement | Historical run | Record |
|---|---|---|
| A1 for D1 | Story 2.11 S1 (`nb`, Standard, course code `LOG100`) and S2 (`en`, Standard, no course code), 5 items each; Story 3.2 attempt 3.2-A1 (`nb`, Standard, recording script on the real connector), 27 citation rows | `test-notes.md` (Story 2.11 category C); `citation-quality.md` |
| A2 | S1 and S2 on D1: S1 every page link in every tab checked [D]; S2 page references recorded as valid and four bracketed terms recorded. Limits: the S2 evidence was recovered afterwards from the developer's notes and screenshots ([S], not seen by Claude Code); "on first use" is not explicitly recorded; the every-link check is recorded for S1 only. R1 adds a fresh cross-language terminology check with first use checked explicitly | `test-notes.md` (RA18, RA19) |
| A4 | S3: a TXT byte copy of `samples/innkjop-og-lager.md`, `nb`, Detaljert; no page references | `test-notes.md` (RA20 row for S3) |

## Requirements

| ID | Requirement | Covers |
|---|---|---|
| SR1 | Code baseline: against the Story 2.11 base (`618bdc7`, the Story 2.10 merge), the only changes on the real-mode path are an optional connector wrapper that `create_app` never passes (`backend/app/application.py`) and a docstring (`backend/app/connectors/demo.py`); `frontend/package.json` gained `next dev -H localhost` (Story 2.11, loopback binding only); no dependency and no other frontend source changed. Re-verified before G-RUN-1 against the then current `HEAD`; any other change to `backend/app/`, `frontend/` (tests excluded) or the lock files stops the session for a decision | D4 |
| SR2 | Historical evidence: before records are written, each D4 claim is checked against its record; any claim the record does not support is reported and not used. Historical rows say "historical", give the run, date and record and its limits (for A2: the D4 table's limits), and are never presented as session observations | A1, A2, A4, D4 |
| SR3 | Permission (G-DOCS): for D2 and D3 the developer records the source, licence or ownership, and separately the permission to send the document to the AI provider (possessing or reading a document is not that permission). Documents without both are not used. D2 and D3 are never committed, and no excerpt or generated content derived from them is recorded (ratings, page numbers and the developer's own short notes only). If a permitted D2 or D3 cannot be supplied, the affected criterion is recorded as not met (A1, and A3 when D2 is missing); no course PDF is substituted without confirmed permission | A1, A3, AR-20 |
| SR4 | Item selection for R1 and R2 (R3 gets the G-C7 comparison and a check of every page link, not item ratings; D1 already has ratings), fixed and recorded before each run: the summary, flashcards 1 and 2, quiz 1 and key concept 1 (five items). If an item is missing, that is recorded; no item is swapped for a better one. For each item the developer reads every cited page needed to judge its factual support and rates it supports, partly supports or does not support, with the page numbers and a short note in the developer's words. Valid page markers (automated, stage 5) are recorded apart from semantic accuracy (manual). Missing terminology and insufficient evidence are recorded as such. No run is discarded or repeated for a better result | A1, A6, NFR-6 |
| SR5 | G-C7 (R3): the Detaljert result is kept outside the repository (screenshots or copied text) and compared side by side with the committed fixture (Standard) after G-KEY-END, either in demo mode (backend restarted with `AI_MODE=demo`) or by reading `samples/demo-response.json` offline. The developer records whether Detaljert is visibly deeper (summary length, depth of answers and explanations) and gives a judgement; it is a limited manual observation of one run each, not proof of consistent model behaviour. No prompt change follows in this story | `issues.md:117` |
| SR6 | Spending: model `claude-haiku-5-5`, effort `low`; prices re-verified at G-CONSOLE on the provider's published page (last verified 2026-12-08: USD 0.10 per million input, USD 0.50 per million output tokens). Exposure estimate, recalculated with the verified prices: per call at most 59,000 input tokens (`max_input_tokens` 60,000 less `ai_token_margin` 1,000, against the free count) and 16,000 output tokens (`ai_max_tokens`), giving USD 0.0139 per call and USD 0.0417 for 3 calls at the 2026-12-08 prices; the provider may bill input slightly above the count. Planning budget USD 0.02. Enforced: `AI_CALL_CAP=3` per backend process, the token ceiling, `max_tokens`, `max_retries=0`, the 90 s timeout, the Console workspace and organization limits, prepaid credits with automatic top-up off. Screening (not enforced): D2 and D3 at most 20 pages and about 60,000 extracted characters, checked offline at G-DOCS without any network call | A6, AR-16, D5 |
| SR7 | Approval: each of R1, R2, R3 runs only after its own G-RUN approval, in that order unless the developer decides otherwise; one attempt each; no automatic retry, no replacement attempt; a failed attempt is recorded and ends that run | A6, D6 |
| SR8 | Stop conditions (the session stops; any further call needs new approval): any error state or outcome other than `complete`; `/api/status` not `real` before a run, or a different process than the checked one; a completed call with counted or reported input above 20,000 tokens; the cap reached; a Console anomaly (unexpected balance, limit or top-up setting); any key or credential exposure | A6, D5 |
| SR9 | Key lifecycle (developer-performed; Claude Code never reads `.env` or any credential): (a) before G-RUN-1 the developer creates a temporary key scoped to the project workspace (G-C3) and enters it in `backend/.env` with `AI_MODE=real` and `AI_CALL_CAP=3`; (b) one backend process without `--reload`, started from a window without `AI_MODE` or `ANTHROPIC_*` set (G-C2); Claude Code checks only `/api/status` and the listening process; (c) after the last run or a stop: `AI_MODE=demo`, `AI_CALL_CAP=1`, the key line emptied, the backend stopped, the key revoked and no active session key confirmed in the Console, re-confirmed at G-CLOSE | D8 |
| SR10 | Cost log (A5): one row per paid or possibly paid request in the session: date and time (UTC), approval, run and document ID, source and permission basis, inputs (language, detail, course code), counted input, reported input and output tokens with their source (the backend log lines reported by the developer), count and generation durations (for `issues.md:94` and `:5`), calculated cost, outcome, reconciliation status. Costs are "calculated" until reconciled; unknown usage is never recorded as zero; no content, path to private files or key | A5 |
| SR11 | Reconciliation (G-CONSOLE and G-CLOSE): the developer reads the Console's token usage and cost for 2026-12-05 (Story 2.11 S1–S3) and 2026-12-08 (3.2-A1), and later for the session day. Token counts are compared first; then any displayed cost. Recorded separately: calculated cost, provider-reported usage, Console-displayed cost, and the charged amount if shown. A displayed USD 0.00 is not evidence of zero cost. Unresolved or not yet visible figures stay pending, listed for Story 3.7 | D7 |
| SR12 | Records: evidence tags [D] developer-performed, [S] screenshot or transcript supplied by the developer (not seen by Claude Code unless stated), [A] automated or computed by Claude Code. Claude Code performs no manual check and gives no rating. Ratings, judgements and language assessments are the developer's own, entry by entry, never prefilled | A6, NFR-6 |

## Allowlist

| Path | Change |
|---|---|
| this specification | records after the frozen block; front matter status |
| `_bmad-output/implementation-artifacts/sprint-status.yaml` | the Story 3.5 line only |
| `docs/testing/citation-quality.md` | new sections for D2, D3 and R3; historical cross-references for D1 (A1, A2, A4); the G-C7 observation; language and terminology records |
| `docs/testing/cost-log.md` | a Story 3.5 section (session rows) and the reconciliation records for 2026-12-05 and 2026-12-08 |
| `docs/testing/test-notes.md` | one short Story 3.5 cross-reference section (D10), including the AR-19/AR-20 note |
| `.logs/amma-kwaasi-eide/issues.md` | updates or closures with evidence (lines 4, 7, 93, 94, 97, 116, 117 and any new finding; line 5 observations only); `:97` stays open |
| `.logs/amma-kwaasi-eide/946-2026-12-12-00-53-01-story-3-5-final-real-mode-quality-session-citations-languages-and-cost.md` | the session log |

Excluded: application code, prompts, tests, scripts, fixtures, `samples/`, `frontend/__tests__/status-response.json`, `.env*`, `backend/recordings/`, screenshots and result copies, the test documents D2 and D3, dependencies, CI, README, canonical planning documents, and the 30 protected entries (`_bmad/`, `.claude/skills/bmad-*`).

## Verification

| ID | Check | Pass |
|---|---|---|
| V1 | historical evidence (SR2) | every D4 claim matches its record and is labelled historical |
| V2 | permissions (SR3) | D2 and D3 each have a recorded source, licence or ownership and AI-processing permission |
| V3 | citation review (SR4) | about 5 fixed items per PDF for D1 (historical), D2 and D3, each rated by the developer with pages, or a missing document recorded as A1 not met |
| V4 | languages (A2, A3) | A2 historical record cited; R1 English source checked with page references and terminology |
| V5 | G-C7 (SR5) | R3 compared side by side and the developer's judgement recorded, or the run's failure recorded |
| V6 | cost log and spending (SR6, SR10) | one row per paid request; total within or reported against the planning budget; no retry |
| V7 | reconciliation (SR11) | 2026-12-05, 2026-12-08 and the session reconciled or explicitly pending for Story 3.7 |
| V8 | key lifecycle (SR9) | key revoked, `.env` back to demo with cap 1 and an empty key line, backend stopped (developer-confirmed) |
| V9 | changed paths | only allowlisted paths; no application, test, fixture or sample change; no credential, excerpt from D2 or D3, email or personal path in the diff |
| V10 | pull-request CI | backend and frontend jobs green (documentation-only change) |

## Gates

1. **G0:** this specification, one focused review, corrections, freeze; sprint line → `ready-for-dev`; session log.
2. **G-DOCS:** the developer names D2 and D3 with SR3 permissions; offline size screening (SR6); item selection confirmed (SR4).
3. **G-CONSOLE:** the developer checks balance, limits and automatic top-up; prices re-verified and SR6 recalculated; reconciliation of 2026-12-05 and 2026-12-08 (SR11). No cost.
4. **G-KEY:** key created and `.env` set by the developer (SR9 a, b); Claude Code checks `/api/status` and the process.
5. **G-RUN-1, G-RUN-2, G-RUN-3:** one approved paid generation each (SR7, SR8); the developer reports the log lines; Claude Code computes the cost row.
6. **G-REV:** the developer's ratings, page checks, terminology and language assessments, and the G-C7 judgement (SR4, SR5).
7. **G-KEY-END:** key lifecycle completed (SR9 c).
8. **Records → G-COMMIT → G-PR** (with CI) **→ G-MERGE → G-CLOSE** (session reconciliation or its pending record; key re-confirmation), each separately approved.

Each gate needs the developer's explicit approval. Claude Code makes no provider request at any gate.

## Out of scope

Prompt or application changes (including any D-11 change after G-C7); new tests; the Story 3.2 fixture recording; regenerating or modifying fixtures or samples; repeating Story 3.4 automated verification; the empty-balance answer and the security and spending-safeguard verification (Story 3.7); manual UI and accessibility checks (Story 3.6); README changes (Story 3.8); revisiting the provisional limits (`issues.md:5`, observations only).

<!-- End of the proposed frozen block. -->

## Review log

One focused independent read-only review of revision 1 (Checkpoint 456; a fresh reviewer checking coverage of the epic criteria and decisions D1–D10, the factual claims about evidence, code, settings and numbers, the historical-evidence support, safety and gate consistency; verdict READY AFTER CORRECTIONS). Each finding was re-checked by Claude Code against the cited records before correction; all nine below were substantiated and corrected in revision 2. Confirmed correct by the reviewer: SR1's code claim, the SR6 arithmetic (USD 0.0139 per call, 0.0417 for three), the 3.2-A1 settings matching R3, the S3 support for A4, and D1–D10 as approved.

| ID | Severity | Disposition | Location | Correction |
|---|---|---|---|---|
| R456-01 | MINOR | corrected | SR3; allowlist; V9 | SR3's option to commit D2 or D3 removed; never committed, no excerpt or derived content |
| R456-02 | MINOR | corrected | historical table (A2); SR2 | A2 limits stated: S2 recovered [S], "first use" not recorded, every-link check for S1 only; R1 adds a first-use check |
| R456-03 | MINOR | corrected | historical table (A1 for D1) | S1's course code `LOG100` and S2's none added |
| R456-04 | MINOR | corrected | SR3; V3 | a missing permitted D2 or D3 is recorded as A1 (and A3) not met; no substitution without permission |
| R456-05 | MINOR | corrected | SR4 | R3 gets the G-C7 comparison and a page-link check, not item ratings |
| R456-06 | MINOR | corrected | SR5 | the comparison happens after G-KEY-END, in demo mode or from `samples/demo-response.json` offline |
| R456-07 | MINOR | corrected | SR10 | count and generation durations recorded (for `issues.md:94`, `:5`) |
| R456-08 | MINOR | corrected | allowlist | `issues.md:5` observations only |
| R456-09 | INFO | corrected | SR1 | "Story 2.11 base (`618bdc7`, the Story 2.10 merge)"; the `next dev -H localhost` change noted; `frontend/` (tests excluded) added to the re-check |

R456-10 (INFO, `issues.md:118` correctly left to Story 3.8): no change.

## Freeze record (Checkpoint 456)

- **Approved:** revision 2 with R456-01 to R456-09 applied; frozen block SHA-256 `2edb4cf32c12b7c52bab7fc2f713017bcc61b4178836529ce2901f9499e486b2` (lines from "## Intent" up to, not including, the end marker; LF-normalised lines joined with LF). File SHA-256 before the G0 administrative lines (freeze comment, status line, this record) `1b202caa28d9b9505beed1cdc5225d1145b7689d731e7d18518d65e5cf69214c`. `review_loop_iteration` 1; no second review cycle.
- **Decisions:** D1–D10 approved at Checkpoint 455; planning only, no paid execution approved.
- **Sprint status:** `3-5-final-real-mode-quality-session-citations-languages-and-cost: backlog` → `ready-for-dev`.
- **Not authorized by G0:** G-DOCS and every later gate, Console access, key creation, `.env` changes, servers, provider requests, costs, tests, commits and pushes.

## G-DOCS record (Checkpoint 457)

- **Provenance and permission (SR3) [D]:** D2 and D3 are original educational test documents generated with ChatGPT and reviewed and approved by the developer. The examples and figures are fictional; neither document contains third-party lecture material or confidential data. The developer has approved sending both to Anthropic during separately authorized runs. Both are kept outside the repository, in the developer's Downloads folder (`AI-Study-Buddy-Test-Docs/`; the checkpoint named the folder `AI-Study-Buddy-Test-Documents/`, which does not exist). They are never committed.
- **Offline screening (SR6) [A]:** pypdf 6.21 from the backend environment, using the same `PdfReader` and `extract_text()` calls as stages 1 and 2; no network call.

| Doc | File | Title | Bytes | SHA-256 | Pages | Characters | Language |
|---|---|---|---|---|---|---|---|
| D2 | `D2-warehouse-receiving.pdf` | as named by the developer; present in the extracted text | 31,328 | `08655ba5a9981054f20ec9fd6eaaa1b042b62ff1f57cd9f7122e4f2976721f49` | 4 | 3,655 (951/871/867/963) | English (112 English and 2 Norwegian function-word hits; no æ/ø/å) |
| D3 | `D3-leverandorvurdering.pdf` | as named by the developer; present in the extracted text | 31,038 | `0fca64c8de1cf5e0e0e8431631a5574f2749fd39ea077ac983c81b0af58410f4` | 4 | 3,149 (749/796/778/823) | Norwegian (86 Norwegian and 9 English function-word hits; 73 æ/ø/å) |

  Neither file is encrypted. Every page has text, with no replacement characters. Both are within the screening thresholds (at most 20 pages and about 60,000 characters). The language check is a heuristic word count; the developer's own language judgement is made at G-REV.
- **Item selection (SR4) [D]:** for R1 and R2, the summary, flashcards 1 and 2, quiz 1 and key concept 1, confirmed before any generation.
- **Frozen block:** SHA-256 `2edb4cf32c12b7c52bab7fc2f713017bcc61b4178836529ce2901f9499e486b2`, re-verified unchanged.
- **Not authorized by G-DOCS:** G-CONSOLE and every later gate.

## G-CONSOLE record (Checkpoint 458)

Source: the developer's Console screenshots of 2026-12-12 [S], not seen by Claude Code. Arithmetic [A].

- **Spending controls [S]:**
  - prepaid balance displayed USD 5.00;
  - automatic top-up off;
  - organization monthly limit USD 5.00;
  - AI Study Buddy workspace limit USD 2.00;
  - organization and workspace spending displayed USD 0.01.
- **Prices (SR6) [S]:** Claude Haiku 5.5, prompts up to 100,000 tokens: USD 0.10 per million input, USD 0.50 per million output tokens. These are unchanged from 2026-12-08. The per-call input ceiling (60,000) is inside that price tier.
- **Recalculated exposure estimate (SR6) [A]:** per call, 59,000 × 0.10/M + 16,000 × 0.50/M = USD 0.0139; three calls USD 0.0417. This is the same as the frozen figure. It is conditional on the enforced limits, is not a cap, and the provider may bill input slightly above the count. It is below the USD 2.00 workspace limit. The planning budget stays USD 0.02.
- **Reconciliation (SR11):** token counts first, then costs.

| Day | Input | Output | Calculated total [A] | Console daily total [S] | Calculated cost [A] | Console displayed cost [S] |
|---|---|---|---|---|---|---|
| 2026-12-05 (S1–S3) | 17,331 | 6,243 | 23,574 | 23,574 | USD 0.0048546 | USD 0.0049 |
| 2026-12-08 (3.2-A1) | 5,807 | 2,234 | 8,041 | 8,041 | USD 0.0016977 | USD 0.0017 |

  - The daily totals match exactly. The Console table did not confirm the input/output split for each day.
  - The costs agree only to the displayed four-decimal precision.
  - The actual billing deductions were not observed. The balance displayed USD 5.00 while spending displayed USD 0.01, so whether and when the prepaid balance reflects charges is unresolved and stays pending for Story 3.7.
- **Pre-session baseline [S]:**
  - Filter: last 30 days, AI Study Buddy workspace, the developer's account, all keys and models.
  - Totals: 26,309 input + 10,275 output = 36,584 tokens; 0 web searches; 2026-12-12 usage shown as zero.
  - The baseline is 4,969 tokens (3,171 input, 1,798 output) above the sum of 5 and 8 December. That is usage on other days in the window, not attributed here.
  - Calculated cost of the whole baseline: USD 0.0077684 [A], consistent with the USD 0.01 displayed after rounding. This is not a reconciliation of those other days.
  - Session usage at G-CLOSE is read as the change from this baseline.
- **Frozen block:** SHA-256 `2edb4cf32c12b7c52bab7fc2f713017bcc61b4178836529ce2901f9499e486b2`, unchanged.
- **Not authorized by G-CONSOLE:** G-KEY and every later gate.

## G-KEY record (Checkpoints 459–460)

- **Key [D]:** `story-3-5-temp`, created by the developer and scoped to the AI Study Buddy workspace, 30-day expiry. The key is entered only in `backend/.env`; the developer confirms it was not set in the terminal. Claude Code read neither the key nor `.env`.
- **First start (Checkpoint 459):**
  - PID 29048 reported `"mode":"demo"` [A], a stop condition under SR8, so the run was halted with no paid request.
  - The cause is unconfirmed. `.env` was saved at 05:34:59, before the process started at 05:38:11 (file time only, contents not read).
- **Restart (Checkpoint 460):** PID 35260, started 05:47:47 local time, `uvicorn app.main:app --host 127.0.0.1 --port 8000` without `--reload`, the only backend process tree; `/api/status` returns `"mode":"real"` [A].
- **Approved deviation from SR9 (a)/(b) [D]:**
  - The developer set `AI_MODE=real` and `AI_CALL_CAP=3` in the PowerShell window that started the backend, to resolve the demo-mode problem.
  - SR9 requires a window without `AI_MODE` and these settings in `backend/.env`.
  - The developer accepted the deviation at Checkpoint 460.
  - SR9 (a)/(b) is therefore not met as specified; the frozen requirement is unchanged.
  - Because terminal values override `.env`, the effective cap is the terminal value 3. `/api/status` does not show the cap, so this is not independently verified.
- **G-RUN-1 [D]:** approved at Checkpoint 460: one developer-triggered generation with D2, `nb`, Standard, no course code; no retry; the SR6 and SR8 safeguards stay in force.

## G-RUN-1 record (Checkpoint 462)

Source: the developer's screenshots (kept outside the repository) and the developer's own assessment [S][D]; arithmetic [A]. No source or generated content recorded.

- **Run [D]:** D2 (English PDF), output `nb`, Standard, no course code, backend PID 35260; one generation, no retry, at about 06:03 local time on 2026-12-12.
- **Cost-log entry (SR10) [S]:**

| Step | HTTP | Outcome | Counted input | Reported input | Output | Duration |
|---|---|---|---|---|---|---|
| Count | 200 | ok | 3,215 | n/a | n/a | 453 ms |
| Generation | 200 | ok, stop reason complete | n/a | 3,215 | 2,353 | 12,131 ms |

  - Calculated cost: USD 0.001498 (3,215 × 0.10/M + 2,353 × 0.50/M; re-checked [A]). This is a calculated cost, not reconciled with the Console, and the reconciliation is pending at G-CLOSE.
  - Counted input is far below the 20,000-token threshold, so there is no stop under D5/SR8.
- **Separate `not_found` entry [S]:**
  - The developer saw an earlier `not_found` entry; its cause and whether it involved a provider request are unconfirmed.
  - It is listed as possibly related, not recorded as zero usage.
  - It is to be checked against the Console token change from the G-CONSOLE baseline at G-CLOSE, and stays pending for Story 3.7 if still unexplained.
- **Citation ratings (SR4) [D]:** every page link for the reviewed items was confirmed.

| Item | Cited pages | Rating |
|---|---|---|
| Summary | 1–4 | supports |
| Flashcard 1 | 1 | supports |
| Flashcard 2 | 1 | supports |
| Quiz 1 | 1 | supports; numerical answer correct |
| Key concept 1 | 1 | supports |

- **Output observations [D]:** 9 flashcards, 8 quiz questions. The Norwegian is clear and understandable.
- **Terminology limitation (A2/A3) [D]:**
  - English terms are kept well in the key concepts shown, but not consistently across sections.
  - The requirement to give the original term on first use is not fully met.
  - This is recorded as a limitation; no prompt or application change in this story.
- **Frozen block:** unchanged. **Not authorized:** G-RUN-2 and later gates.

## G-RUN-2 approval (Checkpoint 463)

- **Approved [D]:** one developer-triggered generation with D3 (Norwegian PDF), output `nb`, Standard, no course code, backend PID 35260. No retry or restart; the SR6 and SR8 safeguards stay in force.

## G-RUN-2 record (Checkpoint 464)

Source: the developer's screenshots (kept outside the repository) and the developer's own assessment [S][D]; arithmetic [A]. No source or generated content recorded.

- **Run [D]:** D3 (Norwegian PDF), output `nb`, Standard, no course code, backend PID 35260; one generation, no retry. Screenshot time about 06:15 CET on 2026-12-12; the exact request time is unconfirmed.
- **Cost-log entry (SR10) [S]:**

| Step | HTTP | Outcome | Counted input | Reported input | Output | Duration |
|---|---|---|---|---|---|---|
| Count | 200 | ok | 3,535 | n/a | n/a | 305 ms |
| Generation | 200 | ok, stop reason complete | n/a | 3,535 | 1,882 | 7,669 ms |

  - Calculated cost: USD 0.0012945 (re-checked [A]); not reconciled, pending at G-CLOSE.
  - Below the 20,000-token threshold.
  - No new unexpected backend entries were seen.
- **Citation ratings (SR4) [D]:** all reviewed PDF links confirmed correct.

| Item | Cited pages | Rating |
|---|---|---|
| Summary | 1–4 | supports |
| Flashcard 1 | 1 | supports |
| Flashcard 2 | 1 | supports |
| Quiz 1 | 1 | supports |
| Key concept 1 | 1 | supports |

- **Output observations [D]:** 6 flashcards, 6 quiz questions.
- **Norwegian quality (`issues.md:7`) [D]:**
  - Clear, coherent and academically appropriate Norwegian.
  - One minor adjective agreement error in flashcard 2; meaning and educational usefulness unaffected.
  - This is one observation from one run, not evidence of error-free Norwegian in general.
- **R1 + R2 combined [A]:** 6,750 input and 4,235 output tokens, 10,985 in total; calculated USD 0.0027925. Not reconciled; pending at G-CLOSE.
- **Frozen block:** unchanged. **Not authorized:** G-RUN-3 and later gates.

## G-RUN-3 approval (Checkpoint 465)

- **Approved [D]:** one developer-triggered generation with D1 (`samples/innkjop-og-lager.pdf`), output `nb`, Detaljert, no course code, backend PID 35260. No retry or restart; no further paid generation after this one.
- **Scope:** no item ratings (R456-05). The developer checks the page links and keeps the results outside the repository. The depth comparison (SR5, G-C7) against the Standard demo fixture is done after G-KEY-END.

## G-RUN-3 record (Checkpoint 466)

Source: the developer's screenshots (kept outside the repository) and the developer's checks [S][D]; arithmetic [A]. No generated content recorded.

- **Run [D]:** D1 (`samples/innkjop-og-lager.pdf`), output `nb`, Detaljert, no course code, backend PID 35260; one generation, no retry.
- **Cost-log entry (SR10) [S]:**

| Step | HTTP | Outcome | Counted input | Reported input | Output | Duration |
|---|---|---|---|---|---|---|
| Count | 200 | ok | 5,805 | n/a | n/a | 332 ms |
| Generation | 200 | ok, stop reason complete | n/a | 5,805 | 2,328 | 9,394 ms |

  - Calculated cost: USD 0.0017445 (re-checked [A]); not reconciled.
  - Below the 20,000-token threshold.
  - No new unexpected backend entries.
- **Checks [D]:**
  - 6 flashcards, 6 quiz questions.
  - The developer confirmed the PDF page links.
  - The warning for the unreadable page 4 was displayed correctly.
  - No item ratings, as specified (R456-05).
- **Depth comparison (SR5, G-C7):** deferred until after G-KEY-END, against the Standard demo fixture.

## G-REV record (Checkpoint 466)

- **Session totals [A]:** three generations, R1–R3. 12,555 input + 6,563 output = 19,118 tokens; calculated USD 0.004537. This is within the USD 0.02 planning budget and well below the USD 0.0417 estimate. These are calculated costs only; the Console reconciliation (SR11) against the G-CONSOLE baseline is pending at G-CLOSE.
- **Call cap:** three paid generations completed under `AI_CALL_CAP=3`. That is consistent with the earlier `not_found` entry not using a cap slot, but does not explain it; it stays pending at G-CLOSE.
- **Developer review (SR12) [D]:**
  - R1 and R2: all ten reviewed items rated "supports", with page links confirmed.
  - R1 terminology on first use not fully met (limitation).
  - R2: one minor agreement error (`issues.md:7`).
  - R3: page links confirmed.
  - The depth judgement is deferred (SR5).
- **Paid phase closed:** no further paid generation is authorized.
- **Frozen block:** unchanged.
- **Next:** G-KEY-END (SR9 c), performed by the developer.

## G-KEY-END record (Checkpoint 467)

- **Developer-confirmed cleanup (SR9 c) [D]:**
  - backend PID 35260 stopped and its terminal closed, which removed the terminal `AI_MODE`/`AI_CALL_CAP` values;
  - `backend/.env` set back to `AI_MODE=demo` and `AI_CALL_CAP=1`, with the `ANTHROPIC_API_KEY` line emptied;
  - temporary key `story-3-5-temp` deleted in the Console.

  Claude Code read neither `.env` nor any credential.
- **Verified [A]:** nothing is listening on port 8000. The frontend (port 3000) was left running.
- **Not yet verified:**
  - SR9 (c) also requires that no active session key remains in the Console. The developer confirmed that `story-3-5-temp` was deleted, but did not separately confirm that the workspace has no other active key. This stays open and is to be re-confirmed at G-CLOSE, as SR9 requires.
  - The `.env` contents were not checked by Claude Code (by design).
- **Correction:** the G-RUN-3 instructions described D1 as a 4-page PDF. It has 6 pages (`samples/PROVENANCE.md:28`): text on pages 1, 2, 3, 5 and 6, and page 4 image-only, matching the page-4 warning the developer saw.

## Standard fixture metrics for SR5 (Checkpoint 467) [A]

Computed offline from `samples/demo-response.json` (the Standard result for D1, `nb`, no course code). These are counts only; no content is recorded.

| Section | Standard fixture |
|---|---|
| Summary | 124 words, 939 characters, 6 sentences; cites pages 1, 2, 3, 5, 6 |
| Key concepts | 6; terms of 1–2 words; explanations 12–22 words (average 16.7) |
| Flashcards | 7; backs 7–22 words (average 13.4) |
| Quiz | 6 questions with free-text answers 7–26 words (average 13.7); one page each (2, 3, 3, 5, 5, 6) |
| Skipped pages | [4] |
| Total words | 526 |

R3 (Detaljert) produced 6 flashcards and 6 quiz questions [D]. The depth judgement is the developer's (SR5).

## G-KEY-END completion, reconciliation and depth comparison (Checkpoint 468)

- **SR9 (c) completed [D]:** the developer confirmed that no active API key remains in the AI Study Buddy workspace. This is to be re-confirmed at G-CLOSE, as SR9 requires. V8 is met on developer confirmation; Claude Code read neither `.env` nor any credential.
- **Session reconciliation (SR11) [S]:**
  - Screenshot at about 06:59 CET on 2026-12-12: workspace AI Study Buddy, all key, account, model and agent filters; Console data last updated 04:55 UTC.
  - Displayed totals: 26,309 input, 10,275 output, 36,584 tokens in all. That is equal to the G-CONSOLE baseline.
  - Expected after the session [A]: 38,864 input, 16,838 output, 55,702 in all (baseline plus 12,555 / 6,563).
  - The session's usage is not yet shown, which is consistent with the data being last updated at 04:55 UTC, before R1 at about 05:03 UTC. **Pending** for Story 3.7. This is not evidence of zero usage or zero billing.
- **Baseline attribution (correction to the G-CONSOLE record) [A]:**
  - The 4,969 baseline tokens not covered by 5 and 8 December (3,171 input, 1,798 output) equal the 2026-11-30 first real call exactly (`issues.md:96`, reconciled in Story 2.11).
  - The 30-day baseline is therefore fully accounted for by the three known paid sessions (30 November, 5 December, 8 December), on totals.
- **Depth comparison (SR5, G-C7) [D]:**
  - The developer compared the R3 screenshots with the Standard fixture metrics (computed offline by Claude Code; whether the developer also viewed the fixture's content itself is not recorded): **PARTLY**. Detaljert appears to give greater explanatory depth, particularly in the summary.
  - Item counts: Standard 7 flashcards and 6 quiz questions; Detaljert 6 and 6. Both summaries cite pages 1, 2, 3, 5 and 6.
  - The R3 word counts and a systematic comparison of individual explanations were not made. There is no claim of consistently greater depth across sections.
  - This is a limited observation of one run per level, not proof of consistent model behaviour. No prompt change (D-11) in this story.
- **SR2 check [A]:**
  - Every D4 claim matches its record, except one. The A2 row's "four bracketed terms" for S2: the record (`test-notes.md:302`) lists three bracketed term pairs and one term without a bracket.
  - Per SR2 the evidence files use the record's wording, not the spec's.
- **SR1 deviation [A]:**
  - SR1 requires the code baseline to be re-verified before G-RUN-1; this was not done at Checkpoints 459–460.
  - It was done at Checkpoint 468, after the runs. Against `618bdc7` the only changes in `backend/app/`, `frontend/` (tests excluded) and the lock and dependency files are the three SR1 names (`application.py`, `connectors/demo.py`, `frontend/package.json`).
  - `HEAD` stayed at `63984cb` throughout the session. `git diff` showed no change to `backend/`, `frontend/` or `samples/` at G-DOCS, at G-KEY-END and at Checkpoint 468.
  - That the working tree was unchanged at the moment of each run is inferred, not observed. Reported to the developer for a decision at G-COMMIT.

## Final review and criteria status (Checkpoint 468)

**Review:** one focused independent read-only review of the records and the evidence files. Verdict: READY AFTER CORRECTIONS. Claude Code re-checked each finding against the files.

| ID | Severity | Disposition |
|---|---|---|
| F468-01 | MAJOR | **Pending developer decision.** SR4 asks for a short note in the developer's words per rated item, and for the automated page-marker validity (stage 5) to be recorded apart from the manual rating. R1/R2 have no per-item notes (except R1 quiz 1), and stage 5 is not recorded separately. Notes are never prefilled (SR12) |
| F468-02 | MINOR | corrected: R1 page-link limit stated in `citation-quality.md` (only the reviewed items' links recorded as checked) |
| F468-03 | MINOR | corrected: session log entry for Checkpoint 468 |
| F468-04 | MINOR | corrected: the comparison is recorded as against the offline fixture counts; whether the fixture's content was viewed is not recorded (SR5 asks for a side-by-side comparison; part of the decision at G-COMMIT) |
| F468-05 | MINOR | corrected: `issues.md:7` closure points to the new terminology item |
| F468-06 | MINOR | corrected: the criteria status below |
| F468-07 | INFO | corrected: the account filters stated in `cost-log.md` |
| F468-08 | INFO | no change: the SR1 deviation is decided at G-COMMIT |
| F468-09 | INFO | no change: the sprint line is decided at G-COMMIT |

Confirmed correct by the reviewer: all the arithmetic, the cross-file consistency, the SR2 historical rows, the absence of overclaiming, V9 (privacy and allowlist), and the `issues.md` dispositions.

**Criteria status:**

| Criterion | Status |
|---|---|
| A1 | met for three PDFs (D1 historical, D2, D3), subject to F468-01 |
| A2 | **partly met**, historical only (S1/S2), with the D4 limits: "first use" not recorded, every-link check for S1 only, S2 recovered [S] |
| A3 | met, with the terminology limitation and the R1 page-link limit (F468-02) |
| A4 | met (historical S3) |
| A5 | met; R3's time not reported |
| A6 | met |
| EV | met |

**Checks:**

| Check | Status |
|---|---|
| V1–V4, V6, V9 | supported; V3 subject to F468-01 |
| V5 | supported, with F468-04 |
| V7 | 5 and 8 December reconciled on token totals; 12 December pending for Story 3.7 |
| V8 | met on developer confirmation; to be re-confirmed at G-CLOSE |
| V10 | CI not yet run |

## G-COMMIT decisions (Checkpoint 469) [D]

1. **F468-01, accepted as a documentation deviation:**
   - R1/R2 have no per-item note in the developer's words (except R1 quiz 1), and the automated page-marker check (stage 5) is not recorded separately from the manual ratings.
   - The human ratings and the page-link evidence are kept as recorded. No note is reconstructed, and the automated check is not claimed as separately verified.
   - **A1 is qualified:** met for three PDFs on the developer's ratings and page-link checks, without the per-item notes and without a separate stage 5 record.
2. **SR1, timing deviation accepted:**
   - Retrospective verification (Checkpoint 468) [A]: against `618bdc7`, only the three files SR1 names have changed.
   - Contemporaneous evidence [A]: `HEAD` was `63984cb` throughout the session, and `git diff` showed no change to `backend/`, `frontend/` or `samples/` at G-DOCS and at G-KEY-END.
   - Inference (not observed): the working tree was unchanged at the moment of each run.
3. **F468-04 / SR5, limited comparison basis accepted:** the R3 screenshots were compared with the Standard fixture statistics measured offline. No direct full-content side-by-side comparison was performed. The PARTLY judgement and its limits stand.
4. **Status:** the spec and the sprint line go to `review` now. `done` only at G-CLOSE, after successful CI and documented acceptance of the limitations.

No criterion is upgraded because a deviation was accepted: A2 stays **partly met**, and A1 is qualified as above.

## G-CLOSE record (Checkpoint 470)

- **Pull request:** PR #69, head `4c7fc0d42f8266a90d4479e248b35e7b4d4541a1` (commits `63984cb`, the inherited Story 3.4 closeout, and `4c7fc0d`).
- **CI (V10):** run 48943908498 on the head passed [A].
  - Backend job 150535103620: 2,251 passed, 2 skipped (the known Linux skips).
  - Frontend job 150535103388: 1,441 tests passed, build succeeded.
- **Merge:** normal merge commit `c8c6f9cfb75ae53ceca8161817964efb6fe65731` at 2026-12-12T06:57:14Z, pinned to the head; parents `d6d450d` and `4c7fc0d`. The merged tree `2b08149e…` equals the head tree. Local `main` was fast-forwarded to `origin/main`, and the Story 3.5 branch is kept.
- **Key re-confirmation (SR9 c) [D]:** the developer re-confirmed at G-CLOSE (Checkpoint 470) that no active API key remains in the AI Study Buddy workspace; a fresh Console screenshot shows `API-nøkler: 0` [S].
- **Accepted deviations, unchanged:**
  - SR9 (a)/(b): terminal-set `AI_MODE`/`AI_CALL_CAP`;
  - SR1: verified retrospectively, with inference for the moment of each run;
  - SR4 (F468-01): no per-item notes, no separate stage 5 record;
  - SR5 (F468-04): comparison against the measured fixture statistics only.
- **Final criteria status:**
  - A1 met, **qualified** (SR4 deviation);
  - A2 **partly met** (historical evidence only);
  - A3 met with its limits;
  - A4, A5, A6 and EV met;
  - G-C7 **PARTLY**, a limited observation.
- **Carried to Story 3.7** (`issues.md`):
  - the 12 December Console reconciliation;
  - the actual billing deductions against the prepaid balance;
  - the `not_found` backend entry.

  Also open: `issues.md:97` (key housekeeping, Story 3.7), and the terminology limitation and the demo-mode start item.
- **Status:** `done` (spec and sprint line), with the limitations above documented and accepted.
