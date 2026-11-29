---
title: 'Story 2.1: Upload route with the byte cap (POST /api/generate)'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-11-run-a-complete-pass-one-at-a-time-stage-6.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-14-serve-the-sample-pdf-for-demo-page-links.md'
---

<!-- APPROVED and frozen at Checkpoint 330 (2026-11-29) by the developer, as reviewed at Checkpoint 329, including Q1 (origin check), Q2 (`ai_unavailable`), Q3 (65,536 bytes) and Q4 (logs).
Freeze edits: status, the frozen markers, D9's tag and the "Decided questions" heading; no requirement, row or value changed. Whole file as presented at Handover A: 2efa3bce796d729ee38dc699a1af2a4a71b9d753a466e3c36dd8fb0a07478921.
Frozen-block SHA-256 (R235-01: CRLF to LF, the lines from "## Intent" through the last line matching ^\| UR\d+ , joined with LF, no trailing LF, UTF-8): df8418478126a2d1853b3ca0c63673c99cdbaf28db3b16a6c84e04956da739c1; 22 rows (UR1-UR22). The marker lines are excluded. -->

> **Status:** approved and frozen at Checkpoint 330 (2026-11-29). Implemented as `447b675`; merged into `main` as `2cead45` via PR #54 (2026-11-29); `status` is `done` since the closeout carried on Story 2.2's branch (Checkpoint 332).

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** the student cannot send an own document to the backend. The pipeline (`run_pass`) is complete, but no route receives an upload.

**Approach:** one route, `POST /api/generate`, which reads the multipart body in chunks **directly into memory**, enforces the exact file limit while reading, and passes the bytes to `run_pass(…, source="upload")`.

**Out of scope:** the cost gate, call cap and paid-call counter (2.2), the real connector (2.3), every frontend change, CI (C2), README.

## Verified facts (installed versions, scratch probes, Checkpoint 329)

FastAPI 0.162.2, Starlette 1.10.0, python-multipart 0.0.32, Uvicorn 0.54.0 (h11), pypdf 6.21.4.

1. **`UploadFile`/`request.form()` cannot meet the requirements.** Starlette reads the whole body before the endpoint runs, has no file-size limit (a 30 MB file was accepted), and spools file parts above 1 MB to a disk temp file. Its size option, `max_part_size`, covers only non-file parts.
2. **The parser does not detect a truncated body.** `MultipartParser.finalize()` checks nothing. Completion is known only from the `on_end` callback.
3. **Bytes after the closing boundary are ignored by the parser, without a limit**, so a total-body limit is needed besides the file limit.
4. **h11 and `Content-Length`:** a non-numeric value is refused by Uvicorn before the app (plain-text 400). With a too small value the app gets a truncated body. With a too large one it waits until the client disconnects. `Transfer-Encoding: chunked` works without the header.
5. **Early refusal reaches the browser:** Chrome 158 received the 413 reply in all 10 attempts with 12 MB and 60 MB files, although the app had read nothing. Uvicorn then discards the rest of the body.
6. **Library log records can contain input.** pypdf puts document values into warnings (reproduced: `Ignoring invalid /FirstChar /SECRETDOC`); with no handler configured, Python prints them to stderr. The multipart parser's warnings include single input characters. The Story 1.6 statement that pypdf's warnings hold no document content is incorrect.
7. **Prototype:** with the route added to a scratch copy, all 1,132 existing tests pass. No `SpooledTemporaryFile` rollover occurred.

## Requirements

| Source | Requirement | Covered by |
|---|---|---|
| Story 2.1 AC 1, AR-4, AR-18 | fields, empty = unset, `run_pass(…, "upload")`, no connector call | D1, D5; UR1–UR3 |
| AC 2, AR-15, AD-14 | exact counted file bytes; conservative early check; before the lock and stage 1 | D3, D4; UR4–UR8 |
| AC 3, AR-14 | demo refusal before the lock | D2; UR9 |
| AC 4 | missing or malformed → `invalid_request` in the envelope | D5; UR11–UR13 |
| AC 5, AR-8, NFR-1 | memory only, no temp file left | D3; UR14 |
| AR-17, AD-16 | lock after the body, busy → 409 | D6; UR15–UR17 |
| AR-26, AD-6 | no content or input in logs or replies | D7, D8; UR18–UR20 |
| 1.8-R3, 1.8-R4, 1.11 duties, 1.6 decision 7 (`issues.md`) | reader as only entry point; no raw value; thread pool; pypdf warnings | D5, D6, D8 |

## Decisions

- **D1 — route:** `POST /api/generate` in a new `backend/app/api/generate.py`. An `async` dependency receives and checks the request; the endpoint is a plain `def`, so `read_generation_inputs` **and** `run_pass` run in FastAPI's thread pool (the dependency returns the decoded text values). No `Form`, `File` or `UploadFile` parameter, because declaring one makes FastAPI parse the body itself. The endpoint returns the `GenerationResponse` instance.
- **D2 — order, before any body byte is read:**
  1. demo mode → `demo_mode_no_uploads` (403);
  2. `Origin` check (D9);
  3. no `app.state.generate_runner` → `ai_unavailable` (502): **fail closed**;
  4. declared length (D4);
  5. `Content-Type` must be `multipart/form-data` with a non-empty boundary, else `invalid_request`.

  `create_app` sets `generate_runner = None` in **both** modes. Story 2.3 is the first to set it, after the cost gate (2.2) exists; tests inject a runner with a fake connector. Until then a real-mode upload is refused without reading the document.
- **D3 — receiving:** the route drives python-multipart's `MultipartParser` from `request.stream()` with its own callbacks. File and text parts are collected in `bytearray`s. Nothing is spooled and no temp file is created. Limits while reading:
  - **file bytes** > `max_upload_bytes` → `file_too_large` (`limit: "bytes"`), before the excess is stored. The parser call processes at most one received chunk beyond the limit; nothing more is read;
  - **all body bytes** > `max_upload_bytes + max_upload_overhead_bytes` with the file within its limit → `invalid_request`. This bounds preamble, headers, text fields and data after the closing boundary.

  For each received chunk, the parser call (file limit) comes first, then the body total. A body that exceeds only one limit always gets that limit's code; a body that exceeds **both** may get either, depending on the chunking.
- **D4 — declared length:** new setting `max_upload_overhead_bytes: PositiveInt = 65536`. A `Content-Length` that is 1–18 ASCII digits and greater than `max_upload_bytes + max_upload_overhead_bytes` → `file_too_large` (`bytes`) with no read. Any other or missing value is ignored; D3 decides. The header is never used to accept anything. Consequence: a small file in an oversized body gets 413 when the length is declared and 400 (D3) when it is not.
- **D5 — form rules:** exactly one `file` part with a non-empty filename; `course_code`, `detail_level` and `output_language` at most once each, without a filename. Every part is `form-data` with one `Content-Disposition`. An unknown name, a duplicate part, a missing or incomplete closing `--boundary--`, invalid UTF-8 in a text field, a parser error or a client disconnect → `invalid_request`.
  - Text fields are decoded as strict UTF-8, so a lone surrogate can never reach the reader (1.8-R4). Empty text = unset.
  - Inputs are built only with `read_generation_inputs` (1.8-R3). A long `course_code` is cut there, not rejected.
  - The filename is decoded as UTF-8 with replacement and used only for stage 1's extension check. Only a zero-length *filename* counts as a missing file; an empty file goes to the pipeline.
  - The part's own `Content-Type` and the form's `charset` are ignored. Repeated parameters inside one header (last wins), `filename*` (ignored) and preamble text other than CR/LF are the parser's behaviour and are not specified.
- **D6 — lock, concurrency, cancellation:** only `run_pass` touches the lock, after the body is complete. A slow or aborted upload therefore never holds it. Once started, a pass runs to its end even if the client leaves; `run_pass` releases the lock in `finally` and the reply is lost. Several uploads may be received at the same time (each bounded by D3, about twice that in peak memory; their number is not bounded, accepted for a local single-user app). One that finishes while a pass runs gets 409. No new cancellation or timeout mechanism.
- **D7 — errors:** existing codes, messages, statuses and handlers only. `AppError` and `PassFailure` carry codes, never values. `AppError`s that replace a parser, decode or disconnect error are raised after the `except` block has ended, so `__context__` and `__cause__` hold no input. Traceback frames can still hold it, as `pass_runner.py` documents; nothing logs them. The upload object's `repr` shows no field values.
- **D8 — library logging (1.6 decision 7 follow-up):** `configure_logging()` adds one `NullHandler` (idempotent) to the loggers `pypdf` and `python_multipart`. Python then no longer prints their records to stderr as a last resort. Levels, filters and propagation are unchanged, and stages 1 and 2 still touch no logging, so their frozen rows hold. Limit: a root handler, if someone configures one, would still receive the records; the README commands configure none. Story 1.6's incorrect statement is recorded in the session log; its spec is not edited.
- **D9 — foreign origin [APPROVED, Q1]:** when an `Origin` header is present and differs from `allowed_origin` → `invalid_request`, before the body. A multipart POST needs no CORS preflight, so without this any website open in the student's browser could start a (later paid) pass; CORS hides only the reply. Headless Chrome 158 blocked such a probe from an opaque origin; other browsers were not tested. A request without `Origin` (such as curl) is allowed.

**Always:** existing error contract; `PassGuard` from `app.state`; 10,485,760 only from `settings.max_upload_bytes`.
**Ask first:** any other file, setting, error code or status.
**Never:** dependencies, `pyproject.toml`, `uv.lock`, `backend/app/pipeline/`, `backend/app/contracts/`, `backend/app/connectors/`, `backend/app/api/demo.py`, existing tests, frontend, README, CI, a real connector or any network call.

## I/O matrix

Tests: `backend/tests/test_generate.py`. **★** marks the eight approved cases. "Spy" is an injected runner that records its arguments; "runner" is a real `PassRunner` with `FakeConnector`. Raw ASGI is used where chunking or the number of reads matters.

| Row | Setup | Expected |
|---|---|---|
| UR1 | real mode, runner; a generated PDF and a TXT with all fields | 200, `mode: "real"`, the AD-11 envelope; the connector receives exactly one request; the PDF has page references, the TXT none |
| UR2 | spy; all fields set, with æøå in the course code and filename | `run_pass` gets the exact bytes, filename, the inputs from `read_generation_inputs` and `"upload"` |
| UR3 | spy; text fields absent, empty, or invalid values; `course_code` of 60,000 characters | defaults; the course code cut to 100; the fields' order does not matter |
| UR4 ★ | spy; file of exactly 10,485,760 bytes with normal fields | accepted; the spy receives 10,485,760 identical bytes |
| UR5 ★ | file of 10,485,761 bytes | 413 `file_too_large`, `limit: "bytes"`; spy not called |
| UR6 ★ | raw ASGI; declared length exactly `max + overhead`, above 10 MB only because of overhead and with a body of exactly that length, and one byte more | the first is accepted; the second is refused with zero reads |
| UR7 ★ | raw ASGI; declared length far above the limit | 413 `bytes`, zero `receive` calls |
| UR8 | raw ASGI; length missing, `0`, negative, non-numeric, more than 18 digits, or too small, with an endless file | 413 `bytes`; at most one chunk is read beyond the limit. With a valid body the same values are accepted. |
| UR9 ★ | demo mode; guard held; valid, invalid and oversize requests | 403 `demo_mode_no_uploads`, zero `receive` calls, guard state unchanged |
| UR10 | real mode from `create_app` without injection | `generate_runner is None` in both modes; 502 `ai_unavailable`, zero `receive` calls, no connector created |
| UR11 ★ | missing `file`; empty filename; `file` without filename; text field with filename; unknown, unnamed or duplicate part; non-`form-data` part; repeated `Content-Disposition` | 400 `invalid_request`; spy not called |
| UR12 ★ | wrong or missing content type; missing, empty or overlong boundary; garbage; empty body; truncation at every position before the final `--` is complete; closing boundary missing; invalid UTF-8, including an encoded lone surrogate, in each text field | 400 `invalid_request`; spy not called. A body that lacks only the final CRLF is accepted. |
| UR13 | raw ASGI, length undeclared or too small; total body above `max + overhead` with a small file: huge text field, CR/LF preamble, and data after the closing boundary; also an endless stream after the closing boundary | 400 `invalid_request`; at most one chunk is read beyond the limit. A total of exactly `max + overhead` received bytes is accepted, one more is refused. A short epilogue is accepted. |
| UR14 ★ | file of 10,485,760 bytes: success, oversize, malformed, disconnect; spies on `tempfile` creation | no temp file created or left in any case; after the request no reference to the upload is kept on `app.state` |
| UR15 ★ | guard already held, valid upload | 409 `generation_in_progress` only after the body is read; the guard is still held by its owner |
| UR16 | concurrent HTTP: a blocking pass on `/api/generate`, then a second `/api/generate`; and, with both runners injected on one app, the demo route in both directions | the second gets an immediate 409; the event loop answers `/api/status` meanwhile; a pass after release succeeds |
| UR17 | raw ASGI; disconnect before, during and after the file part; a half-received upload left waiting while another upload runs | `invalid_request`, spy not called, guard free; the other upload succeeds. The same after the closing boundary but before the last ASGI message. A client that leaves **while** the pass runs: the pass finishes and the guard is released. If the pass raises, the guard is released. |
| UR18 | every failure above, with marker strings in bytes, filename, part headers, course code and invalid options | exactly one `app.errors` line per error reply, none on success; Story 1.8's `app.pipeline` warning for an invalid option (field name and fallback only) is the only other app record. No marker in the reply, stderr or any `app.*` record. Through a wrapped `AppError` handler: `__context__` and `__cause__` are `None` for errors that replace another |
| UR19 | `create_app` twice in a subprocess; a PDF whose `/FirstChar` holds a marker; a malformed multipart header with a marker | nothing from `pypdf` or `python_multipart` on stderr; one `NullHandler` each; levels, filters and propagation unchanged |
| UR20 | (D9) `Origin` absent, equal, different, `null` | absent and equal accepted; the others `invalid_request`, zero reads; in demo mode the demo refusal comes first |
| UR21 | body split into chunks of 1, 2, 3 and 7 bytes and 64 KiB; file content holding near-boundary sequences | identical bytes and result for every split (bodies that exceed both limits excluded, D3) |
| UR22 | route metadata; `GET`, `HEAD`, `PUT`; CORS preflight | sync endpoint, no body parameters; 405 with `Allow: POST`; preflight allowed for the approved origin only |

</frozen-after-approval>

## Code Map

| File | Change |
|---|---|
| `backend/app/api/generate.py` | new: D1–D7, D9 |
| `backend/app/application.py` | `generate_runner = None`, include the router |
| `backend/app/config.py` | `max_upload_overhead_bytes` (D4) |
| `backend/app/api/errors.py` | D8 in `configure_logging()` only |
| `backend/tests/test_generate.py` | new: UR1–UR22 |
| this spec, the Story 2.1 session log, `issues.md`, `sprint-status.yaml` | documentation and tracking |

Workflow documentation delivered on the same branch: `_bmad-output/planning-artifacts/sprint-change-proposal-2026-11-29.md` (Checkpoint 329 decisions).

## Verification

- **Development:** `test_generate.py` and the directly affected suites.
- **Before the PR:** one full backend run. The frontend is unchanged; CI runs it.
- **Mutations (scratch copy, selected risks):** off-by-one in the file and total limits; early check removed or used to accept; demo check after the read; `on_end` ignored; duplicate or unknown part accepted; text decoded with replacement; lock taken before the body; fail-closed removed; `NullHandler` removed; origin check removed; each must be killed.
- **Independent code review** against this spec before delivery.
- **Manual:** none. No paid call.

## Decided questions (approved by the developer at Checkpoint 330)

- **Q1 (D9):** include the origin check in this story? **Recommended: yes.** It is one comparison, and it protects the later paid calls.
- **Q2 (D2):** `ai_unavailable` as the fail-closed code? **Recommended: yes.** Its meaning is true, and 2.9 already treats it as a temporary error.
- **Q3 (D4):** 65,536 bytes of overhead? **Recommended: yes**, the epic's own example.

## Review log

**Checkpoint 329, independent specification review** (a reviewer that did not write the spec; scratch experiments): PASS WITH FINDINGS, 0 BLOCKER, 3 MAJOR, 7 MINOR and 6 NOTE, including two on the workflow record. All are wording or row corrections; the design is unchanged. 6,000 mutated bodies gave no 500 and no difference between chunk splits.

| Finding | Severity | Disposition |
|---|---|---|
| R329-01 | MAJOR | Applied: UR12; only the final CRLF may be missing |
| R329-02 | MAJOR | Applied: UR18 allows Story 1.8's existing fallback warning |
| R329-03 | MAJOR | Applied: D3 states the order and the both-limits case; UR21 |
| R329-04, 05 | MINOR | Applied: UR13 undeclared length and exact edge; UR6; D4 consequence |
| R329-06 | MINOR | Applied: D1, inputs are read in the thread pool (0.74 s on the event loop for a 10 MB field otherwise) |
| R329-07 | MINOR | Applied: UR17, two disconnect cases |
| R329-08 | MINOR | Applied: D5, UR13, CR/LF preamble only |
| R329-09 | MINOR | Applied: D7, UR18 observation point |
| R329-10, 11, 13 | NOTE | Applied: D6, D5, D8 |
| R329-12 | NOTE | No contradiction found in D9; the reviewer agrees with Q1 |
| R329-14 | NOTE | Accepted: worst-case parsing 3.7 s (near-boundary data) and 6.7 s (1,000,000 one-byte chunks), in small steps |
| R329-15, 16 | MINOR, NOTE | Workflow record: 15 applied; 16 confirmed (the heading at `epics.md:1582` is Story 3.6) |

**Checkpoint 330, independent code review** (a reviewer that did not write the code; scratch copy): PASS WITH FINDINGS, 0 BLOCKER, 0 MAJOR, 5 MINOR, 3 NOTE, no product defect. It confirmed the frozen hash, D1–D9, the Code Map scope and the Checkpoint 329 corrections R329-01 to 11 and 13. 5,994 fuzzed requests in three chunk sizes gave no 500 and no split difference (bodies starting with CR or LF excluded). The full suite passed in normal and shuffled order.

| Finding | Severity | Disposition |
|---|---|---|
| R330-01 to 05 | MINOR | Closed with tests: the rest of D2's order; filename decoding; UR18 for 403, 502, 409, 500 and disconnect; UR10 no connector; the 18-digit length |
| R330-06, 07 | NOTE | Closed with tests: excess not stored; `app.state` by identity; `charset` ignored |
| R330-08 | NOTE | No change: preamble text other than CR/LF is the parser's behaviour (D5) |

The author closed the findings after the review; the reviewer did not review them again. The reviewer's surviving mutants, or an equivalent of each, were rerun and are killed.

## Verification record (Checkpoint 330, 2026-11-29)

| Check | Result |
|---|---|
| UR1–UR22, `test_generate.py` | 253 passed |
| Full backend suite, once, on the final files | 1,385 passed (1,132 before + 253), exit 0 |
| Selected mutations (scratch copy, control passes) | 48 of 48 killed before the review; 12 of 12 for the review's gaps killed afterwards |
| Frontend | unchanged, not run locally; CI runs it |
| Manual, paid calls | none |

**Limits:** the delivered code was tested as raw ASGI. The live Uvicorn and Chrome 158 observations under "Verified facts" were made with the Checkpoint 329 prototype, whose receiving logic is the same; other browsers were not tested. A root logging handler, if someone configured one, would still receive library records (D8).

## Closeout (Checkpoint 332, 2026-11-29)

- **Pull request:** [#54](https://github.com/IBE160-2026/G42-eide/pull/54), head `3003b136cc8a02b6a6133a32c82c7772d298e4c0`; 3 commits (`b96ed59`, `447b675`, `3003b13`), 10 files, 1,627 insertions, 9 deletions. Created and merged by the developer.
- **Merge:** `2cead45adc1d3893e5815eade9b9bfacba0f0f00`, parents `e9027bf` and `3003b13`; the merged tree equals the approved head's tree. CI run 46260327138: Backend (pytest) and Frontend (Vitest) success.
- **Carried forward:** browser verification of the final code (Story 2.11) and the root logging handler limit (D8), both in `issues.md`.
- The frozen block (22 rows) is unchanged.
