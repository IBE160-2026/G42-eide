"""Stories 1.13 and 3.2: the recorded demo fixture, ``DemoConnector`` and ``POST /api/demo``.

One test (or one parametrised test) per backend row of the spec's I/O matrix. The rows for
the recorded envelopes (``demo-response.json``, ``status-response.json``), the regeneration
script, the frontend and the README are added with those files. Raw-ASGI tests drive the
app with scripted ``receive`` messages wherever the number or kind of ASGI messages matters,
because ``TestClient`` reads a whole body into one message.
"""

import ast
import asyncio
import datetime
import hashlib
import json
import logging
import re
import socket
import threading
import time
import unicodedata
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import app.api.demo as demo_api
import app.application as application_module
import app.connectors as connectors_package
import app.pipeline.pass_runner as pass_runner
from app.api.errors import LOGGER_NAME
from app.application import create_app
from app.config import Settings
from app.connectors.demo import DemoConnector
from app.contracts.ai_output import AiOutput
from app.contracts.connector import Connector, ConnectorError, ConnectorReply, ConnectorRequest
from app.contracts.errors import MESSAGES
from app.contracts.results import is_valid_result_text
from app.pipeline.pass_runner import PassRunner
from app.pipeline.stage1_validate import validate_bytes
from app.pipeline.stage2_extract import ExtractedDocument, extract_document
from app.pipeline.stage3_prompt import read_generation_inputs
from app.pipeline.stage5_gates import validate_output
from app.samples import DEMO_FIXTURE, DEMO_RESPONSE, SAMPLE_PDF, SAMPLES_DIR
from scripts import write_fixtures
from scripts.record_fixture import SAMPLE_SHA256
from tests._fakes import FAKE_KEY

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = SAMPLES_DIR / DEMO_FIXTURE
SAMPLE_PATH = SAMPLES_DIR / SAMPLE_PDF
PROVENANCE_PATH = SAMPLES_DIR / "PROVENANCE.md"
ORIGIN = "http://localhost:3000"
TEXT_PAGES = {1, 2, 3, 5, 6}
ITEM_KEYS = {
    "flashcards": {"front", "back", "pages"},
    "quiz": {"question", "answer", "pages"},
    "key_concepts": {"term", "explanation", "pages"},
}
STAGE_NAMES = ("validate_bytes", "extract_document", "build_request", "validate_output")
# Captured once at import, before any test patches the module.
REAL_STAGES: dict[str, Callable[..., Any]] = {name: getattr(pass_runner, name) for name in STAGE_NAMES}
STORY_112_SECTION_SHA256 = "3bae2f22daa5faa0346636bca014d209341717283c103536e661f3ced6a6a66d"
STORY_112_HEADING = "## Sample lecture: `innkjop-og-lager.pdf`"
FIXTURE_HEADING = "## Demo fixture: `demo-ai-output.json`"
HISTORICAL_HEADING = "### Previous temporary fixture (replaced)"
TEMPORARY_FIXTURE_SHA256 = "cc18e9f290a3f2ef6d6df74cda0ca921c551e81b397af524f28c8779a4a5ce60"
TEMPORARY_FIXTURE_BLOB = "d96a20dab3e98e5095917358f90e426aa723fc01"
APPROVED_MODEL = "claude-haiku-5-5"


# --- helpers ------------------------------------------------------------------------------


def fixture_lf_bytes() -> bytes:
    return FIXTURE_PATH.read_bytes().replace(b"\r\n", b"\n")


def fixture_data() -> dict[str, Any]:
    return json.loads(fixture_lf_bytes().decode("utf-8"))


def entries(data: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """The summary and every item, in fixture order, with their 1-based names."""
    return [("summary", data["summary"])] + [
        (f"{kind}[{index}]", item)
        for kind in ("flashcards", "quiz", "key_concepts")
        for index, item in enumerate(data[kind], start=1)
    ]


def texts(data: dict[str, Any]) -> list[str]:
    return [value for _, entry in entries(data) for key, value in entry.items() if key != "pages"]


def raw_pages(data: dict[str, Any]) -> list[list[int]]:
    return [entry["pages"] for _, entry in entries(data)]


def validated_pages(results: Any) -> list[list[int]]:
    """Pages of a ``ValidatedResults`` or of the reply's ``results`` JSON, in fixture order."""
    if isinstance(results, dict):
        items = [results["summary"], *results["flashcards"], *results["quiz"], *results["key_concepts"]]
        return [list(item["pages"]) for item in items]
    items = [results.summary, *results.flashcards, *results.quiz, *results.key_concepts]
    return [list(item.pages) for item in items]


def sample_extracted() -> ExtractedDocument:
    checked = validate_bytes(SAMPLE_PATH.read_bytes(), SAMPLE_PDF, max_pdf_pages=80)
    return extract_document(checked, max_text_chars=200_000)


def reply_for(raw_json: str) -> ConnectorReply:
    return ConnectorReply(raw_json=raw_json, stop="complete", input_tokens=0, output_tokens=0)


def a_request() -> ConnectorRequest:
    inputs = read_generation_inputs(course_code=None, detail_level="standard", output_language="nb")
    return ConnectorRequest(system="s", document_block="d", inputs=inputs)


def error_body(code: str) -> dict[str, str]:
    return {"error_code": code, "message": MESSAGES[code]}  # type: ignore[index]


def assert_internal_error(body: dict[str, Any]) -> None:
    """``internal_error`` replies also carry an 8-hex-digit ``reference_id`` (AD-11)."""
    assert set(body) == {"error_code", "message", "reference_id"}
    assert {k: body[k] for k in ("error_code", "message")} == error_body("internal_error")
    assert re.fullmatch(r"[0-9a-f]{8}", body["reference_id"])


@pytest.fixture
def demo(make_settings: Callable[..., Settings]) -> FastAPI:
    return create_app(make_settings())


@pytest.fixture
def real(make_settings: Callable[..., Settings]) -> FastAPI:
    return create_app(make_settings(ai_mode="real", anthropic_api_key=FAKE_KEY))


@pytest.fixture
def client(demo: FastAPI) -> Iterator[TestClient]:
    with TestClient(demo, headers={"Origin": ORIGIN}) as test_client:
        yield test_client


@pytest.fixture
def logs(caplog: pytest.LogCaptureFixture) -> Iterator[pytest.LogCaptureFixture]:
    # ``app.errors`` does not propagate, so capture through the dedicated logger.
    error_logger = logging.getLogger(LOGGER_NAME)
    handler = caplog.handler
    error_logger.addHandler(handler)
    try:
        yield caplog
    finally:
        error_logger.removeHandler(handler)


@pytest.fixture
def stage_calls(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, tuple[Any, ...], dict[str, Any]]]:
    """Recorders around the real stages 1, 2, 3 and 5 (as in Story 1.11's tests)."""
    calls: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = []
    for name in STAGE_NAMES:
        real_stage = REAL_STAGES[name]

        def recorder(*args: Any, _name: str = name, _real: Callable[..., Any] = real_stage, **kwargs: Any) -> Any:
            calls.append((_name, args, kwargs))
            return _real(*args, **kwargs)

        monkeypatch.setattr(pass_runner, name, recorder)
    return calls


class GuardSpy:
    """Wraps the app's guard to record ``try_acquire`` calls."""

    def __init__(self, application: FastAPI, monkeypatch: pytest.MonkeyPatch) -> None:
        self.calls = 0
        guard = application.state.pass_guard
        real_try = guard.try_acquire

        def spy() -> bool:
            self.calls += 1
            return real_try()

        monkeypatch.setattr(guard, "try_acquire", spy)


def assert_lock_free_afterwards(application: FastAPI, defaults: tuple[Any, Any]) -> None:
    """The matrix's "Lock free afterwards": no lock held, a fresh acquire works, and after
    restoring the replaced runner and sample path a following ``POST /api/demo`` gets 200."""
    guard = application.state.pass_guard
    assert not guard.locked()
    assert guard.try_acquire() is True
    guard.release()
    application.state.demo_runner, application.state.demo_sample_pdf = defaults
    with TestClient(application) as follow_up:
        assert follow_up.post("/api/demo").status_code == 200


def defaults_of(application: FastAPI) -> tuple[Any, Any]:
    return application.state.demo_runner, application.state.demo_sample_pdf


def raw_asgi(application: FastAPI, messages: list[dict[str, Any]]) -> tuple[int, bytes, list[dict[str, Any]]]:
    """Drive the app with scripted ``receive`` messages; returns status, body and every
    message ``receive`` handed out (one per call)."""
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/api/demo",
        "raw_path": b"/api/demo",
        "root_path": "",
        "query_string": b"",
        "headers": [(b"host", b"testserver")],
        "client": ("127.0.0.1", 50000),
        "server": ("testserver", 80),
    }
    script = list(messages)
    received: list[dict[str, Any]] = []
    sent: list[dict[str, Any]] = []

    async def receive() -> dict[str, Any]:
        message = script.pop(0) if script else {"type": "http.disconnect"}
        received.append(message)
        return message

    async def send(message: dict[str, Any]) -> None:
        sent.append(message)

    asyncio.run(application(scope, receive, send))
    status = next(m["status"] for m in sent if m["type"] == "http.response.start")
    body = b"".join(m.get("body", b"") for m in sent if m["type"] == "http.response.body")
    return status, body, received


def body_message(data: bytes, more: bool) -> dict[str, Any]:
    return {"type": "http.request", "body": data, "more_body": more}


# --- fixture rows ---------------------------------------------------------------------------


def test_fixture_shape() -> None:
    data = fixture_data()
    output = AiOutput.model_validate(data)
    assert output.status == "ok"
    # At least 5 items in each list, no maximum (Story 3.2 A1; Gate 3 MIN_ITEMS).
    assert all(len(items) >= 5 for items in (output.flashcards, output.quiz, output.key_concepts))
    assert set(data) == {"status", "summary", "flashcards", "quiz", "key_concepts"}
    assert set(data["summary"]) == {"text", "pages"}
    for kind, keys in ITEM_KEYS.items():
        assert all(set(item) == keys for item in data[kind])


def test_fixture_text() -> None:
    for text in texts(fixture_data()):
        assert is_valid_result_text(text)
        assert not any(unicodedata.category(char) == "Cc" for char in text)
        assert not re.search(r"[<>`]|\*\*", text)


def test_fixture_pages() -> None:
    for pages in raw_pages(fixture_data()):
        assert pages
        assert all(earlier < later for earlier, later in zip(pages, pages[1:]))
        assert set(pages) <= TEXT_PAGES
        assert 4 not in pages


def test_fixture_coverage() -> None:
    assert {page for pages in raw_pages(fixture_data()) for page in pages} == TEXT_PAGES


def test_fixture_language() -> None:
    assert any(letter in "".join(texts(fixture_data())) for letter in "æøå")


def test_fixture_encoding() -> None:
    data = fixture_lf_bytes()
    data.decode("utf-8")
    assert not data.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in data
    assert data.endswith(b"\n") and not data.endswith(b"\n\n")


def test_no_silent_removal_stage5() -> None:
    data = fixture_data()
    results = validate_output(reply_for(fixture_lf_bytes().decode("utf-8")), sample_extracted())
    assert validated_pages(results) == raw_pages(data)


def test_no_silent_removal_end_to_end(client: TestClient) -> None:
    response = client.post("/api/demo")
    assert response.status_code == 200
    assert validated_pages(response.json()["results"]) == raw_pages(fixture_data())


def test_page4_control() -> None:
    data = fixture_data()
    data["flashcards"][0]["pages"] = sorted({*data["flashcards"][0]["pages"], 4})
    results = validate_output(reply_for(json.dumps(data, ensure_ascii=False)), sample_extracted())
    assert 4 not in results.flashcards[0].pages  # stage 5 drops page 4 without an error ...
    assert validated_pages(results) != raw_pages(data)  # ... so the comparison detects it


# --- connector rows -------------------------------------------------------------------------


def test_connector_reply() -> None:
    reply = DemoConnector(FIXTURE_PATH).generate(a_request())
    assert reply.raw_json == FIXTURE_PATH.read_text(encoding="utf-8")
    assert reply.stop == "complete"
    assert (reply.input_tokens, reply.output_tokens) == (0, 0)


def test_connector_protocol() -> None:
    # The project's own runtime-checkable protocol (it checks that both methods exist).
    connector = DemoConnector(FIXTURE_PATH)
    assert isinstance(connector, Connector)
    assert callable(connector.count_input_tokens) and callable(connector.generate)


def test_connector_tokens() -> None:
    assert DemoConnector(FIXTURE_PATH).count_input_tokens(a_request()) == 0


def test_connector_reads_per_call(tmp_path: Path) -> None:
    path = tmp_path / "fixture.json"
    path.write_text('{"first": 1}\n', encoding="utf-8")
    connector = DemoConnector(path)
    assert connector.generate(a_request()).raw_json == '{"first": 1}\n'
    path.write_text('{"second": 2}\n', encoding="utf-8")
    assert connector.generate(a_request()).raw_json == '{"second": 2}\n'


def test_connector_missing_file(tmp_path: Path) -> None:
    with pytest.raises(OSError) as caught:
        DemoConnector(tmp_path / "missing.json").generate(a_request())
    assert not isinstance(caught.value, ConnectorError)


def test_connector_imports() -> None:
    tree = ast.parse((Path(__file__).resolve().parents[1] / "app" / "connectors" / "demo.py").read_text("utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.add(node.module or "")
    assert imported == {"pathlib", "app.contracts.connector"}


# --- route rows -----------------------------------------------------------------------------


TEXT_FIELDS = {
    "flashcards": ("front", "back"),
    "quiz": ("question", "answer"),
    "key_concepts": ("term", "explanation"),
}


def test_demo_success(client: TestClient) -> None:
    response = client.post("/api/demo")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"mode", "results", "skipped_pages"}
    assert body["mode"] == "demo"
    assert body["skipped_pages"] == [4]
    assert response.headers.get("access-control-allow-origin") == ORIGIN
    results = body["results"]
    assert set(results) == {"summary", "flashcards", "quiz", "key_concepts"}
    # Every approved text, compared field by field with the committed fixture itself (not
    # with stage 5's output), so any change to the approved wording fails here.
    data = fixture_data()
    assert results["summary"]["text"] == data["summary"]["text"]
    for kind, fields in TEXT_FIELDS.items():
        assert len(results[kind]) == len(data[kind]) >= 5
        for returned, approved in zip(results[kind], data[kind], strict=True):
            for field in fields:
                assert returned[field] == approved[field], (kind, field)
    # The exact citations, also against the fixture.
    assert validated_pages(results) == raw_pages(data)


# Provider SDKs and HTTP clients that none of the demo path's modules may import (AD-13).
PROHIBITED_IMPORTS = ("anthropic", "openai", "httpx", "httpx2", "requests", "urllib3", "aiohttp", "urllib.request", "http.client", "socket")
DEMO_PATH_MODULES = ("connectors/demo.py", "api/demo.py", "samples.py", "application.py")


def _imported_modules(path: Path) -> set[str]:
    imported: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
    return imported


@pytest.mark.parametrize("module", DEMO_PATH_MODULES)
def test_no_provider_or_http_client_imports(module: str) -> None:
    # The static guarantee: no module on the demo path imports a provider SDK or an HTTP
    # client, so no provider client can be created and no network call can be made by it.
    imported = _imported_modules(Path(__file__).resolve().parents[1] / "app" / module)
    assert imported, module
    for name in imported:
        for prohibited in PROHIBITED_IMPORTS:
            assert name != prohibited and not name.startswith(prohibited + "."), (module, name)


def test_no_network_during_demo_request(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    # A runtime guard only: it fails if anything on the request path opens a socket. It cannot
    # prove the absence of providers on its own (TestClient itself uses no sockets); the static
    # import check above is the guarantee.
    def no_network(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("the demo must not open a network connection")

    monkeypatch.setattr(socket.socket, "connect", no_network)
    monkeypatch.setattr(socket, "create_connection", no_network)
    assert client.post("/api/demo").status_code == 200


def test_fixed_inputs(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    input_calls: list[dict[str, Any]] = []
    requests: list[ConnectorRequest] = []

    def spy_inputs(**kwargs: Any) -> Any:
        input_calls.append(kwargs)
        return read_generation_inputs(**kwargs)

    real_generate = DemoConnector.generate

    def spy_generate(self: DemoConnector, request: ConnectorRequest) -> ConnectorReply:
        requests.append(request)
        return real_generate(self, request)

    monkeypatch.setattr(demo_api, "read_generation_inputs", spy_inputs)
    monkeypatch.setattr(DemoConnector, "generate", spy_generate)
    assert client.post("/api/demo").status_code == 200
    assert input_calls == [{"course_code": None, "detail_level": "standard", "output_language": "nb"}]
    assert len(requests) == 1
    assert (requests[0].inputs.detail_level, requests[0].inputs.output_language) == ("standard", "nb")


def test_real_stages_run(client: TestClient, stage_calls: list[tuple[str, tuple[Any, ...], dict[str, Any]]]) -> None:
    assert client.post("/api/demo").status_code == 200
    assert [name for name, _, _ in stage_calls] == list(STAGE_NAMES)
    _, args, _ = stage_calls[0]
    assert args[0] == SAMPLE_PATH.read_bytes()
    assert args[1] == SAMPLE_PDF


def test_startup_wiring_demo(demo: FastAPI) -> None:
    runner = demo.state.demo_runner
    assert isinstance(runner, PassRunner)
    assert runner._guard is demo.state.pass_guard  # private attribute, inspected deliberately
    assert demo.state.demo_sample_pdf == SAMPLES_DIR / SAMPLE_PDF


def test_startup_wiring_real(monkeypatch: pytest.MonkeyPatch, make_settings: Callable[..., Settings]) -> None:
    constructed: list[Any] = []

    class SpyConnector(DemoConnector):
        def __init__(self, fixture_path: Path) -> None:
            constructed.append(fixture_path)
            super().__init__(fixture_path)

    monkeypatch.setattr(application_module, "DemoConnector", SpyConnector)
    application = create_app(make_settings(ai_mode="real", anthropic_api_key=FAKE_KEY))
    assert application.state.demo_runner is None
    assert application.state.demo_sample_pdf is None
    assert constructed == []


def test_real_mode_refused(real: FastAPI, monkeypatch: pytest.MonkeyPatch) -> None:
    spy = GuardSpy(real, monkeypatch)
    reads: list[Path] = []
    real_read_bytes, real_read_text = Path.read_bytes, Path.read_text

    def spy_read_bytes(self: Path) -> bytes:
        reads.append(self)
        return real_read_bytes(self)

    def spy_read_text(self: Path, *args: Any, **kwargs: Any) -> str:
        reads.append(self)
        return real_read_text(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_bytes", spy_read_bytes)
    monkeypatch.setattr(Path, "read_text", spy_read_text)
    with TestClient(real) as test_client:
        response = test_client.post("/api/demo")
    assert response.status_code == 403
    assert response.json() == error_body("demo_not_enabled")
    assert not any(path.parent == SAMPLES_DIR for path in reads)
    assert spy.calls == 0


def test_body_check_after_mode(real: FastAPI) -> None:
    with TestClient(real) as test_client:
        response = test_client.post("/api/demo", json={"x": 1})
    assert response.status_code == 403
    assert response.json() == error_body("demo_not_enabled")


def _chunked(*parts: bytes) -> Iterator[bytes]:
    yield from parts


@pytest.mark.parametrize(
    "send",
    [
        pytest.param(lambda c: c.post("/api/demo", json={}), id="json"),
        pytest.param(lambda c: c.post("/api/demo", data={"a": "b"}), id="form"),
        pytest.param(lambda c: c.post("/api/demo", content=_chunked(b"x")), id="chunked-generator"),
    ],
)
def test_body_refused(
    demo: FastAPI,
    monkeypatch: pytest.MonkeyPatch,
    stage_calls: list[tuple[str, tuple[Any, ...], dict[str, Any]]],
    send: Callable[[TestClient], Any],
) -> None:
    # Through TestClient these cases differ only in headers, not in ASGI framing.
    spy = GuardSpy(demo, monkeypatch)
    with TestClient(demo) as test_client:
        response = send(test_client)
    assert response.status_code == 400
    assert response.json() == error_body("invalid_request")
    assert stage_calls == []
    assert spy.calls == 0


def test_misleading_header(client: TestClient) -> None:
    # In-process only: a real HTTP/1.1 server would frame by the header.
    response = client.post("/api/demo", content=b"abc", headers={"Content-Length": "0"})
    assert response.status_code == 400
    assert response.json() == error_body("invalid_request")


@pytest.mark.parametrize(
    "send",
    [
        pytest.param(lambda c: c.post("/api/demo"), id="no-body"),
        pytest.param(lambda c: c.post("/api/demo", headers={"Content-Length": "0"}), id="content-length-0"),
        pytest.param(lambda c: c.post("/api/demo", content=_chunked(b"")), id="empty-generator"),
    ],
)
def test_empty_body_accepted(client: TestClient, send: Callable[[TestClient], Any]) -> None:
    response = send(client)
    assert response.status_code == 200
    assert response.json()["mode"] == "demo"


def test_bounded_read_raw_asgi(
    demo: FastAPI, monkeypatch: pytest.MonkeyPatch, stage_calls: list[tuple[str, tuple[Any, ...], dict[str, Any]]]
) -> None:
    spy = GuardSpy(demo, monkeypatch)
    messages = [
        body_message(b"", True),
        body_message(b"x" * 70_000, True),
        body_message(b"b", True),
        body_message(b"c", False),
    ]
    status, body, received = raw_asgi(demo, messages)
    assert status == 400
    assert json.loads(body) == error_body("invalid_request")
    assert len(received) == 2
    assert stage_calls == []
    assert spy.calls == 0


def test_empty_messages_raw_asgi(demo: FastAPI) -> None:
    status, body, _ = raw_asgi(demo, [body_message(b"", True), body_message(b"", False)])
    assert status == 200
    assert json.loads(body)["mode"] == "demo"


@pytest.mark.parametrize(
    "messages",
    [
        pytest.param([body_message(b"", True), {"type": "http.disconnect"}], id="mid-body"),
        pytest.param([{"type": "http.disconnect"}], id="first-message"),
    ],
)
def test_client_disconnect_raw_asgi(
    demo: FastAPI, monkeypatch: pytest.MonkeyPatch, logs: pytest.LogCaptureFixture, messages: list[dict[str, Any]]
) -> None:
    spy = GuardSpy(demo, monkeypatch)
    status, body, _ = raw_asgi(demo, messages)
    assert status == 400
    assert json.loads(body) == error_body("invalid_request")
    records = [r for r in logs.records if r.name == LOGGER_NAME]
    assert len(records) == 1
    assert records[0].levelno == logging.INFO
    assert "code=invalid_request" in records[0].getMessage()
    assert "internal_error" not in logs.text
    assert spy.calls == 0


def test_query_ignored(client: TestClient) -> None:
    response = client.post("/api/demo?x=1")
    assert response.status_code == 200
    assert response.json()["mode"] == "demo"


@pytest.mark.parametrize("method", ["GET", "PUT", "HEAD"])
def test_methods(client: TestClient, method: str) -> None:
    response = client.request(method, "/api/demo")
    assert response.status_code == 405
    assert response.headers.get("allow") == "POST"
    if method == "HEAD":
        assert response.content == b""
    else:
        assert response.json() == error_body("method_not_allowed")


def test_busy_guard(demo: FastAPI) -> None:
    guard = demo.state.pass_guard
    assert guard.try_acquire() is True
    try:
        with TestClient(demo) as test_client:
            started = time.perf_counter()
            response = test_client.post("/api/demo")
            elapsed = time.perf_counter() - started
        assert response.status_code == 409
        assert response.json() == error_body("generation_in_progress")
        assert elapsed < 1
        assert guard.locked()  # the holder's lock is untouched
    finally:
        guard.release()


class _BlockingConnector:
    def __init__(self, inner: DemoConnector) -> None:
        self.inner = inner
        self.entered = threading.Event()
        self.release = threading.Event()

    def count_input_tokens(self, request: ConnectorRequest) -> int:
        return self.inner.count_input_tokens(request)

    def generate(self, request: ConnectorRequest) -> ConnectorReply:
        self.entered.set()
        if not self.release.wait(timeout=5):
            raise AssertionError("the test never released the first request")
        return self.inner.generate(request)


def test_concurrent_requests(demo: FastAPI, make_settings: Callable[..., Settings]) -> None:
    defaults = defaults_of(demo)
    blocking = _BlockingConnector(DemoConnector(FIXTURE_PATH))
    demo.state.demo_runner = PassRunner(connector=blocking, settings=make_settings(), guard=demo.state.pass_guard)
    outcome: dict[str, Any] = {}

    def first() -> None:
        try:
            with TestClient(demo) as first_client:
                outcome["first"] = first_client.post("/api/demo").status_code
        except BaseException as error:  # reported to the main thread below
            outcome["error"] = error

    thread = threading.Thread(target=first, daemon=True)
    thread.start()
    try:
        assert blocking.entered.wait(timeout=5), "the first request never reached the connector"
        with TestClient(demo) as second_client:
            started = time.perf_counter()
            second = second_client.post("/api/demo")
            elapsed = time.perf_counter() - started
        assert second.status_code == 409
        assert second.json() == error_body("generation_in_progress")
        assert elapsed < 1
    finally:
        blocking.release.set()
        thread.join(timeout=10)
    assert not thread.is_alive()
    assert "error" not in outcome, repr(outcome.get("error"))
    assert outcome["first"] == 200
    assert_lock_free_afterwards(demo, defaults)


def test_missing_sample(demo: FastAPI, tmp_path: Path) -> None:
    defaults = defaults_of(demo)
    demo.state.demo_sample_pdf = tmp_path / "missing.pdf"
    with TestClient(demo) as test_client:
        response = test_client.post("/api/demo")
    assert response.status_code == 500
    assert_internal_error(response.json())
    assert_lock_free_afterwards(demo, defaults)


def _runner_with_fixture(demo: FastAPI, settings: Settings, path: Path) -> PassRunner:
    return PassRunner(connector=DemoConnector(path), settings=settings, guard=demo.state.pass_guard)


def test_missing_fixture(demo: FastAPI, tmp_path: Path, make_settings: Callable[..., Settings]) -> None:
    defaults = defaults_of(demo)
    demo.state.demo_runner = _runner_with_fixture(demo, make_settings(), tmp_path / "missing.json")
    with TestClient(demo) as test_client:
        response = test_client.post("/api/demo")
    assert response.status_code == 500
    assert_internal_error(response.json())
    assert_lock_free_afterwards(demo, defaults)


def test_broken_fixture(demo: FastAPI, tmp_path: Path, make_settings: Callable[..., Settings]) -> None:
    defaults = defaults_of(demo)
    broken = tmp_path / "broken.json"
    broken.write_text("{not json", encoding="utf-8")
    demo.state.demo_runner = _runner_with_fixture(demo, make_settings(), broken)
    with TestClient(demo) as test_client:
        response = test_client.post("/api/demo")
    assert response.status_code == 502
    assert response.json() == error_body("ai_output_invalid")
    assert_lock_free_afterwards(demo, defaults)


def test_logs_on_success(client: TestClient, logs: pytest.LogCaptureFixture, capsys: pytest.CaptureFixture[str]) -> None:
    assert client.post("/api/demo").status_code == 200
    assert [r for r in logs.records if r.name == LOGGER_NAME] == []
    assert capsys.readouterr().err == ""


# Story 3.2 SR39: fixture-derived leak fragments. Eligibility is a property of the test
# fragments, not of the fixture: the contract sets no minimum text length, so a short text only
# skips its category, with a recorded reason, and never fails the test or the fixture.
FRAGMENT_PREFIX_CHARS = 40
FRAGMENT_MIN_CHARS = 20
SKIP_SHORT = "no text of at least 20 characters"
SKIP_OVERLAP = "every text of at least 20 characters occurs in an expected error text"
EXPECTED_ERROR_CODES = ("internal_error", "ai_output_invalid", "invalid_request")
LEAK_SENTINEL = "SENTINEL-LEAK-5f3a9c2e7b1d4086"


def expected_error_texts() -> list[str]:
    """The error texts a failure may legitimately show, from constants only (never from output)."""
    found: list[str] = []
    for code in EXPECTED_ERROR_CODES:
        found.append(MESSAGES[code])  # type: ignore[index]
        found.append(json.dumps(error_body(code), ensure_ascii=False, separators=(",", ":")))
        found.append(f"stage=api code={code} duration_ms=")
    found.append(" reference_id=")
    return found


def fixture_fragments(data: dict[str, Any]) -> tuple[list[str], dict[str, str]]:
    """Eligible fragments of four categories, each evaluated on its own, and the skip reasons."""
    categories = {
        "summary": [data["summary"]["text"]],
        "flashcard fronts": [item["front"] for item in data["flashcards"]],
        "quiz questions": [item["question"] for item in data["quiz"]],
        "key-concept terms": [item["term"] for item in data["key_concepts"]],
    }
    errors = expected_error_texts()
    fragments: list[str] = []
    skipped: dict[str, str] = {}
    for category, values in categories.items():
        long = [value[:FRAGMENT_PREFIX_CHARS] for value in values if len(value) >= FRAGMENT_MIN_CHARS]
        eligible = [fragment for fragment in long if not any(fragment in error for error in errors)]
        if eligible:
            fragments.extend(fragment for fragment in eligible if fragment not in fragments)
        else:
            skipped[category] = SKIP_OVERLAP if long else SKIP_SHORT
    return fragments, skipped


def _forbidden_fragments(tmp_path: Path) -> list[str]:
    data = fixture_data()
    return [
        str(tmp_path),
        str(SAMPLES_DIR),
        "missing.pdf",
        "missing.json",
        "broken.json",
        DEMO_FIXTURE,
        SAMPLE_PDF,
        "No such file",
        "Errno",
        "Traceback",
        "<page",
        *fixture_fragments(data)[0],
        "Innkjøpsfunksjonen har en sentral rolle",  # sample text (page 1)
    ]


def _categories(summary: str, fronts: list[str], questions: list[str], terms: list[str]) -> dict[str, Any]:
    return {
        "summary": {"text": summary, "pages": [1]},
        "flashcards": [{"front": front, "back": "b", "pages": [1]} for front in fronts],
        "quiz": [{"question": question, "answer": "a", "pages": [1]} for question in questions],
        "key_concepts": [{"term": term, "explanation": "e", "pages": [1]} for term in terms],
    }


LONG_SUMMARY = "SYNTETISK sammendrag om lagerstyring og bestillingspunkt for testen"
LONG_QUESTION = "SYNTETISK spørsmål: hva bestemmer sikkerhetslageret i modellen?"
SHORT_TERMS = ["Lager", "Ordre", "Frakt", "Bølge", "Kø"]


def test_st30a_fragment_eligibility_boundaries() -> None:
    nineteen, twenty, sixty = "a" * 18 + "ø", "b" * 19 + "å", "SYNTETISK " + "c" * 50
    assert (len(nineteen), len(twenty), len(sixty)) == (19, 20, 60)
    fragments, skipped = fixture_fragments(_categories(sixty, [twenty], [nineteen], [nineteen]))
    assert fragments == [sixty[:40], twenty]
    assert skipped == {"quiz questions": SKIP_SHORT, "key-concept terms": SKIP_SHORT}


def _synthetic_fixture(terms: list[str]) -> dict[str, Any]:
    """A synthetic, gate-valid fixture (never AI output), independent of the repository fixture."""
    pages = [[1], [2], [3], [5], [6]]
    return {
        "status": "ok",
        "summary": {"text": LONG_SUMMARY, "pages": [1, 2, 3, 5, 6]},
        "flashcards": [
            {"front": f"SYNTETISK forside {i} om lagerføring", "back": f"SYNTETISK bakside {i}", "pages": pages[i - 1]}
            for i in range(1, 6)
        ],
        "quiz": [
            {"question": f"SYNTETISK spørsmål {i} om bestilling?", "answer": f"SYNTETISK svar {i}", "pages": pages[i - 1]}
            for i in range(1, 6)
        ],
        "key_concepts": [
            {"term": term, "explanation": f"SYNTETISK forklaring {i} på sidene", "pages": pages[i - 1]}
            for i, term in enumerate(terms, start=1)
        ],
    }


def test_st30b_short_valid_terms_only_skip_their_category(
    demo: FastAPI, tmp_path: Path, make_settings: Callable[..., Settings]
) -> None:
    data = _synthetic_fixture(SHORT_TERMS)
    AiOutput.model_validate(data)
    short = tmp_path / "short-terms.json"
    short.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    demo.state.demo_runner = _runner_with_fixture(demo, make_settings(), short)
    with TestClient(demo) as test_client:
        response = test_client.post("/api/demo")
    assert response.status_code == 200  # valid: Gates 1-3 pass with the short terms
    assert [item["term"] for item in response.json()["results"]["key_concepts"]] == SHORT_TERMS
    fragments, skipped = fixture_fragments(data)
    assert skipped == {"key-concept terms": SKIP_SHORT}
    assert fragments and not any(term in fragments for term in SHORT_TERMS)


def test_st30c_overlap_with_an_expected_error_text() -> None:
    message = MESSAGES["internal_error"]  # type: ignore[index]
    assert len(message) >= FRAGMENT_MIN_CHARS
    fragments, skipped = fixture_fragments(_categories(LONG_SUMMARY, [message], [LONG_QUESTION], [message, "Lager"]))
    assert message[:FRAGMENT_PREFIX_CHARS] not in fragments
    assert skipped == {"flashcard fronts": SKIP_OVERLAP, "key-concept terms": SKIP_OVERLAP}
    assert fragments == [LONG_SUMMARY[:40], LONG_QUESTION[:40]]


def test_st30d_mixed_categories() -> None:
    overlap = MESSAGES["ai_output_invalid"]  # type: ignore[index]
    fragments, skipped = fixture_fragments(_categories(LONG_SUMMARY, [overlap, "Kort", "Tre"], [LONG_QUESTION], SHORT_TERMS))
    assert fragments == [LONG_SUMMARY[:40], LONG_QUESTION[:40]]
    assert skipped == {"flashcard fronts": SKIP_OVERLAP, "key-concept terms": SKIP_SHORT}


def test_st30e_no_eligible_fragment() -> None:
    internal, invalid, refused = (MESSAGES[code] for code in EXPECTED_ERROR_CODES)  # type: ignore[index]
    data = _categories(internal, [invalid, internal], [refused], SHORT_TERMS)
    assert all(len(term) < FRAGMENT_MIN_CHARS for term in SHORT_TERMS)  # ineligible by the threshold only
    assert all(len(text) >= FRAGMENT_MIN_CHARS for text in (internal, invalid, refused))  # by the overlap only
    fragments, skipped = fixture_fragments(data)
    assert fragments == []
    assert skipped == {
        "summary": SKIP_OVERLAP,
        "flashcard fronts": SKIP_OVERLAP,
        "quiz questions": SKIP_OVERLAP,
        "key-concept terms": SKIP_SHORT,
    }


@pytest.mark.parametrize("case", ["missing-sample", "missing-fixture", "broken-fixture", "body-refused"])
def test_logs_on_failure(
    demo: FastAPI,
    tmp_path: Path,
    make_settings: Callable[..., Settings],
    logs: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
    case: str,
) -> None:
    expected = {
        "missing-sample": "internal_error",
        "missing-fixture": "internal_error",
        "broken-fixture": "ai_output_invalid",
        "body-refused": "invalid_request",
    }[case]
    if case == "missing-sample":
        demo.state.demo_sample_pdf = tmp_path / "missing.pdf"
    elif case == "missing-fixture":
        demo.state.demo_runner = _runner_with_fixture(demo, make_settings(), tmp_path / "missing.json")
    elif case == "broken-fixture":
        broken = tmp_path / "broken.json"
        broken.write_text("{not json " + LEAK_SENTINEL, encoding="utf-8")
        assert LEAK_SENTINEL in broken.read_text(encoding="utf-8")  # positive control (SR39 c)
        demo.state.demo_runner = _runner_with_fixture(demo, make_settings(), broken)
    with TestClient(demo) as test_client:
        response = test_client.post("/api/demo", json={} if case == "body-refused" else None)
    if expected == "internal_error":
        assert_internal_error(response.json())
    else:
        assert response.json() == error_body(expected)
    records = [r for r in logs.records if r.name == LOGGER_NAME]
    assert len(records) == 1
    assert f"code={expected}" in records[0].getMessage()
    assert records[0].exc_info is None
    stderr = capsys.readouterr().err
    for fragment in [*_forbidden_fragments(tmp_path), LEAK_SENTINEL]:
        assert fragment not in records[0].getMessage(), fragment
        assert fragment not in logs.text, fragment
        assert fragment not in stderr, fragment
        assert fragment not in response.text, fragment


# --- provenance and docstring rows ----------------------------------------------------------


def _provenance_lines() -> list[str]:
    return PROVENANCE_PATH.read_bytes().decode("utf-8").replace("\r\n", "\n").split("\n")


def _section(lines: list[str], heading: str) -> str:
    start = lines.index(heading)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return "\n".join(lines[start:end]).rstrip()


def _fixture_parts() -> tuple[str, str]:
    """The fixture section split into its current part and its last, historical subsection."""
    section = _section(_provenance_lines(), FIXTURE_HEADING)
    current, separator, historical = section.partition("\n" + HISTORICAL_HEADING + "\n")
    assert separator, "the historical subsection is missing"
    assert "\n### " not in historical, "the historical subsection must be the last subsection"
    return current, HISTORICAL_HEADING + "\n" + historical


def _subsection(part: str, heading: str) -> str:
    lines = part.split("\n")
    assert lines.count(heading) == 1, heading
    start = lines.index(heading)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(("### ", "## "))), len(lines))
    return "\n".join(lines[start:end])


def _normalised(text: str) -> str:
    return " ".join(text.replace("*", "").split())


# PA12: the temporary fixture's status statements, verbatim (`samples/PROVENANCE.md` at `32b14f5`, :73, :77,
# :79, :81, the :87 role text, :101, :134, :139). Only the historical subsection may hold them.
OBSOLETE_TEMPORARY_STATEMENTS = (
    "**TEMPORARY:** The demo fixture was drafted with assistance from Claude Code (Anthropic), using the approved sample document as its source.",
    "Although an AI assistant helped prepare this fixture, it was **not recorded from a real AI run through AI Study Buddy's AI-provider connector**.",
    "This fixture is intended solely for development, testing and temporary demonstration.",
    "Before final submission, it must be replaced with output recorded from an approved real AI run, accompanied by its own provenance documentation and manual citation review.",
    "the TEMPORARY AI-output fixture",
    "This TEMPORARY fixture must be replaced by a fixture recorded from one approved real AI run, manually reviewed and committed with its own provenance note (date, model ID, inputs, reviewed), before final demo acceptance and submission (C-2, AD-13; Stories 3.1–3.3, recorded in Story 3.2). Until then, nothing may claim that the demo results come from a real AI run.",
    '- **2026-11-15, G1:** the developer (project developer) reviewed and approved the content of all 16 entries and all 22 entry/page citations, after one wording correction (quiz[5] now refers to "innkjøpsavdelingen", as the source does). The approval covers this temporary fixture only; it does not approve a real AI-generated result and does not remove the replacement duty above.',
    "The course's rules on AI-assisted content have not been checked yet (open item U-1). This fixture is AI-drafted, so it is for development and testing only and is not yet approved for submission.",
)

# PM17: the labelled lines RF-L1 to RF-L13 of "### Recording", each a full-line pattern.
RECORDING_LINES = {
    "RF-L1": r"- \*\*Recorded \(UTC\):\*\* (\d{4}-\d{2}-\d{2})T\d{2}:\d{2}:\d{2}Z",
    "RF-L2": r"- \*\*Sample:\*\* `innkjop-og-lager\.pdf`, SHA-256 `([0-9a-f]{64})`",
    "RF-L3": r"- \*\*Candidate SHA-256 \(raw\):\*\* `([0-9a-f]{64})`",
    "RF-L4": r"- \*\*Fixture SHA-256 \(LF\):\*\* `([0-9a-f]{64})`",
    "RF-L5": r"- \*\*Model:\*\* `([^`]+)`",
    "RF-L6": r"- \*\*Effort:\*\* `([^`]+)`",
    "RF-L7": r"- \*\*Detail level:\*\* `([^`]+)`",
    "RF-L8": r"- \*\*Output language:\*\* `([^`]+)`",
    "RF-L9": r"- \*\*Items:\*\* flashcards (\d+), quiz (\d+), key concepts (\d+)",
    "RF-L10": r"- \*\*Entries:\*\* (\d+)",
    "RF-L11": r"- \*\*Citations:\*\* (\d+)",
    "RF-L12": r"- \*\*Provider-reported tokens:\*\* counted input (\d+), input (\d+), output (\d+)",
    "RF-L13": r"- \*\*Usage source:\*\* (provider-reported, not reconciled with Console billing)",
}


def _recording_values(current: str) -> dict[str, tuple[str, ...]]:
    """PA11: every RF line occurs exactly once in "### Recording", with its label and format."""
    lines = _subsection(current, "### Recording").split("\n")
    values = {}
    for name, pattern in RECORDING_LINES.items():
        label = pattern.split(r":\*\*")[0]
        labelled = [line for line in lines if re.match(label + r":\*\*", line)]
        assert len(labelled) == 1, (name, labelled)
        match = re.fullmatch(pattern, labelled[0])
        assert match, (name, labelled[0])
        values[name] = match.groups()
    return values


def _recorded_date() -> datetime.date:
    current, _ = _fixture_parts()
    return datetime.date.fromisoformat(_recording_values(current)["RF-L1"][0])


def test_provenance() -> None:
    lines = _provenance_lines()
    # PA1: the sample section is pinned (SR2) and unchanged by the migration.
    story_112 = _section(lines, STORY_112_HEADING)
    assert hashlib.sha256(story_112.encode("utf-8")).hexdigest() == STORY_112_SECTION_SHA256
    # PA2: the section is found by its heading, which appears once.
    assert lines.count(FIXTURE_HEADING) == 1
    current, historical = _fixture_parts()
    current_text, historical_text = _normalised(current), _normalised(historical)
    data = fixture_data()
    fixture_sha256 = hashlib.sha256(fixture_lf_bytes()).hexdigest()
    # PA3: no TEMPORARY in the heading or the current part; present in the historical subsection.
    assert "TEMPORARY" not in FIXTURE_HEADING and "TEMPORARY" not in current
    assert "TEMPORARY" in historical
    # PA4: the first paragraph states the recorded run and does not name Claude Code.
    paragraphs = [p for p in current.split("\n\n")[1:] if not p.startswith("#")]
    first = _normalised(paragraphs[0])
    for statement in ("recorded once from an approved real AI run", "never hand-edited", "reviewed by the project developer"):
        assert statement in first, statement
    assert "Claude Code" not in first and "Claude Code" in historical_text
    # PA5-PA7: the temporary-status statements are only in the historical subsection.
    for statement in (
        "not recorded from a real AI run",
        "must be replaced by a fixture recorded from one approved real AI run",
        "before final demo acceptance and submission",
    ):
        assert statement not in current_text and statement in historical_text, statement
    # PA8: U-1 in the current part's U-1 subsection.
    assert "U-1" in _subsection(current, "### Course AI-use rules (U-1)")
    # PA9: the live fixture's hash and counts in the current part; the old identity only in history.
    values = _recording_values(current)
    assert values["RF-L4"] == (fixture_sha256,)
    assert fixture_sha256 in _subsection(current, "### Files")
    for old in (TEMPORARY_FIXTURE_SHA256, TEMPORARY_FIXTURE_BLOB):
        assert old not in current and old in historical, old
    assert tuple(int(n) for n in values["RF-L9"]) == tuple(len(data[kind]) for kind in ("flashcards", "quiz", "key_concepts"))
    # PA10: the totals equal the fixture's entries and (entry, page) pairs.
    pairs = [(name, page) for name, entry in entries(data) for page in entry["pages"]]
    assert int(values["RF-L10"][0]) == len(entries(data))
    assert int(values["RF-L11"][0]) == len(pairs)
    # PA11: the recording's values (RF-L1 is compared with the README in test_readme, B-V3).
    datetime.date.fromisoformat(values["RF-L1"][0])
    assert values["RF-L2"] == (SAMPLE_SHA256,)
    assert values["RF-L5"] == (APPROVED_MODEL,) and Settings.model_fields["ai_model"].default == APPROVED_MODEL
    assert values["RF-L7"] == ("standard",) and values["RF-L8"] == ("nb",)
    # PA12: no TEMPORARY marker and no obsolete temporary-status sentence in the current part.
    for marker in ("TEMPORARY", "**TEMPORARY:**", "(TEMPORARY)"):
        assert marker not in current, marker
    for statement in OBSOLETE_TEMPORARY_STATEMENTS:
        assert statement not in current and statement in historical, statement
    # PA13: the historical subsection keeps the temporary fixture's identity and history.
    for statement in (TEMPORARY_FIXTURE_SHA256, "not recorded from a real AI run", "Claude Code", "2026-11-15", "65f5e34", "9118e2e", "PR #34"):
        assert statement in historical_text, statement


# --- A4 citation-review evidence contract (DS5, SR20) ----------------------------------------

A4_REVIEW_HEADER = "| Entry | Page | Support | Content | Exception | Reviewer | Date |"
A4_EXCEPTION_HEADER = "| ID | Entry | Page | Kind | Justification | Approved by | Date |"
A4_REVIEWER = "project developer"
A4_SUPPORT_NEEDS = {"supports": set(), "partly": {"partly"}}
A4_CONTENT_NEEDS = {"accurate": set(), "minor issue": {"minor issue"}}
A4_PLACEHOLDERS = ("tbd", "n/a", "none", "—", "-")
A4_RESULT_LINES = (
    ("Norwegian language quality", ("good", "acceptable")),
    ("Serious factual inaccuracies", ("none",)),
    ("Unsupported citations", ("none",)),
    ("Decision", ("approved",)),
    ("Reviewer", (A4_REVIEWER,)),
    ("Date", None),
)
A4_ENTRY = re.compile(r"summary|(flashcards|quiz|key_concepts)\[([1-9]\d*)\]")
A4_IDS = re.compile(r"E[1-9]\d*(, E[1-9]\d*)?")


def _iso_date(value: str) -> datetime.date | None:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        return None


def _is_placeholder(text: str) -> bool:
    """A justification made only of placeholders (`—`, `-`, `TBD`, `n/a`, `none`), case ignored."""
    rest = text.lower()
    for placeholder in A4_PLACEHOLDERS:
        rest = rest.replace(placeholder, " ")
    return not rest.strip(" \t.,;:/")


def _a4_table(lines: list[str], header: str, errors: list[str], what: str) -> list[list[str]]:
    table = [line for line in lines if line.startswith("|")]
    if not table or table[0] != header:
        errors.append(f"{what}: wrong header")
        return []
    if len(table) < 2 or set(table[1].replace("|", "").replace("-", "")) != set():
        errors.append(f"{what}: missing separator row")
    rows = []
    for line in table[2:]:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 7:
            errors.append(f"{what}: wrong column count in {line!r}")
            continue
        rows.append(cells)
    return rows


def _a4_parts(section: str, errors: list[str]) -> tuple[list[str], list[str], list[str]]:
    lines = section.replace("\r\n", "\n").split("\n")
    headings = ("### Citation review", "### Approved exceptions", "### Review result")
    if [lines.count(h) for h in headings] != [1, 1, 1]:
        errors.append("the three A4 sections must each occur once")
        return [], [], []
    starts = [lines.index(h) for h in headings]
    if starts != sorted(starts):
        errors.append("the A4 sections are out of order")
        return [], [], []

    def body(index: int) -> list[str]:
        end = next((i for i in range(index + 1, len(lines)) if lines[i].startswith(("### ", "## "))), len(lines))
        return lines[index + 1 : end]

    return body(starts[0]), body(starts[1]), body(starts[2])


def _row_set_errors(found: list[tuple[str, str]], expected: list[tuple[str, str]]) -> list[str]:
    """The rows equal the fixture's (entry, page) pairs, in order, without duplicates."""
    if found == expected:
        return []
    errors = ["citation review: rows differ from the fixture's (entry, page) list"]
    if len(found) != len(set(found)):
        errors.append("citation review: duplicated row")
    missing = [pair for pair in expected if pair not in found]
    extra = [pair for pair in found if pair not in expected]
    if missing:
        errors.append(f"citation review: missing rows {missing}")
    if extra:
        errors.append(f"citation review: unexpected rows {extra}")
    if not missing and not extra:
        errors.append("citation review: rows out of order")
    return errors


def _row_rating_errors(row: list[str], kinds: dict[str, str]) -> list[str]:
    """Support, Content and the exception IDs a row needs (A4)."""
    entry, page, support, content, exception = row[:5]
    errors = []
    if support not in A4_SUPPORT_NEEDS:
        errors.append(f"{entry} page {page}: invalid support {support!r}")
    if content not in A4_CONTENT_NEEDS:
        errors.append(f"{entry} page {page}: invalid content {content!r}")
    ids = [] if exception == "—" else exception.split(", ")
    if exception != "—" and not A4_IDS.fullmatch(exception):
        errors.append(f"{entry} page {page}: malformed exception {exception!r}")
        return errors
    for identifier in ids:
        if identifier not in kinds:
            errors.append(f"{entry} page {page}: unknown exception {identifier}")
    if support in A4_SUPPORT_NEEDS and content in A4_CONTENT_NEEDS:
        needed = A4_SUPPORT_NEEDS[support] | A4_CONTENT_NEEDS[content]
        listed = [kinds[i] for i in ids if i in kinds]
        if sorted(listed) != sorted(needed):
            errors.append(f"{entry} page {page}: exceptions {ids} do not match the needed kinds {sorted(needed)}")
    return errors


def _citation_review_errors(section: str, fixture: dict[str, Any]) -> list[str]:
    """DS5: the A4 evidence contract for ``section`` against ``fixture``. An empty list is a pass.

    Limitation (A4): this proves the evidence's structure and consistency with the fixture only. It
    does not prove semantic accuracy, that a minor issue is not serious, the identity of the actual
    reviewer, or that a human reviewed or approved anything.
    """
    errors: list[str] = []
    review_lines, exception_lines, result_lines = _a4_parts(section, errors)
    if errors:
        return errors
    rows = _a4_table(review_lines, A4_REVIEW_HEADER, errors, "citation review")
    exceptions = _a4_table(exception_lines, A4_EXCEPTION_HEADER, errors, "approved exceptions")
    names = {name: entry for name, entry in entries(fixture)}
    expected = [(name, str(page)) for name, entry in entries(fixture) for page in entry["pages"]]

    for row in rows + exceptions:
        if any(cell == "" for cell in row):
            errors.append(f"empty field in {row}")
    for row in rows:
        if not A4_ENTRY.fullmatch(row[0]) or row[0] not in names:
            errors.append(f"malformed or unknown entry {row[0]!r}")
    errors += _row_set_errors([(row[0], row[1]) for row in rows], expected)

    # Approved exceptions: IDs, kinds, justification, approver, dates.
    kinds: dict[str, str] = {}
    for exc in exceptions:
        identifier, entry, page, kind, justification, approver, date = exc
        if not re.fullmatch(r"E[1-9]\d*", identifier):
            errors.append(f"malformed exception ID {identifier!r}")
        if identifier in kinds:
            errors.append(f"duplicated exception ID {identifier}")
        if kind not in ("partly", "minor issue"):
            errors.append(f"{identifier}: invalid kind {kind!r}")
        kinds.setdefault(identifier, kind)
        if not justification:
            errors.append(f"{identifier}: empty justification")
        elif _is_placeholder(justification):
            errors.append(f"{identifier}: placeholder justification")
        elif len(justification) < 20:
            errors.append(f"{identifier}: justification shorter than 20 characters")
        if approver != A4_REVIEWER:
            errors.append(f"{identifier}: invalid approver {approver!r}")
        if _iso_date(date) is None:
            errors.append(f"{identifier}: invalid date {date!r}")

    # Rows: ratings, needed exceptions, reviewer, date; one content value per entry.
    content_by_entry: dict[str, set[str]] = {}
    for row in rows:
        errors += _row_rating_errors(row, kinds)
        content_by_entry.setdefault(row[0], set()).add(row[3])
        if row[5] != A4_REVIEWER:
            errors.append(f"{row[0]} page {row[1]}: invalid reviewer {row[5]!r}")
        if _iso_date(row[6]) is None:
            errors.append(f"{row[0]} page {row[1]}: invalid date {row[6]!r}")
    for entry, contents in content_by_entry.items():
        if len(contents) != 1:
            errors.append(f"{entry}: content differs between its rows")

    # References: every exception is used by exactly the rows its kind allows.
    refs: dict[str, list[list[str]]] = {}
    for row in rows:
        if A4_IDS.fullmatch(row[4]):
            for identifier in row[4].split(", "):
                refs.setdefault(identifier, []).append(row)
    for exc in exceptions:
        identifier, entry, page, kind = exc[:4]
        used = refs.get(identifier, [])
        if not used:
            errors.append(f"{identifier}: orphan exception")
            continue
        if kind == "partly":
            if len(used) != 1:
                errors.append(f"{identifier}: a partly exception must belong to exactly one row")
            if (entry, page) != (used[0][0], used[0][1]):
                errors.append(f"{identifier}: Entry or Page differs from its row")
        if kind == "minor issue":
            entry_rows = [row for row in rows if row[0] == entry]
            if page != "—" or {row[0] for row in used} != {entry} or len(used) != len(entry_rows):
                errors.append(f"{identifier}: a minor issue exception must be on every row of its one entry, with Page —")

    # Review result: exactly the six lines, in order.
    result = [line for line in result_lines if line.strip()]
    result_date = None
    if len(result) != len(A4_RESULT_LINES):
        errors.append("review result: wrong number of lines")
    for line, (label, allowed) in zip(result, A4_RESULT_LINES):
        prefix = f"- **{label}:** "
        value = line[len(prefix) :] if line.startswith(prefix) else None
        if value is None:
            errors.append(f"review result: expected {label!r}, got {line!r}")
        elif allowed is None:
            result_date = _iso_date(value)
            if result_date is None:
                errors.append(f"review result: invalid date {value!r}")
        elif value not in allowed:
            errors.append(f"review result: invalid {label} {value!r}")

    errors += _date_order_errors(rows, exceptions, refs, result_date)
    return errors


def _date_order_errors(rows: list[list[str]], exceptions: list[list[str]], refs: dict[str, list[list[str]]],
                       result_date: datetime.date | None) -> list[str]:
    """An exception is not dated before its rows; the review result not before any row or exception."""
    errors = []
    for exc in exceptions:
        exc_date = _iso_date(exc[6])
        row_dates = [d for d in (_iso_date(row[6]) for row in refs.get(exc[0], [])) if d]
        if exc_date and row_dates and exc_date < max(row_dates):
            errors.append(f"{exc[0]}: dated before its rows")
    all_dates = [d for d in (_iso_date(r[6]) for r in rows + exceptions) if d]
    if result_date and all_dates and result_date < max(all_dates):
        errors.append("review result: dated before a row or exception")
    return errors


def test_citation_review_contract() -> None:
    # ST16 (replaces test_provenance_citation_table, PA14): the real provenance passes A4.
    current, _ = _fixture_parts()
    assert _citation_review_errors(current, fixture_data()) == []


# Synthetic A4 evidence (ST14, ST15): a small fixture of its own, independent of the real one.
A4_FIXTURE: dict[str, Any] = {
    "summary": {"text": "s", "pages": [1, 2]},
    "flashcards": [{"front": "f", "back": "b", "pages": [2]}, {"front": "f", "back": "b", "pages": [3, 6]}],
    "quiz": [{"question": "q", "answer": "a", "pages": [5]}],
    "key_concepts": [{"term": "t", "explanation": "e", "pages": [1]}],
}
A4_DATE = "2026-12-08"
A4_JUSTIFICATION = "the page states the rule but not the example"


def _a4_rows() -> list[list[str]]:
    return [[name, str(page), "supports", "accurate", "—", A4_REVIEWER, A4_DATE]
            for name, entry in entries(A4_FIXTURE) for page in entry["pages"]]


def _a4_result() -> list[str]:
    return ["good", "none", "none", "approved", A4_REVIEWER, A4_DATE]


def _a4_section(rows: list[list[str]], exceptions: list[list[str]], result: list[str],
                review_header: str = A4_REVIEW_HEADER) -> str:
    def table(header: str, body: list[list[str]]) -> list[str]:
        return [header, "|" + "---|" * header.count(" | ") + "---|"] + ["| " + " | ".join(r) + " |" for r in body]

    labels = [label for label, _ in A4_RESULT_LINES]
    return "\n".join(
        ["### Citation review", ""] + table(review_header, rows)
        + ["", "### Approved exceptions", ""] + table(A4_EXCEPTION_HEADER, exceptions)
        + ["", "### Review result", ""] + [f"- **{label}:** {value}" for label, value in zip(labels, result)]
    )


def _row(rows: list[list[str]], name: str, page: str) -> list[str]:
    return next(row for row in rows if row[0] == name and row[1] == page)


def _a4_partly() -> tuple[list[list[str]], list[list[str]]]:
    rows = _a4_rows()
    row = _row(rows, "quiz[1]", "5")
    row[2], row[4] = "partly", "E1"
    return rows, [["E1", "quiz[1]", "5", "partly", A4_JUSTIFICATION, A4_REVIEWER, A4_DATE]]


def _a4_minor() -> tuple[list[list[str]], list[list[str]]]:
    rows = _a4_rows()
    for page in ("3", "6"):
        row = _row(rows, "flashcards[2]", page)
        row[3], row[4] = "minor issue", "E1"
    return rows, [["E1", "flashcards[2]", "—", "minor issue", A4_JUSTIFICATION, A4_REVIEWER, A4_DATE]]


def _a4_both() -> tuple[list[list[str]], list[list[str]]]:
    rows, exceptions = _a4_minor()
    row = _row(rows, "flashcards[2]", "6")
    row[2], row[4] = "partly", "E1, E2"
    return rows, exceptions + [["E2", "flashcards[2]", "6", "partly", A4_JUSTIFICATION, A4_REVIEWER, A4_DATE]]


@pytest.mark.parametrize("case", ["all-supports", "partly", "minor-issue", "both-kinds"])
def test_st14_a4_positive(case: str) -> None:
    rows, exceptions = {
        "all-supports": lambda: (_a4_rows(), []),
        "partly": _a4_partly,
        "minor-issue": _a4_minor,
        "both-kinds": _a4_both,
    }[case]()
    assert _citation_review_errors(_a4_section(rows, exceptions, _a4_result()), A4_FIXTURE) == []


def _variant(change: Callable[[list[list[str]], list[list[str]], list[str]], Any],
             base: Callable[[], tuple[list[list[str]], list[list[str]]]] = lambda: (_a4_rows(), [])) -> str:
    rows, exceptions = base()
    result = _a4_result()
    replaced = change(rows, exceptions, result)
    if isinstance(replaced, str):
        return replaced
    return _a4_section(rows, exceptions, result)


def _set(target: list[str], index: int, value: str) -> None:
    target[index] = value


def _st15_cases() -> dict[str, list[str]]:
    """Each case: one or more sections, each with exactly one A4 defect (ST15-N01 to ST15-N34)."""
    first = lambda rows: rows[0]  # noqa: E731
    cases: dict[str, list[str]] = {
        "N01": [_a4_section(_a4_rows(), [], _a4_result(), review_header="| Entry | Page | Support | Content | Reviewer | Date |")],
        "N02": [_variant(lambda r, e, x: first(r).append("extra"))],
        "N03": [_variant(lambda r, e, x: r.pop(1))],
        "N04": [_variant(lambda r, e, x: r.append(["quiz[1]", "6", "supports", "accurate", "—", A4_REVIEWER, A4_DATE]))],
        "N05": [_variant(lambda r, e, x: r.insert(1, list(r[0])))],
        "N06": [_variant(lambda r, e, x: r.insert(0, r.pop(1)))],
        "N07": [_variant(lambda r, e, x: _set(_row(r, "quiz[1]", "5"), 1, "3"))],
        "N08": [_variant(lambda r, e, x, v=v: _set(_row(r, "flashcards[1]", "2"), 0, v))
                for v in ("flashcard[1]", "flashcards[0]", "flashcards 1", "flashcards[3]")],
        "N09": [_variant(lambda r, e, x, v=v: _set(first(r), 2, v)) for v in ("doesn't", "unsupported", "yes")],
        "N10": [_variant(lambda r, e, x, v=v: _set(first(r), 3, v)) for v in ("inaccurate", "serious", "yes")],
        "N11": [_variant(lambda r, e, x: _set(_row(r, "summary", "2"), 3, "minor issue") or _set(_row(r, "summary", "2"), 4, "E1")
                         or e.append(["E1", "summary", "—", "minor issue", A4_JUSTIFICATION, A4_REVIEWER, A4_DATE]))],
        "N12": [_variant(lambda r, e, x: _set(_row(r, "quiz[1]", "5"), 2, "partly"))],
        "N13": [_variant(lambda r, e, x: _set(_row(r, "quiz[1]", "5"), 3, "minor issue"))],
        "N14": [_variant(lambda r, e, x: _set(_row(r, "quiz[1]", "5"), 4, "E1")
                         or e.append(["E1", "quiz[1]", "5", "partly", A4_JUSTIFICATION, A4_REVIEWER, A4_DATE]))],
        "N15": [_variant(lambda r, e, x: _set(_row(r, "summary", "1"), 4, "E1"), base=_a4_partly)],
        "N16": [_variant(lambda r, e, x: _set(_row(r, "quiz[1]", "5"), 4, "E9"), base=_a4_partly)],
        "N17": [_variant(lambda r, e, x: e.append(["E2", "summary", "1", "partly", A4_JUSTIFICATION, A4_REVIEWER, A4_DATE]),
                         base=_a4_partly)],
        "N18": [_variant(lambda r, e, x: e.append(list(e[0])), base=_a4_partly)],
        "N19": [_variant(lambda r, e, x: _set(e[0], 3, "doesn't"), base=_a4_partly)],
        "N20": [_variant(lambda r, e, x, i=i, v=v: _set(e[0], i, v), base=_a4_partly) for i, v in ((1, "key_concepts[1]"), (2, "6"))],
        "N21": [_variant(lambda r, e, x: _set(_row(r, "summary", "1"), 2, "partly") or _set(_row(r, "summary", "1"), 4, "E1"),
                         base=_a4_partly)],
        "N22": [_variant(lambda r, e, x: _set(_row(r, "flashcards[2]", "6"), 4, "—"), base=_a4_minor),
                _variant(lambda r, e, x: _set(e[0], 2, "3"), base=_a4_minor)],
        "N23": [_variant(lambda r, e, x: _set(_row(r, "quiz[1]", "5"), 3, "minor issue") or _set(_row(r, "quiz[1]", "5"), 4, "E1"),
                         base=_a4_minor)],
        "N24": [_variant(lambda r, e, x: _set(e[0], 4, ""), base=_a4_partly)],
        "N25": [_variant(lambda r, e, x: _set(e[0], 4, "too short to count"), base=_a4_partly)],
        "N26": [_variant(lambda r, e, x, v=v: _set(e[0], 4, v), base=_a4_partly)
                for v in ("—", "-", "TBD", "n/a", "None", "TBD — TBD — TBD — TBD — n/a")],
        "N27": [_variant(lambda r, e, x: _set(first(r), 5, "")), _variant(lambda r, e, x: _set(e[0], 5, ""), base=_a4_partly)],
        "N28": [_variant(lambda r, e, x, v=v, t=t: _set(first(r) if t == "row" else e[0], 5, v), base=_a4_partly)
                for v in ("Claude Code", "Claude", "ChatGPT", "AI", "KI", "Project Developer", "project developer (AI)")
                for t in ("row", "exception")],
        "N29": [_variant(lambda r, e, x, v=v: _set(first(r), 6, v)) for v in ("2026-13-01", "2026-02-30", "08.12.2026", "7. desember 2026")],
        "N30": [_variant(lambda r, e, x: _set(e[0], 6, "2026-12-07"), base=_a4_partly)],
        "N31": [_variant(lambda r, e, x: _set(x, 5, "2026-12-07"))],
        "N32": [_variant(lambda r, e, x, i=i, v=v: _set(x, i, v))
                for i, v in ((0, "poor"), (1, "minor"), (2, "one"), (3, "rejected"), (4, "Claude Code"), (5, "today"))]
        + [_variant(lambda r, e, x: _a4_section(r, e, x).rsplit("\n", 1)[0])],
        "N33": [_variant(lambda r, e, x, i=i: _set(first(r), i, "")) for i in (2, 3, 6)],
        "N34": [_variant(lambda r, e, x: _set(_row(r, "quiz[1]", "5"), 2, "doesn't"), base=_a4_partly)],
    }
    return cases


@pytest.mark.parametrize("case", [f"N{n:02d}" for n in range(1, 35)], ids=lambda c: f"ST15-{c}")
def test_st15_a4_negative(case: str) -> None:
    sections = _st15_cases()[case]
    assert sections
    for section in sections:
        assert _citation_review_errors(section, A4_FIXTURE), section


# --- README (SR22, Appendix B: B-V1 to B-V7) -------------------------------------------------

README_PATH = REPO_ROOT / "README.md"
README_HEADING = "### Demoresultater"
# The frozen Appendix B template; its only slot is the UTC recording date.
README_TEMPLATE = (
    "Demoresultatene (`samples/demo-ai-output.json`) er ekte KI-utdata, tatt opp én gang <YYYY-MM-DD> (UTC) fra en godkjent kjøring gjennom AI Study Buddys egen pipeline med modellen `claude-haiku-5-5` (detaljnivå Standard, utdataspråk norsk bokmål), og deretter gjennomgått manuelt av prosjektutvikleren. Innholdet er ikke redigert for hånd.",
    "Eksempeldokumentet er utviklet av studenten med KI-assistanse fra ChatGPT og Claude Code, og inneholder en KI-generert illustrasjon. Se [`samples/PROVENANCE.md`](samples/PROVENANCE.md) for nærmere dokumentasjon.",
    "I demomodus viser appen disse lagrede resultatene; demomodusen er laget for å kjøre uten API-nøkkel og uten KI-kall.",
    "Se `samples/PROVENANCE.md` for opprinnelse, gjennomgang og kildehenvisninger.",
)


def _readme_raw() -> str:
    return README_PATH.read_bytes().decode("utf-8").replace("\r\n", "\n")


def _readme_text() -> str:
    """README.md with line endings, emphasis and code markers removed, whitespace collapsed."""
    return " ".join(_readme_raw().replace("*", "").replace("`", "").split())


def _readme_section() -> list[str]:
    lines = _readme_raw().split("\n")
    assert lines.count(README_HEADING) == 1  # B-V1
    start = lines.index(README_HEADING)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("### ")), len(lines))
    return lines[start:end]


def test_readme() -> None:
    raw, text = _readme_raw(), _readme_text()
    section = _readme_section()
    section_text = "\n".join(section)
    # B-V1: the heading once; the temporary heading nowhere.
    assert "Demoresultater (midlertidige)" not in raw
    # B-V2: exactly the four template paragraphs, the date a valid ISO date.
    body = [line for line in section[1:] if line.strip()]
    assert len(body) == len(README_TEMPLATE)
    dates = []
    for line, template in zip(body, README_TEMPLATE):
        pattern = re.escape(template).replace(re.escape("<YYYY-MM-DD>"), r"(\d{4}-\d{2}-\d{2})")
        match = re.fullmatch(pattern, line)
        assert match, line
        dates += [datetime.date.fromisoformat(value) for value in match.groups()]
    assert len(dates) == 1
    # B-V3: the date equals the date of the provenance's RF-L1 line.
    assert dates[0] == _recorded_date()
    # B-V4: nothing temporary in the section; the old statements nowhere in the README.
    assert "midlertidig" not in section_text.lower()
    for phrase in (
        "MIDLERTIDIG testfixture",
        "ikke hentet fra en faktisk KI-kjøring",
        "skal erstattes med resultater fra en godkjent, faktisk KI-kjøring før endelig innlevering",
    ):
        assert phrase not in text, phrase
    # B-V5: real-run phrases only inside the section.
    for phrase in ("faktisk KI-kjøring", "ekte KI-kjøring", "ekte KI-utdata", "godkjent kjøring"):
        assert raw.count(phrase) == section_text.count(phrase), phrase
    # B-V6: the kept assertions (fact 4: :851, :857, :859, :860-862).
    assert "samples/demo-ai-output.json" in text
    assert "samples/PROVENANCE.md" in text
    assert "I demomodus (standard) viser appen et ferdig eksempel basert på den medfølgende eksempelforelesningen" in text
    assert "kommer i senere stories" not in text  # Story 2.11 CC-31 (a): real mode is described
    assert "Demoskjermen i frontend" not in text
    assert "appen har ingen funksjoner ennå" not in text  # the outdated sentence is gone
    # B-V7 (CR-1): the sample-document disclosure once, inside the section, with a working link.
    disclosure = README_TEMPLATE[1]
    assert raw.count(disclosure) == 1 and disclosure in section_text
    assert (README_PATH.parent / "samples" / "PROVENANCE.md").is_file()


def test_connectors_docstring() -> None:
    doc = connectors_package.__doc__ or ""
    assert "(demo, test fakes, real)" not in doc
    assert "demo connector" in doc
    assert "backend/tests/" in doc


# --- recorded envelopes (D8, D10): written only by scripts/write_fixtures.py main() ---------

DEMO_RESPONSE_PATH = SAMPLES_DIR / DEMO_RESPONSE
STATUS_RESPONSE_PATH = REPO_ROOT / "frontend" / "__tests__" / "status-response.json"


def _committed(path: Path) -> Any:
    return json.loads(path.read_bytes().replace(b"\r\n", b"\n").decode("utf-8"))


@pytest.fixture(scope="module")
def rendered() -> dict[Path, bytes]:
    return write_fixtures.render_fixtures()


def test_render_paths(rendered: dict[Path, bytes]) -> None:
    assert set(rendered) == {DEMO_RESPONSE_PATH, STATUS_RESPONSE_PATH}
    assert write_fixtures.DEMO_RESPONSE_PATH == DEMO_RESPONSE_PATH
    assert write_fixtures.STATUS_RESPONSE_PATH == STATUS_RESPONSE_PATH


@pytest.mark.parametrize("which", ["demo", "status"])
def test_render_byte_format(rendered: dict[Path, bytes], which: str) -> None:
    data = rendered[DEMO_RESPONSE_PATH if which == "demo" else STATUS_RESPONSE_PATH]
    assert not data.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in data
    assert data.endswith(b"}\n") and not data.endswith(b"\n\n")
    value = json.loads(data.decode("utf-8"))
    assert data == (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if which == "demo":
        assert "ø".encode() in data and b"\\u00f8" not in data  # letters as characters, not escapes


def test_render_is_deterministic(rendered: dict[Path, bytes]) -> None:
    assert write_fixtures.render_fixtures() == rendered


def test_response_fixture(rendered: dict[Path, bytes], client: TestClient) -> None:
    committed = _committed(DEMO_RESPONSE_PATH)
    assert committed == json.loads(rendered[DEMO_RESPONSE_PATH])
    response = client.post("/api/demo")
    assert response.status_code == 200
    assert committed == response.json()
    # The committed bytes (LF-normalised) are exactly what the command writes.
    assert DEMO_RESPONSE_PATH.read_bytes().replace(b"\r\n", b"\n") == rendered[DEMO_RESPONSE_PATH]


def test_response_fixture_shape() -> None:
    body = _committed(DEMO_RESPONSE_PATH)
    assert set(body) == {"mode", "results", "skipped_pages"}
    assert body["mode"] == "demo"
    assert body["skipped_pages"] == [4]
    results = body["results"]
    assert set(results) == {"summary", "flashcards", "quiz", "key_concepts"}
    assert isinstance(results["summary"]["pages"], list)
    for kind in ("flashcards", "quiz", "key_concepts"):
        assert isinstance(results[kind], list) and len(results[kind]) == len(fixture_data()[kind]) >= 5
        assert all(isinstance(item["pages"], list) for item in results[kind])
    # The recorded envelope carries exactly the approved fixture's texts and citations.
    data = fixture_data()
    assert results["summary"] == data["summary"]
    for kind in ("flashcards", "quiz", "key_concepts"):
        assert results[kind] == data[kind]


def test_status_fixture(rendered: dict[Path, bytes], make_settings: Callable[..., Settings]) -> None:
    committed = _committed(STATUS_RESPONSE_PATH)
    assert committed == json.loads(rendered[STATUS_RESPONSE_PATH])
    with TestClient(create_app(make_settings())) as test_client:
        response = test_client.get("/api/status")
    assert response.status_code == 200
    assert committed == response.json()
    assert committed["mode"] == "demo"
    assert STATUS_RESPONSE_PATH.read_bytes().replace(b"\r\n", b"\n") == rendered[STATUS_RESPONSE_PATH]


def test_regeneration_isolation(rendered: dict[Path, bytes], monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # ``ai_mode`` and ``AI_MODE`` are distinct variables only on case-sensitive systems such
    # as Linux CI; on Windows they are the same variable.
    monkeypatch.setenv("AI_MODE", "real")
    monkeypatch.setenv("ai_mode", "real")
    monkeypatch.setenv("MAX_PDF_PAGES", "5")
    monkeypatch.setenv("ALLOWED_ORIGIN", "not a valid origin")
    env_file = tmp_path / "probe.env"
    env_file.write_text("AI_MODE=real\nMAX_PDF_PAGES=3\n", encoding="utf-8")
    monkeypatch.setitem(Settings.model_config, "env_file", env_file)
    assert write_fixtures.render_fixtures() == rendered


def test_rendering_never_writes(rendered: dict[Path, bytes], monkeypatch: pytest.MonkeyPatch) -> None:
    import builtins

    attempts: list[str] = []

    def is_write(mode: Any) -> bool:
        return isinstance(mode, str) and any(flag in mode for flag in "wax+")

    def refuse(what: str) -> None:
        attempts.append(what)
        raise AssertionError(f"render_fixtures attempted a write: {what}")

    real_open = builtins.open
    real_path_open = Path.open

    def guarded_open(file: Any, mode: str = "r", *args: Any, **kwargs: Any) -> Any:
        if is_write(mode):
            refuse(f"open({file!r}, {mode!r})")
        return real_open(file, mode, *args, **kwargs)

    def guarded_path_open(self: Path, mode: str = "r", *args: Any, **kwargs: Any) -> Any:
        if is_write(mode):
            refuse(f"Path.open({self!r}, {mode!r})")
        return real_path_open(self, mode, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", guarded_open)
    monkeypatch.setattr(Path, "open", guarded_path_open)
    monkeypatch.setattr(Path, "write_bytes", lambda self, data: refuse(f"write_bytes({self!r})"))
    monkeypatch.setattr(Path, "write_text", lambda self, *a, **k: refuse(f"write_text({self!r})"))
    result = write_fixtures.render_fixtures()
    assert attempts == []
    assert result == rendered
