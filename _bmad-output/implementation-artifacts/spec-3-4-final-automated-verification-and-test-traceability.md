---
title: 'Story 3.4: Final automated verification and test traceability'
type: 'verification'
created: '2026-12-12'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/ARCHITECTURE-SPINE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-3-3-regenerate-the-demo-envelope-and-prove-the-demo-is-offline-a.md'
  - '{project-root}/docs/testing/test-notes.md'
  - '{project-root}/.logs/amma-kwaasi-eide/issues.md'
---

<!-- Frozen at Checkpoint 446 (G0). The frozen block runs from "## Intent" up to, not including, the line "<!-- End of the proposed frozen block. -->"; SHA-256 274aefbf3a165d9279e534b8257f659acd70efb1144c4a67f1c7762139b1a969 (LF-normalised lines joined with LF). -->

> **Status:** revision 2 (Checkpoint 446, 2026-12-12), with the review findings R446-01 to R446-10 applied, approved and frozen at G0, Checkpoint 446. Decisions D1–D5 approved at Checkpoint 446. Base: `main` at `77b459e` (Story 3.3 merged, PR #67); branch `story/3-4-final-automated-verification-and-test-traceability` at `a93fb03` (Story 3.3 closeout, documentation only, not pushed). G0 authorizes the freeze only: not implementation, test runs, commits or pushes.

## Intent

**Problem:** SM-1 (NFR-11) and SM-3 (NFR-13) need traceable automated evidence: a single table that maps FR-1 to FR-7, every AD-11 error code, the gates, the Norwegian-character tests and the fixture contract tests to the tests that actually cover them (AR-21 layers 1–3, C-6), and a final green run of both suites without a real key (`epics.md` Story 3.4).

**Approach:** documentation first. The tests already exist; this story writes the traceability table in `docs/testing/test-notes.md` from the collected tests and their assertions, classifies each mapping honestly (direct, by construction, partial, manual by design, gap), lets the developer decide each confirmed gap at G-GAP, runs one fresh local cycle on the final baseline and records the pull-request CI run. No application code changes; tests are added only for confirmed acceptance-criteria gaps approved file by file at G-GAP.

## Acceptance criteria (authoritative: `epics.md` Story 3.4)

- **AC1** — Given `main` with Epics 1 and 2 merged and Stories 3.1–3.3 done, when the full pytest and Vitest suites run locally and in CI, then they pass with no real key. *Precondition:* Story 3.3's code is merged on `main` (`77b459e`); its `done` record (`a93fb03`) is on this story's branch and reaches `main` with this story's pull request, so the precondition is met on the branch the pull request merges.
- **AC2** — Given the existing tests, when a traceability table is written in `docs/testing/test-notes.md`, then it maps FR-1 to FR-7, every AD-11 error code, the gates (including the "page-marker validation, not semantic verification" limit test), the Norwegian-character tests and the fixture contract tests to the tests that cover them, using the traceability IDs of `epics.md` (AR-21 layers 1–3, C-6).
- **AC3** — Given a gap found in the table, when it is confirmed, then a missing test is added in this story, or a defect is fixed in a small linked fix branch, or it is listed as unresolved; nothing is rebuilt.
- **Evidence (EV)** — the traceability table and the CI run link.

## Decisions (approved at Checkpoint 446)

- **D1 — gates:** stage-5 Gates 1–3 (AD-10), the D9 limitation test, the AD-14 limits and the AD-15 cost gate. AD-14 (AR-15) is one decision covering the byte, page, character and token limits in a fixed order; all four are rows (GT-L), the byte limit split as the "Byte limit" decision requires (`epics.md:166`).
- **D2 — local cycle:** one fresh full local cycle (the backend pytest suite and the frontend Vitest suite) on the final Story 3.4 baseline, after the G-GAP decisions, even if no test is added; repeated only if a later relevant change or a failure invalidates it. Keyless execution is verified without reading or displaying any credential (SR5), not by the historical M0 confirmation alone.
- **D3 — CI link:** the final successful pull-request CI run link is added to `docs/testing/test-notes.md` at G-CLOSE.
- **D4 — test-quality weaknesses:** the known weaknesses inside existing coverage are documented as unresolved with their `issues.md` references; no test is added only to remove an optional test-quality finding. Coverage gaps (a requirement part with no test) are kept separate from weaknesses (a test exists but is weaker than ideal).
- **D5 — accuracy:** every mapping names a real collected test and states how its assertions support the requirement; existence and a pass are not proof of coverage. Parametrised tests name the relevant cases. No row claims a whole requirement when only a part is tested.

## Table design (SR1)

One new section at the end of `docs/testing/test-notes.md`, written in English like the rest of the file. Columns: **row ID** (a table-local key), **requirement** (the `epics.md` traceability ID first, as C-6 requires, then the `AD-n` reference and the requirement text in short), **layer** (L1, L2 or L3 per AR-21), **tests** (`path::test` or `path` + test title, with the relevant parametrised cases), **assertion basis** (what the assertions check, with the file and line of the key assertion), **class**.

**Rows (fixed in advance):**

| Group | Row IDs | Source |
|---|---|---|
| FR-1 to FR-7 | `FR-n.0` for the requirement statement and `FR-n.k` for its k-th consequence bullet, in the order of `epics.md` (FR-1 6, FR-2 6, FR-3 6, FR-4 5, FR-5 1, FR-6 1, FR-7 5 bullets); the FR-3 out-of-scope note is not a row | `epics.md:28-71` |
| AD-11 error codes | `EC-01` to `EC-18`, one per code of the closed list in the order of the AD-11 table, each with its backend test (code and HTTP status) and its frontend mapping: a dedicated headline test, or "generic fallback by design, see EC-C1" where AD-11 gives the code no dedicated headline (a valid mapping, not a Partial) | AR-12; AD-11 |
| AD-11 contract | `EC-C1` closed list, enum/TS agreement and the frontend generic fallback; `EC-C2` error envelope shape and the `limit`/`reference_id` rules; `EC-C3` `HEAD`, preflight and framework errors | AR-12; AD-11 |
| Gates (D1) | `GT-1`, `GT-2`, `GT-3` (AR-11; AD-10); `GT-D9` the page-marker limit test (AR-11; `epics.md:164` "Page-marker validation is not semantic verification"); `GT-L1a` conservative declared-length check, `GT-L1b` counted bytes authoritative (exactly 10,485,760 accepted), `GT-L2` pages, `GT-L3` characters, `GT-L4` tokens, `GT-L5` the fixed order (AR-15; AD-14; `epics.md:166`); `GT-C1` cap first, `GT-C2` token count with margin, `GT-C3` counting failure → `ai_unavailable`, `GT-C4` zero retries, `GT-C5` timeout, `GT-C6` the `max_tokens` output cap (AR-16; AD-15) | AR-11, AR-15, AR-16 |
| Norwegian characters | `NO-1` PDF extraction, `NO-2` UTF-8 text, `NO-3` sample PDF | AR-21 layer 1; C-3; FR-1.6 |
| Fixture contracts | `FX-1` `samples/demo-ai-output.json` (backend), `FX-2` `samples/demo-response.json` (backend), `FX-3` `samples/demo-response.json` (frontend, runtime shape check), `FX-4` `frontend/__tests__/status-response.json` | AR-13; AR-21 layer 2; AD-12 |
| Sample PDF route | `SP-1` identical bytes as `application/pdf`, `SP-2` 403 `demo_not_enabled` in real mode, `SP-3` missing file → `internal_error`, `SP-4` query ignored and no other file, `SP-5` other paths 404 `not_found`, `SP-6` other methods including `HEAD` 405 `method_not_allowed` with `Allow: GET` | AR-14; AR-21 layer 1; AD-13, AD-20 |
| Frontend focus set | `UI-1` demo banner (UX-DR-9), `UI-2` skipped-pages notice (UX-DR-11), `UI-3` error headlines (UX-DR-32), `UI-4` plain-text rendering (UX-DR-23, UX-DR-24) | AR-21 layer 3; AR-25 |

**Classes (D5):**
- **Direct:** a named assertion checks the requirement part.
- **By construction:** the requirement holds because of a structure that a named test pins (for example, a function signature that has no language input), stated with that test.
- **Partial:** only a named part is tested; the untested part is stated.
- **Manual by design:** the requirement is verified manually under NFR-6, NFR-7 or AD-20 (for example, semantic page support, terminology quality); the automated part, if any, is stated, and the manual evidence is referenced, not re-run.
- **Gap:** no test covers the requirement part; handled under SR3.

Two kinds of note (never classes of their own): a **test-quality weakness** (D4), a test that exists but is weaker than ideal, with its `issues.md` line; it does not lower a Direct row unless it removes the support for the claim. An **accepted product limitation**, a documented limit of the requirement's behaviour, with its `issues.md` line; a row carrying one is Partial for the bullet, with the untested or unmet part stated.

## Requirements

| ID | Requirement | AC |
|---|---|---|
| SR1 | Write the table as designed above, from the tests' own assertions (the per-story specifications may be used to find tests, not as proof). Every row has at least one test or the class Gap or Manual by design | AC2, EV |
| SR2 | Table accuracy, checked mechanically by a script kept outside the repository: every cited backend test ID (including parametrised case IDs) is in `pytest --collect-only` output, every cited frontend test is in the Vitest run report with its file and title, and every cited test passed in the SR4 cycle. A cited case that was skipped is not evidence: the row must cite a case that ran. Any mismatch stops the story until the table is corrected | AC2, D5 |
| SR3 | Gaps: each Gap row and every Partial row goes to the developer at **G-GAP** with a proposed disposition: (a) add a test (the exact test files approved at G-GAP; backend or frontend test files only), (b) a defect in application code → a separate small linked fix branch with its own approval (outside this story's allowlist), or (c) listed as unresolved in the table and in `issues.md`. Nothing is rebuilt | AC3 |
| SR4 | One fresh local cycle (D2) on the final baseline after G-GAP (and after any approved test addition): full backend suite (`uv run --no-sync pytest`) and `npm test`, with machine-readable reports kept outside the repository. Pass: no failure or error; skips only the known platform skips, by test ID: on Windows `backend/tests/test_record_fixture.py` symbolic-link cases (skip at `:1374`); on Linux CI the junction cases (`:1386`, `:1437`). The production build is checked in CI (SR6). Repeated only if a later relevant change or a failure invalidates it | AC1 |
| SR5 | Keyless execution without reading or displaying any credential: (a) the backend suite runs in a child process from which `ANTHROPIC_API_KEY` and `AI_MODE` are removed (`env -u`), without reading their values; (b) a presence-only check of `ANTHROPIC_API_KEY` in the launching shell is recorded with exactly `if [ -n "${ANTHROPIC_API_KEY+x}" ]; then echo set; else echo unset; fi`, which never prints the value; (c) the conftest isolation that removes every settings and `ANTHROPIC_*` variable and redirects `env_file` away from `backend/.env` for every test (`backend/tests/conftest.py`, `_isolate_settings`), the guard that refuses every request through the `httpx2` transports used by the provider SDK and fails the test at teardown unless it is marked `network_refusal_expected` (`live_network_refusals`), the `app.main` import guard (`_main_never_imported`), and the absence of any key secret in `.github/workflows/` are cited, checked by Claude Code; (d) the frontend suite has no key path. The keyless argument rests on (a) and (c): the developer's key file is `backend/.env` (`issues.md:97`), which the tests never read | AC1 |
| SR6 | Pull-request CI (backend and frontend jobs, including the build) green before merge; the run link added to the table section at G-CLOSE (D3) | AC1, EV |
| SR7 | Notes (D4): the test-quality weaknesses `issues.md` lines 55, 84, 85, 121 and 123 are noted on the rows they concern as unresolved; the accepted product limitations line 49 (invisible-character text passes the no-text check; FR-7.2) and line 57 (residual prompt-input sanitisation limits; FR-2.6) are noted on those rows; lines 45 and 48 (error pickling, hidden exception context) map to no AC2 row and are not cited. None is closed by this story | AC3, D4 |
| SR8 | Claude Code never reads `backend/.env`, `frontend/.env.local` or any credential, makes no API call and changes no application code, fixture or sample | AC1 |

## Implementation file allowlist

| File | Change |
|---|---|
| this specification | records after the frozen block |
| `_bmad-output/implementation-artifacts/sprint-status.yaml` | the Story 3.4 line only (`backlog` → `ready-for-dev` → `review` → `done`) |
| `docs/testing/test-notes.md` | one new section at the end (SR1); the CI run link in it at G-CLOSE (SR6) |
| `.logs/amma-kwaasi-eide/issues.md` | new lines for confirmed gaps listed as unresolved (SR3 c); updates on existing lines only with verified evidence |
| `.logs/amma-kwaasi-eide/947-<timestamp>-story-3-4-final-automated-verification-and-test-traceability.md` | the session log (new) |
| `backend/tests/**`, `frontend/__tests__/**` | **conditional:** only the exact test files the developer approves at G-GAP, only new tests for confirmed AC2 gaps (SR3 a); no existing assertion weakened |
| **Excluded** | `backend/app/**`, `backend/scripts/**`, `frontend/app/**`, `frontend/components/**`, `frontend/lib/**`, `samples/**`, `frontend/__tests__/status-response.json`, `README.md`, `.env*`, CI, dependencies and lock files, `_bmad/`, `.claude/skills/bmad-*` (30 protected untracked entries, never staged) |

The pull request also carries the approved Story 3.3 closeout commit `a93fb03` (four Story 3.3 records), checked against the Checkpoint 444 record, not against this allowlist.

## Verification

| ID | Check | Pass |
|---|---|---|
| V1 | table complete (SR1) | every fixed row present; every row has tests or the class Gap or Manual by design; every row has an assertion basis |
| V2 | table accurate (SR2) | the script finds every cited test collected and passed; zero mismatches |
| V3 | gaps decided (SR3) | every Gap and every Partial row has a recorded G-GAP decision |
| V4 | local cycle (SR4, SR5) | backend and frontend suites pass; keyless conditions (a)–(d) recorded |
| V5 | changed paths | only allowlisted paths (test files only as approved at G-GAP); application code, fixtures and samples unchanged from `77b459e`; protected entries unchanged and unstaged; no credential, email or personal path in the diff |
| V6 | pull-request CI (SR6) | backend and frontend jobs (including the build) green; link recorded at G-CLOSE |

## Gates

1. **G0:** independent review of this draft, corrections, freeze (frozen block: "## Intent" to the end marker); sprint line → `ready-for-dev`; session log created.
2. **Phase 1:** collect the tests (`pytest --collect-only`, a Vitest listing; not a suite run), build the table (SR1), list Gap and Partial rows with proposed dispositions; stop at **G-GAP**.
3. **Phase 2 (only if tests are approved at G-GAP):** add the approved tests in the approved files.
4. **Phase 3:** the SR4 cycle with SR5; SR2 check (V2) against its reports; V1, V3, V4.
5. **Phase 4:** records (this spec, sprint → `review`, session log, `issues.md`); V5; **G-COMMIT**.
6. **Phase 5:** **G-PR** (push without force, pull request against `main`), CI (V6), **G-MERGE** — each separately approved.
7. **Phase 6:** **G-CLOSE:** the CI run link in `test-notes.md` (D3), spec and sprint `done` with a merge and CI record, session-log closeout; commit on the branch the developer decides.

Each gate needs the developer's explicit approval. No API calls, provider contact, credential access, mutation campaigns or manual offline re-verification at any gate.

## Out of scope

Stories 3.5–3.10 (real-mode quality session and Console reconciliation, manual UI and accessibility, privacy and spending safeguards, README, evidence index, submission check and CI on pushes to `main`); application-code fixes (a linked fix branch, SR3 b); new tests for optional test-quality findings (D4); mutation testing; manual re-verification; any fixture, envelope or sample change.

<!-- End of the proposed frozen block. -->

## Review log

One independent read-only review of revision 1 (Checkpoint 446; a fresh reviewer focused on acceptance-criteria coverage, factual correctness, the keyless method, row-group sufficiency, privacy and scope; verdict READY AFTER CORRECTIONS). Each finding's evidence was re-checked by Claude Code against `epics.md`, ARCHITECTURE-SPINE.md, `conftest.py`, the tests and `issues.md` before correction; all ten were substantiated and corrected in revision 2, as G0 authorizes. No second review cycle. Confirmed correct by the reviewer: the FR bullet counts, the 18 AD-11 codes, the conftest isolation, the CI workflow (no key secret), the baseline, privacy and scope.

| Finding | Severity | Disposition | Revised location | Correction |
|---|---|---|---|---|
| R446-01 | MAJOR | corrected | table design (notes); SR7 | test-quality weaknesses limited to `issues.md` lines 55, 84, 85, 121, 123; new note type "accepted product limitation" for line 49 (FR-7.2) and line 57 (FR-2.6), making those rows Partial; lines 45 and 48 map to no AC2 row and are not cited |
| R446-02 | MAJOR | corrected | table design (columns, row sources) | every row cites the `epics.md` ID first (AR-11, AR-12, AR-13, AR-14, AR-15, AR-16, AR-21, AR-25, UX-DR-n, C-3, FR-n) with `AD-n` secondary; row IDs declared table-local |
| R446-03 | MINOR | corrected | SR5 (c) | the network guard described exactly: `httpx2` transports, teardown failure unless marked |
| R446-04 | MINOR | corrected | SR5 (b), (c) | exact presence-only command; undefined tag removed; keyless argument rests on (a) and (c) |
| R446-05 | MINOR | corrected | SR2; SR4 | known skips listed by test ID; a skipped cited case is not evidence |
| R446-06 | MINOR | corrected | gates and sample-PDF row groups | `GT-C6` `max_tokens`; `GT-L1a`/`GT-L1b` and `GT-L5` order; `SP-1` `application/pdf`; `SP-6` including `HEAD` |
| R446-07 | MINOR | corrected | SR3; V3 | every Partial row goes to G-GAP |
| R446-08 | MINOR | corrected | AD-11 row groups | "generic fallback by design, see EC-C1" is a valid frontend mapping |
| R446-09 | INFO | corrected | D1; D2; SR4; V4; V6 | D2 local cycle limited to the approved pytest and Vitest suites, the build left to CI; D1's AD-14 read as the whole AD-14 limit decision (all four limits), stated |
| R446-10 | INFO | corrected | AC1 | precondition note: Story 3.3's `done` record reaches `main` with this pull request |

## Freeze record (Checkpoint 446, 2026-12-12)

- **Approved:** revision 2, with R446-01 to R446-10 applied; frozen block `274aefbf3a165d9279e534b8257f659acd70efb1144c4a67f1c7762139b1a969` (lines 20–120: from "## Intent" up to, not including, the end marker at line 121; LF-normalised lines joined with LF): Intent, AC1–AC3 and EV, D1–D5, the table design (row groups, classes and notes), SR1–SR8, the allowlist, V1–V6, the gates and the out-of-scope list. File SHA-256 before the G0 administrative lines (freeze comment and this record) `026363318fd937868086bb6690b2ddda7f3d996406e4053c51f0c448d9b87222`. `review_loop_iteration` 1.
- **Verification of the corrections (Claude Code):** line diff of revision 1 against revision 2 inside the frozen block: 21 changed lines, each tracing to one of R446-01 to R446-10; no requirement, path or gate added beyond them and D1–D5; the allowlist unchanged.
- **Records at G0:** this specification; `sprint-status.yaml` `3-4-final-automated-verification-and-test-traceability: backlog` → `ready-for-dev`; the session log `.logs/amma-kwaasi-eide/947-2026-12-12-00-09-14-story-3-4-final-automated-verification-and-test-traceability.md`. `issues.md` unchanged at G0. Nothing is staged or committed at G0.
- **Not authorized by G0:** Phase 1 (test collection and the table), test runs, test-file changes, credential access, API calls, commits, pushes and merges.
- **Open:** Phase 1 awaits separate approval.

## Phase 1 record (Checkpoint 447, 2026-12-12)

Phase 1 approved at Checkpoint 447. Baseline `a93fb03` and frozen block `274aefbf…` verified before starting.

- **Inventories (no suite run):** `pytest --collect-only` 2,252 backend test IDs; `vitest list` 685 frontend entries (parametrised `each` titles listed unexpanded, so frontend tests are cited by `file:line`). Both kept outside the repository.
- **Table (SR1):** written to `docs/testing/test-notes.md` as the new section "Automated test traceability (Story 3.4)" (+129 lines, none changed or removed): 91 rows: FR 37 (7 statements, 30 bullets), EC 21 (18 codes, 3 contract), GT 16 (Gates 1–3, D9, L1a–L5, C1–C6), NO 3, FX 4, SP 6, UI 4. Each row cites the `epics.md` ID first and states the assertion basis from the tests' own assertions; parametrised cases named where only some cases are relevant.
- **Classes (D5):** Direct 83, Construction 0, Partial 3, Manual 5, Gap 0. Manual by design: FR-2.4, FR-3.2, FR-3.4, FR-3.5, FR-3.6 (the automated prompt instruction is stated; output quality is the manual real-AI check). Partial: FR-2.6 (*L* `issues.md:57`), FR-4.5 (GC1), FR-7.2 (*L* `issues.md:49`).
- **Notes (SR7):** test-quality weaknesses `issues.md:55` (FR-2.6), `:84`, `:85` (FR-5.0), `:121` (GT-C4), `:123` (FX-1); accepted product limitations `:49` (FR-7.2), `:57` (FR-2.6); `:45`, `:48` not cited.
- **GC1:** confirmed as a partial coverage gap in FR-4.5: stage 5 is language-blind in code (`validate_output(reply, extracted)`, `stage5_gates.py:153`; `_render_system` chooses the page rules by document kind only, `stage3_prompt.py:180-192`), but no test asserts the PDF page rules with `output_language="en"` and no test pins the stage-5 signature. **GC2:** cleared, Direct (FR-6.0, FR-6.1). **GC3:** weaknesses and limitations as above; no AC2 coverage gap among them.
- **SR2 (inventory part):** a script outside the repository found every cited test in the inventories: 218 backend citations (including parametrised case IDs) and 78 frontend `file:line` citations, 0 problems. The passing-status part follows the SR4 cycle.
- **Changed paths in Phase 1:** `docs/testing/test-notes.md` (appended section); this record; the session log. No test file, application code, fixture or sample changed.
- **Open:** G-GAP decisions on FR-2.6, FR-4.5 and FR-7.2.

## G-GAP and Phase 2 record (Checkpoint 448, 2026-12-12)

G-GAP decisions approved by the developer at Checkpoint 448. Baseline `a93fb03` and frozen block `274aefbf…` verified before starting.

| Row | Decision | Class after G-GAP |
|---|---|---|
| FR-2.6 | listed as unresolved (SR3 c) under the existing `issues.md:57`; no test, no application change; no new issue line (the limitation is already tracked) | Partial |
| FR-4.5 | one behavioural regression test in `backend/tests/test_stage3_prompt.py` (SR3 a); the optional stage-5 signature test in `test_stage5_gates.py` **not approved**; existing stage-5 evidence kept as supporting evidence | Partial (see below) |
| FR-7.2 | listed as unresolved (SR3 c) under the existing `issues.md:49`; no test, no application change; no new issue line | Partial |
| GC3 | existing test-quality references kept; no new tests, no issue closures | n/a |

- **New test (Phase 2):** `tests/test_stage3_prompt.py::test_pdf_page_rules_are_the_same_in_both_output_languages` (+52 lines, none removed, CRLF kept). One extracted PDF (pages 1, 3, 4) is prompted with `output_language` `nb` and `en`. For each: the language line names the requested language and not the other; the single "Page references" section equals a hard-coded expected section (page list "1, 3, 4" and the fixed rules); each `PDF_RULE_FRAGMENTS` entry occurs exactly once; no plain-text rule; the document block equals a hard-coded page-marked literal. Across both: the prompts differ, and the `nb` prompt with "Norwegian Bokmål" replaced by "English" equals the `en` prompt. Whole prompts are compared only after the one legitimate language difference is removed. The single test passed when run alone (not a suite run); collection now 2,253 backend tests.
- **Focused review (one, read-only, fresh reviewer):** verdict ACCEPT AFTER CORRECTIONS. Each finding re-checked against `stage3_prompt.py`:
  - MINOR, corrected: a language-dependent page rule placed outside the "Page references" section would have passed. Added the name-replacement equality (the language name enters the prompt only through `{output_language_name}`, `stage3_prompt.py:53` and `:55`).
  - MINOR, corrected: the expected document block was built from the input text. Replaced by a hard-coded literal.
  - INFO, kept: the `!=` check on the prompts is redundant but harmless.
  - INFO, adopted: the test covers the Results language only; the Document language and the stage-5 signature stay uncovered, so FR-4.5 stays Partial.
  - INFO: style matches the file; no existing assertion changed.
- **FR-4.5 classification:** Partial. Covered directly: the Results-language part (the new test plus `test_pdf_pages_are_listed`, `test_exact_wording_pdf`). Supporting: `test_pass_runner.py::test_stage_arguments`. Not covered: no test compares page handling across Document languages, and the stage-5 signature is not pinned; that part holds by construction only (neither `extract_document` nor `validate_output` takes a language input). Whether the remainder gets a new `issues.md` line at Phase 4 is for the developer to decide.
- **Table:** FR-2.6, FR-4.5 and FR-7.2 rows and the status line updated in `docs/testing/test-notes.md`. Classes unchanged: Direct 83, Construction 0, Partial 3, Manual 5, Gap 0 (91 rows). SR2 inventory check repeated against a fresh collection: 219 backend and 78 frontend citations, 0 problems.
- **Not done:** no full suite run (Phase 3), no application, fixture, dependency or other test-file change, no credential access, no API call, nothing staged or committed.

## Phase 3 record (Checkpoint 449, 2026-12-12)

Phase 3 approved at Checkpoint 449. The developer also authorized, for Phase 4, one new `issues.md` line for FR-4.5's remaining automated-coverage limitation (page-reference behaviour not compared across Documents in different languages), classed as a test-coverage limitation, not a confirmed defect; the unpinned stage-5 signature is not a separate defect or a required future test (behavioural coverage preferred). No further tests or reviews.

- **Baseline:** HEAD `a93fb03`; frozen block `274aefbf…` unchanged; `samples/` identical to `77b459e`, the sample PDF (`2e831fac…`) and the AI-output fixture (`c141b691…`) hashes match `samples/PROVENANCE.md`; the only change under `backend/`, `frontend/` and `samples/` against `77b459e` is the approved `backend/tests/test_stage3_prompt.py`.
- **SR5 keyless:** (a) the backend suite ran in a child process under `env -u ANTHROPIC_API_KEY -u AI_MODE`; (b) the presence-only check reported `unset` for both variables in the shell and in the child; (c) the conftest autouse isolation (`conftest.py:22`, `:30`, `:40`), the network guard and the key-free CI workflow; (d) the frontend reads only `NEXT_PUBLIC_API_BASE_URL` (`frontend/lib/status.ts:14`).
- **SR4 backend:** 2,253 collected, 2,249 passed, 4 skipped (the known Windows symbolic-link skips, `test_record_fixture.py:1374`: `test_t37_recordings_folder_symlink`, `test_t37_samples_folder_linked[symlink]`, `test_t37_candidate_symlink`, `test_t37_fixture_symlink`), 0 failed; 77 s.
- **SR4 frontend:** 41 files, 1,441 passed, 0 failed, 0 skipped or todo. No local build (CI).
- **FR-4.5 test:** passed.
- **SR2 / V2:** 218 backend table citations (814 result cases) and 78 frontend citations (576 result cases, `each` templates expanded) all present in the final reports and passed; none skipped; 0 problems.
- **Count correction:** the inventory script of Checkpoints 447 and 448 scanned all of `test-notes.md` and so also counted one citation outside the table (`test_demo.py::test_readme`, an earlier Story section, line 214; it passed in this cycle). The table itself had 217 backend citations at Phase 1 and has 218 now; the "218" and "219" in the two earlier records are each one too high. Frontend counts were unaffected (78).
- **V1** (table complete), **V3** (every Partial row has a G-GAP decision) and **V4** (local cycle with keyless conditions) pass. Classes: Direct 83, Construction 0, Partial 3, Manual 5, Gap 0 (91 rows).
- **Records:** `test-notes.md` status line and a new "Final local verification" subsection; this record; the session log. No test, application, fixture or dependency change in this phase; nothing staged or committed.

## Phase 4 record (Checkpoint 450, 2026-12-12)

Phase 4 approved at Checkpoint 450. Baseline `a93fb03` and frozen block `274aefbf…` verified before starting. No test run, build, review, application, test-file, fixture or dependency change in this phase.

- **Citation count accepted:** 218 backend and 78 frontend table citations, 296 in all, all validated as passed (Checkpoint 449).
- **New `issues.md` line 124:** FR-4.5 test-coverage limitation (not a confirmed application defect): no automated test compares page-reference behaviour across source Documents in different languages. No separate issue for the unpinned stage-5 signature (behavioural coverage preferred). The FR-4.5 row now cites `issues.md:124` and stays Partial. Existing lines 49 and 57 (FR-2.6, FR-7.2) and the weakness lines 55, 84, 85, 121, 123 are unchanged and open; no issue closed.
- **Acceptance status:**
  - **AC1 — pending.** Local part done: keyless backend 2,249 passed and 4 known Windows skips of 2,253, frontend 1,441 of 1,441 (Checkpoint 449). Not yet met: the pull-request CI run (both jobs, including the production build) and the merge; recorded at G-PR, G-MERGE and G-CLOSE.
  - **AC2 — met on the branch:** the table in `docs/testing/test-notes.md` (91 rows; Direct 83, Partial 3, Manual by design 5, Construction 0, Gap 0), every row with its `epics.md` ID and assertion basis; reaches `main` with the pull request.
  - **AC3 — met:** every Partial row decided at G-GAP: FR-2.6 and FR-7.2 listed as unresolved (`issues.md:57`, `:49`); FR-4.5 one test added (Results language) and the remainder listed as unresolved (`issues.md:124`); nothing rebuilt.
  - **EV:** the table is in place; the CI run link follows at G-CLOSE (D3).
- **Manual by design (5):** FR-2.4, FR-3.2, FR-3.4, FR-3.5, FR-3.6; the real-AI output check belongs to Story 3.5.
- **V-checks:** V1, V2, V3, V4 pass (Checkpoint 449); V5 checked at this checkpoint (changed paths); V6 pending (CI).
- **Status:** spec `status: 'review'`; sprint `3-4-final-automated-verification-and-test-traceability: review`.

## Merge and CI record (Checkpoint 454, 2026-12-12)

G-PR (Checkpoint 452), G-MERGE (Checkpoint 453) and G-CLOSE (Checkpoint 454) approved by the developer.

- **Commit:** `d8d4dabd5cd5ec6cc232df47088af1e77a126ee3` (parent `a93fb03`), 6 files, +522/−1, G-COMMIT at Checkpoint 451.
- **Pull request:** #68 (https://github.com/IBE160-2026/G42-eide/pull/68), pushed without force; two commits (`a93fb03`, `d8d4dab`); 8 files, +567/−5; mergeable and `CLEAN` before the merge.
- **CI run 48899646548** (https://github.com/IBE160-2026/G42-eide/actions/runs/48899646548): `pull_request` on head `d8d4dab` (test merge `5245ab6` into `77b459e`), ubuntu-26.04. Backend job 150387080860: 2,253 collected, 2,251 passed, 2 skipped, 0 failed. Frontend job 150387080191: 41 files, 1,441 passed; production build and TypeScript check passed. The two Linux skips are identified from their test positions and the established platform evidence (the Windows-only junction tests at `test_record_fixture.py:1386` and `:1437`); CI did not print skip reasons.
- **Merge:** `d6d450ddbbea18f7b32a246e5a685c9e22b42eee` at 2026-12-11T23:43:58Z, normal merge commit pinned to `d8d4dab` (`--match-head-commit`); parents `77b459e` and `d8d4dab`; merge tree `94feea70…` equals the head tree; local `main` fast-forwarded to `d6d450d`, equal to `origin/main`. The local and remote Story 3.4 branches are kept.
- **Final acceptance:**
  - **AC1 — PASS:** keyless locally (backend 2,249 passed, 4 Windows skips; frontend 1,441 passed; Checkpoint 449) and in CI (backend 2,251 passed, 2 Linux skips; frontend 1,441 passed; build passed); merged into `main`.
  - **AC2 — PASS:** the 91-row table on `main` (Direct 83, Partial 3, Manual by design 5, Construction 0, Gap 0); 296 test citations (218 backend, 78 frontend) validated as passed.
  - **AC3 — PASS:** FR-2.6 (`issues.md:57`) and FR-7.2 (`issues.md:49`) listed as unresolved; FR-4.5 one test added and the remainder listed as unresolved (`issues.md:124`); nothing rebuilt.
  - **EV:** the table and the CI run link (D3) in `docs/testing/test-notes.md`.
- **V-checks:** V1–V4 PASS (Checkpoint 449); V5 PASS (changed paths, Checkpoints 450–451; the merge changes nothing under `backend/app`, `frontend/` or `samples/`); V6 PASS (CI run 48899646548, link recorded).
- **Outstanding outside this story:** the CI `npm ci` step reported 8 npm audit findings (7 moderate, 1 critical); recorded as an open security-assessment item for Story 3.7 in `issues.md`; not resolved by CI; no dependency change or `npm audit fix` in Story 3.4.
- **Integrity:** frozen block `274aefbf…` unchanged on `main`; `samples/` unchanged (fixture `c141b691…`, sample PDF `2e831fac…`); the 30 protected entries untouched.
- **Status:** spec `status: 'done'`; sprint `3-4-final-automated-verification-and-test-traceability: done`. Closeout committed on the local branch `story/3-5-final-real-mode-quality-session-citations-languages-and-cost` (from `d6d450d`), not pushed.
