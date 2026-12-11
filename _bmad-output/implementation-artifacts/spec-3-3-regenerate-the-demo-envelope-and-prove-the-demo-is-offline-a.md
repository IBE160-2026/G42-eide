---
title: 'Story 3.3: Regenerate the demo envelope and prove the demo is offline and keyless'
type: 'verification'
created: '2026-12-08'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/ARCHITECTURE-SPINE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-3-2-record-and-review-the-final-demo-fixture.md'
  - '{project-root}/README.md'
  - '{project-root}/docs/testing/test-notes.md'
  - '{project-root}/.logs/amma-kwaasi-eide/issues.md'
---

<!-- Frozen at Checkpoint 437 (G0). The frozen block runs from "## Intent" up to, not including, the line "<!-- End of the proposed frozen block. -->"; SHA-256 a7b3d78cded0f6290b829d8ab110e2f8272b3993aed1c31aaad88559bf1d3021 (LF-normalised lines joined with LF). -->

> **Status:** revision 2 (Checkpoint 437, 2026-12-09), with the review findings R436-01 to R436-09 applied, approved and frozen at G0, Checkpoint 437. `done` since Checkpoint 444 (2026-12-11), merged into `main` via PR #67 as `77b459e`. Decisions D1–D3 approved at Checkpoint 435. Base: `main` at `7de9ef4` (Story 3.2 merged, PR #66); branch `story/3-3-regenerate-the-demo-envelope-and-prove-the-demo-is-offline-a` at `6d3a034` (Story 3.2 closeout, documentation only, not pushed). G0 authorizes the freeze only: not implementation, test runs, commits or pushes.

## Intent

**Problem:** Story 3.2 replaced the temporary demo fixture with a recorded one and, under its amendment S1, regenerated and committed `samples/demo-response.json` with green CI (PR #66). Story 3.3 must independently show, on the merged code, that everything depending on the fixture matches it and that the demo still needs no key, no external network and no provider (`epics.md` Story 3.3; AR-13, AR-14, AR-21).

**Approach:** verification first. The automated obligations of AC1 and AC2 are already covered by existing tests; they are run once, locally, on this story's head and again in this story's pull-request CI. AC3 needs a new manual network-off check by the developer, recorded in `docs/testing/test-notes.md`. The only code change is the one-line docstring correction SR33. No new tests, no mutation testing, no disk regeneration.

**Merged code:** this story's head descends from `main` at `7de9ef4` and differs from it only by the Story 3.2 closeout records (`6d3a034`) and the SR3 docstring line, so a verification on the head is a verification of the merged code.

## Acceptance criteria (authoritative: `epics.md` Story 3.3, with S1 at `epics.md` "Story 3.2 notes")

- **AC1** — Given the approved final fixture, when the existing backend test regenerates `samples/demo-response.json`, then it is asserted, and the existing frontend contract test with its runtime shape check passes (AR-13). *S1:* the regeneration, its commit and its green CI belong to Story 3.2 (done, PR #66); Story 3.3 credits AC1 only after independently verifying, on the merged code, that the in-memory rendering equals the committed envelope and that the frontend contract test passes.
- **AC2** — Given `AI_MODE=demo` and no key in `backend/.env`, when the existing tests run, then they confirm that no provider client is created, and that `GET /api/demo/sample.pdf` returns bytes identical to the sample processed by the demo pass (AR-14).
- **AC3** — Given the network is off, when the README demo quickstart is followed in a browser, then Key Flow 2 works end to end, including the page links, and the browser's developer tools show only requests to localhost (no fonts, CDN or external calls).
- **Evidence (EV)** — green CI on the story's pull request, and the network-off check recorded in `docs/testing/test-notes.md`.

## Decisions (approved at Checkpoint 435)

- **D1:** SR33 is included, limited to the one-line `backend/app/connectors/demo.py` docstring correction.
- **D2:** AC3 screenshots stay local (never committed); only the written evidence is committed.
- **D3:** lightweight specification, one independent review pass, existing tests as the AC1/AC2 evidence, no mutation testing.
- **D4 (method):** the envelope is verified in memory (`render_fixtures()`); `scripts.write_fixtures` is **not** run to disk (it would also rewrite `frontend/__tests__/status-response.json`; Story 3.2 SR18).

## Requirements

| ID | Requirement | AC |
|---|---|---|
| SR1 | Run the named AC1 and AC2 tests (table below) as part of **one** local verification cycle on the story head after SR33: the full backend suite, `npm test`, `npm run build`. Record each named test's result and the suite totals. A failure stops the story; no test is changed to make it pass | AC1, AC2 |
| SR2 | Integrity check in the same cycle, each step passing or the cycle stops: (a) `git diff --quiet 7de9ef4 HEAD -- samples/ frontend/__tests__/status-response.json` exits with code 0; (b) `git status --porcelain -- samples/` prints nothing; (c) the SHA-256 of `samples/demo-ai-output.json`, computed over its content with every CRLF replaced by LF, is `c141b691867ff49a5fc0a369e4929a0fc26704b71932a4c81800c7cba50a0747` | AC1, AC2 |
| SR3 | SR33 correction (D1): `backend/app/connectors/demo.py` line 1 only, from `"""The demo connector: returns the bundled TEMPORARY fixture (Story 1.13; AD-4, AD-13).` to `"""The demo connector: returns the bundled recorded fixture (Stories 1.13 and 3.2; AD-4, AD-13).` Every other line unchanged | — (SR33, `issues.md`) |
| SR4 | The AC3 manual check is performed by the developer [D] following "AC3 manual procedure" below, on this story's code, with the recorded fixture | AC3 |
| SR5 | The AC3 result is recorded in a new section at the end of `docs/testing/test-notes.md` (fields under "AC3 record"); earlier sections unchanged. No screenshots, HAR files, key values or `.env` contents are committed (D2) | AC3, EV |
| SR6 | Claude Code never reads `backend/.env`, `frontend/.env.local` or any credential; key state is developer-reported [D] | AC2, AC3 |
| SR7 | Pull-request CI (backend and frontend jobs) green before merge | EV, AC1 |
| SR8 | `issues.md` line 122 (SR33) is closed with evidence after the merge; no other issue is closed unless its evidence is verified | — |

## Existing evidence and named test mapping

All paths under `backend/tests/` unless stated. "Reused" means the test already exists and is only run; none is modified.

| AC | Obligation | Named test(s) |
|---|---|---|
| AC1 | in-memory rendering equals the committed envelope (byte-level after LF normalisation) and the live `POST /api/demo` reply | `test_demo.py::test_response_fixture` |
| AC1 | rendering is deterministic and independent of the environment and `.env` | `test_demo.py::test_render_is_deterministic`, `test_demo.py::test_regeneration_isolation` |
| AC1 | rendering writes nothing; byte format | `test_demo.py::test_rendering_never_writes`, `test_demo.py::test_render_byte_format` |
| AC1 | committed envelope carries exactly the fixture's texts and citations | `test_demo.py::test_response_fixture_shape` |
| AC1 | frontend contract test with runtime shape check | `frontend/__tests__/generation.test.ts` "accepts the recorded demo reply (samples/demo-response.json)" (`isGenerationResponse`); `frontend/__tests__/demo-request.test.ts` "rule 4: the recorded demo reply is a success, returned unchanged (C1)" |
| AC2 | no provider SDK or HTTP client imported on the demo path | `test_demo.py::test_no_provider_or_http_client_imports` (all parameters) |
| AC2 | demo mode never builds the real runner, even with a key set | `test_real_connector.py::test_rc4_demo_mode_has_no_real_runner` |
| AC2 | no socket opened during a demo request | `test_demo.py::test_no_network_during_demo_request` |
| AC2 | `GET /api/demo/sample.pdf` bytes equal the bytes processed by the demo pass | `test_demo_sample_pdf.py::test_s2_same_bytes_as_demo_pass` |
| AC2 | the sample route uses no pipeline, connector or outbound network | `test_demo_sample_pdf.py::test_i2_no_pipeline_or_connector`, `test_demo_sample_pdf.py::test_i3_no_outbound_network` |
| AC2 | "no key in `backend/.env`" | the tests never read `backend/.env` (settings are loaded with `_env_file=None`, `conftest.py`), so they hold regardless of its contents; the CI runner has no `.env` at all; the developer's real `backend/.env` (`AI_MODE=demo`, empty key) is exercised in AC3 [D] |
| AC1, AC2 | sample and fixture integrity | `test_sample_pdf.py::test_sample_pinned_bytes` (pins the sample hash `2e831fac…`); `test_demo.py::test_provenance` (checks that the fixture's computed hash appears in `samples/PROVENANCE.md`; it does not pin a literal); SR2 (c) pins the literal fixture hash `c141b691…` |

**Not reusable for AC3:** the Story 1.21 MB1 and Story 2.11 RA16 network-off checks ran on the temporary fixture and captured no network trace.

## AC3 manual procedure (developer, one step at a time)

Claude Code gives one step, waits for the result, then gives the next. Preparation is online; external connectivity is disabled and confirmed **before** the servers start, and only the application run is offline (the approved G0-Q7 interpretation of Story 1.21, `docs/testing/test-notes.md` "Online preparation and offline startup").

- **M0 — Key and mode [D]:** without showing any value, confirm that `backend/.env` has `AI_MODE=demo` and an empty `ANTHROPIC_API_KEY`.
- **M1 — Prepared online:** `backend` dependencies synced (`uv sync`) and `frontend` dependencies installed (`npm install`), and `frontend/.env.local` present per the README; no other change. No server is running.
- **M2 — Network off:** disable the computer's external connectivity (Wi-Fi off and any cable unplugged; do not rely on DevTools "Offline"). Confirm it is off (for example, an external site fails to load in the browser). Localhost stays available.
- **M3 — Start (README quickstart), still offline:** backend `cd backend` → `uv run uvicorn app.main:app --host 127.0.0.1 --port 8000`; in a new terminal `cd frontend` → `npm run dev`. Wait until both are ready.
- **M4 — DevTools:** open `http://localhost:3000` in Chrome; open DevTools → Network; tick **Disable cache** and **Preserve log**; select **All**; reload the page.
- **M5 — Key Flow 2:** click **Vis eksempel**; confirm the results load with the demo banner and the heading `Eksempelresultater (ikke generert nå)`.
- **M6 — Four tabs:** open Sammendrag, Nøkkelbegreper, Flashkort and Quiz in turn; each shows content.
- **M7 — Controls:** in **Flashkort**, click **Vis svar** (the answer appears), then **Skjul svar** (it hides), then **Neste** and **Forrige** (the card changes and returns). In **Quiz**, click **Vis svar** on at least two questions (each answer appears).
- **M8 — Page links:** click one `PDF-side N` link in one result tab and one in a different result tab. For each, in the new tab confirm the address is the configured backend base URL (by `.env.example`, `http://127.0.0.1:8000`) followed by `/api/demo/sample.pdf#page=N`, and that the PDF opens at page N. In one of these new tabs, open DevTools → Network (Disable cache, Preserve log, All) and reload it.
- **M9 — Network evidence (main app tab and PDF viewer tab):** in each tab apply the filter `-domain:localhost -domain:127.0.0.1` and note the count; then clear the filter and note every distinct host and scheme, and every request shown in red (failed or blocked) with its host. Expected: no external request (as defined under "AC3 record"); hosts only `localhost` and `127.0.0.1`. Screenshots, if taken, stay local (D2).
- **M10 — Back to start:** click **Tilbake til start** in the main app tab; the start screen returns.
- **M11 — Restore:** turn the network back on; stop both servers (Ctrl+C).

## AC3 record (written into `docs/testing/test-notes.md`)

Date and time; commit tested (`6d3a034` plus the uncommitted SR3 change, which is a docstring only); browser and version; OS; how the network was disabled and how that was confirmed [D]; M0 confirmation [D] (no values); per step M5–M10 PASS/FAIL; per tab (main app and PDF viewer) the filtered count, the list of hosts and schemes and any failed or unexpected request (host and type, no URLs with query data); network restored [D]; overall result; limits. Evidence tags: [D] developer-reported, [A] checked by Claude Code.

**External request (decided in advance):** any request with the scheme `http`, `https`, `ws` or `wss` to a host other than `localhost` or `127.0.0.1`, whether it succeeded or failed. Any external request, including a failed connection attempt, is recorded and is a FAIL of AC3. Entries with other schemes (for example `data:`, `blob:` or `chrome-extension:`) are not network requests to a host; they are listed by scheme and recorded, not counted as external.

## Implementation file allowlist

| File | Change |
|---|---|
| this specification | records after the frozen block |
| `_bmad-output/implementation-artifacts/sprint-status.yaml` | the Story 3.3 line only (`backlog` → `ready-for-dev` → `review` → `done`) |
| `backend/app/connectors/demo.py` | line 1 only (SR3) |
| `docs/testing/test-notes.md` | one new section at the end (SR5) |
| `.logs/amma-kwaasi-eide/issues.md` | line 122 closed (SR8); new lines only for new findings |
| `.logs/amma-kwaasi-eide/<NNN>-<timestamp>-story-3-3-regenerate-the-demo-envelope-and-prove-the-demo-is-offline-a.md` | the session log (new) |
| **Excluded** | every other file, including `samples/**`, `frontend/__tests__/status-response.json`, all tests, `backend/scripts/**`, `README.md`, `.env*`, CI, dependencies, `_bmad/`, `.claude/skills/bmad-*` (30 protected untracked entries, never staged) |

The pull request also carries the approved Story 3.2 closeout commit `6d3a034` (four Story 3.2 records), which is checked against the Checkpoint 434 record, not against this allowlist.

## Verification

| ID | Check | Pass |
|---|---|---|
| V1 | one local cycle after SR3 (SR1, SR2) | full backend suite passes (only the known Windows symbolic-link skips); `npm test` and `npm run build` pass; every named test passed; SR2 (a)–(c) hold |
| V2 | SR3 diff | exactly one changed line in `demo.py` |
| V3 | AC3 (SR4, SR5) | all steps PASS, zero external requests in the main app tab and the PDF viewer tab |
| V4 | changed paths | only allowlisted paths; protected entries unchanged and unstaged; no credential, email or personal path in the diff |
| V5 | pull-request CI | backend and frontend jobs green |

## Gates

1. **G0** freeze of this specification (frozen block: "## Intent" to the end marker); sprint line → `ready-for-dev`; session log created.
2. **Phase 1:** SR3 and V2.
3. **Phase 2:** V1 (one local cycle).
4. **Phase 3:** AC3 manual check (V3) step by step, then its record (SR5).
5. **Phase 4:** records (this spec, sprint → `review`, session log); V4; **G-COMMIT**.
6. **Phase 5:** **G-PR** (push without force, pull request against `main`), CI (V5), **G-MERGE** — each separately approved.
7. **Phase 6:** **G-CLOSE**: spec and sprint `done` with a merge and CI record; `issues.md` line 122 closed (SR8); session log closeout; commit on the branch the developer decides.

Each gate needs the developer's explicit approval. No API calls, provider contact, recordings, promotion or credential access at any gate.

## Out of scope

Stories 3.4–3.10 (traceability table, final real-mode session and Console reconciliation, final UI and accessibility checks, final README, U-1 re-check); any test change; any fixture, envelope or sample change; R428-03; the proxy issue.

<!-- End of the proposed frozen block. -->

## Review log

One independent read-only review of revision 1 (Checkpoint 436; a fresh reviewer focused on acceptance-criteria coverage, correctness, privacy and scope). All nine findings accepted by the developer at Checkpoint 437 and corrected in revision 2; no second review cycle (D3). Privacy and scope: no findings.

| Finding | Severity | Disposition | Revised location | Correction |
|---|---|---|---|---|
| R436-01 | MAJOR | accepted, corrected | AC3 procedure intro; M1–M3 | network disabled and confirmed (M2) before the servers start (M3); M1 states that no server is running |
| R436-02 | MAJOR | accepted, corrected | M7 | the real controls: Flashkort `Vis svar`, `Skjul svar`, `Neste`, `Forrige`; Quiz `Vis svar` on at least two questions |
| R436-03 | MINOR | accepted, corrected | test mapping, AC2 "no key" row | "never read; hold regardless of its contents" |
| R436-04 | MINOR | accepted, corrected | test mapping, integrity row | `test_provenance` checks the computed hash appears in `PROVENANCE.md`; SR2 (c) pins the literal |
| R436-05 | MINOR | accepted, corrected (scoped as directed) | SR2; V1 | (a) exit code 0; (b) `git status --porcelain -- samples/` empty, scoped to `samples/` so authorized story changes give no false failure; (c) hash over content with CRLF replaced by LF; any failure stops the cycle |
| R436-06 | MINOR | accepted, corrected | AC3 record | commit tested = `6d3a034` plus the uncommitted SR3 docstring change |
| R436-07 | MINOR | accepted, corrected | M8; M9; V3 | configured backend base URL (by `.env.example`, `http://127.0.0.1:8000`) + `/api/demo/sample.pdf#page=N`; two links from different tabs; DevTools capture in one PDF viewer tab |
| R436-08 | MINOR | accepted, corrected | AC3 record ("External request"); M9 | external = `http`/`https`/`ws`/`wss` to another host, succeeded or failed, is a FAIL; other schemes listed by scheme and recorded; the after-the-fact agreement clause removed |
| R436-09 | INFO | accepted, corrected | Intent ("Merged code") | head descends from `7de9ef4` and differs only by the `6d3a034` records and SR3 |

## Freeze record (Checkpoint 437, 2026-12-09)

- **Approved:** revision 2, with R436-01 to R436-09 applied (R436-05 scoped to `samples/` as directed); frozen block `a7b3d78cded0f6290b829d8ab110e2f8272b3993aed1c31aaad88559bf1d3021` (lines 21–139: from "## Intent" up to, not including, the end marker at line 140; LF-normalised lines joined with LF): Intent, AC1–AC3 and EV, D1–D4, SR1–SR8, the named test mapping, M0–M11, the AC3 record and the external-request rule, the six-path allowlist, V1–V5, the gates and the out-of-scope list. File SHA-256 before the G0 administrative lines (freeze comment and this record) `8851879fc0bab5be08e3d626bcf61983b66776558b0e61d0a6fdbed008d4d26c`. `review_loop_iteration` 1.
- **Verification of the corrections (Claude Code, [A]):** line diff of revision 1 against revision 2 inside the frozen block: only the status line, the added "Merged code" paragraph, SR2, the two mapping rows, the AC3 procedure intro, M1–M3 (reordered), M7–M10, the AC3 record with the external-request paragraph, V1 and V3 changed; each change traces to one of R436-01 to R436-09; no requirement, path or gate added beyond them; the six-path allowlist unchanged.
- **Records at G0:** this specification; `sprint-status.yaml` `3-3-regenerate-the-demo-envelope-and-prove-the-demo-is-offline-a: backlog` → `ready-for-dev`; the session log `.logs/amma-kwaasi-eide/948-2026-12-09-15-25-57-story-3-3-regenerate-the-demo-envelope-and-prove-the-demo-is-offline-a.md`. `issues.md` unchanged at G0. Nothing is staged or committed at G0; these records are committed only within an approved commit gate.
- **Not authorized by G0:** implementation (SR3), test runs, the AC3 manual check, credential access, API calls, commits, pushes and merges.
- **Open:** phase 1 (SR3 and V2) awaits separate approval.

## Implementation and automated verification record (Checkpoint 438, 2026-12-09)

Phases 1 and 2 approved together by the developer at Checkpoint 438. Evidence tag [A]: checked by Claude Code. Head `6d3a034` plus the uncommitted SR3 change; nothing staged or committed.

**Phase 1 — SR3 and V2 [A]:**
- `backend/app/connectors/demo.py` line 1 changed exactly from the SR3 "from" text to the SR3 "to" text; `git diff --numstat`: 1 added, 1 removed; 33 lines, CRLF working copy kept (index LF). LF-normalised SHA-256 after the change `ceabd04fc38ce21cd7e9a930de93db6fdbe7d1059f68dd7e895fd8f254f857ef`.
- Runtime behaviour unchanged: the parsed module (Python `ast`) equals the committed one apart from the module docstring; no source file under `backend/app`, `backend/tests` or `backend/scripts` reads `__doc__`. V2 PASS.

**Phase 2 — SR2 integrity [A]** (run before the suites; each step would have stopped the cycle):
- (a) `git diff --quiet 7de9ef4 HEAD -- samples/ frontend/__tests__/status-response.json`: exit code 0.
- (b) `git status --porcelain -- samples/`: empty (also empty after the suites and the build).
- (c) `samples/demo-ai-output.json`, CRLF replaced by LF: `c141b691867ff49a5fc0a369e4929a0fc26704b71932a4c81800c7cba50a0747` (expected).
- Sample PDF `samples/innkjop-og-lager.pdf` raw SHA-256 `2e831fac413529b552fe97dae13b58f41947d2e99f41b306a3e3cd8686f45e63`, equal to `PINNED_PDF_SHA256` (`test_sample_pdf.py:242`).

**Phase 2 — V1, one local cycle [A]:**
- Backend: `uv run --no-sync pytest` (Python 3.13.7, no dependency installation): 2,252 collected, **2,248 passed, 4 skipped**, 0 failed, 0 errors (54 s). The 4 skips are the known Windows symbolic-link skips (`test_record_fixture.py:1374`, "cannot create a symbolic link on this platform"); the Linux CI run of Story 3.2 skipped 2.
- Frontend: `npm test` (`vitest run`): 41 files, **1,441 passed**, 0 failed, 0 pending.
- Build: `npm run build` (Next.js 16.4.6): compiled, TypeScript passed, 3 static pages. The build loads `.env.local` itself; Claude Code did not read it (SR6).
- `write_fixtures` not run (D4); no test added or changed; no mutation testing.

**Named tests (results from the runs above):**

| AC | Test | Result |
|---|---|---|
| AC1 | `test_demo.py::test_response_fixture` | PASS |
| AC1 | `test_demo.py::test_render_is_deterministic` | PASS |
| AC1 | `test_demo.py::test_regeneration_isolation` | PASS |
| AC1 | `test_demo.py::test_rendering_never_writes` | PASS |
| AC1 | `test_demo.py::test_render_byte_format` (2 cases) | PASS |
| AC1 | `test_demo.py::test_response_fixture_shape` | PASS |
| AC1 | `generation.test.ts` "accepts the recorded demo reply (samples/demo-response.json)" | PASS |
| AC1 | `demo-request.test.ts` "rule 4: the recorded demo reply is a success, returned unchanged (C1)" | PASS |
| AC2 | `test_demo.py::test_no_provider_or_http_client_imports` (4 cases) | PASS |
| AC2 | `test_real_connector.py::test_rc4_demo_mode_has_no_real_runner` | PASS |
| AC2 | `test_demo.py::test_no_network_during_demo_request` | PASS |
| AC2 | `test_demo_sample_pdf.py::test_s2_same_bytes_as_demo_pass` | PASS |
| AC2 | `test_demo_sample_pdf.py::test_i2_no_pipeline_or_connector` | PASS |
| AC2 | `test_demo_sample_pdf.py::test_i3_no_outbound_network` | PASS |
| AC1, AC2 | `test_sample_pdf.py::test_sample_pinned_bytes` | PASS |
| AC1, AC2 | `test_demo.py::test_provenance` | PASS |

**AC1 and AC2 assessment [A]:**
- **AC1 (automated part):** deterministic in-memory rendering, equality with the committed envelope and the live `POST /api/demo` reply, no writes, byte format and the runtime response contract all pass on the merged code plus SR3; the committed envelope is unchanged from `7de9ef4`. AC1 is credited locally; final crediting with green pull-request CI (SR7, V5).
- **AC2:** no provider SDK or HTTP client on the demo path, no real runner in demo mode, no socket during a demo request, no pipeline, connector or outbound network on the sample route, and sample PDF byte identity with the demo pass all pass. The `backend/.env` premise is covered by the tests' isolation and, for the developer's real file, by M0 in phase 3 [D]. AC2 is met locally; CI confirmation in V5.
- **AC3:** not started (phase 3).

**V4 interim [A]:** changed paths `sprint-status.yaml` (Story 3.3 line), `backend/app/connectors/demo.py` (line 1); untracked this specification and the session log; all within the allowlist; the 30 protected entries unchanged and unstaged; index empty; `samples/` and `status-response.json` clean. Frozen block re-verified: `a7b3d78cded0f6290b829d8ab110e2f8272b3993aed1c31aaad88559bf1d3021`.

**Open:** phase 3 (the AC3 manual check, M0–M11, and its `test-notes.md` record) awaits separate approval.

## AC3 manual verification and delivery-readiness record (Checkpoint 440, 2026-12-11)

Phase 3 approved at Checkpoint 439 (with the standalone checklist `cp439`, kept outside the repository). Tags: [D] developer-reported; [S] seen in photographs reviewed in the developer's ChatGPT conversation (not seen by Claude Code, not in the repository, never committed); [A] checked by Claude Code.

**Runs:**
- **10 December 2026 (not AC3 evidence):** the checklist was first run while the computer was still connected to the internet. It showed the functions working but does not establish offline operation and is not credited.
- **11 December 2026, about 23:15–23:40 CET (AC3 evidence):** M2–M11 repeated in full after the preparation steps M0 and M1, the developer communicating through a separate phone.

**Results (V3):** M0–M11 all PASS. Network off and confirmed (`ERR_INTERNET_DISCONNECTED` for `https://example.com`) before the servers started [D, S]; both servers started offline with the README commands, no installation command [D]; Key Flow 2 with the heading `Eksempelresultater (ikke generert nå)` [D, S]; four tabs (Flashkort 7, Quiz 6) and the real controls [D]; page links from Sammendrag (`PDF-side 2`, page 2 of 6) and Nøkkelbegreper (`PDF-side 3`, page 3 of 6), each in a new tab [D]; network evidence: main app tab 24 requests, 0 after the filter; PDF viewer tab 15 requests, 13 after the filter, all Chrome-internal PDF viewer and browser resources with status 200, no `http`/`https`/`ws`/`wss` request to another host, succeeded or failed [D, S]; Tilbake til start [D]; servers stopped and network restored [D]. **AC3: PASS.**

**Limits:** the 13 PDF-viewer entries were not itemised by scheme; their classification as browser-internal rests on the developer's report and the reviewed photographs. The Chrome version at run time was not reported (installed 159.0.8154.58 when recorded [A]); OS Windows 11 26H2, build 26300.10251 [A].

**SR5:** recorded in `docs/testing/test-notes.md` as a new section at the end ("Story 3.3: offline and keyless demo check (AC3), 11 December 2026"), 55 lines appended, none changed or removed [A]; no photographs, HAR files, key values or `.env` contents [A].

**Phase 4 records:** `sprint-status.yaml` Story 3.3 line `ready-for-dev` → `review`; this record; the session log. The spec's front matter stays `ready-for-dev` until G-CLOSE (as in Story 3.2). `issues.md` unchanged: line 122 (SR33) stays open until the post-merge closure (SR8).

**V4 [A]:** changed paths are `_bmad-output/implementation-artifacts/sprint-status.yaml` (the Story 3.3 line only), `backend/app/connectors/demo.py` (line 1 only), `docs/testing/test-notes.md` (appended section only); untracked this specification and the session log: five of the six allowlisted paths (`issues.md` unchanged). The 30 protected entries unchanged and unstaged; index empty; `samples/` and `frontend/__tests__/status-response.json` clean and unchanged from `7de9ef4`; `demo.py` working copy unchanged since the Checkpoint 438 cycle (`54f217cb…`), so the V1 results stand without a rerun. Frozen block re-verified: `a7b3d78cded0f6290b829d8ab110e2f8272b3993aed1c31aaad88559bf1d3021`.

**Delivery status:** V1, V2, V3 and V4 pass; AC1 and AC2 met locally and AC3 met; V5 (pull-request CI) and the remaining gates are pending. Story 3.3 is not done. **Next:** G-COMMIT, awaiting approval.

## Merge and CI record (Checkpoint 444, 2026-12-11)

Evidence tags: [A] observed by Claude Code through Git and the GitHub CLI; [D] developer-reported; [S] photographs reviewed outside the repository.

- **Commit (G-COMMIT, Checkpoint 441) [A]:** `c0ab21a895751f31928ea3c513083d8f15d4744d`, parent `6d3a034` (Story 3.2 closeout); five files, +363/−2.
- **Pull request (G-PR, Checkpoint 442) [A]:** [PR #67](https://github.com/IBE160-2026/G42-eide/pull/67) against `main` at `7de9ef4`; two commits, `6d3a034` and `c0ab21a`; eight files, +415/−7; pushed without force.
- **CI run 48892406492 [A]** (`pull_request`, head `c0ab21a`, both jobs green; V5, SR7):
  - **Backend (job 150362094338):** `ubuntu-26.04`, Python 3.13.7, pytest 9.1.1; 2,252 collected; 2,250 passed, 2 skipped; no failures or errors. Locally on Windows (Checkpoint 438): 2,248 passed and 4 symbolic-link skips.
  - **Frontend (job 150362094634):** 41 test files and 1,441 tests passed; the production build compiled successfully, TypeScript passed, 3 static pages generated.
- **Merge (G-MERGE, Checkpoint 443) [A]:** normal merge commit at 2026-12-11T22:53:42Z, pinned to the approved head; merge commit `77b459eeb3ac6387255a2d97be8aeb04eedb8bd7`, parents `7de9ef443c7590d4b4ef82bb9c2f65b208d35095` and `c0ab21a895751f31928ea3c513083d8f15d4744d`; merged tree `01cd0d7e228a173a036ceb49de081808e1434c11` identical to the head tree; local `main` fast-forwarded; the remote Story 3.3 branch kept.
- **Integrity after the merge [A]:** frozen block `a7b3d78c…` unchanged; `samples/` and `frontend/__tests__/status-response.json` identical to `7de9ef4` (fixture `c141b691…`, sample PDF `2e831fac…`); the 30 protected entries untouched.
- **Final acceptance:**
  - **AC1: PASS** — in-memory rendering deterministic and equal to the committed envelope, frontend contract test with runtime shape check passing, locally (Checkpoint 438) and in pull-request CI run 48892406492 (S1 satisfied).
  - **AC2: PASS** — no provider client or real runner in demo mode, no outbound network, sample PDF bytes identical to the demo pass (named tests, locally and in CI); the `backend/.env` premise confirmed by M0 [D].
  - **AC3: PASS** — the genuine network-off run of 11 December 2026 (M0–M11 all PASS; zero external requests in the main app tab and the PDF viewer tab) [D, S]. The 10 December run was made online and is not AC3 evidence. Accepted limits (Checkpoint 440): the 13 PDF-viewer entries were not itemised by scheme; the Chrome version at run time was not reported.
  - **EV:** green CI on PR #67 and the AC3 record in `docs/testing/test-notes.md`.
  - **V1–V5: PASS.** Gates G0, phases 1–4, G-COMMIT, G-PR, G-MERGE and G-CLOSE satisfied, each approved by the developer.
- **Closeout (G-CLOSE, Checkpoint 444):** this record and status `done`; `sprint-status.yaml` Story 3.3 `done`; `issues.md` line 122 (SR33) closed (SR8); session-log closeout. Committed on `story/3-4-final-automated-verification-and-test-traceability`, created from `77b459e` (the Story 3.2 precedent). Not repeated at closeout: tests and reviews (the merged tree equals the tested head).
- **Open follow-ups (`issues.md`, unchanged):** Console billing reconciliation (Story 3.5); key housekeeping (Story 3.5); R428-03; U-1 final re-check (Story 3.10); the open Story 2.11 findings; proxy isolation.
- **Status:** Story 3.3 `done` (`sprint-status.yaml`).
