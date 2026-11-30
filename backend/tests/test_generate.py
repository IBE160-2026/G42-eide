"""Story 2.1: ``POST /api/generate``, the upload route (rows UR1–UR22 of the spec).

The app is driven as raw ASGI, so every test controls the chunks, the declared length and the
number of ``receive`` calls. "Spy" is an injected runner that records its arguments and then
stops the pass; "real runner" is a ``PassRunner`` with a ``FakeConnector``. Most tests use
small limits; UR4, UR5, UR6 and UR14 use the real ones. No key, no network, no provider.
"""

import asyncio
import inspect
import json
import logging
import os
import re
import subprocess
import sys
import tempfile
import threading
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path
from typing import Any

import pytest
import starlette.formparsers
from fastapi import FastAPI, Request
from fastapi.routing import APIRoute

import app.api.generate as generate_api
from app.api.errors import LOGGER_NAME, AppError, build_error_response
from app.application import create_app
from app.config import Settings
from app.connectors.demo import DemoConnector
from app.contracts.connector import ConnectorReply, ConnectorRequest
from app.contracts.errors import MESSAGES
from app.contracts.inputs import GenerationInputs
from app.pipeline.failures import PassFailure
from app.pipeline.pass_runner import PassRunner
from app.samples import DEMO_FIXTURE, SAMPLE_PDF, SAMPLES_DIR
from tests._fake_connectors import FakeConnector
from tests._fakes import FAKE_KEY
from tests._pdf import make_pdf

BACKEND = Path(__file__).resolve().parents[1]
ORIGIN = "http://localhost:3000"
MAX = 10_485_760
OVERHEAD = 65_536
SMALL_MAX, SMALL_OVERHEAD = 1_000, 700
BOUNDARY = b"XXboundary"
SECRET = "HEMMELIG"
DEFAULT_INPUTS = GenerationInputs(course_code="", detail_level="standard", output_language="nb")


# --- request building -----------------------------------------------------------------------


def part(name: bytes | None, value: bytes, filename: bytes | None = None, extra: bytes = b"") -> bytes:
    head = b"Content-Disposition: form-data"
    if name is not None:
        head += b'; name="' + name + b'"'
    if filename is not None:
        head += b'; filename="' + filename + b'"'
    return b"--" + BOUNDARY + b"\r\n" + head + b"\r\n" + extra + b"\r\n" + value + b"\r\n"


def file_part(value: bytes = b"abc", filename: bytes = b"a.txt") -> bytes:
    return part(b"file", value, filename)


def form(*parts: bytes) -> bytes:
    return b"".join(parts) + b"--" + BOUNDARY + b"--\r\n"


def split(data: bytes, size: int = 65_536) -> list[bytes]:
    return [data[i : i + size] for i in range(0, len(data), size)] or [b""]


def messages(chunks: Iterable[bytes]) -> Iterator[dict[str, Any]]:
    """A complete body: the chunks, then the last ASGI message."""
    for chunk in chunks:
        yield {"type": "http.request", "body": chunk, "more_body": True}
    yield {"type": "http.request", "body": b"", "more_body": False}


def cut_off(chunks: Iterable[bytes]) -> Iterator[dict[str, Any]]:
    """The chunks without a last message; the client then leaves."""
    for chunk in chunks:
        yield {"type": "http.request", "body": chunk, "more_body": True}


def endless(first: bytes, chunk: bytes = b"a" * 100) -> Iterator[dict[str, Any]]:
    yield {"type": "http.request", "body": first, "more_body": True}
    while True:
        yield {"type": "http.request", "body": chunk, "more_body": True}


class Reply:
    def __init__(self, status: int, headers: dict[bytes, bytes], body: bytes, reads: int) -> None:
        self.status = status
        self.headers = headers
        self.body = body
        self.reads = reads

    @property
    def data(self) -> dict[str, Any]:
        return json.loads(self.body)

    @property
    def code(self) -> str:
        return self.data["error_code"]


async def call(
    application: FastAPI,
    script: Iterable[dict[str, Any]] = (),
    *,
    content_type: bytes | None = b"multipart/form-data; boundary=" + BOUNDARY,
    length: bytes | None = None,
    origin: bytes | None = None,
    method: str = "POST",
    path: str = "/api/generate",
    headers: Iterable[tuple[bytes, bytes]] = (),
    before_read: Callable[[int], Any] | None = None,
) -> Reply:
    raw = list(headers)
    for name, value in ((b"content-type", content_type), (b"content-length", length), (b"origin", origin)):
        if value is not None:
            raw.append((name, value))
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "query_string": b"",
        "root_path": "",
        "headers": raw,
        "client": ("127.0.0.1", 1),
        "server": ("127.0.0.1", 8000),
    }
    source = iter(script)
    sent: list[dict[str, Any]] = []
    reads = 0

    async def receive() -> dict[str, Any]:
        nonlocal reads
        reads += 1
        if before_read is not None:
            waiting = before_read(reads)
            if waiting is not None:
                await waiting
        return next(source, {"type": "http.disconnect"})

    async def send(message: dict[str, Any]) -> None:
        sent.append(message)

    await application(scope, receive, send)
    start = next(m for m in sent if m["type"] == "http.response.start")
    body = b"".join(m.get("body", b"") for m in sent if m["type"] == "http.response.body")
    return Reply(start["status"], dict(start["headers"]), body, reads)


def post(application: FastAPI, script: Iterable[dict[str, Any]] = (), **kwargs: Any) -> Reply:
    return asyncio.run(call(application, script, **kwargs))


def send_form(application: FastAPI, body: bytes, **kwargs: Any) -> Reply:
    return post(application, messages(split(body)), **kwargs)


# --- runners and apps -----------------------------------------------------------------------


class Spy:
    """Records one tuple per call, then stops the pass with a recognisable code."""

    def __init__(self) -> None:
        self.calls: list[tuple[bytes, str, GenerationInputs, str]] = []

    def run_pass(self, doc: bytes, filename: str, inputs: GenerationInputs, source: str) -> Any:
        self.calls.append((doc, filename, inputs, source))
        raise PassFailure("insufficient_content")


AppFactory = Callable[..., tuple[FastAPI, Spy]]


@pytest.fixture
def spy_app(make_settings: Callable[..., Settings]) -> AppFactory:
    """A real-mode app with a spy runner; small limits unless ``real_limits=True``."""

    def build(*, real_limits: bool = False, **overrides: Any) -> tuple[FastAPI, Spy]:
        settings: dict[str, Any] = {"ai_mode": "real", "anthropic_api_key": FAKE_KEY}
        if not real_limits:
            settings |= {"max_upload_bytes": SMALL_MAX, "max_upload_overhead_bytes": SMALL_OVERHEAD}
        application = create_app(make_settings(**(settings | overrides)))
        spy = Spy()
        application.state.generate_runner = spy
        return application, spy

    return build


@pytest.fixture
def real_app(make_settings: Callable[..., Settings]) -> FastAPI:
    """A real-mode app without a runner; the test sets ``generate_runner``."""
    application = create_app(make_settings(ai_mode="real", anthropic_api_key=FAKE_KEY))
    application.state.generate_runner = None
    return application


def reply_json(pages: list[int]) -> str:
    def items(a: str, b: str) -> list[dict[str, Any]]:
        return [{a: f"{a} {n}", b: f"{b} {n}", "pages": pages} for n in range(1, 6)]

    return json.dumps(
        {
            "status": "ok",
            "summary": {"text": "Sammendrag", "pages": pages},
            "flashcards": items("front", "back"),
            "quiz": items("question", "answer"),
            "key_concepts": items("term", "explanation"),
        }
    )


def real_runner(application: FastAPI, connector: Any) -> PassRunner:
    return PassRunner(
        connector=connector, settings=application.state.settings, guard=application.state.pass_guard
    )


def assert_error(reply: Reply, status: int, code: str, limit: str | None = None) -> None:
    expected: dict[str, Any] = {"error_code": code, "message": MESSAGES[code]}  # type: ignore[index]
    if limit is not None:
        expected["limit"] = limit
    assert (reply.status, reply.data) == (status, expected)


def assert_too_large(reply: Reply) -> None:
    assert_error(reply, 413, "file_too_large", "bytes")


def assert_accepted(reply: Reply, spy: Spy, calls: int = 1) -> None:
    assert_error(reply, 422, "insufficient_content")  # the spy's own code
    assert len(spy.calls) == calls


def assert_invalid(reply: Reply, spy: Spy) -> None:
    assert_error(reply, 400, "invalid_request")
    assert spy.calls == []


# --- success and inputs (UR1–UR3) -----------------------------------------------------------


@pytest.mark.parametrize(
    ("data", "filename", "pages"),
    [(make_pdf("Lager og innkjøp", "Vareflyt"), b"f.pdf", [1, 2]), ("Lager og innkjøp".encode(), b"f.txt", [])],
    ids=["pdf", "txt"],
)
def test_ur1_success(real_app: FastAPI, data: bytes, filename: bytes, pages: list[int]) -> None:
    connector = FakeConnector(raw_json=reply_json(pages))
    real_app.state.generate_runner = real_runner(real_app, connector)
    body = form(
        file_part(data, filename),
        part(b"course_code", b"LOG201"),
        part(b"detail_level", b"brief"),
        part(b"output_language", b"en"),
    )
    reply = send_form(real_app, body, origin=ORIGIN.encode(), length=str(len(body)).encode())
    assert reply.status == 200
    assert set(reply.data) == {"mode", "results", "skipped_pages"}
    assert reply.data["mode"] == "real"
    assert reply.data["skipped_pages"] == []
    assert reply.data["results"] == {
        key: value for key, value in json.loads(reply_json(pages)).items() if key != "status"
    }
    assert reply.headers[b"access-control-allow-origin"] == ORIGIN.encode()
    assert len(connector.generate_requests) == 1
    assert connector.generate_requests[0].inputs == GenerationInputs(
        course_code="LOG201", detail_level="brief", output_language="en"
    )
    assert "Lager og innkjøp" in connector.generate_requests[0].document_block
    assert not real_app.state.pass_guard.locked()


def test_ur2_exact_arguments(spy_app: AppFactory) -> None:
    application, spy = spy_app()
    data = bytes(range(256))
    body = form(
        file_part(data, "forelesning æøå 1.PDF".encode()),
        part(b"course_code", "LØG-201 æå".encode()),
        part(b"detail_level", b"detailed"),
        part(b"output_language", b"en"),
    )
    assert_accepted(send_form(application, body), spy)
    inputs = GenerationInputs(course_code="LØG-201 æå", detail_level="detailed", output_language="en")
    assert spy.calls == [(data, "forelesning æøå 1.PDF", inputs, "upload")]


def test_ur2_inputs_only_from_the_reader(spy_app: AppFactory, monkeypatch: pytest.MonkeyPatch) -> None:
    application, spy = spy_app()
    made = GenerationInputs(course_code="fra leseren", detail_level="brief", output_language="nb")
    seen: list[tuple[dict[str, Any], int]] = []

    def reader(**values: Any) -> GenerationInputs:
        seen.append((values, threading.get_ident()))
        return made

    monkeypatch.setattr(generate_api, "read_generation_inputs", reader)
    assert_accepted(send_form(application, form(file_part(), part(b"course_code", b"X"))), spy)
    assert [values for values, _ in seen] == [
        {"course_code": "X", "detail_level": None, "output_language": None}
    ]
    assert seen[0][1] != threading.get_ident()  # in the thread pool, not on the event loop
    assert spy.calls[0][2] is made


def test_d5_filename_is_decoded_with_replacement(spy_app: AppFactory) -> None:
    application, spy = spy_app()
    assert_accepted(send_form(application, form(file_part(filename=b"\xff\xfe.pdf"))), spy)
    assert spy.calls[0][1] == "\ufffd\ufffd.pdf"


def test_d5_charset_is_ignored(spy_app: AppFactory) -> None:
    application, spy = spy_app()
    content_type = b"multipart/form-data; charset=latin-1; boundary=" + BOUNDARY
    body = form(file_part(), part(b"course_code", "Ø".encode()))
    assert_accepted(send_form(application, body, content_type=content_type), spy)
    assert spy.calls[0][2].course_code == "Ø"


@pytest.mark.parametrize(
    "fields",
    [
        [],
        [(b"course_code", b""), (b"detail_level", b""), (b"output_language", b"")],
        [(b"detail_level", b"huge"), (b"output_language", b"sv")],
    ],
    ids=["absent", "empty", "invalid"],
)
def test_ur3_defaults(spy_app: AppFactory, fields: list[tuple[bytes, bytes]]) -> None:
    application, spy = spy_app()
    texts = [part(name, value) for name, value in fields]
    assert_accepted(send_form(application, form(*texts, file_part())), spy)
    assert_accepted(send_form(application, form(file_part(), *reversed(texts))), spy, calls=2)
    assert [inputs for _, _, inputs, _ in spy.calls] == [DEFAULT_INPUTS, DEFAULT_INPUTS]


def test_ur3_long_course_code_is_cut(spy_app: AppFactory) -> None:
    application, spy = spy_app(real_limits=True)
    assert_accepted(send_form(application, form(file_part(), part(b"course_code", b"a" * 60_000))), spy)
    assert spy.calls[0][2].course_code == "a" * 100


# --- limits (UR4–UR8, UR13) -----------------------------------------------------------------


def test_ur4_exact_limit(spy_app: AppFactory) -> None:
    application, spy = spy_app(real_limits=True)
    assert application.state.settings.max_upload_bytes == MAX
    data = os.urandom(MAX)
    body = form(
        file_part(data),
        part(b"course_code", b"LOG201"),
        part(b"detail_level", b"standard"),
        part(b"output_language", b"nb"),
    )
    assert_accepted(send_form(application, body, length=str(len(body)).encode()), spy)
    assert len(spy.calls[0][0]) == MAX
    assert spy.calls[0][0] == data


@pytest.mark.parametrize("declared", [True, False])
def test_ur5_one_byte_more(spy_app: AppFactory, declared: bool) -> None:
    application, spy = spy_app(real_limits=True)
    body = form(file_part(b"a" * (MAX + 1)))
    reply = send_form(application, body, length=str(len(body)).encode() if declared else None)
    assert_too_large(reply)
    assert spy.calls == []


def body_of_total(total: int, data: bytes) -> bytes:
    """A form around ``data`` padded to exactly ``total`` bytes by the course code."""
    empty = len(form(file_part(data), part(b"course_code", b"")))
    body = form(file_part(data), part(b"course_code", b"a" * (total - empty)))
    assert len(body) == total
    return body


def test_ur6_overhead_boundary(spy_app: AppFactory) -> None:
    application, spy = spy_app(real_limits=True)
    body = body_of_total(MAX + OVERHEAD, b"a" * MAX)
    assert_accepted(send_form(application, body, length=str(MAX + OVERHEAD).encode()), spy)
    reply = send_form(application, body, length=str(MAX + OVERHEAD + 1).encode())
    assert_too_large(reply)
    assert (reply.reads, len(spy.calls)) == (0, 1)


@pytest.mark.parametrize("length", [b"99999999999", b"9" * 18])
def test_ur7_far_above(spy_app: AppFactory, length: bytes) -> None:
    application, spy = spy_app(real_limits=True)
    reply = send_form(application, form(file_part()), length=length)
    assert_too_large(reply)
    assert (reply.reads, spy.calls) == (0, [])


def test_d3_the_excess_is_not_stored() -> None:
    received = generate_api._UploadForm(10)
    parser = generate_api.MultipartParser(BOUNDARY, received.callbacks())
    parser.write(file_part(b"a" * 5)[:-2])
    with pytest.raises(AppError):
        parser.write(b"a" * 1_000)
    assert len(received.parts["file"]) <= 10


LENGTHS = [None, b"", b"0", b"5", b"-1", b"abc", b"1e3", "²".encode("latin-1"), b"9" * 19, b"9" * 5000]


@pytest.mark.parametrize("length", LENGTHS, ids=[str(value)[:12] for value in LENGTHS])
def test_ur8_unusable_length(spy_app: AppFactory, length: bytes | None) -> None:
    application, spy = spy_app()
    start = part(b"file", b"", b"a.txt")[:-2]
    reply = post(application, endless(start), length=length)
    assert_too_large(reply)
    assert spy.calls == []
    # The parser holds back nothing here (no CR in the data): the first chunk that crosses
    # the limit is the last one read.
    assert reply.reads == 1 + SMALL_MAX // 100 + 1
    assert_accepted(send_form(application, form(file_part()), length=length), spy)


def small_total(extra: int) -> bytes:
    return body_of_total(SMALL_MAX + SMALL_OVERHEAD + extra, b"abc")


@pytest.mark.parametrize("length", [None, b"5"])
@pytest.mark.parametrize("size", [1, 7, 65_536])
def test_ur13_total_limit_exact_edge(spy_app: AppFactory, length: bytes | None, size: int) -> None:
    application, spy = spy_app()
    assert_accepted(post(application, messages(split(small_total(0), size)), length=length), spy)
    spy.calls.clear()
    assert_invalid(post(application, messages(split(small_total(1), size)), length=length), spy)


@pytest.mark.parametrize(
    "body",
    [
        form(file_part(), part(b"course_code", b"a" * 2_000)),
        b"\r\n" * 1_000 + form(file_part()),
        form(file_part()) + b"x" * 2_000,
    ],
    ids=["field", "preamble", "epilogue"],
)
@pytest.mark.parametrize("length", [None, b"5"])
def test_ur13_total_limit(spy_app: AppFactory, body: bytes, length: bytes | None) -> None:
    application, spy = spy_app()
    reply = post(application, messages(split(body, 100)), length=length)
    assert_invalid(reply, spy)
    assert reply.reads == (SMALL_MAX + SMALL_OVERHEAD) // 100 + 1


def test_ur13_endless_epilogue_and_short_epilogue(spy_app: AppFactory) -> None:
    application, spy = spy_app()
    first = form(file_part())
    reply = post(application, endless(first))
    assert_invalid(reply, spy)
    assert reply.reads == 1 + (SMALL_MAX + SMALL_OVERHEAD - len(first)) // 100 + 1
    assert_accepted(send_form(application, first + b"\r\nepilogue"), spy)


def test_ur13_declared_oversized_body_is_413(spy_app: AppFactory) -> None:
    application, spy = spy_app()
    body = small_total(1)
    reply = send_form(application, body, length=str(len(body)).encode())
    assert_too_large(reply)
    assert (reply.reads, spy.calls) == (0, [])


# --- refusals before the body (UR9, UR10, UR20) ---------------------------------------------


@pytest.mark.parametrize("held", [True, False])
@pytest.mark.parametrize(
    "kwargs",
    [{}, {"length": b"99999999999"}, {"content_type": None}, {"origin": b"https://example.com"}],
    ids=["valid", "oversize", "invalid", "origin"],
)
def test_ur9_demo_refusal_before_the_lock(demo_app: FastAPI, kwargs: dict[str, Any], held: bool) -> None:
    guard = demo_app.state.pass_guard
    demo_app.state.generate_runner = spy = Spy()  # even with a runner, demo mode refuses
    if held:
        assert guard.try_acquire()
    reply = send_form(demo_app, form(file_part()), **kwargs)
    assert_error(reply, 403, "demo_mode_no_uploads")
    assert (reply.reads, spy.calls, guard.locked()) == (0, [], held)


def test_ur10_real_mode_fails_closed(real_app: FastAPI, demo_app: FastAPI) -> None:
    assert demo_app.state.generate_runner is None
    assert real_app.state.generate_runner is None
    assert real_app.state.demo_runner is None
    for kwargs in ({}, {"length": b"99999999999"}, {"content_type": None}):
        reply = send_form(real_app, form(file_part()), **kwargs)
        assert_error(reply, 502, "ai_unavailable")
        assert reply.reads == 0
    assert not real_app.state.pass_guard.locked()


@pytest.mark.parametrize("origin", [None, ORIGIN.encode()])
def test_ur20_own_or_no_origin(spy_app: AppFactory, origin: bytes | None) -> None:
    application, spy = spy_app()
    assert_accepted(send_form(application, form(file_part()), origin=origin), spy)


@pytest.mark.parametrize(
    "origin",
    [b"https://example.com", b"null", b"", b"http://localhost:3001", b"http://127.0.0.1:3000", b"HTTP://LOCALHOST:3000"],
)
def test_ur20_other_origin(spy_app: AppFactory, origin: bytes) -> None:
    application, spy = spy_app()
    reply = send_form(application, form(file_part()), origin=origin)
    assert_invalid(reply, spy)
    assert reply.reads == 0


def test_d2_order_of_refusals(real_app: FastAPI, spy_app: AppFactory) -> None:
    foreign = {"origin": b"https://example.com"}
    assert_error(send_form(real_app, form(file_part()), **foreign), 400, "invalid_request")  # before fail-closed
    application, spy = spy_app()
    huge = {"length": b"99999999999"}
    assert_invalid(send_form(application, form(file_part()), **foreign, **huge), spy)  # before the length
    assert_too_large(send_form(application, form(file_part()), content_type=None, **huge))  # before the type


def test_ur10_real_mode_creates_no_demo_connector_and_one_runner(
    make_settings: Callable[..., Settings], monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("real mode created a demo connector")

    runners: list[PassRunner] = []

    def recorded(**kwargs: Any) -> PassRunner:
        runners.append(PassRunner(**kwargs))
        return runners[-1]

    monkeypatch.setattr("app.application.DemoConnector", refuse)
    monkeypatch.setattr("app.application.PassRunner", recorded)
    application = create_app(make_settings(ai_mode="real", anthropic_api_key=FAKE_KEY))
    assert runners == [application.state.generate_runner]


# --- form rules (UR11, UR12) ----------------------------------------------------------------

BAD_FORMS: dict[str, bytes] = {
    "missing file": form(part(b"course_code", b"LOG201")),
    "no parts": form(),
    "empty filename": form(file_part(filename=b"")),
    "file without filename": form(part(b"file", b"abc")),
    "text field with filename": form(file_part(), part(b"course_code", b"a", b"b.txt")),
    "text field with empty filename": form(file_part(), part(b"course_code", b"a", b"")),
    "unknown part": form(file_part(), part(b"other", b"a")),
    "unknown file part": form(file_part(), part(b"file2", b"a", b"b.txt")),
    "unnamed part": form(file_part(), part(None, b"a")),
    "other case": form(part(b"File", b"abc", b"a.txt")),
    "duplicate file": form(file_part(), file_part()),
    "duplicate text": form(file_part(), part(b"course_code", b"a"), part(b"course_code", b"a")),
    "duplicate empty text": form(part(b"detail_level", b""), part(b"detail_level", b""), file_part()),
    "not form-data": form(file_part()).replace(b"form-data", b"attachment"),
    "no disposition": form(file_part()).replace(b"Content-Disposition", b"X-Disposition"),
    "repeated disposition": form(
        part(b"file", b"abc", b"a.txt", extra=b'content-disposition: form-data; name="file"; filename="a.txt"\r\n')
    ),
}


@pytest.mark.parametrize("body", BAD_FORMS.values(), ids=BAD_FORMS.keys())
def test_ur11_form_rules(spy_app: AppFactory, body: bytes) -> None:
    application, spy = spy_app()
    assert_invalid(send_form(application, body), spy)


def test_ur11_disposition_is_per_part(spy_app: AppFactory) -> None:
    # A later part must not inherit an earlier part's header.
    application, spy = spy_app()
    later = b"--" + BOUNDARY + b"\r\nX: y\r\n\r\nabc\r\n"
    assert_invalid(send_form(application, form(file_part(), later)), spy)


def test_ur11_an_empty_file_is_a_file(spy_app: AppFactory) -> None:
    application, spy = spy_app()
    assert_accepted(send_form(application, form(file_part(b""))), spy)
    assert spy.calls[0][:2] == (b"", "a.txt")


@pytest.mark.parametrize(
    "content_type",
    [
        None,
        b"",
        b"multipart/form-data",
        b"multipart/form-data; boundary=",
        b'multipart/form-data; boundary=""',
        b"multipart/form-data; boundary=" + b"X" * 257,
        b"multipart/form-data; boundary=other",
        b"multipart/mixed; boundary=" + BOUNDARY,
        b"application/x-www-form-urlencoded",
        b"application/json",
    ],
)
def test_ur12_content_type(spy_app: AppFactory, content_type: bytes | None) -> None:
    application, spy = spy_app()
    assert_invalid(send_form(application, form(file_part()), content_type=content_type), spy)


@pytest.mark.parametrize(
    "body",
    [
        b"",
        b"\x00",
        b"garbage",
        b"--" + BOUNDARY + b"Z\r\n",
        b"--" + BOUNDARY + b"\r\nBad\x01Header: x\r\n\r\n",
        b"--" + BOUNDARY + b"\r\n" + b"X: y\r\n" * 50 + b"\r\n",
        b"\r\n" * 100,
        file_part(),
    ],
)
def test_ur12_malformed_body(spy_app: AppFactory, body: bytes) -> None:
    application, spy = spy_app()
    assert_invalid(send_form(application, body), spy)


def test_ur12_every_truncation(spy_app: AppFactory) -> None:
    application, spy = spy_app()
    body = form(part(b"course_code", b"a"), file_part())
    assert body.endswith(b"--\r\n")
    for end in range(len(body) - 2):
        assert_invalid(send_form(application, body[:end]), spy)
    # Only the final CRLF may be missing.
    for end in (len(body) - 2, len(body) - 1, len(body)):
        spy.calls.clear()
        assert_accepted(send_form(application, body[:end]), spy)


@pytest.mark.parametrize("name", [b"course_code", b"detail_level", b"output_language"])
@pytest.mark.parametrize("value", [b"\xff", b"LOG\xe6", b"\xed\xa0\x80", b"\xed\xbf\xbf", b"\xc3"])
def test_ur12_text_must_be_utf8(spy_app: AppFactory, name: bytes, value: bytes) -> None:
    application, spy = spy_app()
    assert_invalid(send_form(application, form(file_part(), part(name, value))), spy)


# --- memory only (UR14) ---------------------------------------------------------------------


@pytest.mark.parametrize("case", ["success", "oversize", "malformed", "disconnect"])
def test_ur14_no_temp_file(spy_app: AppFactory, monkeypatch: pytest.MonkeyPatch, case: str) -> None:
    application, spy = spy_app(real_limits=True)
    created: list[str] = []

    def record(name: str, original: Any) -> Any:
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            created.append(name)
            return original(*args, **kwargs)

        return wrapper

    names = ("SpooledTemporaryFile", "TemporaryFile", "NamedTemporaryFile", "mkstemp", "mkdtemp")
    for name in names:
        monkeypatch.setattr(tempfile, name, record(name, getattr(tempfile, name)))
    monkeypatch.setattr(
        starlette.formparsers,
        "SpooledTemporaryFile",
        record("starlette", starlette.formparsers.SpooledTemporaryFile),
    )
    state = vars(application.state)["_state"]
    before = {key: id(value) for key, value in state.items()}
    data = b"a" * MAX
    if case == "success":
        assert_accepted(send_form(application, form(file_part(data))), spy)
    elif case == "oversize":
        assert_too_large(send_form(application, form(file_part(data + b"a"))))
    elif case == "malformed":
        assert_invalid(send_form(application, file_part(data)), spy)
    else:
        assert_invalid(post(application, cut_off(split(file_part(data)))), spy)
    assert created == []
    assert {key: id(value) for key, value in state.items()} == before


# --- lock, concurrency, disconnects (UR15–UR17) ---------------------------------------------


def test_ur15_busy_after_the_body(real_app: FastAPI) -> None:
    connector = FakeConnector(raw_json=reply_json([]))
    real_app.state.generate_runner = real_runner(real_app, connector)
    guard = real_app.state.pass_guard
    assert guard.try_acquire()
    chunks = split(form(file_part(b"a" * 500)), 100)
    reply = post(real_app, messages(chunks))
    assert_error(reply, 409, "generation_in_progress")
    assert reply.reads == len(chunks) + 1  # the whole body, then the lock
    assert guard.locked()  # still the holder's
    assert connector.generate_requests == []
    guard.release()


class BlockingConnector:
    """Holds the first ``generate`` until the test releases it."""

    def __init__(self, inner: Any) -> None:
        self.inner = inner
        self.entered = threading.Event()
        self.go = threading.Event()

    def count_input_tokens(self, request: ConnectorRequest) -> int:
        return self.inner.count_input_tokens(request)

    def generate(self, request: ConnectorRequest) -> ConnectorReply:
        self.entered.set()
        if not self.go.wait(timeout=10):
            raise AssertionError("the test never released the pass")
        return self.inner.generate(request)


async def entered(connector: BlockingConnector) -> None:
    assert await asyncio.to_thread(connector.entered.wait, 10)


TXT = form(file_part("Lager og innkjøp".encode()))


def generate(application: FastAPI) -> Any:
    return call(application, messages(split(TXT)))


def demo(application: FastAPI) -> Any:
    return call(application, messages([b""]), content_type=None, path="/api/demo")


def both_runners(application: FastAPI, blocked: str) -> BlockingConnector:
    """Give one app both routes' runners on its one guard; block the chosen one."""
    upload: Any = FakeConnector(raw_json=reply_json([]))
    sample: Any = DemoConnector(SAMPLES_DIR / DEMO_FIXTURE)
    blocking = BlockingConnector(upload if blocked == "generate" else sample)
    application.state.generate_runner = real_runner(application, blocking if blocked == "generate" else upload)
    application.state.demo_runner = real_runner(application, blocking if blocked == "demo" else sample)
    application.state.demo_sample_pdf = SAMPLES_DIR / SAMPLE_PDF
    return blocking


@pytest.mark.parametrize(
    ("first", "second"),
    [("generate", "generate"), ("generate", "demo"), ("demo", "generate")],
)
def test_ur16_one_pass_at_a_time(real_app: FastAPI, first: str, second: str) -> None:
    routes = {"generate": generate, "demo": demo}
    blocking = both_runners(real_app, first)

    async def scenario() -> None:
        running = asyncio.create_task(routes[first](real_app))
        try:
            await entered(blocking)
            # One event loop serves everything, so these replies prove that it is not blocked.
            refused = await asyncio.wait_for(routes[second](real_app), timeout=5)
            assert_error(refused, 409, "generation_in_progress")
            status = await asyncio.wait_for(
                call(real_app, messages([b""]), content_type=None, method="GET", path="/api/status"), timeout=5
            )
            assert status.status == 200
            assert not running.done()
            assert real_app.state.pass_guard.locked()
        finally:
            blocking.go.set()
        assert (await running).status == 200
        assert (await routes[second](real_app)).status == 200

    asyncio.run(scenario())
    assert not real_app.state.pass_guard.locked()


BODY = form(part(b"course_code", b"LOG201"), file_part(b"abc" * 20), part(b"detail_level", b"brief"))
FILE_AT = BODY.index(b"abcabc")


@pytest.mark.parametrize(
    "cut",
    [0, 10, FILE_AT, FILE_AT + 20, BODY.index(b"detail_level"), len(BODY)],
    ids=["no body", "boundary", "file start", "in the file", "after the file", "after the closing boundary"],
)
def test_ur17_disconnect_while_receiving(spy_app: AppFactory, cut: int) -> None:
    application, spy = spy_app()
    assert_invalid(post(application, cut_off([BODY[:cut]] if cut else [])), spy)
    assert not application.state.pass_guard.locked()
    assert_accepted(send_form(application, BODY), spy)


def test_ur17_a_waiting_upload_does_not_block_another(real_app: FastAPI) -> None:
    real_app.state.generate_runner = real_runner(real_app, FakeConnector(raw_json=reply_json([])))

    async def scenario() -> None:
        resume, waiting = asyncio.Event(), asyncio.Event()

        def pause(read: int) -> Any:
            if read != 2:
                return None
            waiting.set()
            return resume.wait()

        slow = asyncio.create_task(call(real_app, messages([TXT[:60], TXT[60:]]), before_read=pause))
        await asyncio.wait_for(waiting.wait(), timeout=5)
        assert not real_app.state.pass_guard.locked()
        assert (await asyncio.wait_for(generate(real_app), timeout=5)).status == 200
        resume.set()
        assert (await slow).status == 200

    asyncio.run(scenario())


def test_ur17_client_leaves_during_the_pass(real_app: FastAPI) -> None:
    blocking = BlockingConnector(FakeConnector(raw_json=reply_json([])))
    real_app.state.generate_runner = real_runner(real_app, blocking)

    async def scenario() -> None:
        # After the last message, every further receive is a disconnect.
        running = asyncio.create_task(generate(real_app))
        await entered(blocking)
        assert real_app.state.pass_guard.locked()
        running.cancel()  # the strongest form of "the client is gone"
        await asyncio.sleep(0.05)
        assert real_app.state.pass_guard.locked()  # the pass goes on and keeps its lock
        assert_error(await generate(real_app), 409, "generation_in_progress")
        blocking.go.set()
        await asyncio.gather(running, return_exceptions=True)
        for _ in range(200):
            if not real_app.state.pass_guard.locked():
                break
            await asyncio.sleep(0.01)
        assert len(blocking.inner.generate_requests) == 1  # it ran to its end
        assert (await generate(real_app)).status == 200

    asyncio.run(scenario())
    assert not real_app.state.pass_guard.locked()


def test_ur17_a_failing_pass_releases_the_lock(real_app: FastAPI) -> None:
    class Broken:
        def count_input_tokens(self, request: ConnectorRequest) -> int:
            return 1000

        def generate(self, request: ConnectorRequest) -> ConnectorReply:
            raise RuntimeError(SECRET)

    real_app.state.generate_runner = real_runner(real_app, Broken())
    reply = send_form(real_app, TXT)
    assert (reply.status, reply.code) == (500, "internal_error")
    assert SECRET.encode() not in reply.body
    assert not real_app.state.pass_guard.locked()


# --- nothing from the request in replies, logs or stderr (UR18, UR19) -----------------------

S = SECRET.encode()
LEAKS: dict[str, tuple[bytes, dict[str, Any], str]] = {
    "accepted": (form(file_part(S, S + b".txt"), part(b"course_code", S)), {}, "insufficient_content"),
    "oversize": (form(file_part(S * 1_000, S)), {}, "file_too_large"),
    "declared": (form(file_part(S)), {"length": b"99999"}, "file_too_large"),
    "total": (form(file_part(S), part(b"course_code", S * 500)), {}, "invalid_request"),
    "unknown part": (form(file_part(S), part(S, S)), {}, "invalid_request"),
    "bad header": (b"--" + BOUNDARY + b"\r\n" + S + b"\x01: x\r\n\r\n", {}, "invalid_request"),
    "garbage": (S, {}, "invalid_request"),
    "truncated": (file_part(S, S), {}, "invalid_request"),
    "not utf-8": (form(file_part(S), part(b"course_code", S + b"\xff")), {}, "invalid_request"),
    "surrogate": (form(file_part(S), part(b"course_code", S + b"\xed\xa0\x80")), {}, "invalid_request"),
    "origin": (form(file_part(S)), {"origin": b"https://" + S}, "invalid_request"),
    "content type": (form(file_part(S)), {"content_type": b"text/" + S}, "invalid_request"),
    "boundary": (form(file_part(S)), {"content_type": b"multipart/form-data; boundary=" + S * 40}, "invalid_request"),
    "part header": (form(part(b"file", S, b"a.txt", extra=b"X-Extra: " + S + b"\r\n")), {}, "insufficient_content"),
    "invalid option": (form(file_part(S), part(b"detail_level", S)), {}, "insufficient_content"),
    "duplicate part": (form(file_part(S), file_part(S, S)), {}, "invalid_request"),
    "empty filename": (form(file_part(S, b"")), {}, "invalid_request"),
}


@pytest.fixture
def app_records(caplog: pytest.LogCaptureFixture) -> Iterator[Callable[[], list[logging.LogRecord]]]:
    """Every record of the ``app`` loggers (``app.errors`` does not propagate)."""
    caplog.set_level(logging.DEBUG)
    error_logger = logging.getLogger(LOGGER_NAME)
    added = caplog.handler not in error_logger.handlers
    if added:
        error_logger.addHandler(caplog.handler)
    yield lambda: [r for r in caplog.records if r.name.split(".")[0] == "app"]
    if added:
        error_logger.removeHandler(caplog.handler)


@pytest.mark.parametrize("case", LEAKS)
def test_ur18_no_input_in_reply_or_logs(
    spy_app: AppFactory,
    app_records: Callable[[], list[logging.LogRecord]],
    capfd: pytest.CaptureFixture[str],
    case: str,
) -> None:
    body, kwargs, code = LEAKS[case]
    application, _ = spy_app()
    contexts: list[tuple[BaseException | None, BaseException | None]] = []

    async def wrapped(request: Request, error: Exception) -> Any:
        assert isinstance(error, AppError)
        contexts.append((error.__context__, error.__cause__))
        return build_error_response(request.scope, error.code, limit=error.limit)

    application.add_exception_handler(AppError, wrapped)
    reply = send_form(application, body, **kwargs)
    assert reply.code == code
    assert all(pair == (None, None) for pair in contexts)
    assert len(contexts) == (0 if code == "insufficient_content" else 1)

    records = app_records()
    errors = [r for r in records if r.name == LOGGER_NAME]
    assert len(errors) == 1
    assert re.fullmatch(rf"stage=api code={code} duration_ms=\d+", errors[0].getMessage())
    others = [r.getMessage() for r in records if r.name != LOGGER_NAME]
    expected = ["stage=prompt field=detail_level fallback=standard"] if case == "invalid option" else []
    assert others == expected
    output = capfd.readouterr()
    for text in (reply.body.decode(), repr(reply.headers), output.out, output.err, *(repr(vars(r)) for r in records)):
        assert SECRET not in text
        assert SECRET.lower() not in text.lower()


def assert_no_leak(
    reply: Reply, code: str, records: list[logging.LogRecord], capfd: pytest.CaptureFixture[str]
) -> None:
    """One code-only line, and no marker anywhere."""
    assert reply.code == code
    line = rf"stage=api code={code} duration_ms=\d+( reference_id=[0-9a-f]{{8}})?"
    assert len(records) == 1 and re.fullmatch(line, records[0].getMessage())
    output = capfd.readouterr()
    for text in (reply.body.decode(), output.out, output.err, repr(vars(records[0]))):
        assert SECRET not in text


@pytest.mark.parametrize("complete", [False, True], ids=["in the file", "after the closing boundary"])
def test_ur18_disconnect_leaks_nothing(
    spy_app: AppFactory,
    app_records: Callable[[], list[logging.LogRecord]],
    capfd: pytest.CaptureFixture[str],
    complete: bool,
) -> None:
    application, spy = spy_app()
    contexts: list[Any] = []

    async def wrapped(request: Request, error: Exception) -> Any:
        contexts.append((error.__context__, error.__cause__))
        return build_error_response(request.scope, "invalid_request")

    application.add_exception_handler(AppError, wrapped)
    body = form(file_part(S, S)) if complete else part(b"course_code", S) + file_part(S, S)
    reply = post(application, cut_off([body]))
    assert_invalid(reply, spy)
    assert contexts == [(None, None)]
    assert_no_leak(reply, "invalid_request", app_records(), capfd)


@pytest.mark.parametrize("code", ["demo_mode_no_uploads", "ai_unavailable", "generation_in_progress", "internal_error"])
def test_ur18_other_refusals_leak_nothing(
    demo_app: FastAPI,
    real_app: FastAPI,
    app_records: Callable[[], list[logging.LogRecord]],
    capfd: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    code: str,
) -> None:
    application = demo_app if code == "demo_mode_no_uploads" else real_app
    if code in ("generation_in_progress", "internal_error"):
        connector = FakeConnector(raw_json=reply_json([]))
        real_app.state.generate_runner = real_runner(real_app, connector)
        if code == "generation_in_progress":
            assert real_app.state.pass_guard.try_acquire()
        else:

            def broken(request: ConnectorRequest) -> ConnectorReply:
                raise RuntimeError(request.document_block)

            monkeypatch.setattr(connector, "generate", broken)
    reply = send_form(application, form(file_part(S, S + b".txt"), part(b"course_code", S)))
    assert_no_leak(reply, code, app_records(), capfd)


def test_ur18_success_logs_nothing(
    real_app: FastAPI,
    app_records: Callable[[], list[logging.LogRecord]],
    capfd: pytest.CaptureFixture[str],
) -> None:
    real_app.state.generate_runner = real_runner(real_app, FakeConnector(raw_json=reply_json([])))
    assert send_form(real_app, form(file_part(S), part(b"course_code", S))).status == 200
    assert app_records() == []
    output = capfd.readouterr()
    assert SECRET not in output.out + output.err


def test_ur18_upload_repr_shows_no_values() -> None:
    upload = generate_api.Upload(data=S, filename=SECRET, texts={SECRET: SECRET})
    assert SECRET not in repr(upload) and SECRET not in str(upload)


LIBRARY_SCRIPT = r"""
import logging, sys
from io import BytesIO
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, NameObject, NumberObject
from python_multipart.exceptions import FormParserError
from python_multipart.multipart import MultipartParser

names = ["pypdf", "python_multipart"]
loggers = [logging.getLogger(n) for n in names]
def state():
    return [(l.level, list(l.filters), l.propagate, l.disabled) for l in loggers]
before = state()
if sys.argv[1] == "app":
    from app.application import create_app
    from app.config import load_settings
    create_app(load_settings(_env_file=None))
    create_app(load_settings(_env_file=None))
assert state() == before
count = [sum(type(h) is logging.NullHandler for h in l.handlers) for l in loggers]
assert count == ([1, 1] if sys.argv[1] == "app" else [0, 0]), count

writer = PdfWriter()
page = writer.add_blank_page(100, 100)
font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
    NameObject("/BaseFont"): NameObject("/Helvetica"), NameObject("/FirstChar"): NameObject("/HEMMELIG"),
    NameObject("/Widths"): ArrayObject([NumberObject(1)])})
page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
stream = DecodedStreamObject()
stream.set_data(b"BT /F1 12 Tf (hei) Tj ET")
page[NameObject("/Contents")] = writer._add_object(stream)
data = BytesIO()
writer.write(data)
assert PdfReader(data).pages[0].extract_text() == "hei"
try:
    MultipartParser(b"X", {}).write(b"--X\r\nHEMMELIG\x01: x\r\n\r\n")
except FormParserError:
    pass
else:
    raise AssertionError("expected a parser error")
"""


@pytest.mark.parametrize("mode", ["control", "app"])
def test_ur19_library_records_do_not_reach_stderr(mode: str) -> None:
    result = subprocess.run(
        [sys.executable, "-c", LIBRARY_SCRIPT, mode],
        cwd=BACKEND,
        env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"},
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    if mode == "control":
        # Without the app's setup both libraries print input: the check below can fail.
        assert "Ignoring invalid /FirstChar /HEMMELIG" in result.stderr
        assert "Found invalid character" in result.stderr
    else:
        assert (result.stdout, result.stderr) == ("", "")


# --- chunk splits and route metadata (UR21, UR22) -------------------------------------------


@pytest.mark.parametrize("size", [1, 2, 3, 7, 65_536])
def test_ur21_every_split_gives_the_same_result(spy_app: AppFactory, size: int) -> None:
    application, spy = spy_app()
    tricky = b"\r\n--XXboun\r\n--XXboundaryX\r\n--XXboundary-\r\r\n\r\n--XXboundary\r\r--" * 3
    body = form(file_part(tricky, b"a.pdf"), part(b"course_code", "LØG".encode()))
    reply = post(application, messages(split(body, size)))
    assert_accepted(reply, spy)
    inputs = GenerationInputs(course_code="LØG", detail_level="standard", output_language="nb")
    assert spy.calls == [(tricky, "a.pdf", inputs, "upload")]


@pytest.mark.parametrize("size", [1, 2, 3, 7, 65_536])
@pytest.mark.parametrize("name", BAD_FORMS)
def test_ur21_bad_forms_stay_bad_for_every_split(spy_app: AppFactory, size: int, name: str) -> None:
    application, spy = spy_app()
    assert_invalid(post(application, messages(split(BAD_FORMS[name], size))), spy)


@pytest.mark.parametrize("size", [1, 2, 3, 7, 65_536])
def test_ur21_file_limit_for_every_split(spy_app: AppFactory, size: int) -> None:
    application, spy = spy_app()
    exact, over = form(file_part(b"a" * SMALL_MAX)), form(file_part(b"a" * (SMALL_MAX + 1)))
    assert_accepted(post(application, messages(split(exact, size))), spy)
    spy.calls.clear()
    assert_too_large(post(application, messages(split(over, size))))
    assert spy.calls == []


def registered_route(application: FastAPI) -> APIRoute:
    found: list[APIRoute] = []
    for entry in application.routes:
        nested = getattr(getattr(entry, "original_router", None), "routes", [entry])
        found += [r for r in nested if isinstance(r, APIRoute) and r.path == "/api/generate"]
    assert len(found) == 1
    return found[0]


def test_ur22_route_metadata(demo_app: FastAPI) -> None:
    route = registered_route(demo_app)
    assert route.methods == {"POST"}
    assert not inspect.iscoroutinefunction(route.endpoint)
    assert route.body_field is None  # FastAPI never parses the body itself
    assert [d.call for d in route.dependant.dependencies] == [generate_api.receive_upload]
    for dependant in (route.dependant, *route.dependant.dependencies):
        assert dependant.body_params == [] and dependant.query_params == []
        assert dependant.header_params == [] and dependant.path_params == []


@pytest.mark.parametrize("method", ["GET", "HEAD", "PUT", "DELETE"])
def test_ur22_other_methods(demo_app: FastAPI, method: str) -> None:
    reply = post(demo_app, messages([b""]), method=method)
    assert reply.status == 405
    assert reply.headers[b"allow"] == b"POST"
    if method == "HEAD":
        assert reply.body == b""
    else:
        assert reply.code == "method_not_allowed"


@pytest.mark.parametrize(("origin", "status"), [(ORIGIN.encode(), 200), (b"https://example.com", 400)])
def test_ur22_preflight(demo_app: FastAPI, origin: bytes, status: int) -> None:
    reply = post(
        demo_app,
        method="OPTIONS",
        content_type=None,
        origin=origin,
        headers=[(b"access-control-request-method", b"POST")],
    )
    assert reply.status == status
    assert (reply.headers.get(b"access-control-allow-origin") == origin) is (status == 200)
