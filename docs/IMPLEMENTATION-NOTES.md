# AI Study Buddy — implementation notes

These notes explain what was built, why, and at what cost in trade-offs and limitations. They are written for a reviewer who wants to understand the code, and for the developer explaining it (SM-2, NFR-12).

- The rules themselves are in the [architecture spine](../_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/ARCHITECTURE-SPINE.md) (AD-1 to AD-22).
- A plain-language tour is in [REVIEWER-EXPLAINER](../_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/REVIEWER-EXPLAINER.md).
- How to run the app is in the [README](../README.md) (in Norwegian).
- The verification evidence is in [`docs/testing/`](testing/).

These notes link to those documents rather than repeat them.

## Contents

1. [What was built](#what-was-built)
2. [Architecture and technology choices](#architecture-and-technology-choices)
3. [Frontend and backend responsibilities](#frontend-and-backend-responsibilities)
4. [The generation pipeline](#the-generation-pipeline)
5. [Source grounding and page references](#source-grounding-and-page-references)
6. [Error handling](#error-handling)
7. [Privacy and secrets](#privacy-and-secrets)
8. [Spending safeguards](#spending-safeguards)
9. [Accessibility](#accessibility)
10. [Testing and CI](#testing-and-ci)
11. [Design trade-offs](#design-trade-offs)
12. [Architecture decision traceability](#architecture-decision-traceability)
13. [Known limitations and unresolved findings](#known-limitations-and-unresolved-findings)

## What was built

AI Study Buddy turns one lecture document (PDF or TXT) into study material: Sammendrag (summary), Nøkkelbegreper (key concepts), Flashkort (flashcards) and Quiz. For PDF documents, every item cites the PDF pages it is based on; TXT documents have no pages, so their results carry no page references. The interface is in Norwegian Bokmål; results can be in Norwegian or English.

There are two modes, fixed when the backend starts:

- **Demo mode** (the default) needs no API key and makes no AI call. It shows results for the bundled sample lecture (`samples/innkjop-og-lager.pdf`). These results were recorded once from the app's own pipeline and reviewed by hand (`samples/PROVENANCE.md`).
- **Real mode** sends the user's own document to Anthropic's API (Claude Haiku 5.5) with the reviewer's own key. It is optional and costs money per generation.

The app runs locally only. Per the lecturer's clarification of 17 November 2026, local execution is sufficient and no deployment is required.

## Architecture and technology choices

| Part | Choice | Why |
|---|---|---|
| Backend | Python 3.13.7, FastAPI 0.162, Pydantic 2.14, pypdf 6.21, Uvicorn 0.54, the Anthropic SDK 2.3; managed with uv 0.8.15 and a lockfile | Python has mature PDF and AI libraries; Pydantic gives one typed source of truth for every contract (AD-12) |
| Frontend | Next.js 16.4.6 (App Router), React 19.3, TypeScript; Vitest and Testing Library | A standard, well-documented stack for an accessible single-page interface |
| Topology | backend on `127.0.0.1:8000`, frontend on `localhost:3000`, no proxy, no deployment | Binding to loopback keeps the backend off the network, which limits who can reach it and spend the credits behind the key (AD-3). It is not authentication: other programs or users on the same machine can still send requests to `127.0.0.1:8000` |
| AI provider | Anthropic, `claude-haiku-5-5`, effort `low`, a paid tier | The cheapest practical paid model; chosen over a free tier whose terms allow training on inputs (AD-5). Provider, model and limits are settings, not literals |

## Frontend and backend responsibilities

- **The backend is the single authority** (AD-2). It validates every file, extracts text, builds the prompt, calls the AI, validates the answer and decides every error.
- **The frontend is thin.** It renders, and pre-checks file type and size only for friendliness, using the limits it reads from `GET /api/status`. It never holds a key and never calls the AI provider.
- **All text is rendered as plain text** (AD-18): AI output, document text and backend messages. There is no `dangerouslySetInnerHTML` and no Markdown-to-HTML conversion, so markup in a document or an AI reply cannot run in the browser.
- **Contracts:** the Pydantic models in `backend/app/contracts/` define every request, reply and error. `frontend/lib/contracts.ts` mirrors them by hand with the same `snake_case` names (AD-12). Fixture tests catch drift between the two, using `samples/demo-response.json` (the exact `/api/demo` envelope, regenerated and asserted by a backend test).

## The generation pipeline

Every generation, demo or real, goes through one entry point, `run_pass` in `backend/app/pipeline/pass_runner.py` (AD-1). Each stage can stop the pass with an error code; nothing after it runs.

| Step | Module | What it does |
|---|---|---|
| Receive | `api/generate.py` | Streams the multipart body into memory with a byte limit; no temporary files. Rejects an oversize body early from its declared length |
| 1 Validate bytes | `pipeline/stage1_validate.py` | File type by content first: a PDF must start with `%PDF-`, and a TXT file must be readable UTF-8 text. Then the filename extension, and for PDFs the page limit (AD-14) |
| 2 Extract | `pipeline/stage2_extract.py` | pypdf, page by page. Each page with text becomes `<page number="N">…</page>`, where N is the 1-based PDF page; pages without text are listed as skipped (AD-8). Marker-like text inside a page is neutralised. The character limit |
| 3 Prompt | `pipeline/stage3_prompt.py` | Fixed instructions plus the document in delimiters, with fake delimiters neutralised. The course code is cleaned and capped; the output language and detail level come from closed lists (AD-17) |
| Cost gate | `pipeline/cost_gate.py` | Real mode only: the call cap first, then a free token count against the ceiling (AD-15) |
| 4 Connector | `connectors/demo.py`, `connectors/real.py` | One interface, `count_input_tokens` and `generate`; the mode is chosen at startup (AD-4). The real connector asks for structured JSON output matching the AD-9 schema, with `max_retries=0` |
| 5 Validate output | `pipeline/stage5_gates.py` | Three gates (AD-10), below |
| 6 Respond | `pipeline/pass_runner.py`, `api/` | The success envelope `{mode, results, skipped_pages}` (AD-11) |

**The three gates of stage 5:**

1. **Completeness:** the AI must have stopped normally. A truncated, refused or otherwise incomplete reply is rejected (`ai_output_invalid`).
2. **Shape:** the JSON must match the AD-9 contract, with no empty texts. If the AI answers `status: "insufficient_content"`, that honest "too little material" signal is passed on as its own error, instead of padded results.
3. **Rules:** at least 5 flashcards, quiz items and key concepts each. For PDFs, every cited page must be in the set of pages that had text. Unknown pages are removed, and an item left with no valid page rejects the whole reply. For TXT, there are no pages, so any cited page rejects the reply. Texts are never edited, and items are never dropped silently.

**One pass at a time** (AD-16): a single `PassGuard` (`pipeline/pass_guard.py`) holds a non-blocking lock shared by both routes, and the paid-call counter. A second request while one runs gets `generation_in_progress`, which protects against double clicks and parallel tabs.

## Source grounding and page references

Grounding is enforced in two places:

- the prompt tells the model to use only the document and to cite page markers;
- gate 3 checks every citation against the pages actually supplied.

This proves that a cited page **exists** in the document and had text. It does **not** prove that the page supports the item: that is semantic verification, which no automated check here does. Citation quality was rated by hand on the demo fixture and in the real-mode sessions; see [citation-quality.md](testing/citation-quality.md).

In the interface, each item shows `PDF-side N` links. In demo mode they open the bundled sample PDF at that page; in real mode they open the user's own file through a local object URL, which is never uploaded again. Pages skipped for having no text are announced to the user.

## Error handling

- **One error shape:** every non-2xx reply, including framework errors, unknown routes, oversize bodies and unhandled exceptions, has the body `{error_code, message, limit?, reference_id?}`, from a closed list of codes mapped to HTTP statuses (AD-11, `backend/app/contracts/errors.py`).
- **Who owns which text:** the frontend owns the Norwegian headline and action text per code (`frontend/lib/real-errors.ts`, `demo-errors.ts`). The backend's Norwegian `message` is shown as a secondary line.
- **No leaks:** provider errors are mapped to `ai_unavailable`, `ai_rate_limited` or `ai_credits_exhausted`, and are never passed through raw.
- **Logging:** with the logging set-up the app configures, started with the README command, each error reply writes one application log line, `stage=api code=<code> duration_ms=<n>`. This was verified in the Story 3.7 keyless run. If another set-up configures a root logging handler, records from pypdf or python-multipart could also reach it; that is an accepted limitation (`issues.md:90`). An `internal_error` also carries a `reference_id`, shown to the user and in the log, so a failure can be matched without logging content.

## Privacy and secrets

- **No persistence** (AD-7): uploads are held in memory for one request. No document or result is stored, and logs hold only stage, code, duration, token counts and references. In real mode the interface shows a notice that the text is sent to Anthropic, linking its retention policy. The README's privacy statement gives Anthropic's defaults **with their exceptions**.
- **Keys** (AD-6):
  - only the backend reads `ANTHROPIC_API_KEY`, from `backend/.env` (ignored by Git) or the environment;
  - no `NEXT_PUBLIC_*` variable holds a secret;
  - the key is never logged or returned;
  - in real mode, the backend refuses to start if SDK variables that would log requests or replace headers are set.
- **Public repository hygiene** (AD-19): no keys, `.env` files or non-public documents are committed. The sample lecture is the developer's own work.
- **Evidence:** Story 3.7 found:
  - no key pattern anywhere in the Git history or the built frontend;
  - in a keyless run with outbound traffic blocked: no content, key or library records in the logs, and no leftover files.

  See [test-notes.md](testing/test-notes.md), the Story 3.7 section.

## Spending safeguards

These are **spending safeguards, not a budget guarantee** (AD-15, AD-16):

- a per-process call cap (`AI_CALL_CAP`, default 20), checked first;
- a free token count against a 60,000-token input ceiling before any paid call;
- an output cap of 16,000 tokens;
- no automatic retry (`max_retries=0`);
- a per-network-operation timeout;
- one pass at a time.

A user-triggered retry can make a new paid call, and a failed call may still be billed. The outer limits are the Anthropic Console spend limit and prepaid credit with automatic top-up off.

**Evidence:**
- Story 3.7 verified the cap, the size refusals and the absence of AI calls, with the outbound connection blocked independently.
- The token-ceiling refusal and the empty-balance answer are covered by automated tests only.
- The real sessions' Console usage matched the calculated tokens exactly; see [cost-log.md](testing/cost-log.md).

## Accessibility

The interface is designed and tested against WCAG 2.2 AA as a **design and testing target, not a compliance claim**. The work includes:

- keyboard operation;
- focus management after state changes;
- one live status region;
- tabs with arrow-key navigation;
- `lang="en"` on English results;
- support for zoom and 320 CSS px width.

Story 3.6 combined several kinds of evidence:

- automated headless-browser checks;
- Lighthouse;
- the developer's manual checks;
- screen-reader evidence reused from earlier stories.

Real mode was verified against a simulated backend (a synthetic stub), not the AI provider.

The result:

- **B1 (every state, both modes): met.**
- **B2 (T-1 to T-3): partly met.** T-3 rests on earlier evidence, and the English-voice finding F1 is unresolved.

The accepted deviations (F36-01, F36-02 and the substitute evidence DV1–DV4) are recorded in the test notes. Findings that stay open are listed below. See [test-notes.md](testing/test-notes.md), the Story 3.6 section.

## Testing and CI

- **Backend** (`uv run pytest`): one test module per stage and route. Every error code is driven through fakes, there are full gate-chain tests, extraction tests for æ, ø and å, and tests that pin the README's real-mode and demo wording to the settings. Real mode is tested with fake transports only, so the suite makes no network call and needs no key.
- **Frontend** (`npm test`, Vitest with Testing Library): component and state tests for every screen and error state, focus, keyboard and accessible names, run against the committed fixtures.
- **CI** (`.github/workflows/ci.yml`): runs both suites and the production build on every pull request, with the pinned uv, Python and Node versions and no secrets. The last run, 48955352932, passed: backend 2,251 passed and 2 skipped (known Linux skips); frontend 1,441 tests; build succeeded. Lint (`npm run lint`) is run locally, not in CI.
- **Manual and paid evidence** is kept separate in [`docs/testing/`](testing/) and was never automated (AD-20):
  - the real-mode sessions and their costs;
  - the citation ratings;
  - the UI and accessibility checks.

## Design trade-offs

- **No OCR.** Scanned pages are skipped and reported. This keeps extraction simple, free and predictable, at the cost of image-only documents.
- **Strict PDF signature.** A file with bytes before `%PDF-` is rejected. This gives a simple, safe type check, but rejects some unusual, otherwise valid files.
- **Page-level citations, checked for existence only.** One PDF page is one citation unit, so citations are cheap to verify and easy to follow. Semantic support is judged by hand.
- **Rejecting rather than repairing.** A reply that fails any gate is rejected whole. Showing nothing is safer than showing partly unsupported material, but a retry costs a new call.
- **A per-process call cap instead of a budget.** It is simple and works offline, but resets on restart, which is why the Console limits remain the real boundary.
- **No persistence.** This is strong for privacy, but results are lost on reload.
- **A recorded demo fixture.** Examiners get real, reviewed output with no key or cost. It is fixed to one document.
- **A display-only quiz.** The quiz has a show-answer toggle only; scoring was deferred to keep the scope small (UX-DR-40).
- **No Next.js server proxy.** The browser calls the loopback backend directly, so there is one place for secrets and limits. The price is a strict CORS origin (`http://localhost:3000` only).
- **Hand-mirrored TypeScript types.** No code generator to maintain, at the cost of drift risk, which the shared fixtures reduce.

## Architecture decision traceability

| AD | Decision | Where | Evidence |
|---|---|---|---|
| AD-1 | One six-stage pipeline for every pass | `pipeline/pass_runner.py` | `test_pass_runner.py`; [test-notes](testing/test-notes.md) (Story 3.4 traceability) |
| AD-2 | Backend is the authority; thin frontend | `backend/app/`; `frontend/lib/file-check.ts` (pre-check only) | backend validation tests; frontend tests |
| AD-3 | Local-only topology | README commands; `config.py` `allowed_origin`; `package.json` `dev -H localhost` | `test_readme_real_mode.py::test_local_only_startup`; Story 2.11 RA11 |
| AD-4 | One connector interface; mode fixed at startup | `contracts/connector.py`, `connectors/` | `test_demo.py`, `test_real_connector.py` |
| AD-5 | Provider and model in configuration | `config.py` settings | `test_config.py` |
| AD-6 | API key handling | `config.py`, `connectors/real.py`, `.gitignore` | `test_config.py`; Story 3.7 history and build scan |
| AD-7 | Zero persistence; privacy disclosure | `api/generate.py`; `ExternalAiNotice.tsx`; README | `test_generate.py::test_ur14_no_temp_file`; Story 3.7 keyless run |
| AD-8 | Page markers, one page per citation | `pipeline/stage2_extract.py` | `test_stage2_extract.py` |
| AD-9 | AI output contract | `contracts/ai_output.py`; the real connector's JSON schema | `test_connector_contracts.py`, `test_real_connector.py` |
| AD-10 | Three validation gates | `pipeline/stage5_gates.py` | `test_stage5_gates.py`; gate-chain tests in `test_pass_runner.py` |
| AD-11 | Closed error list and HTTP mapping | `contracts/errors.py`, `api/errors.py` | `test_errors.py`; frontend error-state tests |
| AD-12 | Pydantic as contract source of truth | `contracts/`; `frontend/lib/contracts.ts`; `samples/demo-response.json` | fixture tests in both suites |
| AD-13 | Demo mode | `api/demo.py`, `connectors/demo.py`, `samples/` | `test_demo.py`; [PROVENANCE](../samples/PROVENANCE.md); Story 3.3 offline check |
| AD-14 | Input limits in a fixed order (provisional values) | `api/generate.py`, stages 1–2, `cost_gate.py` | `test_generate.py`, `test_stage1_validate.py`, `test_stage2_extract.py`, `test_cost_gate.py`; Story 3.7 keyless run |
| AD-15 | Paid-call cost controls | `pipeline/cost_gate.py`, `connectors/real.py` | `test_cost_gate.py`; [cost-log](testing/cost-log.md) |
| AD-16 | One pass at a time, one owner | `pipeline/pass_guard.py` | `test_cost_gate.py` (lock and counter, cg19–cg20); `test_pass_runner.py` |
| AD-17 | Inputs and language enter the prompt safely | `pipeline/stage3_prompt.py`, `contracts/inputs.py` | `test_stage3_prompt.py` |
| AD-18 | Plain-text rendering | `frontend/components/` | frontend tests; Story 3.4 traceability |
| AD-19 | Public repository hygiene | `.gitignore`; `samples/PROVENANCE.md` | Story 3.7 history scan |
| AD-20 | Testing layers | `backend/tests/`, `frontend/__tests__/`; `docs/testing/` | [test-notes](testing/test-notes.md) |
| AD-21 | Git workflow, CI, process evidence | `.github/workflows/ci.yml`; one PR per story | the PR history and CI runs |
| AD-22 | A reviewer can run it from the README | [README](../README.md) | README tests; the Story 3.8 fresh-clone walkthrough |

## Known limitations and unresolved findings

**By design** (also listed in the README):
- no OCR;
- tables and figures may be unreadable;
- the strict PDF signature;
- page-marker validation is not semantic verification;
- one file at a time;
- the quiz is display-only;
- results are not saved.

**Open findings**, tracked in the developer's [issue list](../.logs/amma-kwaasi-eide/issues.md):

- **Provisional limits** (10 MB, 80 pages, 200,000 characters, 60,000 input tokens, 20 calls) were not revised. The real sessions stayed well inside them (`issues.md:5`).
- **FastAPI's default documentation routes** (`/docs`, `/redoc`, `/openapi.json`) are still enabled. They return non-envelope content, contrary to AD-11; they are reachable on loopback only (`issues.md:68`).
- **Double click on Generer:** the button bar changes size at the first click, so the second click can land beside the button and move focus. Only one request is sent (`issues.md:109`).
- **English voice in Narrator** (F1): Narrator read English results in the Norwegian voice although they are marked `lang="en"`. Unresolved (`issues.md:115`).
- **Cross-language page references:** no automated test compares page references across source documents in different languages (`issues.md:124`).
- **Terminology with an English source:** English terms were not kept consistently across sections in one run (`issues.md:127`).

**Accepted verification limits:**
- Story 3.7:
  - the token-ceiling refusal and the empty-balance answer were not observed live;
  - the logging limit applies to non-README logging set-ups;
  - no Python dependency audit was performed;
  - billing was reconciled only to the Console's displayed precision.
- Story 3.6: Firefox, NVDA and macOS browsers were not tested, and real mode was simulated for the UI checks.
