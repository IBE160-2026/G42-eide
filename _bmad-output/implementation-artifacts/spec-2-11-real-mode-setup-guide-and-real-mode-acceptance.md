---
title: 'Story 2.11: Real-mode setup guide and real-mode acceptance'
type: 'feature'
created: '2026-12-02'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/ARCHITECTURE-SPINE.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/EXPERIENCE.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/DESIGN.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-2-cost-gate.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-3-real-anthropic-connector.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-6-generate-and-see-my-results.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-9-service-limit-and-connection-problems.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-10-start-over-and-protection-against-leaving.md'
  - '{project-root}/docs/testing/test-notes.md'
  - '{project-root}/.logs/amma-kwaasi-eide/issues.md'
---

<!-- Frozen at Checkpoint 367. The acceptance block runs from "## Intent" through the last RA row. -->

> **Status:** approved and frozen at Checkpoint 367 (2026-12-02), with the approved qualifications of Q2, Q3, Q7 and Q9 worked in (see Review log). Base: `main` at `618bdc7` (Story 2.10 merged). Merged into `main` as `4c2f475` via PR #64 (2026-12-05); `status` is `done` since the closeout carried on Story 3.1's branch.

## Intent

**Problem:** real mode works end to end on synthetic replies, but nothing proves it with the real service, the README has no real-mode section (it still says that uploads "come in later stories"), and Epic 2 carries open spending, browser and accessibility obligations that must be settled before the epic can close.

**Approach:** write the README's real-mode section (Norwegian, AR-8, AR-16, AR-23, G-5); close the Story 2.10 `preventDefault()` test-evidence gap with a meaningful test; bind the development server to loopback; verify the delivered upload route and the hard-stop path against the real backend with a zero call cap (no provider request possible); run the milestone's manual UI, T-1 to T-3 and cross-browser checks; and, with separate explicit approval, one bounded real-AI session of exactly three paid calls with a citation-quality table, a cost log and Console reconciliation. Every finding is fixed or recorded as unresolved. No runtime change to the backend, the request path or the spending safeguards.

**Out of scope:** deduplication of the browser's POST replay or of a user-triggered retry (a contract change; accepted risk, D3); a client timeout; any change to the prompt (D-11) or the limits (D-12) without separate approval; the final demo fixture and its recording (Stories 3.1, 3.2); the full Norwegian-quality check (3.5); the Epic 3 accessibility milestone (3.6); CI on pushes to `main` (C2, before 3.10); edits to PRD, architecture, DESIGN.md or EXPERIENCE.md (D8); any dependency change.

## Verified facts

1. **Settings** (`backend/app/config.py`): `ai_model` `claude-haiku-5-5`, `ai_effort` `low`, `ai_max_tokens` 16,000, `ai_timeout_seconds` 90 and `ai_count_timeout_seconds` 20 (per network operation), `ai_call_cap` 20 (0 refuses every paid call), `ai_token_margin` 1,000, `max_input_tokens` 60,000, `max_upload_bytes` 10,485,760, `max_pdf_pages` 80, `max_text_chars` 200,000. Values come from the environment and `backend/.env`, resolved from the code's own location.
2. **Cost gate** (`pipeline/cost_gate.py`, Story 2.2): the call cap is checked first; once reached, nothing is sent, not even the token count. Then one token count plus the margin against the ceiling. `run_pass` counts the paid call before generating, so a failed or timed-out call counts. The counter lives in the process; a restart resets it. Zero automatic retries (AR-16).
3. **Requests per pass:** one application-initiated POST from the browser starts at most one backend pass; one pass makes at most two provider requests: one token count (free) and one generation (paid). The browser itself may resend a POST (spec 2.6 D9); request-count tests do not prove exactly-once execution in the backend.
3a. **Retries and the cap** (Checkpoint 367, read in the installed packages `anthropic` 2.3.0, `httpx2` and `httpcore2` 2.16.0): the client is built with `max_retries=0`, `follow_redirects=False` and `trust_env=False`; the SDK's request loop runs `max_retries + 1` attempts, so one; `httpcore2` re-dispatches only on `ConnectionNotAvailable`, which is raised before any byte of the request is sent. `run_pass` counts the paid call before `generate`. So within **one backend process** at most `AI_CALL_CAP` generation requests leave the backend. The counter is in memory: a restart, or a second backend process, starts at 0 again. A request that fails or times out on our side may still be billed. Only the Console's workspace and organization limits and the prepaid balance bound spending across restarts.
4. **Pricing** (read 2026-12-02; the pages show no date): `https://platform.claude.com/docs/en/about-claude/pricing.md`: Claude Haiku 5.5, prompts up to 100,000 tokens, USD 0.10 per million input tokens and USD 0.50 per million output tokens (above 100,000: 0.50 and 2.50, not reachable with the 60,000 ceiling); global routing, the default, has standard prices (US-only `inference_geo`, not used, costs 1.1x); no minimum charge per request; credits are bought in at least USD 5. The page does not say how thinking or structured outputs are billed; `max_tokens` bounds every generated token, so the maximum below bills all 16,000 as output. `https://platform.claude.com/docs/en/about-claude/models/overview.md`: the API ID is `claude-haiku-5-5` (a pinned snapshot). `https://platform.claude.com/docs/en/build-with-claude/token-counting.md`: **token counting is free** but rate-limited; its count is an estimate; system-added tokens are not billed.
5. **First real call** (Story 2.3, 2026-11-30, developer-reported log lines): one TXT pass, 3,171 tokens counted and 3,171 reported, 1,798 output tokens, generation 9.2 s; estimated USD 0.0012161. Console usage and cost not yet reconciled (`issues.md`). Console before the call (developer-reported): dedicated workspace, workspace limit USD 2, organization limit USD 5, USD 5 prepaid, automatic top-up off.
6. **Privacy pages** (read 2026-12-02): the retention article (`https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data`, updated 1 July 2026): API inputs and outputs are deleted within 30 days, except for services with longer retention under the customer's control (e.g. the Files API, not used here), agreements, enforcing the Usage Policy (flagged content up to 2 years) and legal requirements. The training article (`https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training`, updated 18 August 2026): by default, inputs and outputs from commercial products including the API are not used for training, except reported feedback or an explicit choice to allow it. The app links the retention article (`ExternalAiNotice.tsx`).
7. **README** today: a no-key demo quickstart, a temporary-fixture disclosure (C-2), tests and one known limitation. It says "Opplasting og generering av egne resultater kommer i senere stories", which is now false; `backend/tests/test_demo.py::test_readme` asserts that sentence (Story 1.21 D6). The known-limitations list lacks AR-23's "no OCR, tables and figures may be unreadable".
8. **Development server:** `npm run dev` (`next dev`) listens on every interface (`::` on port 3000, observed 2026-11-30); `next dev -H localhost` was used in every smoke check of Stories 2.6–2.10. The backend instructions bind 127.0.0.1. CI runs `npm ci`, `npm test`, `npm run build`, never `dev`.
9. **Story 2.10 gap:** the jsdom tests dispatch a plain `Event`, whose legacy boolean `returnValue` makes `returnValue = ""` a cancellation, so removing `preventDefault()` survived. A browser's `BeforeUnloadEvent.returnValue` is a string.
10. **Sample lecture** `samples/innkjop-og-lager.pdf`: the developer's original Norwegian lecture, 6 pages, page 4 image-only (`skipped_pages`), 8,831 characters of source text (`innkjop-og-lager.md`); provenance in `samples/PROVENANCE.md`. U-1 limits it to development and testing until the course rules are checked; sending it to the API for a test is within that use.
11. **Test notes** (`docs/testing/test-notes.md`) hold the demo milestone (Story 1.21, MB1–MB10) with evidence tags [D], [S], [A]; T-3 at 1.21 used Narrator with Chrome; Edge and NVDA were not tested.
12. **Browsers named by EXPERIENCE.md:** Chrome, Edge and Firefox for the page-link mechanism; T-3 names NVDA with Firefox or Chrome, or Narrator with Edge.

## Requirements

| Source | Requirement | Covered by |
|---|---|---|
| Epic AC 1, AR-8, AR-16, AR-23 | README real-mode section: own key in `backend/.env` (never committed); `AI_MODE=real`; cost controls as spending safeguards, not budget guarantees; each user-triggered retry may make a new paid call; the privacy statement with exceptions, the policy page and the check date | RA1–RA5 |
| Epic AC 2, AR-21 layer 4, NFR-7, NFR-11 | Developer Checklist done; Key Flow 1 on a permitted PDF and a TXT; one Norwegian document in both output languages; citation-quality table and cost log | RA17–RA22 |
| Epic AC 3, UX-DR-39 | Manual UI checklist and T-1 to T-3 for Key Flow 1; findings recorded, fixed or listed unresolved | RA12–RA16, RA24 |
| Epic AC 4–6, D-11, D-12, C-2 | Prompt changes only with review; limit and cap observations recorded, changes need approval; no real-run claim for the demo | RA5, RA23 |
| AR-23, AD-3 | README runnability, known limitations; local-only app | RA6, RA7, RA11 |
| G-5, R359-01, spec 2.6 D9 | Retry and replay disclosed; user guidance | RA3, D3 |
| Story 2.10 carry-over | Leave warning across browsers; `preventDefault()` evidence gap | RA8, RA15 |
| Story 2.1 carry-over | The delivered upload route in a browser against real Uvicorn | RA10 |
| Story 2.4, 2.7 carry-overs | Privacy page answers; Narrator reads its link; own-PDF links in other browsers | RA4, RA14, RA15 |
| Story 2.3 carry-overs | Console reconciliation of the first call; first schema use after 24 unused hours; count versus billed input | RA17, RA21 |

## Decisions

- **D1 — no runtime change.** Story 2.11 changes documentation, tests, one `package.json` script and the test notes. The backend, the frontend components, the request path and the spending safeguards stay as merged. A defect found in acceptance is fixed only with separate approval (stop and report).
- **D2 — README real-mode section** (Norwegian; Appendix A's wording approved in principle, Q2, with every claim verified). It covers RA1–RA6, keeps every C-2 sentence, replaces the outdated sentence, and adds AR-23's known limitations. Claims are limited to what facts 1–6 support; amounts are not promised.
- **D3 — retry and replay are accepted residual risks of this application** (R359-01, spec 2.6 D9; Q3). The application does not deduplicate passes, so they are not described as someone else's responsibility. No deduplication token, no client change. The README states the practical consequence: each press of `Generer` after an error may be a new paid call, a lost reply does not prove that nothing was paid, and the browser may in rare cases resend a request the app sent once; a repeated pass costs as much as a normal one. It names the existing safeguards and their limits (the call cap per backend run, reset by a restart; the input and output limits; no automatic retries; the Console's spend limit and prepaid credits) and gives the guidance: no `--reload` in real mode; after a crash or lost connection, check usage in the Console before trying again. Exactly-once execution is not claimed.
- **D4 — waiting state and double click are accepted for Epic 2.** No client timeout (spec 2.6 D6): the README says a pass normally takes under two minutes, the AI timeout is per network operation, and a wait without end is ended by reloading (results are not saved). The double click (GR33: one request, focus moves to the page) is observed in T-1 and stays open for Story 3.6.
- **D5 — loopback.** `frontend/package.json` `dev` becomes `next dev -H localhost`; the README keeps `npm run dev`. RA11 checks that only loopback addresses listen.
- **D6 — the `preventDefault()` gap** is closed by one added test that dispatches a `beforeunload` event whose `returnValue` is a plain string property (as in a browser), asserting `defaultPrevented`. The Story 2.10 mutation "warning not requested" must then be killed. No browser negative control is required (Chrome's own handling of an empty `returnValue` is not this app's contract).
- **D7 — synthetic real-backend check without any provider request.** A scratch copy of `backend/` (without `.env`) runs under the project's existing virtual environment with `AI_MODE=real`, a dummy non-key value and `AI_CALL_CAP=0`, on 127.0.0.1 only. The process gets an explicit environment: every inherited `ANTHROPIC_*` and `AI_*` variable is removed before the test values are set. The settings the process actually loaded (mode, cap, key present or not, never the value) are checked before any generation, and the cap refuses before the token count, so nothing can reach the provider; no `stage=ai` log line may appear. It verifies the upload route (RA10), the real hard-stop path and RA11. Started and stopped by Claude Code, no `--reload`.
- **D8 — planning documents unchanged.** CF-2 and the other UX documentation follow-ups (Stories 1.19, 2.5, 2.6) are recorded as a reconciliation list in the test notes (the accepted deviations and decided open questions with their sources); DESIGN.md and EXPERIENCE.md are revised only in a separately approved change.
- **D9 — the real-AI session** (category C) needs its own explicit approval after categories A and B (Q9: approved in principle only). Appendix B is the **maximum** authorized test plan, not permission to run it: at most three paid calls with `AI_CALL_CAP=3` (S1 sample PDF, `Norsk bokmål`, `Standard`, course code `LOG100`; S2 the same PDF, `Engelsk`, `Standard`; S3 a TXT copy of the lecture's source text `innkjop-og-lager.md`, `Norsk bokmål`, `Detaljert`), no retry without a new approval, stop conditions in Appendix B. Earlier evidence (fact 5) is reused, not repeated.
- **D10 — evidence tags.** The test notes use [D] developer-performed, [S] screenshot or transcript supplied by the developer, [A] automated by Claude Code; no manual result is claimed by Claude Code.

### CC-31 — changes to existing tests [PROPOSED, Q4]

- (a) `backend/tests/test_demo.py::test_readme`: the assertion `"Opplasting og generering av egne resultater kommer i senere stories" in text` is replaced by `"kommer i senere stories" not in text`. Every other assertion stays.
- (b) `frontend/__tests__/new-file.test.tsx`: one test added (RA8). No existing test is edited.

### SV-31 — supersession [PROPOSED, Q4]

Story 1.21 D6's README sentence about later stories, and the assertion in (a), are superseded by RA6. The specs are not edited.

**Ask first:** any runtime change; any prompt or limit change; a fourth paid call; any change to planning documents, CI or dependencies.
**Never:** read, print, log or commit the API key or `backend/.env`; commit real AI output about non-public material or private documents (AR-20); claim a budget guarantee, unconditional deletion or exactly-once execution.

## Acceptance matrix

| Row | Check | Expected |
|---|---|---|
| RA1 | README real-mode section: key and mode | the reviewer's own key in `backend/.env`, which is ignored by Git and never committed; `AI_MODE=real`; start the backend without `--reload`; `AI_MODE=demo` to go back |
| RA2 | README cost controls | described as spending safeguards, "ikke en budsjettgaranti"; names the call cap per backend run (default 20, reset by a restart), the input-token ceiling (60,000), the output limit (16,000), no automatic retries, the AI timeout per network operation, and the Console's own spend limit and prepaid credits with automatic top-up off |
| RA3 | README retry and replay (G-5, D3) | each user-triggered retry may make a new paid call; a lost reply does not prove nothing was paid; the browser may resend a request; a repeated pass costs as much as a normal one; the safeguards and their limits named; guidance: check Console usage before retrying after a crash or lost connection; not presented as outside the app's responsibility; no exactly-once claim |
| RA4 | README privacy statement (AR-8) | inputs and outputs sent to Anthropic; deleted within 30 days by default **with exceptions** (Usage Policy, law, agreements); not used for training by default (exceptions: feedback, explicit choice); both page URLs and the check date; no promise of unconditional deletion; uploads are not stored by the app |
| RA5 | README C-2 | every existing temporary-fixture sentence kept; no sentence claims a real AI run for the demo |
| RA6 | README currency (AR-23) | the outdated "senere stories" sentence gone; real mode described as available; limits (10 MB, 80 pages, 200,000 characters); known limitations: no OCR, tables and figures may be unreadable, the `%PDF-` rule |
| RA7 | loopback (D5) | `dev` is `next dev -H localhost`; README backend command keeps `--host 127.0.0.1` |
| RA8 | the `preventDefault()` gap (D6) | the added test passes with the code and fails with the mutation "warning not requested"; the other NF tests unchanged |
| RA9 | regression | backend (scratch copy, then CI), frontend suite, lint, type check, production build pass; only CC-31's test edits |
| RA10 | upload route, real Uvicorn (D7), from Chrome | inherited credentials removed and the loaded cap shown as 0 before any generation; a normal PDF reaches the cost gate and gets `session_call_limit_reached` (hard stop, S5); a 10,485,760-byte TXT passes the byte cap and is refused by the character limit; one byte more gets `file_too_large` (413); a much larger body gets the early 413; no provider request (cap 0, log lines) |
| RA11 | listeners | backend on 127.0.0.1 and frontend on loopback only during RA10 and the manual checks |
| RA12 | T-1 (developer, Chrome, synthetic API) | EXPERIENCE.md T-1 criteria for Key Flow 1 and the demo flow, including the dialog focus, 320 px and text spacing; findings recorded |
| RA13 | T-2 (developer, Lighthouse) | S1, S3, S4 (each tab), S5 and demo S4; no failure left unexplained |
| RA14 | T-3 (developer, Narrator with Edge) | EXPERIENCE.md T-3 items, including the privacy link and a page link as `PDF-side N, åpnes i ny fane`, and English results in an English voice |
| RA15 | cross-browser (developer, Edge and Firefox where installed) | own-PDF page links open the right page and fail after `Fortsett`; the leave warning appears in S4 after interaction and not after `Fortsett`; a browser not available is recorded as untested |
| RA16 | manual UI checklist, both modes | real mode (synthetic API) and the network-off demo check pass or findings are recorded |
| RA17 | real-session prerequisites (developer) | Console: workspace, spend limits, balance, top-up off, smallest purchase; permission basis per document; Console reconciliation of the 2026-11-30 call; `AI_CALL_CAP=3`, `AI_MODE=real`, no `--reload` |
| RA18 | S1: sample PDF, `Norsk bokmål` | Key Flow 1 steps 1–10: four panels, ≥5 flashcards, quiz questions and key concepts; page references only to pages 1, 2, 3, 5, 6; the skipped-pages notice for page 4; a link opens the own PDF; `Ny fil` and a second session |
| RA19 | S2: the same PDF, `Engelsk` | English results; terminology checked manually against the Norwegian source (NFR-7) |
| RA20 | S3: TXT, `Detaljert` | results without page references; detail visibly deeper than S1 |
| RA21 | citation-quality table and cost log | about five items per PDF run rated supports / partly / does not; per call: tokens counted and reported, output tokens, durations, reference, computed cost; Console totals reconciled |
| RA22 | spending | at most three paid calls and as many token counts in the backend log, one per approved pass; no retry; no backend restart during the session; Console agrees or the difference is explained |
| RA23 | D-11 and D-12 | observations recorded; any proposed change listed for approval, none made |
| RA24 | findings | every finding of RA10–RA23 fixed (with approval) or listed as unresolved in the test notes and `issues.md` |
| RA25 | Epic 2 closeout | every Story 2.11 item in `issues.md` closed with evidence, accepted with approval, or moved to a named Epic 3 story |

## Code Map

| File | Change |
|---|---|
| `README.md` | the real-mode section (Appendix A); the outdated sentence; known limitations |
| `backend/tests/test_readme_real_mode.py` (new) | RA1–RA6 assertions on the normalised README text |
| `backend/tests/test_demo.py` | CC-31 (a): one assertion |
| `frontend/package.json` | `"dev": "next dev -H localhost"` |
| `frontend/__tests__/new-file.test.tsx` | CC-31 (b): one added test |
| `docs/testing/test-notes.md` | new section "Real-mode milestone (Story 2.11)": evidence, T-1 to T-3, cross-browser, citation table, cost log, D-11/D-12 observations, UX reconciliation list (D8) |
| spec, session log, `issues.md`, `sprint-status.yaml` | records |

No other file. No change to `backend/app`, `frontend/components`, `frontend/lib`, `.env.example` files, CI or lockfiles.

## Verification plan

- **Category A (Claude Code, no credentials, no paid call):** targeted tests while developing (the new backend README tests on a scratch copy without `backend/.env`, `test_demo.py`, `new-file.test.tsx`); the mutation "warning not requested" against RA8; README claims checked against facts 1–6; D7's real-backend browser check (RA10, RA11); one full regression on the final bytes (RA9); CI on the pull request.
- **Category B (developer, guided one step at a time, synthetic API stub, about 90 minutes in total):** RA12–RA16.
- **Category C (developer, only after a separate explicit go-ahead; Appendix B is the maximum plan):** RA17–RA23.
- **Review:** normal author review plus a claims check of the README against the cited sources. An independent review is not proposed: no code that executes requests, spends money or handles data changes.

## Appendix A — proposed README text (Norwegian, for approval with D2)

> ### Ekte modus (valgfritt, med egen API-nøkkel)
>
> I ekte modus laster du opp din egen PDF- eller TXT-fil (høyst 10 MB, 80 sider og 200 000 tegn) og får studiemateriell laget av KI-tjenesten Anthropic (modell Claude Haiku 5.5). Dette krever en egen API-nøkkel fra Anthropic Console, og hver generering koster penger.
>
> 1. Lag `backend/.env` (filen ignoreres av Git og skal aldri committes) med `AI_MODE=real` og `ANTHROPIC_API_KEY=<din nøkkel>`.
> 2. Start backend uten `--reload` (som over), og frontend med `npm run dev`. Sett `AI_MODE=demo` for å gå tilbake til demomodus.
>
> **Kostnadskontroll.** Appen har sperrer som begrenser forbruket, men de er **ikke en budsjettgaranti**: høyst 20 betalte kall per backend-kjøring (`AI_CALL_CAP`; telleren nullstilles når backend startes på nytt), høyst 60 000 input-tokens per dokument (telles gratis før kallet), høyst 16 000 output-tokens per kall, ingen automatiske nye forsøk, og en tidsgrense på 90 sekunder per nettverksoperasjon (ikke for hele kallet). Et kall som feiler eller blir avbrutt, kan likevel bli fakturert. Bruk derfor også Anthropic Consoles egen forbruksgrense og forhåndsbetalte kreditter med automatisk påfylling slått av; det er bare de som begrenser forbruket på tvers av omstarter.
>
> **Nye forsøk kan koste.** Hvert nytt trykk på **Generer** etter en feil kan gi et nytt betalt kall, og et gjentatt kall koster like mye som det første. Mistet svar betyr ikke at kallet var gratis. Appen hindrer heller ikke at nettleseren i sjeldne tilfeller sender en forespørsel på nytt av seg selv. Start ikke backend med `--reload` i ekte modus, og hvis backend krasjer eller kontakten blir brutt, sjekk forbruket i Anthropic Console før du prøver igjen.
>
> **Personvern.** Dokumentet ditt og resultatene sendes til Anthropic. Appen lagrer ikke opplastede filer eller resultater. Etter Anthropics standardregler for API-et slettes inndata og utdata innen 30 dager og brukes ikke til å trene modeller, **med unntak**: blant annet lengre lagring ved brudd på bruksvilkårene (inntil 2 år), når loven krever det, eller hvis du gir tilbakemelding eller samtykker. Se [lagring](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data) og [modelltrening](https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training) (sjekket 2. desember 2026). Ikke last opp dokumenter du ikke har lov til å dele.
>
> **Ventetid.** En generering tar vanligvis under to minutter. Henger den, last inn siden på nytt (resultatene lagres ikke).

Known limitations (added to the existing list): no OCR, so scanned pages without a text layer are skipped; tables and figures may be read poorly or not at all.

## Appendix B — real-AI session plan (category C; the maximum authorized plan, run only after a separate go-ahead)

- **Calls:** at most 3 paid generations and 3 free token counts (at most 6 provider requests), one per approved pass, with `AI_CALL_CAP=3`; at most 3 application-initiated POSTs. Approval of this plan is not permission to run it (Q9).
- **What bounds the calls (fact 3a):** within one backend process the cap lets at most three generation requests leave the backend, because the SDK and its HTTP client do not resend. A backend restart resets the counter, so the session forbids restarts; a second process would have its own counter. Across restarts only the Console's workspace limit (USD 2, developer-reported), organization limit (USD 5) and the prepaid balance bound spending. A failed or timed-out generation counts and may still be billed.
- **Prices (fact 4):** USD 0.10 per million input tokens and USD 0.50 per million output tokens (prompts up to 100,000 tokens, global routing, no minimum per request); counting free.
- **Expected cost:** the lecture's source text has 8,831 characters; the first real call (a TXT) counted 3,171 input tokens and produced 1,798 output tokens. Expected per call about 4,000–6,000 input and 2,000–4,000 output tokens: USD 0.0014–0.0026; **three calls about USD 0.004–0.008**.
- **Conservative maximum:** input bounded by the gate at 59,000 counted tokens; allowing 11,000 tokens for anything the count leaves out, 70,000 input tokens (USD 0.0070) plus 16,000 output tokens (USD 0.0080) = **USD 0.0150 per call, USD 0.045 for three**. Both stay in the lower price tier.
- **Before:** the developer checks in the Console (read only): workspace and organization limits, balance, top-up off, the smallest purchase offered; reconciles the 2026-11-30 call; confirms the key has not expired (created 2026-11-30, 30-day expiry). The developer edits `backend/.env` (`AI_MODE=real`, `AI_CALL_CAP=3`); Claude Code never reads it. Permission basis recorded: S1–S3 use the developer's own sample lecture.
- **During:** backend without `--reload` and never restarted; frontend `npm run dev`; the developer reports each call's log line (stage, tokens, duration, `reference_id`, no content). The first generation's duration is recorded as observed; whether the provider's compiled schema was still cached is not known and is not assumed.
- **Stop at once if:** any S5 error; a wait over two minutes; a page reference to page 4 or to a page outside 1–6; more log lines than approved passes; a token count over 20,000; Console balance or usage moving more than USD 0.10; output unusable. Report; no retry without a new approval.
- **After:** `AI_MODE=demo`, `AI_CALL_CAP=1`; Console reconciliation once the usage pages cover the session (they may lag); results stay local (screenshots for the table may be kept by the developer, not committed unless approved; no real AI output is committed). Whether the key is kept for Story 3.2 or revoked is decided then.
- **Reconciliation:** per call, input × 0.10 + output × 0.50 per million; sum compared with the Console's cost for the workspace and the period; counts compared with reported input (difference recorded).

## Decided questions (Checkpoint 367, 2026-12-02)

- **Q1:** approved: scope and Code Map as proposed.
- **Q2:** approved in principle; every README claim verified against the implementation and the cited sources.
- **Q3:** approved with limitations: the residual retry and replay risks are accepted without deduplication, not described as outside the application's responsibility; the practical spending consequence and the existing safeguards are documented (D3).
- **Q4:** approved: CC-31 and SV-31 only.
- **Q5:** approved: the waiting-state limit documented; the double-click focus issue kept for Story 3.6.
- **Q6:** approved: the development server bound to localhost.
- **Q7:** approved: the real backend from an isolated scratch copy with a dummy key and `AI_CALL_CAP=0` (D7).
- **Q8:** approved: UX documentation reconciled in the test notes; planning documents unchanged.
- **Q9:** approved in principle only; no real provider request is authorized at Checkpoint 367.
- **Q10:** approved: normal author review and a focused README claims check; available browsers confirmed by the developer before manual testing; nothing installed.

## Review log

**Checkpoint 366, focused review by the author** (draft):

| Finding | Severity | Disposition |
|---|---|---|
| R366-01: the README test asserts the outdated sentence (fact 7); editing the README without CC-31 (a) would fail CI | MAJOR | CC-31 (a), approval requested |
| R366-02: a 10,485,760-byte upload through the app is blocked by the browser pre-check, so RA10 must send the requests from the page with `fetch` rather than the file picker | MINOR | RA10 drives `fetch` from the page origin in Chrome |
| R366-03: backend tests on the working tree could load `backend/.env` through the default settings path | MAJOR (secrecy) | backend tests run on a scratch copy without `.env`; CI runs the full suite |
| R366-04: the training statement depends on a second article, not the one the app links | MINOR | Appendix A cites both; RA4 |
| R366-05: the README must not promise amounts ("koster under en krone") | MINOR | Appendix A gives limits, not prices |
| R366-06: Detaljert in S3 changes two variables against S1 (format and detail) | NOTE | accepted: language comparison is S1/S2; S3 covers TXT and the detail level |
| R366-07: Lighthouse S3 needs a long wait; the stub's 2-second delay is too short | MINOR | the stub gets a delay argument (scratch only) |

**Checkpoint 367, freeze** (qualifications approved at Q2, Q3, Q7 and Q9; no acceptance requirement weakened or removed):

| Change against the Handover A draft (block `1a917d4b…`) | Reason |
|---|---|
| Fact 3a added (retries and the cap, read in the installed SDK) | Q9: the cap may be claimed only as far as the implementation and the SDK establish it |
| Fact 4 rewritten with the three source URLs and the pricing conditions | Section 3 of Checkpoint 367: official sources and conditions |
| D3 reworded | Q3: not outside the application's responsibility; consequences and safeguards |
| D7 extended: inherited `ANTHROPIC_*`/`AI_*` removed, the loaded cap checked, no `stage=ai` line | Q7 and Checkpoint 367 section 5 |
| D9: the plan is a maximum, not permission | Q9 |
| Rows: RA2 adds "reset by a restart"; RA3 adds the cost of a repeat, the safeguards and the responsibility wording; RA10 adds the environment and cap checks; RA22 "exactly three" becomes "at most three … no restart" | the same qualifications; each row is stricter or equal, none weaker |
| Outside the block: status lines, Appendix A (cost and retry paragraphs), Appendix B (recalculated: expected USD 0.004–0.008, maximum USD 0.045), the decided questions | records |

**Checkpoint 367, normal code review and README claims check** (by the author, Q10; no independent review):

| Finding | Severity | Disposition |
|---|---|---|
| R367-01: "60 000 input-tokens per dokument": the ceiling covers the whole request (document and instructions) | MINOR (accuracy) | "per kall (dokument og instruksjoner …)"; test updated |
| R367-02: the log list read as complete; the lines also hold the status code and the outcome | MINOR | "som trinn, feilkode, statuskode, varighet og antall tokens" |
| R367-03: "bruksvilkårene" is not Anthropic's "Usage Policy" | MINOR | "bruksreglene (Usage Policy; inntil 2 år)" |
| R367-04: reloading during a long wait does not stop a call already sent; it may finish and be billed, and the pass lock refuses a new generation until then | MAJOR (spending disclosure) | added to "Ventetid"; the lock is `pass_runner.py:75` |
| R367-05: a PDF without any text is rejected, not only skipped | MINOR | added to the OCR limitation |
| R367-06: the copy command must run from the project root | MINOR | "fra rotmappen" |
| R367-07: Norwegian word order "Start ikke" | NOTE | "Ikke start" |
| R367-08: "10 MB" is 10 MiB (10,485,760 bytes); the app shows the same rounding (Story 2.5) | NOTE | kept; the test pins the byte value |
| R367-09: `npm run dev` now listens on `[::1]` only; a browser that resolves `localhost` to 127.0.0.1 first falls back to `::1` (Chrome did in every smoke check) | NOTE | recorded for the T-1 session; Firefox is checked in RA15 |
| R367-10: the app's own hard-stop text says the limit protects "budsjettet"; the README says the safeguards are not a budget guarantee | NOTE | consistent (protection, not a guarantee); no runtime text change (D1) |
| R367-11: `test_demo.py`'s comment above the amended assertion still said uploads "come later" | NOTE | comment updated with the CC-31 (a) line; no other change |

## Verification record (Checkpoint 367, 2026-12-02)

| Row | Status | Evidence |
|---|---|---|
| Row RA1–RA4, RA6, RA7 | **passed** [A] | `test_readme_real_mode.py` (6 tests) on the final README; the same tests fail on the previous README and `package.json` (negative control); claims checked against facts 1–6, 3a and the code (R367) |
| Row RA5 | **passed** [A] | `test_demo.py::test_readme` with CC-31 (a) |
| Row RA8 | **passed** [A] | the added test passes; mutation "warning not requested" killed by exactly this test; control passes; "double confirm" still equivalent |
| Row RA9 | **passed** [A] | backend 2,013 of 2,013 (scratch copy without `.env`, environment scrubbed of `ANTHROPIC_*`/`AI_*`); frontend 1,425 of 1,425 in 41 files; lint, type check, production build |
| Row RA10 | **passed** [A] | real Uvicorn from the scratch copy, loaded settings `real 0 True` before any generation; hard stop in S5 with `Generer` unavailable; 10,485,760 bytes → 413 `characters`; +1 → 413 `bytes`; 60 MB → early 413; no `stage=ai` line; no key or content in the log; headless Chrome 158 with all non-loopback hosts unresolvable |
| Row RA11 | **passed** [A] | `127.0.0.1:8000`, `127.0.0.1:3100`; `npm run dev` on `[::1]:3200` only; nothing left listening |
| Row RA12–RA16 | **pending** (category B) | not yet performed |
| Row RA17–RA23 | **pending** (category C, separate go-ahead) | not yet performed; no provider request made |
| Row RA24, RA25 | **pending** | at the end of categories B and C |

**Limits:** dummy key with cap 0, so no provider behaviour is observed; scratch copies; headless Chrome only; no manual or screen-reader evidence yet.

## Verification record, category B (Checkpoint 372, 2026-12-03)

Gate B approved by the developer at Checkpoint 372 (D1, D2, F1–F5). Evidence and the Lighthouse table: [test notes, Category B](../../docs/testing/test-notes.md). [D] developer-performed, [A] automated or inspected by Claude Code; Claude Code performed no manual check. Real mode used the synthetic stub; no provider request was made.

| Row | Status | Evidence |
|---|---|---|
| Row RA12 | **passed** [D], two clauses by approved combined evidence | Key Flow 1 and the demo flow by keyboard in Chrome 158: tabs, one `Tab` from `Generer` to `Ny fil`, one POST for a double click, the dialog's focus, flashcards and quiz, error and recovery, 320 px and WCAG text spacing in both modes. D1: focus on `Vis eksempel` after `Tilbake til start` by the developer's screenshot and BS4 [A]. D2: focus at the deck ends and never on `<body>` by FC8, FC9 [A] and visible focus [D]; `document.activeElement` was not monitored continuously |
| Row RA13 | **passed** [D], reports inspected [A] | 12 Lighthouse 13.5.0 snapshots (S1, S3, the four S4 tabs, S5, demo S1 and S4; Chrome and Edge 158): 0 failed automated audits; not a WCAG compliance claim |
| Row RA14 | **not passed: one item unresolved (F1)** | Narrator with Edge: every other T-3 item and the privacy link passed [D]. English results were read with the Norwegian voice although marked `lang="en"` (GR19, GR20 [A]); recheck at Story 3.6 (`issues.md`). Not a waiver |
| Row RA15 | **passed** [D]; Firefox **not tested** (not installed) | Edge 158: page 4 opens in a new tab; the leave warning after interaction, none after `Fortsett`; the old PDF tab gives `ERR_FILE_NOT_FOUND` after `Fortsett`. Chrome reused (Checkpoints 355, 365 [D]; NF20 [A]) |
| Row RA16 | **passed** [D] | Real mode on the synthetic stub; demo mode on the real backend (`mode:demo` read [A]); the network-off demo check (results and the example PDF) |
| Row RA24 (category B part) | **recorded** | F1 unresolved; F2 stub WinError 10053 (test tool); F3 favicon 404 (console noise); F4 Firefox not tested; F5 DevTools and dev-tool noise. Category C findings follow |
| Row RA17–RA23 | **pending** (category C, separate go-ahead) | not performed; no provider request made |
| Row RA25 | **pending** | at the Story 2.11 closeout |

## Verification record, category C (Checkpoint 378, 2026-12-05)

Gate C approved at Checkpoint 374 and resumed with approval at Checkpoints 375–377; recording approved at Checkpoint 378. Evidence, cost log and citation tables: [test notes, Category C](../../docs/testing/test-notes.md). [A] Claude Code, [S] log lines reported by the developer, [D] developer-performed. Claude Code made no AI request and never read `backend/.env`.

| Row | Status | Evidence |
|---|---|---|
| Row RA17 | **passed**, smallest purchase not rechecked (approved) | Console limits, balance, top-up off, the 30 November call reconciled [D]; permission basis [A]; `real`, one process, no `--reload` [A] |
| Row RA18 | **passed** [D] | S1: 8 flashcards, 7 questions, 7 concepts; pages 1, 2, 3, 5, 6 only; the page 4 notice; own-PDF links; `Ny fil` → `Fortsett` and a second session (dialog wording and focus not established in this session; RA12) |
| Row RA19 | **passed** [D] | S2 in English with the Norwegian interface; terminology checked; recovered from the developer's notes and screenshots |
| Row RA20 | **not concluded** | no page references and four usable panels [D]; "visibly deeper than S1" not concluded (no saved results; counts not used as evidence); limitation, follow-up G-C7 (Story 3.5); not a waiver |
| Row RA21 | **passed except the Console totals (pending)** | citation tables S1 and S2, 10 of 10 "supports" [D]; cost log [A, S]: USD 0.0017327 + 0.0014149 + 0.0017070 = USD 0.0048546 |
| Row RA22 | **passed except the Console clause (pending)** | three paid calls and three counts in PID 101832, no retry, no restart [A, S]; two earlier 401 count lines (G-C4) |
| Row RA23 | **recorded** | no limit reached; no quality issue noticed; RA20 depth not concluded; no change proposed or made |
| Row RA24 (category C part) | **recorded** | G-C1 two 401s at the free count, cause not established; G-C2 a start in demo mode; G-C3 no workspace header; G-C4 two extra count lines; G-C5 no reference logged; G-C6 key handling without secrets; G-C7 RA20 depth. F1 stays unresolved |
| Row RA25 | **pending** | the Story 2.11 closeout |

## Acceptance closeout (Checkpoint 379, 2026-12-05)

Approved by the developer at Checkpoint 379. The real-mode backend of the session was stopped by the developer and verified stopped (no listener on port 8000, no backend process) [A]. Story 2.11 is set to `review` in the sprint status; `status` becomes `done`, and Epic 2 `done`, only after the merge (the convention of Stories 2.1–2.10).

| Row | Verdict |
|---|---|
| Row RA1–RA11 | passed [A] |
| Row RA12, RA13, RA16 | passed [D] |
| Row RA14 | **not passed** (F1, moved to Story 3.6) |
| Row RA15 | passed [D]; Firefox not tested (not installed) |
| Row RA17–RA19 | passed |
| Row RA20 | **not concluded** (G-C7, moved to Story 3.5; not a waiver) |
| Row RA21, RA22 | passed except the Console totals: reconciliation **pending**, moved to Story 3.5 (computed USD 0.0048546) |
| Row RA23 | recorded |
| Row RA24 | **met**: F1–F5 and G-C1 to G-C7 recorded in the test notes; the open ones (F1, G-C3, G-C7, the Console reconciliation) listed in `issues.md` |
| Row RA25 | **met**: Story 2.11 items in `issues.md` closed with evidence (G-5, the upload route, the 30 November reconciliation, the privacy link, loopback, the waiting state, own-PDF links, retry and spending, the leave warning), accepted by the developer (browser replay, D3), or moved: Story 3.2 (smallest purchase, local key housekeeping), 3.5 (Console reconciliation, G-C7), 3.6 (G-4, double click, F1), 3.7 (empty balance), 3.8 (G-C3) |

**Epic 2 criteria** (epics.md, Story 2.11 acceptance criteria): the README's real-mode section (RA1–RA7); Key Flow 1 on a permitted PDF and a TXT, one Norwegian document in both output languages, the citation-quality table and cost log recorded (RA17–RA21; the Console reconciliation pending); the manual checklist and T-1 to T-3 findings recorded and fixed or listed unresolved (RA12–RA16, RA24); no prompt change (D-11) and limit observations recorded (D-12, RA23); no real-run claim for the demo (C-2, RA5). Stories 2.1–2.10 are merged and `done`. Epic 2 becomes `done` when this story is merged.

## Closeout (Checkpoint 383, 2026-12-05)

- **Pull request:** [#64](https://github.com/IBE160-2026/G42-eide/pull/64), head `9c1b345a46bbbc395658ec9fe3adc388609bbde0`; 4 commits (`d86b4d5`, `cae9ddf`, `d106abd`, `9c1b345`), 12 files, 748 insertions, 27 deletions. Created and merged by the developer.
- **Merge:** `4c2f47592dae5b59aaa578a5d333f17d5a7e41db` (2026-12-05 10:01:12Z), parents `618bdc7` and `9c1b345`; the merged tree equals the approved head's tree. CI run 47505786954 on the pull request: Backend (pytest) and Frontend (Vitest) success. No CI run on the merge commit (the workflow runs on pull requests only).
- **Status:** Story 2.11 `done`; Epic 2 `done` (Stories 2.1–2.11 merged). Progress: 32 of 42 stories (76.2 %).
- **Carried, not passed** (unchanged from the acceptance closeout): RA14 not passed (F1, Story 3.6); RA20 not concluded (G-C7, Story 3.5; not a waiver); the Console reconciliation of the session pending (Story 3.5); Firefox not tested (not installed). The nine open `issues.md` items keep their stories (3.2, 3.5, 3.6, 3.7, 3.8).
- **Process note:** the Checkpoint 382 pre-push script ran one frozen-block check through a shell construction that Windows Python could not open; the command failed, the script went on, and the push ran without that check. The same check had passed on the same head at Checkpoint 381 and passed again on the pushed branch afterwards. Verification scripts now fail closed: every check is a command whose failure stops the script.
- The frozen block (25 rows) and Appendix B are unchanged.
