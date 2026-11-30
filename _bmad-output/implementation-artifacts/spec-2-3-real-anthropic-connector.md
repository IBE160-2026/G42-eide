---
title: 'Story 2.3: Real Anthropic connector'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-11-run-a-complete-pass-one-at-a-time-stage-6.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-2-cost-gate.md'
---

<!-- APPROVED and frozen at Checkpoint 336 (2026-11-30) by the developer, as reviewed and corrected at Checkpoint 335, with Q1-Q7 approved as recommended and R335-17 accepted.
Freeze edits: status, the frozen markers and the "Decided questions" heading; no requirement, row or value changed. Whole file as presented at Handover A: 76fdf0813241f828efe9f063c3f0f0c2670ee4961464dea0b48882ffb8301906.
Frozen-block SHA-256 (R235-01: CRLF to LF, the lines from "## Intent" through the last line matching ^\| RC\d+ , joined with LF, no trailing LF, UTF-8): 3f2bca4952160f2ff69ab7356161c635f1d04dfd5c4a8547ad0be312d8ef9268; 26 rows (RC1-RC26). The marker lines are excluded. -->

> **Status:** approved and frozen at Checkpoint 336 (2026-11-30). Implemented as `71d4664`; merged into `main` as `74d08d8` via PR #56 (2026-11-30); `status` is `done` since the closeout carried on Story 2.4's branch.

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** real mode has the safeguards of Story 2.2 but no connector, so uploads are refused.

**Approach:** one new module, `app/connectors/real.py`, implements the existing `Connector` interface on the Anthropic SDK. `create_app` builds it only in real mode and puts it behind the existing cost gate, guard and `POST /api/generate`.

**Out of scope:** streaming, retries, fallback models, prompt caching, tools, the Gemini connector, the frontend, the README's real-mode section (2.11), the recording script (3.1), and any real provider call.

## Verified facts

Evidence classes: **[DOC]** official documentation read 2026-11-29, not measured. **[SRC]** read in the source of the official `anthropic-2.3.0` wheel (SHA-256 `aa6a3984f9276f307933d42dc6f58b6efc821a5ecafbc8d1bb5993a066767622`), unpacked in scratch, **not installed and not executed**. **[RUN]** run locally without the SDK. **[CALL]** can only be established by a real call.

1. **Dependency.** The SDK is not installed or locked. Epics and the architecture fix `2.3.x`; the only such release is 2.3.0 (not yanked, Python ≥ 3.10). It needs `httpx2` ≥ 2, `pydantic`, `anyio`, `typing-extensions` (all locked already) and four new packages: `jiter`, `docstring-parser`, `sniffio`, `opentelemetry-api`. [SRC]
2. **Model.** `claude-haiku-5-5`: active, no retirement before 2027-10-07, 1M context, 128k output; structured outputs, effort (`low` to `max`, default `medium`) and token counting all list it. Thinking is adaptive when omitted and counts toward `max_tokens`; `temperature`, `top_p` and `top_k` are errors. [DOC] The SDK's model list contains it. [SRC]
3. **API version.** SDK 2.3.0 sends `anthropic-version: 2026-10-21` and the key as `Authorization: Bearer`. [SRC]
4. **Counting versus generation.** `count_tokens` accepts `model`, `system`, `messages` and the whole `output_config` (`effort` and `format`); it has no `max_tokens` parameter. [SRC][DOC] Structured outputs add a system prompt that costs input tokens, and they "work with" token counting. [DOC] That the count includes that added prompt in full is **not stated**. [CALL] The count is an estimate; this spec does not claim that it equals the billed input.
5. **Structured outputs.** `output_config.format = {"type": "json_schema", "schema": …}`. `additionalProperties: false`, `$ref` and `$defs` are supported. Enum capitalisation is not guaranteed. A refusal or `max_tokens` stop may not match the schema. The first use of a schema compiles a grammar (extra latency; the API's own compilation limit is 180 s), which is then cached 24 h from its last use. Counting does not compile. How long this schema takes is unknown. [CALL] The schema is cached up to 24 h; it holds no document text. [DOC] `messages.parse()` parses in the SDK, so AD-4 requires `messages.create()`. [SRC]
6. **Retries.** With `max_retries=0` the attempt loop runs once, whatever `x-should-retry` says. The 401 re-try exists only with a token cache, which an explicit `api_key` never creates, and is inside the same loop. [SRC]
7. **Redirects.** The SDK's default HTTP client has `follow_redirects=True`. A 307 or 308 answer would re-send the POST, document included, outside the paid-call counter and `max_retries`. [SRC]
8. **Environment.** With an explicit `api_key=` the SDK reads no credential variable. It still reads `ANTHROPIC_BASE_URL` unless `base_url=` is given; `ANTHROPIC_CUSTOM_HEADERS` always (and it can replace `Authorization`); OpenTelemetry variables unless `open_telemetry=` is given (they can put content in spans); and `ANTHROPIC_LOG` at import, which calls `logging.basicConfig` (a root handler) and logs whole requests at DEBUG. Proxy settings of the computer are read by its HTTP client, also with `trust_env=False`; an unusable one raises while the client is built. `ANTHROPIC_WEBHOOK_SIGNING_KEY` is read and unused here. [SRC] `backend/.env` is read by pydantic-settings and is not copied to the process environment. [RUN]
9. **Timeouts.** A timeout is per operation (connect, read, write), not a total. TCP connect and TLS each get the connect limit, every address is tried, name lookup has no limit, and each read restarts the read limit. **There is no hard bound on a call.** An explicit per-request timeout also skips the SDK's own non-streaming length check. [SRC] A request on track to succeed is charged when the client times out. [DOC]
10. **Errors.** Exceptions hold the request (with the key and document) and the response body, and `str()` contains the body. [SRC] 402 `billing_error`; 429 `rate_limit_error`, with `error.details.error_code` `enforced_spend_limit_reached` or `contract_spend_limit_reached` for spend caps; a spend limit set by the customer is a **400** `invalid_request_error`, told apart only by its message, which starts `You have reached your specified API usage limits` or `You have reached your specified workspace API usage limits`; 529 overloaded. [DOC] The documentation's newer names (`EnforcedSpendLimitReachedError`, `ContentTooLargeError`) do not exist in 2.3.0, and 2.3.0 does not read `details`. [SRC] The API reference also says of error messages "Its wording can change, so don't match on it"; the rate-limits page nevertheless gives the message as the only way to recognise the 400. The answer for an empty prepaid balance is not in the pages read. [CALL]
11. **Unvalidated replies.** The SDK builds its models without validation: a 200 with another JSON shape gives an object with wrong types, and a 200 that is not JSON gives a string. A malformed JSON body raises an exception that holds the body. [SRC]
12. **Stop reasons:** `end_turn`, `max_tokens`, `stop_sequence`, `tool_use`, `pause_turn`, `refusal`, `model_context_window_exceeded`. Haiku 5.5 can refuse with HTTP 200. Some refusals are billed. [DOC]
13. **Wiring prototype** (stub connector, scratch copy): exactly four existing tests fail, in two files (CC-23). Two further failures there also occur unpatched, because the copy lacks `.gitattributes`. [RUN]
14. **Environment file.** `backend/.env` does not exist; `.gitignore` excludes it and keeps `.env.example`. [RUN]

## Requirements

| Source | Requirement | Covered by |
|---|---|---|
| AC 1 | SDK 2.3.x with `uv add`, lockfile shown | D1; RC1 |
| AC 2, AD-4, AD-5, AD-6, AD-9 | cloud API, settings, `max_retries=0`, structured output, unparsed text, only SDK importer | D2–D6; RC2–RC9 |
| AC 3, AD-15 | error mapping; no SDK exception leaves; nothing logged or returned | D7, D9; RC11–RC15 |
| AC 4, AD-10 | stop mapping | D8; RC16–RC17 |
| "And" | no retries; demo creates no client; mocked transport | D3, D10; RC3, RC8, RC24 |
| Story 2.2 D11 (a)–(e) | the five duties | (a) D10, RC4; (b) D5, RC7; (c) D3, RC8; (d) D7, RC12; (e) D2, RC2, RC4 |
| `issues.md` (1.2, 1.8-R2) | strip the key, validate provider and effort; send `document_block` as given | D2, D5; RC5, RC6 |

## Decisions

- **D1 — dependency:** `uv add "anthropic>=2.3,<2.4"`. The lockfile change must add only `anthropic` and fact 1's four packages and upgrade nothing; otherwise stop. `httpx2` stays a dev pin used by tests; `real.py` imports only `anthropic`.
- **D2 — construction:** `RealConnector(settings, *, transport=None)`. `transport` is a test seam only; the HTTP client itself is always the production one (D3).
  - `settings.ai_mode != "real"` → `ValueError` with a fixed text, before anything else (duty e).
  - `ai_provider != "anthropic"`, `ai_effort` not one of the five levels, a blank `ai_model`, a key that after `strip()` is empty or not printable ASCII without spaces, or a non-blank `ANTHROPIC_LOG` or `ANTHROPIC_CUSTOM_HEADERS` in the process environment (fact 8) → `SettingsRefused(INVALID_SETTINGS_MESSAGE)`. Existing Norwegian text, no value in it.
  - `build_app` turns a `SettingsRefused` from `create_app` into `SystemExit` with only the fixed message, raised after the `except` clause has ended. Never a fallback to demo.
  - A missing key keeps its existing message (Story 1.2); a key of `None` in unvalidated real settings (`model_copy`) → `SettingsRefused(MISSING_KEY_MESSAGE)`.
  - The two environment variables are checked by one function in `config.py`, called first in D10's helper, **before** the SDK import they affect, and again by the connector.
  - Any exception while the client is built → `SettingsRefused(INVALID_SETTINGS_MESSAGE)`, raised after the clause.
- **D3 — client:** one `Anthropic` client per app, created at startup and kept for the process. Explicit `api_key` (stripped), `base_url="https://api.anthropic.com"`, `max_retries=0`, `open_telemetry={"traces": False, "propagation": False}`, and `http_client=DefaultHttpxClient(follow_redirects=False, trust_env=False)`, plus `transport=` only when a test passes one. No middleware and no default headers. A redirect is then an error status (D7). Proxy settings of the computer are still honoured by the SDK's client (an encrypted tunnel; certificates are verified).
- **D4 — timeouts (Q2):** per request `Timeout(value, connect=5.0)` (connect never above `value`). Generation: `ai_timeout_seconds` (90). Counting: a new setting `ai_count_timeout_seconds: PositiveFiniteFloat = 20`, because counting is quick in the normal case and a pass must not wait 90 s twice. Both are per-operation timeouts (fact 9): **no total deadline is claimed**, and 120 s (AR-17) is the browser's minimum, not a budget. A pass that takes longer keeps its lock and its counted call. The first generation, and one after 24 unused hours, also carries grammar compilation, so it may time out and may still be charged (Q7).
- **D5 — payload:** one function builds the token-bearing payload for both calls:
  `model`, `system = request.system`, `messages = [{"role": "user", "content": request.document_block}]`, `output_config = {"effort": settings.ai_effort, "format": {"type": "json_schema", "schema": SCHEMA}}`.
  Counting sends exactly that. Generation sends exactly that plus `max_tokens`. No `thinking`, sampling parameters, tools, metadata, cache control, beta header or `service_tier`. `request.inputs` is never read. Both calls are non-streaming.
- **D6 — schema:** derived once from `AiOutput.model_json_schema()` (AD-12), with the schema keywords `title` and `description` removed (never a property of that name), so that internal docstrings are not sent. It is the D-11 shape; counts and pages remain Gate 3's.
- **D7 — errors:** each SDK call and the reading of its reply is inside one `try … except Exception`. Only a code and a status number leave it; the `ConnectorError` is raised after the clause has ended, and no local keeps the exception. The payload local is deleted before raising.

  | Failure while generating | Code |
  |---|---|
  | 402, or error type `billing_error`; 429 with `error_code` `enforced_spend_limit_reached` or `contract_spend_limit_reached` (the linked-organization code is a 402); 400 whose message starts with one of fact 10's two texts, or with `Your credit balance is too low` (Q3) | `ai_credits_exhausted` |
  | any other 429 | `ai_rate_limited` |
  | everything else: timeout, connection, 3xx, other 4xx (also 401, 403, 404), 5xx, 529, malformed 200, any other exception | `ai_unavailable` |

  While **counting**, every failure is `ai_unavailable`. A count must be an exact `int` ≥ 0, otherwise `ai_unavailable`. `KeyboardInterrupt` and `SystemExit` propagate. Classification reads `status_code` and `body` defensively and can never raise.
- **D8 — reply:** stop map: `end_turn` → `complete`; `max_tokens`, `model_context_window_exceeded` → `length`; `refusal` → `refusal`; anything else, also missing, unknown or not exactly a `str` → `other`. `raw_json` is the `text` of all `text` blocks joined in order, unparsed and unstripped; `thinking` and `redacted_thinking` are skipped. Any other block type makes a `complete` reply `other`. No text gives `""`, which Gate 2 rejects. A wrong `content`, `text`, `type` or `usage` type is a malformed 200 (D7). `input_tokens` is the sum of `input_tokens` and, when present, the two cache fields. A partial or refused text is never shown (Gate 1). Accepted limit: Gate 2 compares `status` exactly, so a reply with other capitalisation is `ai_output_invalid`.
- **D9 — diagnostics (Q4):** one INFO line per provider call on the logger `app.ai`: `stage=ai call=count|generate outcome=ok|<code> status=<http status or -> duration_ms=<n>`, and on success `input_tokens=<n>`, plus `output_tokens=<n> stop=<mapped>` for generation. No request ID, message, model text, document, key or header. `configure_logging` gives `app.ai` the existing stderr handler, INFO and no propagation. `RealConnector` sets the loggers `anthropic`, `httpx2` and `httpcore2` to WARNING with a `NullHandler` and no propagation.
- **D10 — wiring:** in `create_app`, only for `ai_mode == "real"`, set `generate_runner = build_real_runner(settings, application.state.pass_guard)`. That helper, in `application.py`, checks the environment, imports `app.connectors.real`, and gives **one** settings object to both the connector and the `PassRunner`. Story 3.1 must use it (`issues.md`); `PassRunner` itself cannot tell that its connector has other settings. `demo_runner` stays `None`. Demo mode imports no SDK and creates no client.
- **D11 — gate unchanged:** `cost_gate.py`, `pass_guard.py`, `pass_runner.py` and the contracts are not edited. The connector does not count, retry or read the cap. A client that leaves does not stop the pass; the provider call ends by reply or timeout and the lock is then released.
- **D12 — no live network in tests:** an autouse fixture in `conftest.py` replaces `httpx2.HTTPTransport.handle_request` (and the async one) with a refusal, so a forgotten fake can never reach the provider. Each refusal is recorded and fails the test at teardown unless the test opts in (RC26). Subprocess tests block sockets themselves.

### CC-23 — authorized changes to existing tests

1. `tests/test_generate.py`: the `real_app` fixture sets `generate_runner = None` so that UR10's route rule ("no runner → `ai_unavailable`, nothing read") is still tested; `test_ur10_real_mode_creates_no_connector` becomes "real mode creates no **demo** connector and exactly one runner". No other assertion changes.
2. `tests/test_cost_gate.py`: `test_cg23_app_wiring` expects a runner in real mode and `None` in demo mode.
3. `tests/test_config.py`: one line in `test_defaults` for the new setting; `test_timeout_must_be_positive_and_finite` is parametrized over both timeouts.
4. `tests/conftest.py`: D12, and removal of the `ANTHROPIC_*` process variables in `_isolate_settings`.

### SV-23 — supersession

Story 2.1's and 2.2's statements that real mode has **no** runner (UR10's app-level part, CG23) described those stories and are superseded. UR10's route rule stays. Their specs are not edited. `api/generate.py`'s docstring wording on Story 2.3 is corrected, nothing else there.

**Ask first:** any other file, dependency, setting, error code or status.
**Never:** a real call or key; contracts; pipeline; `DemoConnector`; frontend; README; CI; SDK import outside `real.py`.

## I/O matrix

Tests: `backend/tests/test_real_connector.py`, with the **real SDK** on an `httpx2.MockTransport` that records requests, passed as `transport`, so the production HTTP client is what is tested. App-level rows patch the connector's one transport factory. No network, no real key. "No retry" means exactly one request.

| Row | Setup | Expected |
|---|---|---|
| RC1 | `pyproject.toml`, `uv.lock`, installed SDK | `>=2.3,<2.4`; 2.3.x installed. That only D1's packages were added is a diff check in Handover B, not a test |
| RC2 | demo settings without and with a key; real settings copied to demo; demo settings without a key copied to real | `ValueError` (three); missing-key refusal; no client created |
| RC3 | a fresh process in demo mode: start, status, demo pass | `anthropic` is not in `sys.modules`; works with sockets blocked and no key |
| RC4 | `create_app` in real mode | runner's connector is `RealConnector`; connector, runner and app share the **same** settings object; runner's guard `is` `app.state.pass_guard`; `demo_runner` `None`. `build_real_runner` alone gives the same identities |
| RC5 | provider, effort, model, key (newline inside, non-ASCII, inner space, surrounding whitespace), `ANTHROPIC_LOG`, `ANTHROPIC_CUSTOM_HEADERS`, an unusable proxy setting | refused with the fixed message, also through `build_app` as `SystemExit` with `__context__` `None` and no value in any output; with the two variables, in a subprocess, the SDK is not imported; surrounding whitespace accepted and stripped |
| RC6 | request body and path of `generate` | `POST https://api.anthropic.com/v1/messages`; body equals D5 exactly; document block and system byte-equal, with æøå, quotes and delimiters; course code only where stage 3 put it; `Authorization: Bearer <stripped key>`, `anthropic-version: 2026-10-21` |
| RC7 | `count` against `generate` for the same request; settings with other model, effort and `max_tokens` | `/v1/messages/count_tokens`; generate's body without `max_tokens` **equals** count's body, schema included; both follow the settings |
| RC8 | 408, 409, 429, 500, 503, 529, each with and without `x-should-retry: true` and `retry-after`; connection error; timeout; 401 | one request each, both calls; `max_retries` 0 |
| RC9 | 301, 302, 303, 307, 308 to the same and another host | one request; `ai_unavailable`; nothing sent to the target |
| RC10 | `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_API_KEY`, `ANTHROPIC_PROFILE` and OpenTelemetry content variables set to distinctive values | host, key, headers and body as in RC6; no span |
| RC11 | `generate`: each row of D7's table, each 429 and 400 variant, message variants that must not match, body `null`, list, text, empty, deeply wrong types | the exact code |
| RC12 | `count`: the same failures, a lone surrogate in the document (both calls: no request), and counts `null`, missing, `true`, `1.0`, `"1"`, `-1` | always `ai_unavailable` |
| RC13 | 200 with HTML, broken JSON, empty body, JSON list, missing or wrong `content`, `usage`, `text` | `ai_unavailable` |
| RC14 | every failure, with markers in document, course code, key, body and headers | only `ConnectorError`; `__cause__` and `__context__` `None`; no marker in `str`, `repr` (also of the connector), `args`, stdout, stderr or any record. Root, `anthropic`, `httpx2` and `httpcore2` are at DEBUG with a capturing handler each **before** construction; afterwards the three have level WARNING, no propagation and exactly one `NullHandler`, also after a second construction. Apart from `self` and `request`, no connector frame local is an SDK or httpx2 object or holds a marker |
| RC15 | `KeyboardInterrupt` from the transport | propagates |
| RC16 | every stop reason, `null`, unknown, a list, a dict | D8's map |
| RC17 | thinking + text; two texts; no text; `tool_use` with `end_turn`; text with whitespace and æøå; cache token fields | D8 |
| RC18 | schema | equals the expected literal; no `title` or `description` keyword; every object has `additionalProperties: false` and all its properties `required`; a valid AD-9 reply validates against `AiOutput` |
| RC19 | timeouts in the request's `timeout` extension; timeouts 3, 90, 600, `max_tokens` 100,000 | D4; no SDK length check triggers |
| RC20 | full pass over HTTP (`POST /api/generate`, PDF and TXT): success, refusal, truncation, malformed JSON text, `insufficient_content`, 402, 429, 500, timeout | 200 with `mode: "real"`; 502, 502, 502, 422, 503, 429, 502, 502 in the AD-11 envelope |
| RC21 | gate over the real connector: cap 0; cap exhausted; count 58,999, 59,000, 59,001; count fails | cap: **zero** HTTP requests; over the ceiling: one count, no generation; the counter as in Story 2.2 |
| RC22 | counter seen when the generate request reaches the transport; after each failure | already incremented; every started generation counts one |
| RC23 | two passes at once; client leaves during count and during generate | 409 without an HTTP request; the abandoned pass finishes, counts and releases the lock |
| RC24 | source and import scan of `app/` | only `connectors/real.py` imports `anthropic`; no `parse`, `stream`, `with_options`, retry loop or literal model, effort or limit |
| RC25 | diagnostics | exactly one `app.ai` line per call, matching D9's pattern; none in demo mode or at cap 0 |
| RC26 | D12 | an unmocked `RealConnector` (opted in) is refused by the guard and gives `ai_unavailable`; no socket. Without the opt-in the guard's teardown check fails |

</frozen-after-approval>

## Code Map

| File | Change |
|---|---|
| `backend/app/connectors/real.py` | new: D2–D9 |
| `backend/app/application.py` | D10 helper and wiring; `build_app` (D2) |
| `backend/app/config.py` | D4 setting; D2 environment check |
| `backend/app/api/errors.py` | D9: `configure_logging` |
| `backend/app/api/generate.py` | docstring only (SV-23) |
| `backend/pyproject.toml`, `backend/uv.lock` | D1 |
| `backend/tests/test_real_connector.py` | new: RC1–RC26 |
| `backend/tests/conftest.py`, `test_generate.py`, `test_cost_gate.py`, `test_config.py` | CC-23 only |
| this spec, session log 959, `issues.md`, `sprint-status.yaml` | documentation and tracking |
| **Story 2.2 closeout:** `spec-2-2-cost-gate.md` (outside its frozen block), log 960, `sprint-status.yaml` | `done`, merge record |

## Verification

- **First step of Handover B:** `uv add`, the lockfile check, then a probe of facts 3–12 on the **installed** SDK with a mock transport. A contradiction stops the work before any product code.
- **Development:** the new file plus `test_generate.py`, `test_cost_gate.py`, `test_config.py`, `test_errors.py`, `test_demo.py`. **Before the PR:** one full backend run. Frontend unchanged; CI runs it.
- **Mutations (scratch copy, selected):** `max_retries` default; redirects on; `base_url`, `open_telemetry` or environment checks removed or after the import; `trust_env` on; another HTTP client; schema or effort left out of the count; `max_tokens` in the count; another system or block text; key not stripped; mode check removed; `model_copy` of the settings; own guard; demo branch builds the connector; 429 spend codes, 402 and 400 prefixes dropped or widened; counting mapped by code; `except` narrowed to SDK errors; error chained or logged; stop map entries swapped; unknown → `complete`; thinking text included; texts stripped or only the first; type checks removed; default timeout; schema keywords kept; a retry loop; document or tokens logged wrongly. Each must be killed.
- **Independent code review** before delivery. No paid call and no real key.

## Decided questions (Q1–Q7 approved as recommended by the developer at Checkpoint 336)

- **Q1 (D1):** keep SDK 2.3.x as approved, although 2.14.0 is newest? **Recommended: yes**; it supports everything needed.
- **Q2 (D4):** a 20-second counting timeout as a new setting, and per-operation timeouts without a hard total deadline? **Recommended: yes.** A true deadline needs streaming or a second thread.
- **Q3 (D7):** match the two documented 400 prefixes and the undocumented `Your credit balance is too low`? The API reference advises against matching messages, but the rate-limits page gives no other signal. **Recommended: yes.** A wrong guess only shows `ai_unavailable` instead of `ai_credits_exhausted`.
- **Q4 (D9):** one content-free `app.ai` line per provider call (AR-26)? **Recommended: yes**; otherwise a wrong key and an outage look the same, and Story 3.5's token figures have no source.
- **Q5 (D2):** refuse to start in real mode when `ANTHROPIC_LOG` or `ANTHROPIC_CUSTOM_HEADERS` is set? **Recommended: yes.**
- **Q6:** CC-23 and SV-23 as listed? **Recommended: yes.**
- **Q7 (D4):** keep 90 s (AD-15) although the first generation also compiles the grammar? **Recommended: yes**, recorded in `issues.md` and observed in the first approved call. A timed-out generation counts and may be charged.

## Review log

**Checkpoint 335, independent specification review** (a reviewer that did not write the spec; static reading of the SDK, probes with `httpx2` only): PASS WITH FINDINGS, 0 BLOCKER, 4 MAJOR, 9 MINOR, 4 NOTE. No path to `generate` around the gate was found in the app wiring. All findings are applied; the reviewer has not re-reviewed the corrections.

| Finding | Severity | Disposition |
|---|---|---|
| R335-01 | MAJOR | Applied: D2, D3; the seam is the transport, so redirect and environment rows test the production client |
| R335-02 | MAJOR | Applied: D7, RC14 rewritten to be achievable and not vacuous |
| R335-03 | MAJOR | Applied: fact 9, D4, Q2; the 115 s claim is withdrawn |
| R335-04 | MAJOR | Applied: fact 5, D4, Q7 |
| R335-05, 06, 07 | MINOR | Applied: D2, RC2, RC5 |
| R335-08 | MINOR | Applied: D2, D10, RC5; checked before the import |
| R335-09 | MINOR | Applied: CC-23 item 3 |
| R335-10 | MINOR | Applied: D12, RC26 |
| R335-11 | MINOR | Applied: fact 10, D7, Q3 |
| R335-12 | MINOR | Applied: RC12 |
| R335-13 | MINOR | Applied: D10, RC4; Story 3.1 duty |
| R335-14 to 17 | NOTE | Applied: D8, RC16, RC1, fact 8; R335-17 accepted as a limit |

**Checkpoint 336, independent code review** (a reviewer that did not write the code; scratch copy, installed SDK on fake transports and a fake socket backend): PASS WITH FINDINGS, 0 BLOCKER, 0 MAJOR, 6 MINOR, 6 NOTE. No spending bypass, retry, redirect or credential or document leak. It confirmed the frozen hash, D1–D12 against the code, the Checkpoint 335 corrections, CC-23 without weakened assertions, and SV-23.

| Finding | Severity | Disposition |
|---|---|---|
| R336-01 | MINOR | Fixed: a non-`ConnectorError` could escape on absurd token counts; the usage text is built inside the `try` (RC13, RC14) |
| R336-02 | MINOR | Fixed: the reply's bytes must be UTF-8; wrong bytes were replaced before (RC13) |
| R336-03 | MINOR | Fixed: the diagnostic line shows the reply's own status (RC25) |
| R336-04 | MINOR | Closed: RC14 also checks attributes, module globals and warnings |
| R336-05 | MINOR | Closed for the new test file; other files can still depend on an unusable proxy setting of the computer |
| R336-06 | MINOR | Closed: nine surviving mutants now have tests |
| R336-07 | NOTE | Recorded below |
| R336-08, 09 | NOTE | Accepted; `issues.md` |
| R336-10 | NOTE | Recorded below |
| R336-11 | NOTE | Existing behaviour of FastAPI's import, unchanged |
| R336-12 | NOTE | Fixed: no frame of a refusal holds the key (RC5) |

The author closed the findings after the review; the reviewer did not review them again.

**Implementation notes, outside the frozen block:**

- **Raw replies (R336-07).** The connector calls `messages.with_raw_response.create` and `.count_tokens` and reads the reply's JSON envelope itself. The probe passed, but the tests then showed that the SDK *converts* wrong types in optional integer fields (`true` and `"1"` become `1`), which D8 calls a malformed reply; fact 11 says only "without validation". The raw reply makes D8 exact. Same method, one request, no retry; both calls carry one fixed header, `X-Stainless-Raw-Response: raw`. The AI's text is still parsed only by Gate 2.
- **Packages (R336-10).** Fact 1 calls `opentelemetry-api` new. It was already locked, through FastAPI. `uv add` added four packages (`anthropic` 2.3.0, `docstring-parser` 0.18.0, `jiter` 0.19.0, `sniffio` 1.3.1) and upgraded none, so D1 holds.

## Verification record (Checkpoint 336, 2026-11-30)

| Check | Result |
|---|---|
| Installed SDK | `anthropic` 2.3.0; its source equals the wheel read at Checkpoint 335; no known advisory (OSV) for it or its dependencies |
| Probe before product code | facts 3–4 and 6–11 observed on a fake transport; also `SSLKEYLOGFILE` is ignored |
| RC1–RC26, `test_real_connector.py` | 463 passed |
| Full backend suite, on the final files | 2,007 passed, exit 0 (1,539 + 463 + 5 in `test_config.py`) |
| Selected mutations (scratch copy, control passes, final files) | 158 of 158 killed |
| Frontend | unchanged, not run locally; CI runs it |
| Manual, paid or provider calls | none |

The last mutation round before the final files had three survivors of 160: an untested empty `content` (test added), a redundant line (removed) and a typing-only guard (equivalent, left out of the count). An earlier full run (2,004 passed) preceded these last edits.

**Limits:** every result is the app and the installed SDK against a **fake transport**. Nothing shows how the provider behaves: acceptance of the schema, count accuracy, charging, real error texts, compilation time, output quality. Linux was not run locally; CI does.

## Closeout (Checkpoint 338, 2026-11-30)

- **Pull request:** [#56](https://github.com/IBE160-2026/G42-eide/pull/56), head `7a4c595ba903e607b17237e25aef1ee598bd2c58`; 4 commits (`1de9cbd`, `78bc5a2`, `71d4664`, `7a4c595`), 18 files, 2,078 insertions, 36 deletions. Created and merged by the developer.
- **Merge:** `74d08d8f4d1ab11e163800d6d4170acbd4003b7a`, parents `5ba6706` and `7a4c595`; the merged tree equals the approved head's tree. CI run 46360664160: Backend (pytest, on Linux) and Frontend (Vitest) success.
- **Carried forward:** the first approved real call and every other real-provider verification, the Story 3.1 duty and the limits review, all in `issues.md`. No provider call had been made at the merge.
- The frozen block (26 rows) is unchanged.

## First real call (Checkpoint 341, 2026-11-30)

One TXT upload to `POST /api/generate` on the merged code (`74d08d8`), approved and run by the developer with `AI_CALL_CAP=1`. Not part of the story's acceptance; no automated test uses a key.

| Evidence | Value | Source |
|---|---|---|
| Request | one upload, HTTP 200, 9.552402 s | developer-reported |
| Log, count | `outcome=ok status=200 duration_ms=372 input_tokens=3171` | developer-reported |
| Log, generate | `outcome=ok status=200 duration_ms=9152 input_tokens=3171 output_tokens=1798 stop=complete` | developer-reported |
| Console | zero usage and cost, as of 16:56 UTC, before the call: **pending** | developer-reported |
| Document | own Norwegian TXT, SHA-256 `7a56f604…d5ef`, unchanged | independently verified |
| Response file | 3,980 bytes, SHA-256 `b83ffeb397daab027b118f8f66365f8f5a1e21791cb4803fa67a8f950d910aab`; `mode` real; 6 flashcards, 6 quiz items, 6 key concepts, distinct; every `pages` empty; `skipped_pages` empty; valid against `GenerationResponse` | independently verified |
| Content | every statement traceable to the document; one spelling error («tør luft») and a few unidiomatic phrases | independently read; developer reviewed screenshots |
| Arithmetic | 3,171 × 0.10 + 1,798 × 0.50 per million = USD 0.0012161; counted minus reported input = 0 | independently verified (from the reported numbers and documented prices) |

**What it shows:** facts 2–5 hold for this request: the model, effort, schema and parameters are accepted, and for this document the count equals the reported input. **What it does not show:** the charge, PDF page references, English output, other detail levels, refusals, timeouts, error answers, a real browser or reliability. The response and the document are not committed.

**Cleanup (Checkpoint 342).** Developer-reported: the two log lines saved to a local file outside the repository; the server shut down normally; `backend/.env` **kept** with the key, `AI_MODE` changed from `real` to `demo`, `AI_CALL_CAP` still 1; the configuration check printed `mode demo | key set True`; no second generation. (Checkpoints 338 and 341 had proposed deleting the file.) Independently verified without reading the file: it is ignored by Git, untracked and in no commit; processes 4704 and 65104 are gone and nothing listens on port 8000; the saved log holds exactly the two lines above.
