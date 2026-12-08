---
title: 'Story 3.1: Build and test the fixture-recording script'
type: 'feature'
created: '2026-12-05'
status: 'done'
route: 'dispatch'
review_loop_iteration: 2
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/ARCHITECTURE-SPINE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-13-temporary-fixture-demo-connector-and-post-api-demo.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-2-cost-gate.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-3-real-anthropic-connector.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-11-real-mode-setup-guide-and-real-mode-acceptance.md'
  - '{project-root}/samples/PROVENANCE.md'
  - '{project-root}/.logs/amma-kwaasi-eide/issues.md'
---

<!-- Frozen at Checkpoint 391 (G0). The frozen block runs from "## Intent" up to, not including, the line "<!-- End of the proposed frozen block. -->"; SHA-256 01eb6c9788f0ba67ee0167998f247ffa32d06293150bcbb6e6725dee82d6f2c0 (LF-normalised lines joined with LF). -->

> **Status:** revision 3 approved and frozen at G0, Checkpoint 391 (2026-12-05); `done` since Checkpoint 409 (2026-12-06), merged into `main` via PR #65 as `f03a4b6`. Base: `main` at `4c2f475` (Story 2.11 merged); branch `story/3-1-build-and-test-the-fixture-recording-script` at `6249f8f` (Story 2.11 and Epic 2 closeout, not pushed). Decisions Q1–Q10 approved at Checkpoint 386; QA1–QA5 approved at Checkpoint 387; review findings R387-01 to R387-15 resolved in revision 2 (Checkpoint 388) and R389-01 to R389-08 in revision 3 (see "Review log"). Erratum E1, approved at Checkpoint 395 (2026-12-06), supersedes three proxy descriptions and two T27 expected-result parentheses; see "Erratum E1" at the end of this file.

## Intent

**Problem:** the demo still shows the TEMPORARY fixture drafted in Story 1.13 (C-2). Story 3.2 must replace it with output recorded from one approved real AI run, but nothing can record that output safely today: no tool runs the approved pipeline on the sample, asks before spending, keeps a recording out of Git, or replaces the fixture only on an explicit, verified decision.

**Approach:** one developer-run module, `backend/scripts/record_fixture.py`, with two separate commands:

- `record` runs **one** Generation Pass on the bundled sample with the demo inputs (`standard`, `nb`) through the existing `run_pass` on a runner built by `build_real_runner`, after the developer's explicit approval and before any provider contact. Output that passes Gates 1–3 is written only as a candidate to the Git-ignored `backend/recordings/`, with a separate content-free metadata file.
- `promote` needs no key and no provider: it re-validates a candidate through the pipeline in demo settings, checks integrity and current compatibility with the existing fixture tests, asks for confirmation bound to the candidate's exact SHA-256, and only then replaces `samples/demo-ai-output.json` with a mechanical re-serialisation, restoring the original bytes if verification fails.

`build_real_runner` gets one optional keyword-only parameter so the script can wrap the real connector; the app's own path is unchanged. Everything is tested with fakes or a mock transport; no test uses a key, the network or a paid call.

**In scope:** the module, its tests, the `.gitignore` rules, the `build_real_runner` parameter, and the records.

**Out of scope (Story 3.1 makes no recording):**

- every paid or free provider call, including the first real recording; U-1; a new API key (Story 3.2);
- running `promote` on a real candidate, the manual review, the citation table, `PROVENANCE.md`, removing the TEMPORARY marker, `cost-log.md` (Story 3.2);
- regenerating `samples/demo-response.json`, the frontend contract test, the offline and keyless check (Story 3.3);
- any change to `backend/tests/test_demo.py`, frontend tests or other existing fixture tests (Q6);
- the README (Story 3.8, Q9); G-C3, the workspace header (Story 3.8);
- the prompt (D-11), the limits (D-12), CI, dependencies, planning documents;
- combining or re-scoping Stories 3.2 and 3.3 (see "Dependencies and follow-ups", F1).

## Authoritative sources and traceability

| Source | Requirement | Rows |
|---|---|---|
| `epics.md` Story 3.1 AC 1, AR-4 | reuse stages 1–3, the cost gate, the connector interface and Gates 1–3 on the sample with `standard`, `nb`; no duplicated pipeline logic | RF1, RF2 |
| Story 3.1 AC 1, AR-22 | no public endpoint; not imported by the app; never runs in CI | RF3, RF4 |
| Story 3.1 AC 2, AR-16, AD-15 | explicit approval for each attempt; declining makes no call; at most one call per approved attempt; no retries | RF8–RF10 |
| Story 3.1 AC 3, AR-13, AD-12 | candidate only, in a Git-ignored location added in this story; never writes the fixture directly; promotion separate and explicitly confirmed; failed output not written | RF11–RF14, RF16–RF21 |
| Story 3.1 AC 4, AR-26, AD-7 | no document text, AI output or key in logs | RF24 |
| Story 3.1 AC 5, AR-21, AD-20 | pytest with fakes only, no key, no paid call; the five named cases | RF25, RF26 |
| C-2, AD-13, Story 3.2 | the final fixture is recorded once from an approved real run with the approved settings, reviewed, never hand-edited; the sample is the pinned PDF | RF5, RF7, RF15, RF19 |
| Decision history "Spending safeguards" (`epics.md`); spec 2.11 D9, fact 3a | safeguards are not budget guarantees; Console limits and prepaid credit are external limits | RF10, RF28 |
| Spec 2.2 D11; spec 2.3 D10; `issues.md` item "Story 3.1 duty from the cost gate" | real-mode settings loaded once and given to connector and runner; runner built with `build_real_runner`; generation only through `run_pass`; no tracebacks with local values | RF1, RF2, RF6, RF24 |
| Spec 2.3 D12 | no live network in tests | RF25 |
| Checkpoints 386–388: Q1–Q10, QA1–QA5, R387-01 to R387-15 | as listed in Decisions and the Review log | RF1–RF30 |

## Verified facts

Read at Checkpoints 385–388 (2026-12-05) in the repository at `6249f8f` and in the installed packages under `backend/.venv` (facts 5a–5c from the Checkpoint 387 independent review, with file references).

1. **`PassRunner.run_pass(doc, filename, inputs, source)`** (`backend/app/pipeline/pass_runner.py`) takes the pass lock, runs stages 1–3, in real mode the cost gate and `try_count_paid_call(ai_call_cap)`, then `generate`, Gates 1–3 (`validate_output`) and stage 6. It returns the validated `GenerationResponse`, **not** the raw reply; a stage-4 `ConnectorError` becomes `PassFailure(code)`; any other exception propagates.
2. **Cost gate** (`pipeline/cost_gate.py`): cap check first (nothing sent once reached), then exactly one `count_input_tokens` plus `ai_token_margin` against `max_input_tokens` (refused when count + margin exceeds the ceiling); a counting failure is `ai_unavailable` with no paid call; any exception other than `ConnectorError` propagates.
3. **`PassGuard`** (`pipeline/pass_guard.py`): in-memory counter, grows only, counted immediately before `generate`.
4. **`build_real_runner(settings, guard)`** (`backend/app/application.py`) calls `refuse_unsafe_sdk_environment()`, imports `app.connectors.real` and returns `PassRunner(connector=RealConnector(settings), settings=settings, guard=guard)`. It has no parameter through which a caller can wrap the connector. `create_app` calls it only when `ai_mode == "real"`. `Connector` is a `runtime_checkable` protocol (`contracts/connector.py`).
5. **`RealConnector`** (`connectors/real.py`) refuses non-real settings, builds the SDK client with `max_retries=0` and an HTTP client with `follow_redirects=False` and `trust_env=False`, silences the SDK loggers, and logs one `app.ai` line per call (`stage=ai call=… outcome=… status=… duration_ms=…` plus token counts and stop; no content). `generate` returns `ConnectorReply.raw_json = "".join(texts)` over the reply's `text` content blocks (thinking and redacted-thinking blocks skipped; any other block kind turns `stop` into `other`); the strings come from the JSON-decoded reply envelope, so `raw_json` is the joined, decoded provider text, **not** the HTTP response bytes. `_classify` maps every `APIStatusError` other than the spend-limit cases and 429 to `ai_unavailable`, including a 3xx status.
   - **5a — SDK:** `anthropic` 2.3.0 runs `for retries_taken in range(max_retries + 1)` (`_base_client.py`), so one attempt with `max_retries=0`; the explicit `api_key` disables the credential chain; `ANTHROPIC_LOG` and `ANTHROPIC_CUSTOM_HEADERS` are refused by `config.py`.
   - **5b — HTTP client:** `follow_redirects=False`, so a 3xx reply is returned, not followed; `trust_env=False`, so no proxy from the environment; HTTP/2 is off (`http2=False` default) and the `h2` package is not installed; connect retries default to 0 (`httpcore2/_sync/connection.py`).
   - **5c — transport re-dispatch:** with HTTP/1.1, `httpcore2`'s pool re-dispatches a request only on `ConnectionNotAvailable`, raised before any request byte is sent (`http11.py`, `connection_pool.py`). Under HTTP/2 it can be raised after the request was sent (GOAWAY, `http2.py`); that path is unreachable while HTTP/2 is off. These statements are verified in the installed source, **not** by tests: the mock transport replaces the layer above `httpcore2`.
6. **Settings** (`config.py`): environment first, then `backend/.env`; keyword arguments passed to `Settings(...)` take precedence over both (pydantic-settings source order: init, environment, dotenv, secrets; not overridden by `Settings`). `load_settings(**overrides)` passes overrides to `Settings`; failures raise `SettingsRefused` with a fixed Norwegian message and no value. `anthropic_api_key` is a `SecretStr`. Declared defaults: `ai_provider` `anthropic`, `ai_model` `claude-haiku-5-5`, `ai_effort` `low`, `ai_max_tokens` 16000, `ai_timeout_seconds` 90, `ai_count_timeout_seconds` 20, `ai_call_cap` 20, `ai_token_margin` 1000, `max_upload_bytes` 10485760, `max_upload_overhead_bytes` 65536, `max_pdf_pages` 80, `max_text_chars` 200000, `max_input_tokens` 60000, `allowed_origin` `http://localhost:3000`.
7. **Demo inputs and sample** (`api/demo.py`, `samples.py`, `stage3_prompt.py`): `read_generation_inputs` takes keyword-only arguments; the demo calls `read_generation_inputs(course_code=None, detail_level="standard", output_language="nb")`. `SAMPLES_DIR` is derived from the module's location; sample `SAMPLES_DIR / "innkjop-og-lager.pdf"`, pinned SHA-256 `2e831fac413529b552fe97dae13b58f41947d2e99f41b306a3e3cd8686f45e63` (`samples/PROVENANCE.md`, `tests/test_sample_pdf.py`); text pages 1, 2, 3, 5, 6; page 4 image-only. `.gitattributes` marks `*.pdf` binary.
8. **`DemoConnector(path)`** reads the fixture with `read_text(encoding="utf-8")` (strict decoding, universal newlines) on every call and returns it with `stop="complete"` and zero tokens.
9. **`scripts/write_fixtures.py`** is run as `uv run python -m scripts.write_fixtures` from `backend/`; `default_settings()` passes every field explicitly at its default with `_env_file=None`, so neither the environment nor `backend/.env` changes it; `encode(value)` is `json.dumps(value, ensure_ascii=False, indent=2) + "\n"` in UTF-8. pytest has `pythonpath = ["."]` in `backend/`; `scripts` is a namespace package; `tests/test_demo.py` imports `scripts.write_fixtures`.
10. **Existing fixture tests** (`tests/test_demo.py`), unchanged by this story. `entries()` yields the summary and the 15 items; `texts()` yields every value of every entry except `pages`. Rules: `AiOutput` validates; `status` `ok`; exactly 5 flashcards, 5 quiz items, 5 key concepts; key sets exactly `{status, summary, flashcards, quiz, key_concepts}`, `{text, pages}`, `{front, back, pages}`, `{question, answer, pages}`, `{term, explanation, pages}` (`test_fixture_shape`); every text passes `is_valid_result_text`, has no character of Unicode category `Cc`, and no match of `[<>`]|\*\*` (`test_fixture_text`); every entry's pages, the summary included, non-empty, strictly ascending, within {1, 2, 3, 5, 6}, never 4 (`test_fixture_pages`); all five text pages cited (`test_fixture_coverage`); at least one lower-case `æ`, `ø` or `å` in the texts (`test_fixture_language`); UTF-8, no BOM, no CR, exactly one final newline after CRLF normalisation (`test_fixture_encoding`); validated pages equal raw pages (`test_no_silent_removal_*`); `PROVENANCE.md` carries the fixture's LF-normalised SHA-256 and the TEMPORARY heading (`test_provenance`); `demo-response.json` equals the rendered demo reply (`test_response_fixture*`). The prompt asks for **at least** 5 items per list (`stage3_prompt.py`); Gate 3 requires at least 5, filters unsupplied pages and allows empty summary pages (`stage5_gates.py`); Gate 2 parses with `json.loads`, which accepts duplicate keys (last wins) and `NaN`/`Infinity`.
11. **Line endings:** `core.autocrlf=true` in this repository; `samples/demo-ai-output.json` is stored with LF and checked out with CRLF (126 CR in the working tree at `6249f8f`); `PROVENANCE.md` records the LF-normalised hash `cc18e9f2…`.
12. **Test isolation** (`tests/conftest.py`): every settings environment variable and `ANTHROPIC_*` removed (not `CI` or `GITHUB_ACTIONS`); `env_file` pointed at an absent file; `httpx2` transports refuse and fail the test unless marked `network_refusal_expected` (in-process only); `app.main` must never be imported. `tests/test_real_connector.py` injects an `httpx2.MockTransport` by replacing `app.connectors.real._http_client`; `tests/_fakes.py` has `FAKE_KEY`; `tests/_fake_connectors.py` has `FakeConnector`. `configure_logging()` (`api/errors.py`) gives `app.ai` and `app.errors` their own handler with `propagate=False`, so `caplog` does not see them unless a handler is attached to those loggers directly.
13. **CI** (`.github/workflows/ci.yml`): on pull requests only; backend `uv run pytest`; frontend `npm ci`, `npm test`, `npm run build`; GitHub Actions sets `CI=true`. Nothing in `backend/app/` imports `scripts`. **`.gitignore`** has no rule for a recordings folder or promotion temporary files.
14. **Python** 3.13.7 (`backend/.python-version`): `Path.is_junction()` exists; on Windows `os.lstat` reports `st_file_attributes` with `FILE_ATTRIBUTE_REPARSE_POINT`; `os.replace` is documented as atomic on POSIX; on Windows it uses `MoveFileExW` with replace-existing and is not documented as atomic.

## Decisions

- **D1 — one module, two commands.** `backend/scripts/record_fixture.py`, run from `backend/` as `uv run python -m scripts.record_fixture record` and `uv run python -m scripts.record_fixture promote <candidate-file>`. The commands share no state; `record` never writes `samples/` and `promote` never contacts a provider. Production paths are module constants fixed from the module's own location, never from the working directory or the environment: `BACKEND_DIR = Path(__file__).resolve().parents[1]`, `RECORDINGS_DIR = BACKEND_DIR / "recordings"`, and the sample and fixture paths from `app.samples` (`SAMPLES_DIR`, `SAMPLE_PDF`, `DEMO_FIXTURE`). Every external dependency (environment, interactivity, input, output, clock, random source, paths, settings loader, runner builder, file-system operations) is a keyword parameter of the command functions with the production value as default, so tests inject fakes and temporary paths; `main(argv)` passes only the candidate argument and never path overrides.
- **D2 — wrapper parameter in `build_real_runner`** (Q2). New signature `build_real_runner(settings, guard, *, wrap_connector=None)`. Order: `refuse_unsafe_sdk_environment()`, import, `inner = RealConnector(settings)`, then, only when `wrap_connector` is given, `connector = wrap_connector(inner)`; a result that is not a `Connector` (runtime protocol check) raises `TypeError` and no runner is built. The runner gets the same `settings` object as `RealConnector`. Without the argument the behaviour and the returned object are exactly as before; `create_app` is not changed and never passes it. No other change to `application.py`.
- **D3 — the recording wrapper.** A private class in the script wraps the inner connector. It starts **disarmed**: any call while disarmed raises `RuntimeError` without calling the inner connector. After approval it is armed and allows exactly one `count_input_tokens` and one `generate`; a second call of either raises `RuntimeError` without calling the inner connector. It returns the inner results unchanged (the same `ConnectorReply` object), keeps the reply in memory, records the counted tokens and whether `generate` was invoked, and never logs or prints.
- **D4 — forced settings and once per process** (Q3). `record` loads settings once with `load_settings(ai_mode="real", ai_call_cap=1)`; these keyword arguments override the environment and `backend/.env` (fact 6); every other value comes from the environment and `backend/.env` as for the backend; the key is never read by the script itself. The same object goes to `build_real_runner` (and so to connector and runner). A fresh `PassGuard` per command. A module attribute `_RECORD_STARTED` is set to `True` as the first action of `record` and never reset by production code; when it is already `True`, `record` is refused before anything else. Tests reset it with an autouse fixture (D14); the repeated-run test sets it explicitly.
- **D4a — approved settings only** (QA1). After loading, `record` compares these settings with their declared defaults read from `Settings.model_fields` (fact 6), not with copied constants: `ai_provider`, `ai_model`, `ai_effort`, `ai_max_tokens`, `ai_timeout_seconds`, `ai_count_timeout_seconds`, `ai_token_margin`, `max_upload_bytes`, `max_pdf_pages`, `max_text_chars`, `max_input_tokens`. The comparison is by value (`!=`), not by type: the declared default `90` and a loaded `90.0` for `ai_timeout_seconds` are equal and do not refuse. (D11's type-strict equality applies only to the JSON comparison of promotion.) Any difference refuses before the approval prompt, printing only the setting names. A change of a declared default in `config.py` changes what D4a accepts; such a change is itself a reviewed code change (see "Residual risks"). `ai_mode` and `ai_call_cap` are forced; `anthropic_api_key`, `allowed_origin` and `max_upload_overhead_bytes` may differ (key needed; the others do not affect a sample pass).
- **D5 — approval before any provider contact** (Q1, QA2). After the local checks and before `run_pass`, the script prints a summary without secrets (mode `real`, model, effort, `max_tokens`, token ceiling and margin, call cap 1, "API key: present" (never the value), sample file name and SHA-256, inputs `standard`, `nb`, no course code) and states that one approval allows one token count (free, sends the document) and one paid generation, with no retry. Approval is the exact, case-sensitive input `RECORD`; anything else, including empty input, other case, surrounding spaces, end of input or Ctrl+C, declines. Declining makes zero connector calls and sends nothing.
- **D6 — CI and interactivity** (Q7). Before reading any settings, loading the sample or building a connector, both commands refuse when the environment variable `CI` or `GITHUB_ACTIONS` is set to a non-empty value, or when standard input or standard output is not an interactive terminal (`isatty()`). Under Git Bash's mintty without ConPTY, `isatty()` may be false and both commands then refuse; the docstring says to run them from PowerShell or Windows Terminal (D15).
- **D7 — sample pin** (Q8). Both commands read the sample once into memory and compare the SHA-256 of its raw bytes (a binary file, fact 7) with the pinned value; a mismatch refuses. `record` passes exactly those bytes to `run_pass`. `promote` checks the sample again immediately before writing.
- **D8 — candidate and metadata files** (Q4, Q10). See "Candidate and metadata contracts" and "File-system outcomes". Names are chosen and checked **before** the approval prompt; if either file exists, `record` refuses. Each file is created exclusively (`os.open` with `O_CREAT | O_EXCL | O_WRONLY`, plus `O_BINARY` where defined), written in full, flushed and synced with `os.fsync`; nothing is ever overwritten. Raw candidate first, then metadata. If writing either file fails or is interrupted, the files this attempt created are deleted; a candidate counts as complete only with matching metadata, and `promote` refuses anything else. Failed or interrupted passes write nothing (Q10): only the code, token counts and duration are printed.
- **D9 — compatibility report** (Q6). After a successful pass, `record` computes the checks C0–C7 (see contracts) on the raw candidate and prints and stores only booleans. A candidate that fails any of them is still written for review, with a printed warning that `promote` will refuse it while the check fails. The metadata's `compatibility` is a **historical record** of the result at recording time; it never decides anything. `promote` recomputes C0–C7 on the candidate and requires all to pass; no metadata edit can change that outcome. The checks are implemented in the script and mirror fact 10 exactly; `test_demo.py` is neither changed nor imported.
- **D10 — promotion** (Q5). See "Promotion flow". It requires no key and no provider: settings come from `scripts.write_fixtures.default_settings()` (demo mode, environment and `.env` ignored), the pass runs on an in-memory connector that returns the candidate text exactly as `DemoConnector` would read the file (strict UTF-8 decoding, then universal-newline translation), and the promote path never imports `app.connectors.real` or the SDK. Confirmation is the candidate's **full** SHA-256 as printed (64 lower-case hexadecimal characters, exact); anything else declines.
- **D11 — mechanical re-serialisation** (Q5, QA4). The fixture written is `json.dumps(value, ensure_ascii=False, indent=2) + "\n"` encoded as UTF-8 without BOM, LF only, where `value` is the candidate parsed by the strict parser of C0. Key order is kept as received (no sorting). Semantic equality is proved before confirmation by a recursive comparison that requires, at every level, the identical Python type (`type(a) is type(b)`, so `1`, `1.0` and `True` differ), equal object key sequences in the same order, equal list lengths in the same order, and equal scalar values, between the strict parse of the raw candidate and the strict parse of the canonical bytes; and Gates 1–3 on the canonical text give a `ValidatedResults` equal to the one from the raw text. The raw candidate is never changed; its SHA-256 stays in the metadata and is printed with the canonical SHA-256 for Story 3.2's provenance note.
- **D12 — output, errors, interruption and exit codes** (QA3). The script prints only fixed English messages, file names, hashes, counts, booleans, setting names, codes, token counts and durations. `main` handles `PassFailure` (prints its code), `SettingsRefused` (prints its fixed message), `KeyboardInterrupt` (explicitly, per phase, see the flows) and any other `Exception` (prints `internal error: <exception class name>`); no traceback and no exception message is ever printed. **Top-level interruption fallback** (R389-04): a `KeyboardInterrupt` that no phase handles (for example a second Ctrl+C during a cleanup, a re-read or a restore) is caught by `main`; it exits 2 when the command has neither contacted the provider nor created, changed or deleted any file (the empty recordings folder excepted), and otherwise exits 5 with the D19 diagnostics, without a traceback. The phase-specific outcomes of the flows take precedence wherever a phase completes its handling. `SystemExit` and other `BaseException` subclasses are not caught; `try/finally` blocks still run their cleanup for them. Exit codes, the same meaning for both commands:
  - **0** — success.
  - **2** — refused or cancelled before any provider contact (`record`) or before any change to the fixture (`promote`); nothing written by the command except possibly the empty recordings folder.
  - **3** — `record` only: the pass ended without a candidate after approval; the provider may have been contacted and a paid call may have been made.
  - **4** — a file operation failed or was interrupted and the cleanup is complete and verified: no file of this attempt remains (`record`), or the fixture's bytes equal the original bytes (`promote`).
  - **5** — state not verified: a cleanup or restore could not be completed or verified, or an unexpected exception occurred. The script prints the paths to inspect and states that manual inspection is required before any further run.
- **D13 — logging.** `record` calls `configure_logging()` (`app.api.errors`) so the connector's `app.ai` lines appear on standard error as in the backend; the script itself logs nothing. `promote` makes no provider call and so produces no `app.ai` line.
- **D14 — test isolation.** Tests use `FakeConnector`, or `RealConnector` on an `httpx2.MockTransport` through `_http_client` (fact 12), with `FAKE_KEY` and `make_settings`; recordings directory, fixture path and sample path are `tmp_path` paths (the sample is a copy of the real one; fixture copies are tested both with LF and with CRLF bytes). Autouse fixtures in the test module: (a) monkeypatch `_RECORD_STARTED` to `False` before each test; (b) assert that the real `samples/demo-ai-output.json`, `samples/PROVENANCE.md`, `samples/demo-response.json` (raw bytes) and the existence and listing of `backend/recordings/` are identical before and after each test. Privacy tests attach their own handlers directly to the `app.ai` and `app.errors` loggers (as `test_real_connector.py` does) and also capture standard output and error.
- **D15 — documentation** (Q9). The module docstring documents both commands, the approval word `RECORD`, the full-hash confirmation, the files written, the exit codes, that `record` makes one token count and one paid call, that the safeguards are not a budget guarantee, and to run from PowerShell or Windows Terminal (Git Bash may be detected as non-interactive). No README change.
- **D16 — spending language** (R387-15). The approval, the forced cap of 1, the once-per-process rule, the cost gate and the paid-call counter are spending safeguards, not budget guarantees. The Anthropic Console's spend limits and the prepaid credit with automatic top-up off are external limits that also apply across restarts; whether and when they stop a request, including one already in progress, was not verified in this project. One attempt is bounded in tokens, not money: at most one counted input with count plus margin within the 60,000-token ceiling (the count is the provider's estimate) and at most 16,000 output tokens (`max_tokens`, including thinking). No amount of money is stated or promised.
- **D17 — paths, symlinks and junctions** (R387 residuals, Q4). Before use, each of these must be the expected kind of entry and must not be a symbolic link, a junction or any other reparse point (checked with `os.lstat`: `stat.S_ISLNK`, `Path.is_junction()`, and on Windows `st_file_attributes & FILE_ATTRIBUTE_REPARSE_POINT`): the recordings folder (a directory; created with `mkdir` if absent, then checked), the candidate and metadata files (regular files), the samples folder and the fixture (a directory and a regular file), and the sample PDF (a regular file). In addition the resolved path (`resolve(strict=True)`) must equal the expected location: the recordings folder resolves to `BACKEND_DIR.resolve() / "recordings"`, a candidate's resolved parent is the resolved recordings folder, and the fixture resolves to `SAMPLES_DIR.resolve() / "demo-ai-output.json"`. Any mismatch refuses (exit 2).
- **D18 — line endings** (R387-02). Two kinds of comparison are kept apart. **Raw-byte integrity:** the fixture's original bytes F0 are kept exactly as read (with their line endings); "unchanged" and "restored" always mean byte-identical to F0; the re-check before writing compares raw bytes; the post-write check compares the written raw bytes with the canonical bytes. **Normalised content:** the "no change" decision and every printed fixture SHA-256 use the LF-normalised content (CRLF replaced by LF, as the fixture tests do), so the hashes match `PROVENANCE.md`. Candidate hashes are always over the raw candidate bytes.
- **D19 — file-system outcomes** (R387-13, R389-03). Every write, replace, cleanup and restore ends in exactly one of these reported outcomes: **cleanup complete** (no file of the attempt remains; exit 4), **cleanup failed** (named files remain; exit 5), **restored** (fixture bytes verified equal to F0 by a re-read; exit 4), **state unknown** (a change to the fixture was attempted, a restore was required, and the fixture's bytes could not afterwards be verified equal to F0; exit 5). A promotion whose written bytes and demo pass are both verified is a success (exit 0), never "state unknown"; a fixture verified equal to the canonical bytes while a required restore failed is "state unknown", because it is not F0. An outcome is reported as complete or restored only after a successful re-read. Every exit 5 prints, without contents, the path of the fixture or candidate concerned and of every temporary or partial file created by the current run that still exists (including the restore's own temporary file); it stops the command and requires manual inspection.

## Control flows

### Recording flow (`record`)

1. If `_RECORD_STARTED` is `True`: refuse (exit 2). Otherwise set it.
2. CI or non-interactive (D6): refuse (exit 2). Nothing read yet.
3. Check the sample's path (D17); read it once; SHA-256 against the pin (D7); mismatch: refuse (exit 2).
4. Create or check the recordings folder (D17); choose the candidate and metadata names from the UTC clock; either name exists: refuse (exit 2).
5. Load settings once, forced `ai_mode="real"`, `ai_call_cap=1` (D4); `SettingsRefused`: print its fixed message (exit 2). D4a check (exit 2).
6. `configure_logging()`; build the runner with `build_real_runner(settings, PassGuard(), wrap_connector=<disarmed wrapper>)` (D2, D3). No network.
7. Print the summary and ask (D5). Not `RECORD`, end of input or Ctrl+C: "cancelled, nothing sent" (exit 2).
8. Arm the wrapper; `run_pass(sample_bytes, "innkjop-og-lager.pdf", read_generation_inputs(course_code=None, detail_level="standard", output_language="nb"), "sample")` exactly once. Inside: cap check, token count, ceiling, paid-call count, generate, Gates 1–3.
9. `PassFailure`: print the code and, if known, counted tokens; write nothing (exit 3). Ctrl+C during the pass: print "interrupted; nothing written"; if the wrapper shows that `generate` was invoked, add "a paid call may have been made; check the Console" (exit 3). Another exception: `internal error: <class>` (exit 5, nothing written).
10. Success: compute C0–C7 (D9); write the raw candidate, then the metadata (D8). On a write failure or Ctrl+C during writing: delete the files this attempt created and re-check that they are gone — cleanup complete (exit 4; the paid output is lost and is not printed) or cleanup failed (exit 5, the remaining file names printed; `promote` refuses a candidate without valid metadata).
11. Print the file names, the candidate SHA-256, token counts, item counts, C0–C7 and, if any check failed, the warning (exit 0).

### Promotion flow (`promote <candidate-file>`)

1. CI or non-interactive (D6): refuse (exit 2).
2. Check the argument: it is a path (absolute, or relative to the working directory) to the candidate file; its final name matches `^candidate-\d{8}T\d{6}Z\.json$`; the entry is a regular file whose resolved parent is the resolved recordings folder; every D17 check applies to it, its metadata file and the recordings folder; else refuse (exit 2).
3. Read the candidate bytes (B0) and the metadata bytes (M0) once; validate the metadata contract and its consistency with B0 (integrity checks I1–I8); else refuse (exit 2).
4. Check the sample's path, read it once, SHA-256 against the pin (D7); else refuse (exit 2).
5. Check the fixture's path (D17) and read its raw bytes (F0).
6. Recompute C0 on B0 (strict parse); run one pass in demo settings on the in-memory connector over B0's decoded text with the sample bytes (D10); `PassFailure`: refuse with its code (exit 2).
7. Recompute C1–C7 on B0; any false: refuse, "incompatible with the existing fixture tests" with the failing check names (exit 2).
8. Build the canonical bytes (D11) and prove semantic equality; if the canonical bytes equal F0's LF-normalised content (D18): "no change", exit 2 without writing.
9. Print candidate SHA-256 (raw bytes), canonical SHA-256, current fixture SHA-256 (LF-normalised, D18), item counts and C0–C7; ask for the candidate's full SHA-256 (D10). Anything else, end of input or Ctrl+C: "cancelled, fixture unchanged" (exit 2).
10. Re-read candidate, metadata, fixture and sample and re-check their paths (D17); each must equal B0, M0, F0 (raw bytes) and the pin; else refuse, fixture unchanged (exit 2).
11. Write the canonical bytes to a new temporary file in the fixture's folder named `.demo-ai-output.json.<32 random lower-case hexadecimal characters>.promote-tmp` (exclusive create, flush, `os.fsync`), then `os.replace` it onto the fixture. Temporary files left by earlier runs have other names, never block this run, are never touched, and are reported by count only. If writing the temporary file or `os.replace` fails (including a Windows `PermissionError` when the fixture is locked) or is interrupted by Ctrl+C before `os.replace` returns: re-read the fixture; equal to F0 → delete this run's temporary file → cleanup complete (exit 4) or cleanup failed (exit 5); equal to the canonical bytes → continue with the restore of step 12; anything else → state unknown (exit 5).
12. Verify: the fixture's raw bytes equal the canonical bytes, and a demo pass through `DemoConnector(fixture_path)` on the sample succeeds with results equal to step 6. On a verification failure, or Ctrl+C after `os.replace` returned and before verification completed: restore F0 by the same temporary-file procedure (a new temporary file with its own random name) and re-read — equal to F0 → restored (exit 4); otherwise state unknown (exit 5, D19), even when the re-read shows the canonical bytes. A Ctrl+C during the restore ends in the same re-read and outcome. Exit 5 names every remaining temporary file of this run (D19).
13. Print the new fixture SHA-256 (LF-normalised) and that `PROVENANCE.md` and `samples/demo-response.json` are now out of date and the existing tests will fail until Stories 3.2 and 3.3 update them (exit 0).

## Candidate and metadata contracts

**Location:** `RECORDINGS_DIR` = `backend/recordings/` (Git-ignored, never committed; outside `samples/`, so the demo can never load it).

**Names:** candidate `candidate-<UTC YYYYMMDDTHHMMSSZ>.json` (pattern `^candidate-\d{8}T\d{6}Z\.json$`); metadata: the candidate's name with the final `.json` replaced by `.meta.json`.

**Candidate:** exactly `reply.raw_json.encode("utf-8")`, where `raw_json` is the joined, decoded text of the reply's text blocks (fact 5); no BOM added, nothing normalised, nothing appended.

**Metadata:** UTF-8 JSON, `ensure_ascii=False`, `indent=2`, LF, one final newline, exactly these keys and no others:

| Key | Value |
|---|---|
| `format` | `"g42-fixture-candidate/1"` |
| `candidate_file` | the candidate's file name |
| `candidate_sha256` | SHA-256 (lower-case hexadecimal) of the raw candidate bytes |
| `candidate_bytes` | length of the raw candidate bytes |
| `recorded_at_utc` | time the reply was received, `YYYY-MM-DDTHH:MM:SSZ` |
| `model`, `effort`, `max_tokens` | from the settings used |
| `inputs` | exactly `{"detail_level": "standard", "output_language": "nb", "course_code": null}` |
| `sample_file`, `sample_sha256` | `"innkjop-og-lager.pdf"`, the pinned SHA-256 |
| `stop` | `"complete"` |
| `counted_input_tokens`, `input_tokens`, `output_tokens` | non-negative integers: the token count's result; from the reply |
| `gates` | `"passed"` |
| `item_counts` | exactly `{"flashcards": int, "quiz": int, "key_concepts": int}` |
| `compatibility` | exactly `{"C0": bool, …, "C7": bool}`; historical, never decides (D9) |

No text from the document or the reply, no key, no path.

**Compatibility checks** (on the raw candidate; the same functions in `record` and `promote`; C1–C7 mirror fact 10 without importing tests; C1–C7 are false when C0 is false):

| Check | Rule |
|---|---|
| C0 | strict parse: UTF-8 decoding without errors; no BOM; JSON parsed with duplicate object keys refused (`object_pairs_hook`), `NaN`, `Infinity`, `-Infinity` refused (`parse_constant`), and every number written with a fraction or an exponent refused (`parse_float`, so `1.0`, `1e5` and `1E0` are refused; `-0` is the integer 0); every string (keys and values) encodable as UTF-8 (no lone surrogates); the top level is an object. Justified by AD-9 and `AiOutput`, whose values are only strings and integers |
| C1 | `status` is `"ok"`; key sets exactly `{status, summary, flashcards, quiz, key_concepts}`, summary `{text, pages}`, each flashcard `{front, back, pages}`, each quiz item `{question, answer, pages}`, each key concept `{term, explanation, pages}`; exactly 5 flashcards, 5 quiz items, 5 key concepts; `AiOutput` validates |
| C2 | for every entry (summary and 15 items), every value except `pages`: `is_valid_result_text` is true, no character has Unicode category `Cc`, no match of `[<>`]|\*\*` |
| C3 | for every entry, the summary included: `pages` non-empty and strictly ascending |
| C4 | every page of every entry within the sample's text pages {1, 2, 3, 5, 6} |
| C5 | the union of all entries' pages equals {1, 2, 3, 5, 6} |
| C6 | at least one lower-case `æ`, `ø` or `å` in the texts of C2 |
| C7 | the validated pages from the pass equal the raw pages, entry by entry in order (no silent removal) |

The fixture-encoding rule of `test_fixture_encoding` is met by construction (D11); `test_provenance`, `test_provenance_citation_table` and `test_response_fixture*` fail by design after a promotion until Stories 3.2 and 3.3 update their files (F1).

**Integrity checks** (promotion, step 3):

| Check | Rule |
|---|---|
| I1 | names as in "Names"; the metadata file exists next to the candidate and passes the C0 strict parser as an object |
| I2 | exactly the contract keys; `format` is `"g42-fixture-candidate/1"`; nested key sets of `inputs`, `item_counts`, `compatibility` exact; every value of the type in the contract |
| I3 | `candidate_file` equals the candidate's name |
| I4 | `candidate_sha256` and `candidate_bytes` equal those of B0 |
| I5 | `sample_file` and `sample_sha256` equal the pinned sample |
| I6 | `inputs`, `stop`, `gates` equal the contract values |
| I7 | `model`, `effort`, `max_tokens` equal the declared defaults of `ai_model`, `ai_effort`, `ai_max_tokens` (QA1, D4a) |
| I8 | `recorded_at_utc` has the contract format; `compatibility` and `item_counts` are well-formed but never decide (D9) |

## Failure-handling matrix

Exit codes as defined in D12; file-system outcomes as in D19.

| Situation | Provider contact | Paid call | Files left | Exit | Printed |
|---|---|---|---|---|---|
| `record` again in one process | no | no | none | 2 | refused |
| CI or not interactive | no | no | none | 2 | refused |
| sample, recordings folder or other path fails D17; sample hash mismatch | no | no | none, or the empty recordings folder | 2 | refused, the check's name; hashes for a mismatch |
| candidate or metadata name exists | no | no | existing files untouched | 2 | refused |
| settings refused (no key, invalid) | no | no | recordings folder only | 2 | fixed `SettingsRefused` message |
| a D4a setting differs from its default | no | no | recordings folder only | 2 | names of the differing settings, never values |
| approval not `RECORD`, empty, end of input, Ctrl+C at the prompt | no | no | recordings folder only | 2 | cancelled, nothing sent |
| cap reached (cannot occur with a fresh guard and cap 1; covered by test) | no | no | none | 3 | `session_call_limit_reached` |
| token count fails | count only | no | none | 3 | `ai_unavailable` |
| tokens over ceiling | count only | no | none | 3 | `file_too_large` (`tokens`) |
| generation error (timeout, connection, 5xx, 3xx, 429, credits) | yes, one generation request | possibly | none | 3 | the connector code |
| Gate 1–3 failure, `insufficient_content` | yes | yes, one | none | 3 | the code |
| Ctrl+C during the pass | possibly | possibly | none | 3 | interrupted; "may have been paid" if `generate` was invoked |
| unexpected exception during the pass | possibly | possibly | none | 5 | `internal error: <class>` |
| candidate or metadata write fails or Ctrl+C while writing | yes | yes, one | none (cleanup complete) | 4 | write failed; output lost |
| as above, cleanup fails | yes | yes, one | named incomplete files | 5 | manual inspection; `promote` refuses them |
| success | yes | one | candidate + metadata | 0 | names, hash, tokens, counts, C0–C7 |
| `promote`: CI, not interactive, path, name, integrity, sample, strict parse, gates, compatibility, no change, wrong confirmation, end of input, Ctrl+C at the prompt, changed between steps | never | never | fixture byte-identical to F0 | 2 | refused or cancelled; fixture unchanged |
| `promote`: temporary write or `os.replace` fails or is interrupted, fixture still F0 | never | never | none (own temporary file removed) | 4 | fixture unchanged |
| as above, own temporary file cannot be removed | never | never | named temporary file (Git-ignored) | 5 | fixture unchanged; manual inspection |
| `promote`: verification fails or Ctrl+C after the replace; restore verified | never | never | fixture byte-identical to F0 | 4 | restored |
| `promote`: a required restore fails or is interrupted and the fixture is not verified equal to F0 | never | never | fixture state unknown; named temporary files of the run | 5 | state unknown; paths to inspect, never contents |
| `promote`: success | never | never | fixture replaced | 0 | hashes; follow-up notice |
| either command: Ctrl+C not handled by a phase, before any provider contact or file change | no | no | none, or the empty recordings folder | 2 | interrupted, nothing changed |
| either command: Ctrl+C not handled by a phase, after provider contact or a file change | possibly | possibly | as re-read | 5 | D19 diagnostics; manual inspection |
| either command: unexpected exception | depends | depends | as re-read | 5 | `internal error: <class>` |

## Security, privacy and spending safeguards

- **Spending (D16):** approval before any provider contact (D5); forced cap 1, a fresh `PassGuard` and once per process (D4); approved settings only (D4a); the wrapper allows one count and one generate (D3); the cost gate, ceiling and counter of `run_pass` unchanged; one SDK attempt, no redirect, no proxy (facts 5a, 5b); no loop, no retry. These are safeguards, not budget guarantees; the Console limits and prepaid credit are external limits whose enforcement was not verified here; bounds are stated in tokens, never in money.
- **Retries and resubmission:** the connector is invoked at most once per method (D3, tested); the SDK sends one HTTP request per invocation, including on 3xx, 429, 5xx, timeout and connection errors (tested with the mock transport); the transport does not re-dispatch a sent HTTP/1.1 request (fact 5c, verified in source, not testable here). If a future change enabled HTTP/2, fact 5c would no longer hold; this story does not enable it.
- **Key:** read only by `Settings` from the environment or `backend/.env`; never read, printed or written by the script; the summary says only "present". `SettingsRefused` messages carry no value; `Settings` and its key are never printed (the key is a `SecretStr`).
- **Privacy:** no document text, AI output or key on standard output, standard error, in logs, the metadata, exception output or tracebacks (D12). The raw candidate holds the AI output about the developer's own sample and stays in the Git-ignored folder (AR-20). Failed output is discarded (Q10).
- **Repository:** `record` never writes `samples/`; `promote` writes only `samples/demo-ai-output.json`, through its own Git-ignored temporary file in `samples/`; neither touches `PROVENANCE.md` or `demo-response.json`; paths are fixed from the module's location and links or junctions are refused (D17).
- **Isolation:** no endpoint, no import from `app/`, refused under CI (D6).

## Automated test matrix

All in `backend/tests/test_record_fixture.py`; fakes or a mock transport only; temporary paths; no key; no network; no paid call. "Byte-identical" compares raw bytes.

| Row | Case | Expected |
|---|---|---|
| T1 | `build_real_runner(settings, guard)` without wrapper | connector is a `RealConnector` whose settings object is the runner's; same behaviour as before |
| T2 | with `wrap_connector` | called once with the `RealConnector`; the runner uses its result; that `RealConnector`'s settings object is the runner's |
| T3 | wrapper returns a non-`Connector` | `TypeError`; no runner |
| T4 | unsafe SDK variable set | `SettingsRefused` before the wrapper is called |
| T5 | `create_app` in real mode (spy on `build_real_runner`) | called without `wrap_connector` |
| T6 | static checks | no module under `backend/app/` imports `scripts`; no route path or endpoint refers to the script; `ci.yml` does not mention `record_fixture` |
| T7 | `CI` or `GITHUB_ACTIONS` set (both commands) | refused, exit 2; settings loader, sample read and runner builder not called |
| T8 | standard input or output not interactive (both commands) | refused, exit 2, before settings |
| T9 | sample copy altered by one byte (both commands) | refused, exit 2; no settings, no connector call; fixture copy byte-identical |
| T10 | production settings loader with `AI_MODE=demo` and `AI_CALL_CAP=20` in the test environment (spy on `load_settings`) | called once with `ai_mode="real"`, `ai_call_cap=1`; the loaded object has `real` and 1; that object reaches `build_real_runner` |
| T11 | settings refused (no key) | fixed message only, exit 2, no connector built |
| T12 | QA1: each D4a setting changed in the environment; `allowed_origin` and `max_upload_overhead_bytes` changed; `AI_TIMEOUT_SECONDS=90` and `AI_COUNT_TIMEOUT_SECONDS=20` set (loaded as floats equal to the integer defaults) | the first refused before the prompt, exit 2, only the setting's name printed; the second and third not refused |
| T13 | declined: `""`, `"n"`, `"record"`, `" RECORD"`, `"RECORD "`, end of input, Ctrl+C at the prompt | zero count and generate calls; with `RealConnector` on the mock transport zero HTTP requests; nothing written; exit 2 |
| T14 | approved, `FakeConnector` returning the current fixture text | exactly one count and one generate; guard `paid_calls == 1`; candidate and metadata in the temporary recordings folder; fixture copy byte-identical; exit 0 |
| T15 | approved, `RealConnector` on the mock transport, reply with two text blocks and one thinking block | exactly two HTTP requests (count, messages); candidate bytes equal the two text blocks joined, UTF-8 |
| T16 | SDK attempts: messages reply 500, 529, 429, 400 credit message, 307 and 308 with a `Location` header, `ReadTimeout`, `ConnectError` | exactly one messages request each and no request to the `Location`; nothing written; exit 3 with the mapped code (`ai_unavailable` for 3xx) |
| T17 | count reply 401, 500, 307 with a `Location` header, and a `ReadTimeout` on the count | exactly one count request each, no request to the `Location`, zero messages requests; `ai_unavailable`; exit 3 |
| T18 | `record` with `_RECORD_STARTED` already `True`; and two calls in one test | refused, exit 2, zero calls |
| T19 | wrapper unit: disarmed call; second count; second generate | `RuntimeError`; inner connector not called |
| T20 | cost gate kept: count over ceiling; guard already at cap | `file_too_large` with zero generate; `session_call_limit_reached` with zero count |
| T21 | gate failures: stop `length`, `refusal`, `other`; invalid JSON; `insufficient_content`; 4 items; an item citing only page 4 | nothing written; code printed; exit 3 |
| T22 | connector errors on generate: `ai_unavailable`, `ai_rate_limited`, `ai_credits_exhausted` | nothing written; exit 3 |
| T23 | Ctrl+C during the count; during `generate`; another exception during the pass | nothing written; exit 3 (exit 5 for the other exception); "may have been paid" printed only in the `generate` case |
| T24 | candidate or metadata name already exists | refused before the prompt; existing files byte-identical; exit 2 |
| T25 | write failure (`OSError`) and Ctrl+C while writing the candidate and while writing the metadata; and the same with the cleanup's delete failing | no file of the attempt left, exit 4; with the failing delete exit 5 and the remaining file named |
| T26 | metadata contract | exact key sets and types; hashes and lengths match the candidate; inputs, sample, stop, tokens, counts; time format; no marker text from document or reply |
| T27 | C0–C7 on the current fixture text and on one variant per rule: duplicate key, `NaN`, a float page, a BOM, a lone surrogate escape (C0); 6 items, an extra key (C1); a `Cc` character, `**` (C2); empty summary pages, unsorted pages (C3); page 4 with page 2 (C4, C7); missing page 6 (C5); only upper-case `Æ` (C6) | all true for the fixture; the targeted check false for each variant (and the dependent ones as stated); the candidate still written if the gates pass; warning printed |
| T28 | promotion declined: wrong hash, 12-character prefix, upper-case hash, empty, end of input, Ctrl+C at the prompt | fixture byte-identical; no temporary file left; exit 2 |
| T29 | promotion confirmed, with the current fixture copy as LF and as CRLF | fixture equals the canonical bytes: UTF-8, no BOM, LF only, one final newline, letters not escaped, key order as in the candidate; candidate unchanged; candidate, canonical and LF fixture hashes printed; `DemoConnector` demo pass succeeds; exit 0 |
| T30 | promotion refused: I1–I8 each violated; C0–C7 recomputed false (with metadata saying true); gate failure; canonical equal to the current fixture copy in CRLF form | refused, exit 2, fixture byte-identical (CRLF kept) |
| T31 | promotion allowed although the metadata's `compatibility` is false while the recomputed checks are true | promoted, exit 0 (historical field does not decide) |
| T32 | changed between validation and writing: candidate, metadata, fixture, sample (changed from inside the prompt function) | refused, exit 2, fixture byte-identical |
| T33 | promotion temporary file: name matches `^\.demo-ai-output\.json\.[0-9a-f]{32}\.promote-tmp$` and the `.gitignore` pattern; stale temporary files present; writing the temporary file fails; `os.replace` raises `OSError` and `PermissionError`; Ctrl+C during `os.replace`; own temporary file cannot be deleted | stale files untouched and not blocking; fixture byte-identical and own temporary file removed (exit 4); undeletable temporary file named (exit 5) |
| T34 | after the replace: verification fails; Ctrl+C before verification completes; restore fails (fixture left with the canonical bytes); Ctrl+C during the restore; fixture matches neither F0 nor canonical; restore's own temporary file cannot be deleted | restored and byte-identical to F0, CRLF kept (exit 4); otherwise "state unknown" (exit 5) with the fixture path and every remaining temporary file of the run named and no file contents printed |
| T35 | promotion without key or provider: `subprocess.run([sys.executable, "-I", "-c", harness], cwd=<backend directory>, env=<sanitised>)`. The sanitised environment is built from scratch with only `SYSTEMROOT`, `PATH` and `TEMP`/`TMP` copied (needed by Python on Windows), plus `AI_MODE=real`; it therefore contains no `CI`, `GITHUB_ACTIONS`, `ANTHROPIC_*`, `PYTHON*` or settings variable in any letter case (asserted by the test before the run). The harness puts the backend directory on `sys.path`, sets `Settings.model_config["env_file"]` to a path inside a fresh temporary directory that is asserted not to exist, wraps `builtins.open`, `io.open` and `pathlib.Path.open`/`read_bytes`/`read_text` to record any access to the real `backend/.env`, installs a guard on `socket.socket.connect`, `connect_ex` and `socket.create_connection` that records and refuses, calls the promote function with injected interactivity, confirmation input and temporary paths, and prints a JSON result | exit 0 on a temporary fixture; no access to `backend/.env` recorded; no socket connection attempted; `anthropic` and `app.connectors.real` not in `sys.modules` after the call (`httpx2` may be imported through `scripts.write_fixtures` and FastAPI's `TestClient`, so it is not asserted); no key in the environment or the settings used |
| T36 | recursive equality (D11) | `1`, `1.0` and `True` differ; a different key order differs; a different list order differs; the canonical round trip of the current fixture is equal |
| T37 | paths (D17): production constants derived from the module location; recordings folder that is a file; recordings folder and candidate as symbolic links (where the platform permits creating them, otherwise skipped with a reason); recordings folder as a junction (Windows only, created with `_winapi.CreateJunction`); a reparse-point attribute (injected `lstat` result); candidate outside the folder or given with `..`; fixture as a symbolic link | each refused, exit 2, nothing written; the target of a link untouched |
| T38 | privacy: markers in the reply text, in exception messages and `FAKE_KEY` in settings, over success and every failure, with handlers attached directly to `app.ai` and `app.errors` | positive control: in the approved cases run with `RealConnector` on the mock transport (which logs; `FakeConnector` does not), the `app.ai` handler received the expected `stage=ai` lines, so the leakage assertions are not vacuous; `app.errors` has no positive control because the script never logs there and runs no HTTP route, so its handler must stay empty; no marker on standard output, standard error, either handler or the metadata; no `Traceback`; an unexpected exception prints only its class name (exit 5); `SystemExit` raised inside is not swallowed |
| T39 | real repository files and once-per-process flag (D14 autouse fixtures) | `samples/demo-ai-output.json`, `PROVENANCE.md`, `demo-response.json` raw bytes and `backend/recordings/` unchanged by the module; each test starts with `_RECORD_STARTED` false |
| T40 | `.gitignore` and docstring | `.gitignore` contains `/backend/recordings/` and `/samples/.*.promote-tmp`; the docstring names both commands, `RECORD`, the full-hash confirmation, the one count and one paid call, the exit codes, "not a budget guarantee", and PowerShell or Windows Terminal |
| T41 | regression | full backend suite and frontend suite pass unchanged; CI green on the pull request |
| T42 | top-level interruption fallback (D12): Ctrl+C injected where no phase handles it — before the sample is read; during record's cleanup delete and its re-check; during promote's re-read after a failed replace; during the restore's re-read | before any provider contact or file change: exit 2; otherwise exit 5 with the D19 paths; never a `Traceback`; `SystemExit` injected at the same points propagates |

## Requirements proposed for freezing

| Row | Requirement | Tests |
|---|---|---|
| RF1 | `record` generates only through one `run_pass` on the sample with `read_generation_inputs(course_code=None, detail_level="standard", output_language="nb")` and `source="sample"`; no stage function is called directly and no pipeline logic is duplicated | T14, T15 |
| RF2 | `build_real_runner` gains only the optional keyword-only `wrap_connector`; without it nothing changes; with it the same settings object reaches connector and runner; `create_app` never passes it | T1–T5 |
| RF3 | no endpoint; nothing in `backend/app/` imports the script; CI never runs it | T6 |
| RF4 | both commands refuse under CI or without interactive input and output, before settings, sample or connector | T7, T8 |
| RF5 | the sample's full SHA-256 over its raw bytes is checked before recording and before promotion, and again before the promotion writes | T9, T32 |
| RF6 | `record` loads settings once with `ai_mode="real"`, `ai_call_cap=1`, overriding the environment and `.env`; a fresh `PassGuard`; at most one `record` per process | T10, T11, T18 |
| RF7 | `record` refuses unless the D4a settings equal their declared defaults; only setting names are printed | T12 |
| RF8 | explicit, exact, case-sensitive approval `RECORD` before any provider contact, including the token count; anything else makes zero connector calls and zero HTTP requests | T13 |
| RF9 | one approved attempt invokes the connector at most once per method; at the SDK and HTTP-client level it sends at most one count request (tested for 401, 500, 307 and a timeout) and at most one generation request (tested for 3xx, 429, 5xx, a credit refusal, timeout and connection errors), never following a redirect; the absence of transport re-dispatch for HTTP/1.1 is source-verified (fact 5c, re-read per V1), with HTTP/2 off | T13–T17, T19 |
| RF10 | the cost gate, ceiling and paid-call counter of `run_pass` apply unchanged | T20 |
| RF11 | success writes the raw candidate (`raw_json` encoded as UTF-8) and separate content-free metadata to the Git-ignored `backend/recordings/` only | T14, T15, T26, T40 |
| RF12 | files are created exclusively and never overwritten; a failed or interrupted write ends in "cleanup complete" (exit 4) or "cleanup failed" with the files named (exit 5) | T24, T25 |
| RF13 | any pass failure or interruption after approval writes nothing | T16, T17, T20–T23 |
| RF14 | `record` never writes `samples/` | T14, T39 |
| RF15 | C0–C7 are computed by the same functions in both commands and reported as booleans only; a failing candidate is kept and flagged; the metadata's result is historical | T27, T31 |
| RF16 | `promote` is separate, needs no key, contacts no provider and imports neither the SDK nor `app.connectors.real` | T35 |
| RF17 | `promote` checks I1–I8, re-runs Gates 1–3 against the sample's markers and requires the recomputed C0–C7 | T30, T31 |
| RF18 | confirmation is the candidate's full SHA-256; candidate, metadata, fixture and sample re-checked before writing | T28, T32 |
| RF19 | the fixture written is the mechanical re-serialisation of D11, key order kept; recursive equality with identical types, key order and list order is proved; the raw candidate and its hash are kept | T29, T36 |
| RF20 | the fixture is replaced through a uniquely named temporary file and `os.replace`; refusal, cancellation or failure before the replace leaves it byte-identical; a failed or interrupted verification restores it; a fixture not verified equal to F0 after a required restore is reported as "state unknown" (exit 5) with every remaining temporary file of the run named, and requires manual inspection; stale temporary files never block a run | T28, T30, T32–T34 |
| RF21 | integrity uses raw bytes; the "no change" decision and printed fixture hashes use LF-normalised content (D18) | T29, T30 |
| RF22 | production paths are fixed from the module's location; symbolic links, junctions, other reparse points and unexpected resolved paths are refused (D17) | T37 |
| RF23 | Ctrl+C is handled explicitly at the prompt, during the pass, while writing, during replacement and during restoration, with the outcomes of D12 and D19; any other Ctrl+C reaches the top-level fallback (exit 2 before any provider contact or file change, otherwise exit 5); never a traceback; `SystemExit` is not swallowed | T13, T23, T25, T28, T33, T34, T38, T42 |
| RF24 | no document text, AI output or key in any output, log, metadata or traceback; fixed messages and codes only | T11, T26, T38 |
| RF25 | tests use fakes or a mock transport only, temporary paths, no key, no network, no paid call; the once-per-process flag reset per test; real repository files untouched | T13–T39 |
| RF26 | the five AC cases: declined → no connector call; approved → exactly one call; gate failure → nothing written; success → candidate only, fixture unchanged; promotion only after explicit confirmation | T13, T14, T21, T28, T29 |
| RF27 | usage documented in the module docstring, including PowerShell or Windows Terminal; no README change; no change to existing tests | T40, T41 |
| RF28 | no output, docstring or record states a guaranteed monetary limit or verified external enforcement; bounds are stated in tokens (D16) | T40 |
| RF29 | full regression passes; CI green | T41 |
| RF30 | the Story 3.2/3.3 integration dependency and the frontend fixture-count question are recorded as unresolved follow-ups (F1, F2), and the accepted residual risks are recorded as listed | records |
| RF31 | the implementation-time obligations M1–M7 and V1–V2 are carried out and their results recorded before the implementation is offered for review; a mutation that no test kills, or a source reading that contradicts fact 5c or D19, is reported and not silently fixed | M1–M7, V1, V2 |

## Implementation file allowlist

| File | Change |
|---|---|
| `backend/scripts/record_fixture.py` (new) | D1–D19 |
| `backend/tests/test_record_fixture.py` (new) | T1–T40, T42 |
| `.gitignore` | two rules under a Story 3.1 comment: `/backend/recordings/`, `/samples/.*.promote-tmp` |
| `backend/app/application.py` | D2 only: the `wrap_connector` parameter, its check and its docstring |

**Records (not implementation):** this spec, the session log, `.logs/amma-kwaasi-eide/issues.md`, `_bmad-output/implementation-artifacts/sprint-status.yaml`.

No other file. Not changed: `backend/app/` except `application.py`, `backend/tests/` except the new file, `samples/`, `README.md`, `docs/`, CI, `pyproject.toml`, `uv.lock`, the frontend. `backend/recordings/` is never committed.

## Dependencies and follow-ups

- **Depends on:** Story 1.13 (sample path, demo inputs, `DemoConnector`, `write_fixtures.default_settings`, fixture tests), Story 2.2 (cost gate, `PassGuard`), Story 2.3 (`RealConnector`, `build_real_runner`, the mock-transport test seam), Story 2.11 (verified real path; G-C2 shows why the script forces real mode).
- **Closes, when merged:** the `issues.md` item "Story 3.1 duty from the cost gate (D11, R332-01)".
- **F1 — Story 3.2/3.3 integration (unresolved planning item, RF30).** After `promote`, the existing tests fail until `PROVENANCE.md` (fixture hash, TEMPORARY heading, citation table) and `samples/demo-response.json` are updated; a genuine recording may also fail C1 (the prompt asks for at least 5 items, the tests pin exactly 5), C3, C5 or C7, which `promote` refuses. How Stories 3.2 and 3.3 sequence promotion, provenance, envelope regeneration and any approved test change, so that no pull request is merged with failing CI, is decided when Story 3.2 starts. This story does not combine or re-scope them.
- **F2 — frontend fixture tests (unresolved question for Story 3.2, RF30).** The Checkpoint 387 review reported that frontend tests may also pin properties of the recorded envelope, such as exactly 5 items (for example `frontend/__tests__/key-concepts.test.tsx`). This was not established at Checkpoint 388; Story 3.2 checks which frontend tests depend on the fixture's content before a promotion is planned.
- **Carried to Story 3.2:** U-1; a new API key (v5 revoked); the Console checks; approval of each paid attempt; the cost log.

## Residual risks

- **Paid attempt without output:** an attempt interrupted during the pass, or whose files cannot be written, may have been paid and leaves no output (Q10).
- **Delayed interruption:** on Windows, Ctrl+C during a blocking network read may take effect only when the read returns (up to the 90-second operation timeout); Ctrl+C during `input()` may arrive as end of input followed by a late interrupt. Both are handled as cancellation or interruption, but the timing is not controlled.
- **Concurrent runs:** names are chosen before the approval; another run creating the same name during the pass makes the exclusive create fail after a paid call (exit 4, output lost). Only one developer runs the script.
- **Time-of-check window:** between the re-check of step 10 and `os.replace`, another process can still change the fixture; a restore in step 12 can overwrite a change made after the replace. Only one developer runs the script; Git shows any such change.
- **Replacement on Windows:** `os.replace` is not documented as atomic on Windows; the post-write verification, the restore and the "state unknown" outcome cover a partial result, but cannot prevent one.
- **Retries:** the call cap and approval bound calls per process, not exactly-once execution. Fact 5c holds only while HTTP/1.1 is used and HTTP/2 stays off.
- **Defaults:** D4a and I7 tie the recording and its promotion to the declared defaults; a later approved limit change (D-12) changes both together and can make an earlier candidate unpromotable.
- **Git Bash:** under mintty without ConPTY the commands refuse as non-interactive (D6, D15).
- **Refused reparse points (fail closed):** OneDrive or other cloud placeholder files, and any other entry that is a reparse point (D17), are refused even when their content is correct; the developer must make the file local or move the repository. This is a deliberate limitation, not a defect.

## Implementation-time verification obligations

Carried out by Claude Code during implementation, with no key and no network, on a scratch copy of `backend/` without `backend/.env`; results recorded in the spec's verification record (RF31).

| ID | Obligation | Pass condition |
|---|---|---|
| M1 | mutation: the approval check in `record` removed (RF8) | at least one test fails |
| M2 | mutation: the wrapper's second-call refusal removed (RF9) | at least one test fails |
| M3 | mutation: exclusive creation replaced by overwriting (RF12) | at least one test fails |
| M4 | mutation: promotion trusts the metadata's `compatibility` instead of recomputing (RF15) | at least one test fails |
| M5 | mutation: the re-check before writing removed (RF18) | at least one test fails |
| M6 | mutation: the restore after a failed verification removed (RF20) | at least one test fails |
| M7 | mutation: the top-level interruption fallback removed (RF23) | at least one test fails |
| V1 | re-read fact 5 (5a–5c) in the installed `anthropic`, `httpx2` and `httpcore2` source: one SDK attempt, no redirect, no proxy, HTTP/2 off and `h2` absent, re-dispatch only before a request is sent | confirmed with file and line references, or the contradiction reported |
| V2 | Windows replacement-failure behaviour: `os.replace` onto a fixture copy held open without delete sharing, in a temporary folder | the observed exception type and that the target stayed byte-identical recorded; a different behaviour reported against D19 |

<!-- End of the proposed frozen block. -->

## Acceptance and verification plan

- **Before implementation:** G0 freeze of this revision with the hash rule in the header comment; sprint status for Story 3.1 and Epic 3 changed only with that approval.
- **During implementation (Claude Code, no key, no network):** targeted tests on a scratch copy of `backend/` without `backend/.env`; the obligations M1–M7 and V1–V2 in the frozen block.
- **Final:** full backend and frontend suites on the final bytes; `git diff` limited to the allowlist; frozen blocks, Appendix B, dependency baselines and protected entries verified fail closed; BMAD code review; CI green on the pull request.
- **Manual:** none in Story 3.1. No `record` or `promote` is run against the real repository or a real provider in this story.

## Review log

| Finding | Severity | Resolution in revision 2 |
|---|---|---|
| R387-01 | MEDIUM | C3 covers every entry including the summary (fact 10); T27 adds empty summary pages |
| R387-02 | MEDIUM | D18 separates raw-byte integrity from LF-normalised comparison and hashes; fact 11; promotion steps 5, 8, 9, 10; T29, T30 with a CRLF fixture; RF21 |
| R387-03 | MEDIUM | T35: injected harness in a subprocess with a sanitised environment, socket-connect guard and module checks |
| R387-04 | MEDIUM | D9: metadata compatibility historical only; I8 redefined; recomputation decides; T30, T31; RF15, RF17 |
| R387-05 | MEDIUM | D4 `_RECORD_STARTED`; D14 autouse reset; T18, T39 |
| R387-06 | LOW-MEDIUM | recording step 8 and RF1 use keyword arguments (fact 7) |
| R387-07 | MEDIUM | D12 explicit `KeyboardInterrupt`, `SystemExit` not caught; flows record 7, 9, 10 and promote 9, 11, 12; matrix rows; T13, T23, T25, T28, T33, T34, T38; RF23 |
| R387-08 | LOW-MEDIUM | facts 5a–5c; T16 adds 307 and 308; RF9 separates tested SDK behaviour from source-verified transport behaviour; HTTP/2 condition |
| R387-09 | LOW | fact 5 and the candidate contract describe `raw_json` as joined, decoded text blocks; T15 two text blocks and a thinking block |
| R387-10 | LOW | C1 literal key sets, C2 category `Cc`, C6 lower-case letters |
| R387-11 | LOW | C0 strict parse shared by both commands; I1 uses it; T27 variants |
| R387-12 | LOW | promotion step 11: name pattern, stale files, `os.replace` and `PermissionError` handling; T33; `.gitignore` rule (QA5) |
| R387-13 | LOW | D19 four outcomes; exit 5 for unverified states; matrix "Files left"; residual risk on Windows replacement |
| R387-14 | LOW | D11 recursive equality with identical types, key order and list order; T36 |
| R387-15 | LOW | D16 and RF28 align with spec 2.11: safeguards, external limits not verified, token bounds only |
| QA1 | approved | D4a, I7, RF7, T12 (declared defaults from `Settings.model_fields`) |
| QA2 | approved | D5, RF8, T13 |
| QA3 | approved | D12 exit codes with one meaning each; matrix |
| QA4 | approved | D11, T29 |
| QA5 | approved | `.gitignore` rule, promotion step 11, T33, T40 |
| R389-01 | MEDIUM | T35 no longer asserts that `httpx2` is absent (imported through `scripts.write_fixtures` and `TestClient`); `anthropic`, `app.connectors.real` and the socket guard kept; RF16 |
| R389-02 | LOW-MEDIUM | T35 builds its environment from scratch, runs `sys.executable -I` with `cwd` at the backend directory, points `env_file` at an asserted non-existent temporary path and records any access to `backend/.env` |
| R389-03 | LOW | D19 defines "state unknown" as not verified equal to F0 after a required restore; a verified promotion is success; exit 5 names every remaining temporary file of the run; promotion step 12, matrix, T34, RF20 |
| R389-04 | LOW | D12 top-level interruption fallback (exit 2 before any contact or change, otherwise exit 5); matrix rows; T42; RF23; M7 |
| R389-05 | LOW | C0 refuses numbers with a fraction or an exponent (`parse_float`), with the `AiOutput` justification |
| R389-06 | LOW | F1, F2, the residual risks and the obligations M1–M7, V1–V2 moved inside the frozen block; RF30, RF31 |
| R389-07 | LOW | T17 asserts exactly one count request for 401, 500, 307 and a timeout; RF9 states tested and source-verified parts separately |
| R389-08 | LOW | `test_provenance_citation_table` added to the tests that fail after a promotion (F1) |
| C390-a | correction | D4a compares by value (`90 == 90.0`); D11's type-strict equality unchanged; T12 |
| C390-b | clarification | T38 positive control with `RealConnector` on the mock transport; `app.errors` has none and must stay empty |
| C390-c | clarification | promotion step 2: the argument is a path subject to every D17 check |
| C390-d | residual | refused reparse points (OneDrive placeholders) recorded as a fail-closed limitation |

## Freeze record (Checkpoint 391, 2026-12-05)

- **Approved:** revision 3, file SHA-256 `f3eb618bec817333cfc478c8966b3841942487751bab3c89137975a7948c456f` before these administrative lines; frozen block `01eb6c9788f0ba67ee0167998f247ffa32d06293150bcbb6e6725dee82d6f2c0` (RF1–RF31, T1–T42, D1–D19 and D4a, C0–C7, I1–I8, M1–M7, V1–V2). The G0 changes touch only the front matter (`status`, `review_loop_iteration`), the header comment, the status line and this section; the block's bytes are unchanged.
- **History:** requirements discovery (Checkpoint 385); decisions Q1–Q10 and draft (386); independent review R387 (15 findings, READY AFTER CORRECTIONS) and QA1–QA5 (387); revision 2 (388); focused independent re-review R389 (8 findings, READY AFTER CORRECTIONS) (389); revision 3 (390); G0 (391).
- **Allowlist for implementation:** `backend/scripts/record_fixture.py`, `backend/tests/test_record_fixture.py`, `.gitignore`, `backend/app/application.py`; none changed at G0.
- **Open:** F1 and F2 (unresolved follow-ups); the implementation-time obligations M1–M7 and V1–V2 (RF31).

## Erratum E1 (approved at Checkpoint 395, 2026-12-06)

<!-- Erratum E1 begins -->
**Scope.** E1 corrects three descriptive statements about proxies and two expected-result parentheses in T27. It supersedes only the text quoted below. The frozen block (`01eb6c9788f0ba67ee0167998f247ffa32d06293150bcbb6e6725dee82d6f2c0`) stays byte-identical; every requirement, decision, contract, test row and obligation not quoted here is unchanged, including RF1–RF31, D1–D19 and D4a, C0–C7, I1–I8, T1–T42, M1–M7 and V1–V2. No implementation file and no allowlist entry changes.

**Basis.** Spec 2.3 D3 (frozen) already states: "Proxy settings of the computer are still honoured by the SDK's client (an encrypted tunnel; certificates are verified)." The epics, the architecture spine, the PRD and the UX documents state no proxy requirement. The installed source (`anthropic` 2.3.0, `httpx2` and `httpcore2` 2.16.0) confirms D3; V1 (Checkpoint 393) found Story 3.1's statements inaccurate.

**E1-1 — fact 5b.** The clause "`trust_env=False`, so no proxy from the environment" is superseded by: "`trust_env=False` makes the HTTP client ignore `SSL_CERT_FILE` and `SSL_CERT_DIR`, but it does not disable proxies: the SDK's `DefaultHttpxClient` mounts proxy transports from `urllib.request.getproxies()` (`HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY` and `NO_PROXY`, or on Windows the registry's proxy settings when no proxy variable is set) (`anthropic/_base_client.py`, `_DefaultHttpxClient`). This is the behaviour accepted in spec 2.3 D3. For the `https://api.anthropic.com` endpoint an HTTP or HTTPS proxy receives a `CONNECT api.anthropic.com:443` request and then relays a TLS connection that the client opens to `api.anthropic.com` and verifies (server name `api.anthropic.com`; on Windows and macOS against the operating system's certificate store through `truststore`, otherwise against OpenSSL's compiled-in paths) (`httpcore2/_sync/http_proxy.py`, `TunnelHTTPConnection`; `httpcore2/_ssl.py`). A SOCKS proxy (`socksio` is not installed) or an unusable proxy setting makes the client unbuildable, so the connector refuses to start (spec 2.3 RC5). Behind a proxy the request is still sent by an `HTTP11Connection` in a `ConnectionPool` (`HTTPProxy` is a `ConnectionPool`), so fact 5c applies unchanged." The rest of fact 5b is unchanged.

**E1-2 — safeguards.** In "Security, privacy and spending safeguards", the words "one SDK attempt, no redirect, no proxy (facts 5a, 5b)" are superseded by "one SDK attempt and no redirect (facts 5a, 5b); a proxy from the environment or the Windows registry may route the encrypted connection (fact 5b as corrected by E1-1)". Nothing else in that section changes.

**E1-3 — V1.** In the V1 row, "no proxy" is superseded by "proxy behaviour as described in fact 5b (E1-1)". V1 was carried out at Checkpoint 393; its result is recorded in the verification record together with this erratum.

**E1-4 — T27.** In the T27 row, "unsorted pages (C3)" is superseded by "unsorted pages (C3, C7)", and "page 4 with page 2 (C4, C7)" by "page 4 with page 2 (C4, C5, C7)". Reason: the gates sort and filter pages, so validated pages differ from raw ones (C7), and a cited page 4 makes the union of cited pages differ from {1, 2, 3, 5, 6} (C5), exactly as `test_fixture_pages`, `test_fixture_coverage` and `test_no_silent_removal_*` would fail. The expected results become stricter, not weaker.

**Residual risk added to "Residual risks".** A TLS-intercepting proxy whose root certificate is installed in the operating system's certificate store could read the document and the API key. This does not depend on a proxy setting (interception without one is trusted in the same way), was not introduced by Story 2.3 or 3.1, and was not observed in this project; the developer runs the recording on their own machine and network.

**Process note.** At Checkpoint 393 the implementation continued after V1 found this contradiction, although the instruction was to stop and report before implementing the affected behaviour. Claude Code judged that no implemented behaviour depended on the statement; that judgement was not Claude Code's to make. From now on any contradiction between evidence and a frozen specification stops the checkpoint at once and is reported before any further implementation step, whatever its assessed impact.
<!-- Erratum E1 ends -->

## Verification record (Checkpoint 405, 2026-12-06)

Evidence tags: [A] automated or inspected by Claude Code. Every verification ran on a scratch copy of the repository at `b93057c` (no `backend/.env`), with no key, no network and no provider call; scratch evidence is named by file, not by path.

- **Implementation (Checkpoint 393; corrected at Checkpoint 403):** the four allowlisted files only. Final LF-normalised SHA-256 [A]:

  | File | SHA-256 |
  |---|---|
  | `backend/scripts/record_fixture.py` | `dce168efd71dbca4b8696c2dfa29887e579c44290bbf24f35bf82ebf13e544f3` |
  | `backend/tests/test_record_fixture.py` | `d5bb8a447f463ad21a78aea9559781e466861b439cf09bdbea16ac49fa43c1f0` |
  | `backend/app/application.py` | `c8ba2146478578b34af74b7ce0be04fc89c81b5f16615a8ffbd4785679bc0722` |
  | `.gitignore` | `1aba022165002258fbba5e59c0c161e030416384ded179afa315de886669ecbf` |

- **V1 (Checkpoint 393) [A]:** the installed `anthropic` 2.3.0 makes one attempt with `max_retries=0`; `follow_redirects=False` returns a 3xx; HTTP/2 is off and `h2` absent; `httpcore2` re-dispatches only before a request is sent, also through a proxy tunnel. One contradiction: the SDK honours proxies from the environment or the Windows registry despite `trust_env=False`, which fact 5b denied; resolved by Erratum E1 (approved at Checkpoint 395; E1 block `10a4314f…`, verified at Checkpoint 396) in line with spec 2.3 D3. Still valid: no connector, settings or SDK change since.
- **V2 (Checkpoint 393) [A]:** on Windows, `os.replace` onto a target held open raises `PermissionError` (WinError 5), leaves the target byte-identical and the temporary file in place, as D19 assumes. Still valid: the replace and temporary-file code is unchanged.
- **Independent code review (Checkpoint 402):** one fresh read-only reviewer with the BMAD review lenses, instead of the multi-agent `bmad-code-review` workflow (which renders from `_bmad/`, runs reviewers in parallel and may apply fixes; accepted at Checkpoint 403). No blocking defect; R402-01 (medium) to R402-08 (low) corrected at Checkpoint 403:
  - production: R402-04 the strict-parse check inside the `RecursionError` boundary (C0, D12); R402-05 step 10 re-validates the sample's path and hash (D17, RF18); R402-06 the samples folder checked (D17); R402-07 an unreadable fixture during a re-read is "state unknown" (D19);
  - tests: R402-01 an `_InjectedInterrupt` sentinel and `_no_escape()` turn an escaping injected Ctrl+C into a test failure (M7); R402-02 T35 runs `-I -B` and asserts `sys.flags.dont_write_bytecode`, with a synthetic positive control for the `.env` watcher; R402-03 the SDK's bound `getproxies` is patched too; R402-08 connector-error privacy cases.
  Each new test failed against the uncorrected code and passed after the correction [A]. R402-09 to R402-13 not implemented (informational).
- **Mutation checks, final (Checkpoint 404, corrected hashes `dce168ef…` / `d5bb8a44…`) [A]:** structured JUnit-XML classification; for each mutation the pristine control passed, exactly one mutation was applied in scratch, the mutated run ended with exit code 1 and only relevant, matching failures, the original bytes were restored (hash verified) and the control passed again.

  | | Mutation | Detecting tests (failing / run) | Evidence | Controls before / after |
  |---|---|---|---|---|
  | M1 | approval check removed | `test_t13_declined` ×7, `…_real_connector_sends_nothing` (8/8) | `assert 0 == 2` | 8 / 8 passed |
  | M2 | wrapper second-call refusal removed | `test_t19_wrapper` (1/1) | `DID NOT RAISE RuntimeError` | 1 / 1 |
  | M3 | `O_EXCL` replaced by `O_TRUNC` | `test_t24_exclusive_create_never_overwrites`, `…name_taken_after_the_check` (2/4) | `DID NOT RAISE FileExistsError`; `assert 0 == 4` | 4 / 4 |
  | M4 | promotion trusts metadata compatibility | `test_t30_content_refusals[recomputed-c1-false]`, `test_t31_…` (2/4) | `assert 0 == 2`; `assert 2 == 0` | 4 / 4 |
  | M5 | step 10 re-check removed | `test_t32_changed_before_writing` ×4, `…sample_replaced_by_prohibited_entry` (5/5) | `assert 0 == 2` | 5 / 5 |
  | M6 | restore removed | `test_t34_restored` ×4 (4/4) | `assert 5 == 4` | 4 / 4 |
  | M7 | top-level interruption fallback removed | the three T42 tests (4/4) | "the injected KeyboardInterrupt escaped the command", exit code 1 (a test failure, not an interrupted session) | 4 / 4 |

  **Score 7/7; the mutation obligations of RF31 are complete.** Historical evidence on the earlier hash `97ea9c0c…` (M1 at Checkpoint 399, M2–M6 at Checkpoint 400; M7 then not measurable) is kept but superseded by the table above.
- **Backend regression, final (Checkpoint 404) [A]:** full suite in scratch with `python -B -m pytest -p no:cacheprovider`: 2,183 collected, 2,179 passed, 4 skipped, 0 failed, 0 errors, 0 warnings. Skipped on Windows (symbolic links cannot be created): `test_t37_recordings_folder_symlink`, `test_t37_samples_folder_linked[symlink]`, `test_t37_candidate_symlink`, `test_t37_fixture_symlink`; their Linux execution is pending. T35's subprocess wrote no bytecode.
- **Frontend regression (Checkpoint 401) [A]:** `npm test` 41 files and 1,425 tests passed; `npm run build` compiled, TypeScript passed, 0 warnings. The local build loaded `frontend/.env.local` (contents not read); it regenerated the Git-ignored `frontend/.next/` and `frontend/next-env.d.ts`. Still valid: no frontend file or dependency changed since.
- **Traceability:** RF1–RF28 implemented and tested; RF30 recorded (F1, F2 in `issues.md`); RF31 complete (M1–M7, V1, V2). T41 and RF29 are satisfied locally (backend and frontend); the green pull-request CI, including the four symbolic-link cases on Linux, is outstanding. Follow-up outside the allowlist: the proxy patch in `backend/tests/test_real_connector.py:152` (registered in `issues.md`).
- **Evidence (scratchpad):** `cp404_results.json` and `cp404_reports/` (21 reports), `cp404_full_backend.xml`/`.log`, `cp403_targeted.log`, `cp403_detects.xml`, `cp401_npm_test.log`, `cp401_npm_build.log`; historical `cp399_results.json`, `cp400_results.json` and their reports.

## Merge and CI record (Checkpoint 409, 2026-12-06)

- **Pull request:** [PR #65](https://github.com/IBE160-2026/G42-eide/pull/65), three commits (`6249f8f` Story 2.11 and Epic 2 closeout, `b93057c` specification freeze, `f946d00` implementation), 10 files, +3,282/−9. Implementation commit `f946d003fcc2c33f9e978a078cd538cecffafb87`.
- **Merge:** `f03a4b64790c67a636d9c4922b3b1a9b4c860ac1` (2026-12-06T21:08:21Z), parents `4c2f475` and `f946d00`; its tree equals the implementation commit's tree.
- **CI run 47700704299** (`pull_request`, head `f946d00`), both jobs on `ubuntu-latest` [A, from the job logs]:
  - **Frontend (job 146243859671):** `npm ci`, `npm test` and `npm run build` passed; 41 test files and 1,425 tests passed; compiled successfully; TypeScript passed; 3 static pages generated.
  - **Backend (job 146243859906):** Linux, Python 3.13.7, pytest 9.1.1; 2,183 collected; 2,181 passed, 2 skipped; no failures or errors.
- **Symbolic-link cases on Linux:** the committed tests contain exactly six tests that can skip: the four symbolic-link cases (skipped only when `os.symlink` fails) and the two Windows-only junction cases (`skipif(sys.platform != "win32")`). CI ran the whole suite (`uv run pytest`, no selection; 2,183 collected, as locally). With exactly two skips, those are the junction tests, so `test_t37_recordings_folder_symlink`, `test_t37_samples_folder_linked[symlink]`, `test_t37_candidate_symlink` and `test_t37_fixture_symlink` ran and passed. This is an inference from the committed test inventory and the CI summary line, not individual test-name evidence.
- **Complete:** T41 and RF29 (local suites and green pull-request CI), RF31 (M1–M7, V1, V2). The local verification record above, including the four Windows skips and the `frontend/.env.local` disclosure, is unchanged.
- **Status:** Story 3.1 `done`. No paid fixture recording or promotion has been made; that is Story 3.2. Open follow-ups: F1, F2 and the proxy patch in `backend/tests/test_real_connector.py:152` (`issues.md`).

<!-- Amendment A1 begins -->
## Story 3.2 amendments: pointer (appended 2026-12-08)

Amendments **A1** (minimum item counts: C1 accepts at least 5 items in each list, no maximum), **A2** (normal-outcome output names files only) and **A5** (the Story 3.1 tests use a frozen test-data copy of the temporary fixture as their base) supersede specific quoted text of this specification, for promotions and tests from Story 3.2 on. They are authoritative only in `_bmad-output/implementation-artifacts/spec-3-2-record-and-review-the-final-demo-fixture.md` (section "Amendments", frozen at G0, Checkpoint 419, 2026-12-07). This specification's frozen block (`01eb6c97…`), Erratum E1 (`10a4314f…`) and every record above are unchanged and remain the record of Story 3.1's verification at `f946d00`. Under A5-3, the change of `test_provenance` is Story 3.2's own obligation (AC6, SR21).
<!-- Amendment A1 ends -->
