---
title: 'Story 3.8: Final README and implementation explanation'
type: 'documentation'
created: '2026-12-12'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/ARCHITECTURE-SPINE.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/REVIEWER-EXPLAINER.md'
  - '{project-root}/README.md'
---

<!-- Frozen at Checkpoint 484 (G0). The frozen block runs from "## Intent" up to, not including, the line "<!-- End of the proposed frozen block. -->"; SHA-256 085d5552130b61dfb4b2a9fbc33bace8c548d1be32e3efc5e80f8de4d6fed4be (LF-normalised lines joined with LF). Records go after the end marker. -->

> **Status:** revision 1 (Checkpoint 483, 2026-12-12); approved and frozen at G0, Checkpoint 484. Decisions D1–D6 as recorded below. Base: branch `story/3-8-final-readme-and-implementation-explanation` at `acae089` (the Story 3.7 closeout, documentation only, not pushed) on `main` `a2e4ec4`.

## Intent

**Problem:** an examiner must be able to run, understand and judge the project from its documentation alone (NFR-12, AR-23, AD-22, the lecturer criterion "README og kjørbarhet"). The lecturer's clarification of 17 November 2026 [D, developer-reported] says local execution is enough, internet deployment is not required, and the README must explain how to run the app and which API keys are needed.

**Approach:**
- Keep the existing README, which already meets most of AR-23 (see the gap table), and add only what is missing.
- Write the new `docs/IMPLEMENTATION-NOTES.md` as the detailed technical explanation.
- Verify every command against the repository and, with approval, through one fresh-clone demo walkthrough by Claude Code.
- No application change, test change, dependency change, key or paid call.

## Acceptance criteria (authoritative: `epics.md` Story 3.8)

- **E1 (README, AR-23):** the README contains all of the following:
  - the no-key demo quickstart and the optional real-mode setup;
  - the privacy statement: Anthropic's default 30-day deletion and no-training default **with exceptions**, the policy page and the check date;
  - the cost controls described as spending safeguards, including that a user-triggered retry may make a new paid call;
  - the known limitations: no OCR; tables and figures may be unreadable; the strict PDF signature rule; page-marker validation is not semantic verification; one file at a time; the Quiz is display-only.
- **E2 (C-2):** the README says that the demo results come from a real AI run.
- **E3:** a new `docs/IMPLEMENTATION-NOTES.md` explains the main implementation decisions and how they follow AD-1 to AD-22, linking to the architecture spine and REVIEWER-EXPLAINER, so that the developer can explain them (SM-2, NFR-12).
- **E4:** the architecture spine and REVIEWER-EXPLAINER are **not** changed.
- **EV:** the README and `docs/IMPLEMENTATION-NOTES.md`, reviewed by the developer.

## Facts verified at Checkpoint 483 [A]

- **README coverage today:**
  - the demo quickstart and the real-mode setup;
  - the privacy statement with both policy links, "med unntak" and the check date (2 December 2026);
  - the cost controls ("ikke en budsjettgaranti") and the retry cost;
  - C-2 (the Demoresultater section, recorded 2026-12-08);
  - the tool versions;
  - the test commands;
  - four limitations.
- **README pinned by tests** (`backend/tests/test_readme_real_mode.py`, `backend/tests/test_demo.py::test_readme`), which constrain the edit:
  - the `### Demoresultater` section must stay exactly the four template paragraphs, up to the next `### ` heading;
  - the phrases "faktisk KI-kjøring", "ekte KI-kjøring", "ekte KI-utdata" and "godkjent kjøring" may appear **only** in that section;
  - named sentences on mode, key, `--reload`, cost controls, retries, privacy, limits and the Uvicorn command must stay. The tests compare text with emphasis and code markers removed and whitespace collapsed;
  - `frontend/package.json` `dev` = `next dev -H localhost`.
- **Commands and configuration:**
  - backend: `uv sync`, then `uv run uvicorn app.main:app --host 127.0.0.1 --port 8000`;
  - frontend: `npm install`, then `npm run dev` (localhost:3000), with `lint` = `eslint`, `build` = `next build`, `test` = `vitest run`;
  - **no backend linter** is configured (pyproject has no ruff or mypy);
  - `npm start` (`next start`) binds every interface, so it is not suitable for this README (AD-3);
  - CI pins uv 0.8.15, Python 3.13.7 and Node 22.19.0, and runs `uv sync --locked`, `uv run pytest`, `npm ci`, `npm test` and `npm run build`; it does not lint.
- **Environment:**
  - `backend/.env.example`: `AI_MODE=demo`, `ANTHROPIC_API_KEY=` (blank). Without a `.env`, the backend starts in demo mode (default `AI_MODE=demo`).
  - `frontend/.env.example`: `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000`, `NEXT_TELEMETRY_DISABLED=1`. A missing value falls back to `http://127.0.0.1:8000` (`frontend/lib/status.ts`).
  - The backend's `ALLOWED_ORIGIN` defaults to exactly `http://localhost:3000`, so the frontend on another port or at `127.0.0.1:3000` is refused by CORS.
  - pydantic-settings 2.16.2: environment variables take precedence over `backend/.env`. This is relevant to `issues.md:128`, but its cause stays unconfirmed.
- **Startup refusals** (fixed Norwegian messages, `backend/app/config.py`):
  - real mode without a key;
  - an invalid `AI_MODE`;
  - an invalid setting, including a set `ANTHROPIC_LOG` or `ANTHROPIC_CUSTOM_HEADERS` in real mode.
- **Provider answers** (`backend/app/connectors/real.py`):
  - a rejected key (401) or any other provider 400, including an organization-scoped key without the `anthropic-workspace-id` header (`issues.md:118`), gives `ai_unavailable` → "KI-tjenesten svarte ikke" at the free count;
  - a spend limit, a billing error or a low balance gives `ai_credits_exhausted` → "KI-kreditten er brukt opp";
  - the call cap gives "Grensen for KI-kall er nådd";
  - a lost connection to the server gives "Mistet kontakten med serveren".
- **Repository:** public, `https://github.com/IBE160-2026/G42-eide.git`.
- **No `docs/IMPLEMENTATION-NOTES.md`** exists yet; `docs/` holds `testing/` only.

## README gap table

| Item | Today | Change |
|---|---|---|
| Purpose, members | present | keep; add one short line on what an examiner can do in about 5 minutes |
| Clone | missing | add `git clone https://github.com/IBE160-2026/G42-eide.git` and `cd G42-eide` |
| Prerequisites | present | keep; state that `uv` installs Python 3.13.7 |
| Backend and frontend start, URLs | present | keep the pinned command; add the startup order (backend first), checking `http://127.0.0.1:8000/api/status` (`"mode": "demo"`), and stopping with Ctrl+C in each terminal |
| Demo | present | keep; state no key, no credit purchase and no internet needed after installation |
| Demoresultater (C-2) | present, pinned | **unchanged, byte-identical** |
| Real mode | present | add: a **workspace-scoped** key (dedicated workspace; an organization-scoped key is refused, `issues.md:118`); Console spend limit and prepaid credit with automatic top-up off before the first call |
| Cost controls, retries, privacy | present, pinned | unchanged. The privacy check date per D3 |
| Tests | partial | add `npm run lint` and `npm run build`; state that the backend has no linter; mention CI |
| Troubleshooting | missing | new short section (below) |
| Limitations | 4 of 6 AR-23 items | add: page-marker validation is not semantic verification; one file at a time; the Quiz is display-only. Link to the notes for unresolved findings |
| Further reading | missing | links to `docs/IMPLEMENTATION-NOTES.md`, the architecture spine, REVIEWER-EXPLAINER, `docs/testing/` |
| Navigation | none | a short table of contents |

**Troubleshooting entries (verified against code):**
- port 3000 or 8000 in use (both ports are fixed; CORS accepts only `http://localhost:3000`);
- the page opened at `127.0.0.1:3000`;
- "Mistet kontakten med serveren";
- `uv` or the Node version missing;
- the backend refuses to start (the three messages);
- `/api/status` shows `demo` although `.env` says `real`. Check that the file is `backend/.env`, that no `AI_MODE` is set in the terminal (terminal variables take precedence), and restart (`issues.md:128`; the cause is not claimed);
- "KI-tjenesten svarte ikke" in real mode: a wrong key, an organization-scoped key, or the provider unavailable;
- "KI-kreditten er brukt opp" (the Console limit or balance);
- "Grensen for KI-kall er nådd" (restart the backend).

## `docs/IMPLEMENTATION-NOTES.md` outline (English, about 200–280 lines)

1. **Purpose and reading guide:** for whom, how it relates to the spine (rules) and REVIEWER-EXPLAINER (plain explanation).
2. **Architecture and technology choices:** FastAPI backend and Next.js frontend, local-only (AD-2, AD-3); the stack versions; why Claude Haiku 5.5 on a paid tier (AD-5).
3. **Frontend and backend responsibilities:** a thin frontend with plain-text rendering (AD-2, AD-18); the contracts mirrored from Pydantic (AD-12).
4. **The pipeline:** `run_pass`, its six stages and the cost gate (AD-1).
   - PDF and TXT processing: byte checks, pypdf, page markers, skipped pages (AD-8, AD-14).
   - Prompt safety (AD-17).
   - Connector and modes (AD-4, AD-13).
   - Output contract and the three validation gates (AD-9, AD-10).
5. **Source grounding and page references:** what is verified (a page exists in the supplied set) and what is not (semantic correctness).
6. **Errors:** the closed list and HTTP mapping (AD-11).
7. **Privacy and secrets:** AD-6, AD-7, AD-19, with Story 3.7 evidence.
8. **Spending safeguards:** AD-15, AD-16, with Story 3.7 evidence; not a budget guarantee.
9. **Accessibility:** WCAG 2.2 AA as a design and testing target, **not a compliance claim**; Story 3.6 evidence.
10. **Testing and CI:** AD-20, AD-21; the counts from CI run 48955352932; links to `docs/testing/`.
11. **Design trade-offs:** for example, no OCR, a strict PDF signature, a per-process call cap instead of a budget, no persistence, a display-only quiz, a hand-recorded demo fixture, and no Next.js proxy.
12. **AD traceability table:** AD-1 to AD-22, one row each: the decision, where it lives in the code, and its evidence.
13. **Known limitations and unresolved findings:**
    - the AR-23 list;
    - provisional limits (`issues.md:5`);
    - the English Narrator voice F1 (`:115`);
    - terminology with an English source (`:127`);
    - double click (`:109`);
    - the FastAPI documentation routes (`:68`);
    - cross-language page references untested (`:124`);
    - the Story 3.7 D3 limitations.

## Proposed decisions

- **D1, README approach:** targeted additions in Norwegian Bokmål (the existing README language), with technical terms, commands and identifiers untranslated. All test-pinned text stays, the Demoresultater section stays byte-identical, and the README stays at about 150–180 lines. Recommended over a full rewrite, which would re-risk pinned and already-verified wording.
- **D2, notes language:** `docs/IMPLEMENTATION-NOTES.md` in **English**, the project rule for technical documentation and the language of the spine and REVIEWER-EXPLAINER. The alternative is Norwegian.
- **D3, privacy check date:** either
  - **(a)** Claude Code reads the two cited public Anthropic privacy pages (read-only; nothing is sent but the page request). If they still support the README statement, it updates "sjekket 2. desember 2026" to the new date; if not, it stops and reports; or
  - **(b)** keep the 2 December date.

  Recommendation: (a), because the check date is part of AR-23 and the submission is on 15 December.
- **D4, fresh-clone walkthrough** (Claude Code, demo mode, about 10 minutes). A fresh clone into a scratch folder, following the README exactly:
  - `uv sync`, then the Uvicorn command;
  - `cp .env.example .env.local`, `npm install` and `npm run dev`;
  - check `/api/status` = demo, `POST /api/demo` 200, `GET /api/demo/sample.pdf` 200 and the page loading on `localhost:3000`;
  - run `npm run lint`, `npm run build` and the two test commands;
  - stop the servers and delete the clone.

  No key and no `.env` from the working copy. Package downloads from the public registries are the only network use. This proves the README commands, not just their presence.
- **D5, issue dispositions:**
  - close `:118`, once the README states the workspace-scoped key;
  - close `:128` as documented in troubleshooting, with the cause unconfirmed;
  - reference, but do not close, `:5`, `:68`, `:109`, `:115`, `:124` and `:127` (listed as limitations or findings in the notes);
  - leave `:9`, `:19`, `:20` and `:88` for Stories 3.9 and 3.10;
  - no other issue is touched.
- **D6, developer review (EV):** you read the README and the notes once, at G-REV, and either accept them or list changes. One correction round at most; no independent review cycle.

## Requirements

| ID | Requirement |
|---|---|
| SR1 | No application, test, CI, dependency, spine or REVIEWER-EXPLAINER change; no key, `.env` read or paid call |
| SR2 | Every command, URL, setting, message and number in the README and notes is verified against the repository; Norwegian UI texts quoted character for character |
| SR3 | The pinned README tests pass: `uv run pytest tests/test_readme_real_mode.py tests/test_demo.py -k readme` and then the full backend suite |
| SR4 | No unsupported claims: no WCAG compliance, complete security, zero cost or budget guarantee; unresolved findings stay unresolved |
| SR5 | No credential, email, personal path or document content in the documents |
| SR6 | Every link in the README and notes resolves (relative paths checked by script; external links only those already cited) |

## Allowlist

| Path | Change |
|---|---|
| `README.md` | per D1 and the gap table |
| `docs/IMPLEMENTATION-NOTES.md` | new |
| this specification | records after the frozen block; status |
| `_bmad-output/implementation-artifacts/sprint-status.yaml` | the Story 3.8 line only |
| `.logs/amma-kwaasi-eide/issues.md` | D5 dispositions |
| `.logs/amma-kwaasi-eide/943-…-story-3-8-final-readme-and-implementation-explanation.md` | the session log |

Excluded: application code, tests, `package.json`, the lockfiles, `.env*`, the architecture spine, REVIEWER-EXPLAINER, the PRD, the UX documents, `docs/testing/*`, CI, the 30 protected entries.

## Verification

| ID | Pass |
|---|---|
| V1 | every E1 element is present (a checklist with quoted lines); E2 is unchanged |
| V2 | E3: the notes cover outline items 1–13, with an AD-1 to AD-22 row each and working links to the spine and REVIEWER-EXPLAINER |
| V3 | E4: `git diff` is empty for the spine and REVIEWER-EXPLAINER |
| V4 | SR3 tests pass, and the full backend suite passes |
| V5 | SR2 and SR6: a command, link and quoted-text check; with D4, the fresh-clone walkthrough passes |
| V6 | D6: the developer's review recorded |
| V7 | only allowlisted paths changed; SR5 |
| V8 | pull-request CI green |

## Gates

1. **G0:** approval of this specification and D1–D6; freeze; sprint line `ready-for-dev`.
2. **G-DRAFT:** Claude Code writes both documents; D3 and D4; V1–V5 and V7.
3. **G-REV:** the developer's review (D6); at most one correction round.
4. **Records → G-COMMIT → G-PR (CI) → G-MERGE → G-CLOSE.**

## Out of scope

- Application, test or configuration changes.
- New features.
- Deployment.
- Edits to the planning documents.
- The evidence index and the reflection report (Story 3.9).
- The final submission checks, CI on `main` and the tool-folder decision (Story 3.10).

<!-- End of the proposed frozen block. -->

## Freeze record and decisions (Checkpoint 484) [D]

- **Approved:**
  - D1: targeted Norwegian README additions; pinned text kept; Demoresultater byte-identical; the keyless demo as the primary examiner route.
  - D2: `docs/IMPLEMENTATION-NOTES.md` in English.
  - D3 (a): verify the two Anthropic privacy sources; update the check date only if they support the existing wording; flag any material discrepancy rather than change pinned text.
  - D4: one fresh-clone walkthrough containing the exact proposed documents with the approved code, recording how they were included.
  - D5: close `:118` and `:128` (the cause of `:128` stays unconfirmed); the six referenced findings stay open.
  - D6: one developer review, at most one correction round.
- **Explicit in the checkpoint:**
  - the README explains workspace-scoped keys and the precedence of terminal environment variables;
  - only loopback startup commands;
  - no commit or push before G-REV.
- **Frozen block:** SHA-256 `085d5552130b61dfb4b2a9fbc33bace8c548d1be32e3efc5e80f8de4d6fed4be`; `review_loop_iteration` 0; no review cycle.
- **Sprint status:** `3-8-final-readme-and-implementation-explanation: backlog` → `in-progress` (G0 and G-DRAFT in the same checkpoint).

## G-DRAFT record (Checkpoint 484) [A]

### Documents

- **`README.md`** (162 lines, Norwegian Bokmål).
  - Built by a script from the original README: every kept paragraph is copied verbatim from it, and the `### Demoresultater` section is asserted byte-identical (LF-normalised). The four real-run phrases appear only inside that section.
  - **Added:**
    - table of contents;
    - examiner route (keyless demo, no account, no credit purchase, no `backend/.env`);
    - Git prerequisite and `git clone`;
    - `/api/status` check; loopback note; why not to use `npm start`;
    - where the sample lecture is;
    - «Stoppe appen» (Ctrl+C);
    - «Om nøkkelen» (workspace-scoped key, Console limit and automatic top-up off);
    - «Terminalvariabler går foran `backend/.env`»;
    - `npm run lint` and `npm run build`, and that the backend has no lint command;
    - «Feilsøking» (9 entries, the UI texts quoted from the code);
    - the three missing AR-23 limitations;
    - «Mer dokumentasjon».
  - **Changed:** only the privacy check date (D3) and the «Tester» heading («Tester, lint og bygg»).
  - **Tests:** `test_readme_real_mode.py` and `test_demo.py::test_readme` pass (7 tests).
- **`docs/IMPLEMENTATION-NOTES.md`** (new, English). Outline items 1–13, with an AD-1 to AD-22 traceability table. The cited modules, settings and test files were checked against the code.
- **Links:** 42 relative links and anchors in both documents resolve (script check). The external links are only the three already in the README.
- **Unchanged:** the spine, REVIEWER-EXPLAINER and every other planning document (empty diff).

### D3: privacy sources (checked 2026-12-12)

- **Retention page:** `privacy.claude.com/en/articles/7996866-…`, "How long do you store my organization's data?", dated July 1, 2026.
  - Supports the 30-day default deletion of inputs and outputs.
  - Supports up to 2 years for inputs and outputs flagged under the Usage Policy, retention when required by law, and when otherwise agreed (for example zero data retention).
- **Training page:** `privacy.claude.com/en/articles/7996868-…`, "Is my data used for model training?", dated August 18, 2026.
  - No training on commercial-product (including API) inputs and outputs by default.
  - Training if the customer reports feedback or otherwise allows it.
- **Covered Models article** (linked from the retention page): it names only the Fable and Mythos models and says that all other models stay under the current terms. Claude Haiku 5.5 is not affected.
- **Result:** the README wording is supported. It says "blant annet" (among other things), so it does not claim to list every exception. The check date was changed to **12. desember 2026**; no other privacy text was changed.
- **Not material, not added:** trust-and-safety classification scores kept up to 7 years; feedback conversations up to 5 years; possible anonymised retention for research. The developer can decide at G-REV whether to name any of these.

### D4: fresh-clone walkthrough (29 of 29 checks passed)

- **How the documents were included:**
  - `git clone https://github.com/IBE160-2026/G42-eide.git` into a scratch folder gave `main` at the approved merge `a2e4ec4`;
  - the two proposed documents were copied over it, byte-identical to the working copy by SHA-256 (README `ef3dc91f905e…`, notes `65a6b5dc4d61…`);
  - `git status` in the clone showed only `M README.md` and `?? docs/IMPLEMENTATION-NOTES.md`.

  The approved code is therefore `main` unchanged; Story 3.8 changes no code.
- **Environment:** no `.env` files; inherited `ANTHROPIC_*`, `AI_*`, `NEXT_PUBLIC_*` and `PYTHON*` variables removed.
- **Installation:**
  - `uv sync` succeeded;
  - `cp .env.example .env.local` (as a file copy);
  - `npm install` added 423 packages and found 0 vulnerabilities, and left `package-lock.json` unchanged.
- **Running:**
  - `/api/status` returned `"mode":"demo"`;
  - CORS allows `http://localhost:3000` and refuses `http://127.0.0.1:3000`, which confirms the troubleshooting entry;
  - `POST /api/demo` 200 (7 flashcards, 6 quiz items, 6 key concepts);
  - `GET /api/demo/sample.pdf` 200, byte-identical to `samples/innkjop-og-lager.pdf`;
  - listeners `127.0.0.1:8000` and `[::1]:3000` only.
- **Browser (headless Chrome):**
  - **Vis eksempel**, four tabs, 20 `PDF-side` links to `http://127.0.0.1:8000/api/demo/sample.pdf#page=N`, and **Tilbake til start** all work;
  - no request left loopback.
- **Stop:** both servers stopped (process-tree stop, the equivalent of Ctrl+C); both ports free; no `stage=ai` line in the backend log.
- **Commands:**
  - `uv run pytest`: 2,249 passed, 4 skipped. These are the local Windows counts; CI on Linux gives 2,251 passed and 2 skipped;
  - `npm test`: 1,441 passed;
  - `npm run lint`: passed;
  - `npm run build`: compiled successfully.
- **Cleanup:** the script's own final cleanup failed because it still held its two log files open (a harness fault, after every check had run). The scratch folder was then deleted manually and the ports confirmed free.
- **No key, no `.env` read, no provider request.** Network use: the Git clone and the package registries only.

### D5: issue dispositions

- `issues.md:118` closed: documented in the README; no code support.
- `issues.md:128` closed: documented in the README; **cause unconfirmed**.
- `:5`, `:68`, `:109`, `:115`, `:124` and `:127` are referenced in the notes and stay open.

### Status

- V1–V5 and V7 are met.
- V6 waits for the developer's review (G-REV); V8 for CI.

## G-REV record (developer document review, Checkpoint 485) [D]

- **Review:** the developer read `README.md` and `docs/IMPLEMENTATION-NOTES.md` in full and accepted both, subject to one focused correction round. No further review round is required once the corrections are applied as instructed.
- **Corrections applied [A]:**
  1. **README, «KI-tjenesten svarte ikke»:** now separates a key rejected at the free token count (usually before any paid call) from a failure during the generation itself, after the count, which may still be billed: check spending in the Console before trying again.
  2. **README, «Grensen for KI-kall er nådd»:** check spending in the Console before restarting the backend, because a restart resets the per-process call counter.
  3. **Notes, introduction:** page references are qualified to PDF documents; TXT results carry no page references.
  4. **Notes, topology:** the absolute claim is replaced. Loopback binding limits network exposure but is not authentication against other programs or users on the same machine.
  5. **Notes, logging:** "one application log line" is qualified to the logging set-up the app configures with the README command (verified in Story 3.7), with the accepted `issues.md:90` limitation for other set-ups.
  6. **Notes, accessibility:** the Story 3.6 evidence is spelled out: automated headless-browser checks, Lighthouse, manual checks, reused screen-reader evidence, and real mode verified against a simulated backend. B1 met; B2 partly met; F1 unresolved; the accepted deviations F36-01, F36-02 and DV1–DV4 are referenced.
- **Privacy decision:** the existing README privacy wording and the check date 12 December 2026 are kept. The three extra retention details are **not** added.
- **Checks after the corrections:**
  - the README tests pass (`test_readme_real_mode.py`, `test_demo.py::test_readme`: 7 passed);
  - the Demoresultater section is byte-identical to the original, and the real-run phrases appear only inside it;
  - 42 relative links and anchors resolve;
  - the spine and REVIEWER-EXPLAINER are unchanged;
  - the frozen hash is unchanged.
- **Reused evidence:** the D4 fresh-clone walkthrough (29 of 29) ran on the pre-correction documents (README `ef3dc91f905e…`, notes `65a6b5dc4d61…`). The developer decided it is reused for these wording-only corrections and not repeated. Final documents: README `4d9201d07d23…`, notes `4a88eaf763bf…`.
- **Verification status:** V1–V7 met; V8 (pull-request CI) pending.
- **Status:** `review`; sprint line `in-progress` → `review`. `review_loop_iteration` 0 (no independent review cycle).

## G-CLOSE record (Checkpoint 487)

- **Pull request:** PR #72, head `5c67530c22195f77535588a8505bac9010cd1098` (commits `acae089`, the Story 3.7 closeout, and `5c67530`).
- **CI (V8): met.** Run 48976042636 passed [A].
  - Backend job 150637618264: 2,251 passed, 2 skipped (the known Linux skips).
  - Frontend job 150637618485: `npm ci` found 0 vulnerabilities; 1,441 tests passed; the production build succeeded.
- **Merge:** normal merge commit `21af9f943cb4d34c988674d05edc9c6f88f470c0` at 2026-12-12T12:52:57Z, pinned to the head; parents `a2e4ec4` and `5c67530`.
  - The merged tree `1b86ec81…` equals the head tree.
  - Local `main` = `origin/main`; the Story 3.8 branch is kept.
- **Final status, unchanged from G-REV:**
  - E1–E4 met.
  - The developer review was accepted, with the six corrections applied.
  - The privacy wording and the check date 12 December 2026 are kept.
  - The fresh-clone walkthrough evidence (29 of 29) was on the pre-correction documents and is reused by the developer's decision.
  - `issues.md:118` and `:128` are closed; the cause of `:128` stays unconfirmed.
  - The six referenced findings stay open.
- **Status:** `done` (spec and sprint line).
