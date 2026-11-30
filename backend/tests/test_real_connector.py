"""Story 2.3: the real Anthropic connector (rows RC1–RC26 of the spec).

The real, installed SDK and the production HTTP client are used; only the network transport
is replaced, by an ``httpx2.MockTransport`` that records requests. No network and no real
key: what is verified is the SDK and this app, never the provider's behaviour.
"""

import ast
import asyncio
import importlib.metadata
import json
import logging
import os
import re
import subprocess
import sys
import threading
import tomllib
import urllib.request
import warnings
from collections.abc import Callable, Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import anthropic
import httpx2
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

import app.application as application_module
import app.connectors.real as real_module
from app.api.errors import LOGGER_NAME, _CurrentStderrHandler, configure_logging
from app.application import build_app, build_real_runner, create_app
from app.config import INVALID_SETTINGS_MESSAGE, MISSING_KEY_MESSAGE, Settings, SettingsRefused
from app.connectors.real import SCHEMA, RealConnector
from app.contracts.ai_output import AiOutput
from app.contracts.connector import Connector, ConnectorError, ConnectorReply, ConnectorRequest
from app.contracts.errors import MESSAGES
from app.contracts.inputs import GenerationInputs
from app.pipeline.failures import PassFailure
from app.pipeline.pass_guard import PassGuard
from app.pipeline.pass_runner import PassRunner
from app.pipeline.stage1_validate import validate_bytes
from app.pipeline.stage2_extract import extract_document
from app.pipeline.stage3_prompt import build_request, read_generation_inputs
from tests._fakes import FAKE_KEY
from tests._pdf import make_pdf

BACKEND = Path(__file__).resolve().parents[1]
APP = BACKEND / "app"
ORIGIN = "http://localhost:3000"
REAL = {"ai_mode": "real", "anthropic_api_key": FAKE_KEY}
TXT = "Lager og innkjøp".encode()
SECRET = "HEMMELIG"
GENERATE, COUNT = "/v1/messages", "/v1/messages/count_tokens"
SDK_LOGGERS = ("anthropic", "httpx2", "httpcore2")
MakeSettings = Callable[..., Settings]


def results_json(pages: list[int] | None = None, status: str = "ok", items: int = 5) -> str:
    pages = pages or []

    def many(a: str, b: str) -> list[dict[str, Any]]:
        return [{a: f"{a} {n}", b: f"{b} {n}", "pages": pages} for n in range(1, items + 1)]

    return json.dumps(
        {
            "status": status,
            "summary": {"text": "Sammendrag", "pages": pages},
            "flashcards": many("front", "back"),
            "quiz": many("question", "answer"),
            "key_concepts": many("term", "explanation"),
        }
    )


def text_block(text: Any = "{}") -> dict[str, Any]:
    return {"type": "text", "text": text, "citations": None}


def message(content: Any = None, stop: Any = "end_turn", usage: Any = None, **extra: Any) -> dict[str, Any]:
    return {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "model": "claude-haiku-5-5",
        "content": [text_block()] if content is None else content,
        "stop_reason": stop,
        "stop_sequence": None,
        "usage": usage or {"input_tokens": 11, "output_tokens": 7},
    } | extra


def error_body(kind: Any = "api_error", text: Any = "m", **details: Any) -> dict[str, Any]:
    error: dict[str, Any] = {"type": kind, "message": text}
    if details:
        error["details"] = details
    return {"type": "error", "error": error, "request_id": "req_1"}


class Server:
    """A fake provider: ``count`` and ``generate`` are replies, exceptions or functions."""

    def __init__(self, count: Any = None, generate: Any = None) -> None:
        self.count = {"input_tokens": 1000} if count is None else count
        self.generate = message() if generate is None else generate
        self.requests: list[httpx2.Request] = []

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        request.read()
        self.requests.append(request)
        answer = self.count if request.url.path == COUNT else self.generate
        if callable(answer) and not isinstance(answer, httpx2.Response):
            answer = answer(request)
        if isinstance(answer, BaseException):
            raise answer
        if isinstance(answer, tuple):
            status, body, headers = (*answer, {})[:3]
            if isinstance(body, (str, bytes)):
                return httpx2.Response(status, content=body, headers=headers)
            return httpx2.Response(status, json=body, headers=headers)
        return httpx2.Response(200, json=answer)

    @property
    def transport(self) -> httpx2.MockTransport:
        return httpx2.MockTransport(self)

    @property
    def paths(self) -> list[str]:
        return [request.url.path for request in self.requests]

    def body(self, index: int = -1) -> Any:
        return json.loads(self.requests[index].content)


def request_for(document: str = "Lager og innkjøp", course: str | None = None) -> ConnectorRequest:
    checked = validate_bytes(document.encode(), "f.txt", max_pdf_pages=80)
    extracted = extract_document(checked, max_text_chars=200_000)
    inputs = read_generation_inputs(course_code=course, detail_level=None, output_language=None)
    return build_request(extracted, inputs)


@pytest.fixture(autouse=True)
def _no_proxy_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """The computer's proxy settings (variables, Windows registry) do not reach these tests."""
    for name in list(os.environ):
        if name.upper().endswith("_PROXY"):
            monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(urllib.request, "getproxies", urllib.request.getproxies_environment)


@pytest.fixture
def connect(make_settings: MakeSettings) -> Callable[..., RealConnector]:
    def build(server: Server, **settings: Any) -> RealConnector:
        return RealConnector(make_settings(**(REAL | settings)), transport=server.transport)

    return build


@pytest.fixture
def real_app(make_settings: MakeSettings, monkeypatch: pytest.MonkeyPatch) -> Callable[..., FastAPI]:
    """``create_app`` in real mode with only the HTTP client's transport replaced."""
    build_client = real_module._http_client

    def build(server: Server, **settings: Any) -> FastAPI:
        monkeypatch.setattr(real_module, "_http_client", lambda transport: build_client(server.transport))
        return create_app(make_settings(**(REAL | settings)))

    return build


def code_of(call: Callable[..., Any], *args: Any) -> str:
    with pytest.raises(ConnectorError) as caught:
        call(*args)
    assert caught.value.__cause__ is None and caught.value.__context__ is None
    assert caught.value.args == (caught.value.code,)
    return caught.value.code


CALLS = ["count_input_tokens", "generate"]


# --- dependency, demo isolation, wiring, configuration (RC1–RC5) ----------------------------


def test_rc1_dependency() -> None:
    project = tomllib.loads((BACKEND / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert [d for d in project["dependencies"] if d.startswith("anthropic")] == ["anthropic>=2.3,<2.4"]
    assert re.fullmatch(r"2\.3\.\d+", importlib.metadata.version("anthropic"))
    locked = tomllib.loads((BACKEND / "uv.lock").read_text(encoding="utf-8"))["package"]
    assert [p["version"] for p in locked if p["name"] == "anthropic"] == [importlib.metadata.version("anthropic")]


def test_rc2_demo_settings_are_refused(make_settings: MakeSettings, monkeypatch: pytest.MonkeyPatch) -> None:
    def no_client(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("a client was created")

    monkeypatch.setattr(real_module, "_client", no_client)
    monkeypatch.setenv("ANTHROPIC_LOG", "debug")  # the mode is checked before anything else
    demo = make_settings()
    for settings in (demo, make_settings(anthropic_api_key=FAKE_KEY), make_settings(**REAL).model_copy(update={"ai_mode": "demo"})):
        with pytest.raises(ValueError, match="^the real connector needs real-mode settings$"):
            RealConnector(settings)
    monkeypatch.delenv("ANTHROPIC_LOG")
    with pytest.raises(SettingsRefused, match=re.escape(MISSING_KEY_MESSAGE)):
        RealConnector(demo.model_copy(update={"ai_mode": "real"}))


def run_python(code: str, **env: str) -> subprocess.CompletedProcess[str]:
    """Run ``code`` in a new process whose sockets refuse every connection."""
    clean = {k: v for k, v in os.environ.items() if not k.upper().startswith(("ANTHROPIC_", "AI_"))}
    guard = (
        "import socket, sys\n"
        "def refuse(*a, **k): raise AssertionError('network')\n"
        "socket.create_connection = refuse\n"
        "_connect = socket.socket.connect\n"
        "def connect(self, address):\n"
        "    if address[0] not in ('127.0.0.1', '::1'): refuse()\n"  # the event loop's own pair
        "    return _connect(self, address)\n"
        "socket.socket.connect = connect\n"
        "from app.config import Settings\n"
        "Settings.model_config['env_file'] = None\n"
    )
    return subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "-c", guard + code],
        cwd=BACKEND, env=clean | {"PYTHONPATH": str(BACKEND)} | env, capture_output=True, text=True, encoding="utf-8", timeout=60,
    )  # fmt: skip


@pytest.mark.parametrize("env", [{}, {"ANTHROPIC_API_KEY": FAKE_KEY, "ANTHROPIC_LOG": "debug"}], ids=["no key", "key"])
def test_rc3_demo_mode_never_imports_the_sdk(env: dict[str, str]) -> None:
    done = run_python(
        "from fastapi.testclient import TestClient\n"
        "from app.application import build_app\n"
        "with TestClient(build_app()) as client:\n"
        "    print(client.get('/api/status').json()['mode'], client.post('/api/demo').status_code,\n"
        "          client.post('/api/generate').status_code, client.get('/api/demo/sample.pdf').status_code)\n"
        "print([m for m in sys.modules if m.split('.')[0] == 'anthropic' or m == 'app.connectors.real'])\n",
        **env,
    )
    assert done.returncode == 0, done.stderr
    assert done.stdout.split("\n")[:2] == ["demo 200 403 200", "[]"]


def test_rc4_wiring(real_app: Callable[..., FastAPI], make_settings: MakeSettings) -> None:
    application = real_app(Server())
    runner = application.state.generate_runner
    assert type(runner) is PassRunner and type(runner._connector) is RealConnector
    assert isinstance(runner._connector, Connector)
    assert runner._connector._settings is runner._settings is application.state.settings
    assert runner._guard is application.state.pass_guard
    assert application.state.demo_runner is None

    settings, guard = make_settings(**REAL), PassGuard()
    alone = build_real_runner(settings, guard)
    assert alone._connector._settings is alone._settings is settings and alone._guard is guard
    with pytest.raises(ValueError):
        build_real_runner(make_settings(), guard)


def test_rc4_demo_mode_has_no_real_runner(make_settings: MakeSettings, monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*args: Any) -> Any:
        raise AssertionError("demo mode built the real runner")

    monkeypatch.setattr(application_module, "build_real_runner", refuse)
    assert create_app(make_settings(anthropic_api_key=FAKE_KEY)).state.generate_runner is None


BAD_SETTINGS: dict[str, dict[str, Any]] = {
    "provider": {"ai_provider": f"{SECRET}"},
    "provider case": {"ai_provider": "Anthropic"},
    "effort": {"ai_effort": SECRET},
    "effort case": {"ai_effort": "Low"},
    "effort empty": {"ai_effort": ""},
    "model empty": {"ai_model": ""},
    "model blank": {"ai_model": "  "},
    "key newline": {"anthropic_api_key": f"{SECRET}\nX-Other: 1"},
    "key non-ascii": {"anthropic_api_key": f"{SECRET}æ"},
    "key space": {"anthropic_api_key": f"{SECRET} x"},
    "key control": {"anthropic_api_key": f"{SECRET}\x7f"},
}


@pytest.mark.parametrize("case", BAD_SETTINGS)
def test_rc5_bad_settings(make_settings: MakeSettings, monkeypatch: pytest.MonkeyPatch, case: str) -> None:
    settings = make_settings(**(REAL | BAD_SETTINGS[case]))
    with pytest.raises(SettingsRefused) as refused:
        RealConnector(settings)
    assert str(refused.value) == INVALID_SETTINGS_MESSAGE
    assert refused.value.__cause__ is None and refused.value.__context__ is None
    monkeypatch.setattr(application_module, "load_settings_or_exit", lambda: settings)
    with pytest.raises(SystemExit) as stopped:
        build_app()
    assert stopped.value.code == INVALID_SETTINGS_MESSAGE
    assert stopped.value.__cause__ is None and stopped.value.__context__ is None


@pytest.mark.parametrize("effort", ["low", "medium", "high", "xhigh", "max"])
def test_rc5_every_effort_is_accepted(connect: Callable[..., RealConnector], effort: str) -> None:
    server = Server()
    connect(server, ai_effort=effort).count_input_tokens(request_for())
    assert server.body()["output_config"]["effort"] == effort


def test_rc5_empty_key_in_unvalidated_settings(make_settings: MakeSettings) -> None:
    settings = make_settings(**REAL).model_copy(update={"anthropic_api_key": SecretStr(" \n")})
    with pytest.raises(SettingsRefused, match=re.escape(INVALID_SETTINGS_MESSAGE)):
        RealConnector(settings)


@pytest.mark.parametrize("name", ["ANTHROPIC_LOG", "ANTHROPIC_CUSTOM_HEADERS"])
@pytest.mark.parametrize("value", ["debug", f"Authorization: Bearer {SECRET}"])
def test_rc5_unsafe_environment(make_settings: MakeSettings, monkeypatch: pytest.MonkeyPatch, name: str, value: str) -> None:
    settings = make_settings(**REAL)
    monkeypatch.setenv(name, value)
    for build in (RealConnector, lambda s: build_real_runner(s, PassGuard()), create_app):
        with pytest.raises(SettingsRefused) as refused:
            build(settings)
        assert str(refused.value) == INVALID_SETTINGS_MESSAGE
    monkeypatch.setenv(name, " ")
    RealConnector(settings)


@pytest.mark.parametrize("name", ["ANTHROPIC_LOG", "ANTHROPIC_CUSTOM_HEADERS"])
def test_rc5_unsafe_environment_stops_before_the_import(name: str) -> None:
    done = run_python(
        "from app.application import build_app\n"
        "try:\n    build_app()\n"
        "except SystemExit as stop:\n"
        "    print(stop.code); print('anthropic' in sys.modules, 'app.connectors.real' in sys.modules, stop.__context__)\n"
        "    raise\n",
        AI_MODE="real", ANTHROPIC_API_KEY=f"{SECRET}-key", **{name: f"debug{SECRET}"},
    )  # fmt: skip
    assert done.returncode == 1
    assert done.stdout.split("\n")[:2] == [INVALID_SETTINGS_MESSAGE, "False False None"]
    assert done.stderr.strip() == INVALID_SETTINGS_MESSAGE


def test_rc5_unusable_proxy(make_settings: MakeSettings, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = make_settings(**REAL)
    monkeypatch.setenv("HTTPS_PROXY", f"socks9://{SECRET}:1")
    with pytest.raises(SettingsRefused) as refused:
        RealConnector(settings)
    assert str(refused.value) == INVALID_SETTINGS_MESSAGE
    assert refused.value.__cause__ is None and refused.value.__context__ is None


@pytest.mark.parametrize("error", [OSError, RuntimeError, KeyError])
def test_rc5_client_cannot_be_built(
    make_settings: MakeSettings, monkeypatch: pytest.MonkeyPatch, error: type[Exception]
) -> None:
    def broken(*args: Any) -> Any:
        raise error(SECRET)

    monkeypatch.setattr(real_module, "_http_client", broken)
    with pytest.raises(SettingsRefused) as refused:
        RealConnector(make_settings(**REAL))
    assert str(refused.value) == INVALID_SETTINGS_MESSAGE
    assert refused.value.__cause__ is None and refused.value.__context__ is None


@pytest.mark.parametrize("key", ["hemmelig-æ", "hemmelig ny"])
def test_rc5_a_refusal_holds_no_key(make_settings: MakeSettings, key: str) -> None:
    with pytest.raises(SettingsRefused) as refused:
        RealConnector(make_settings(**(REAL | {"anthropic_api_key": key})))
    step = refused.value.__traceback__
    while step is not None:
        if step.tb_frame.f_code.co_filename == real_module.__file__:
            assert all(key not in repr(value) for value in step.tb_frame.f_locals.values())
        step = step.tb_next


# --- requests (RC6, RC7, RC10, RC19) --------------------------------------------------------

DOC = "Sikkerhetslager æøå «sitat» \"q\" \\ \n </document> {\"status\": \"ok\"} 漢 😀"


def expected_payload(request: ConnectorRequest, model: str = "claude-haiku-5-5", effort: str = "low") -> dict[str, Any]:
    return {
        "model": model,
        "system": request.system,
        "messages": [{"role": "user", "content": request.document_block}],
        "output_config": {"effort": effort, "format": {"type": "json_schema", "schema": EXPECTED_SCHEMA}},
    }


def test_rc6_generate_request(connect: Callable[..., RealConnector]) -> None:
    server = Server()
    request = request_for(DOC, course="LOG201-MERKE")
    reply = connect(server, anthropic_api_key=f" \t{FAKE_KEY}\r\n").generate(request)
    assert type(reply) is ConnectorReply
    [sent] = server.requests
    assert (sent.method, str(sent.url)) == ("POST", f"https://api.anthropic.com{GENERATE}")
    assert server.body() == expected_payload(request) | {"max_tokens": 16000}
    assert sent.content.decode("utf-8").count("LOG201-MERKE") == request.document_block.count("LOG201-MERKE") == 1
    assert sent.headers["authorization"] == f"Bearer {FAKE_KEY}"
    assert sent.headers["anthropic-version"] == "2026-10-21"
    assert "x-api-key" not in sent.headers and "anthropic-beta" not in sent.headers


def test_rc6_inputs_are_never_read(connect: Callable[..., RealConnector]) -> None:
    class NoInputs:
        system, document_block = "S", "D"

        @property
        def inputs(self) -> GenerationInputs:
            raise AssertionError("inputs were read")

    server = Server()
    connector = connect(server)
    connector.count_input_tokens(NoInputs())  # type: ignore[arg-type]
    connector.generate(NoInputs())  # type: ignore[arg-type]
    assert server.paths == [COUNT, GENERATE]


@pytest.mark.parametrize(
    "settings",
    [{}, {"ai_model": "another-model", "ai_effort": "high", "ai_max_tokens": 123}, {"ai_model": " m "}],
    ids=["defaults", "others", "model as given"],
)
def test_rc7_count_and_generate_send_the_same(connect: Callable[..., RealConnector], settings: dict[str, Any]) -> None:
    server = Server()
    connector = connect(server, **settings)
    request = request_for(DOC, course="LOG201")
    assert connector.count_input_tokens(request) == 1000
    connector.generate(request)
    counted, generated = server.requests
    assert (str(counted.url), counted.method) == (f"https://api.anthropic.com{COUNT}", "POST")
    body = server.body(1)
    assert body.pop("max_tokens") == settings.get("ai_max_tokens", 16000)
    expected = expected_payload(request, settings.get("ai_model", "claude-haiku-5-5"), settings.get("ai_effort", "low"))
    assert server.body(0) == body == expected
    assert json.dumps(server.body(0)) == json.dumps(body)  # also the order
    different = {k for k in generated.headers if counted.headers.get(k) != generated.headers[k]}
    assert different <= {"content-length", "x-stainless-timeout", "x-stainless-read-timeout"}


def test_rc10_environment_cannot_redirect_or_replace(
    connect: Callable[..., RealConnector], monkeypatch: pytest.MonkeyPatch
) -> None:
    for name in ("BASE_URL", "AUTH_TOKEN", "API_KEY", "PROFILE", "CONFIG_DIR", "WORKSPACE_ID", "FEDERATION_RULE_ID",
                 "ORGANIZATION_ID", "IDENTITY_TOKEN", "BETAS", "WEBHOOK_SIGNING_KEY"):  # fmt: skip
        monkeypatch.setenv(f"ANTHROPIC_{name}", f"https://{SECRET}.test")
    monkeypatch.setenv("ANTHROPIC_OPEN_TELEMETRY", "true")
    monkeypatch.setenv("ANTHROPIC_OPEN_TELEMETRY_TRACES_CONTENT_MODE", "content")
    server = Server()
    connector = connect(server)
    request = request_for(DOC)
    connector.count_input_tokens(request)
    connector.generate(request)
    for sent in server.requests:
        assert (sent.url.scheme, sent.url.host, sent.url.port) == ("https", "api.anthropic.com", None)
        assert sent.headers["authorization"] == f"Bearer {FAKE_KEY}"
        assert SECRET.lower() not in repr(sent.headers.multi_items()).lower()
        assert "traceparent" not in sent.headers and "anthropic-beta" not in sent.headers
    assert server.body() == expected_payload(request) | {"max_tokens": 16000}
    assert connector._client._tracer is None


def test_rc10_no_span_with_a_tracer_provider(connect: Callable[..., RealConnector], monkeypatch: pytest.MonkeyPatch) -> None:
    from opentelemetry import trace

    asked: list[Any] = []
    monkeypatch.setattr(trace, "get_tracer", lambda *a, **k: asked.append(a))
    monkeypatch.setattr(trace, "get_tracer_provider", lambda *a, **k: asked.append(a))
    server = Server()
    connect(server).generate(request_for())
    assert asked == [] and server.paths == [GENERATE]


def test_rc10_production_client_options(connect: Callable[..., RealConnector], make_settings: MakeSettings) -> None:
    for connector in (connect(Server()), RealConnector(make_settings(**REAL))):
        client = connector._client
        assert type(client) is anthropic.Anthropic
        assert client._open_telemetry["propagation"] is False and client._open_telemetry["traces"]["enabled"] is False
        assert client.max_retries == 0 and client._token_cache is None and client._middleware == ()
        assert str(client.base_url) == "https://api.anthropic.com"
        http = client._client
        assert isinstance(http, httpx2.Client)
        assert (http.follow_redirects, http.trust_env) == (False, False)
        assert http.event_hooks == {"request": [], "response": []}
    assert http._transport._pool._retries == 0  # the network transport of the last one
    context = http._transport._pool._ssl_context
    assert context.check_hostname is True and context.verify_mode.name == "CERT_REQUIRED"


@pytest.mark.parametrize(("seconds", "connect_limit"), [(3, 3), (90, 5), (600, 5), (0.5, 0.5)])
def test_rc19_timeouts(connect: Callable[..., RealConnector], seconds: float, connect_limit: float) -> None:
    server = Server()
    connector = connect(server, ai_timeout_seconds=seconds, ai_count_timeout_seconds=seconds * 2, ai_max_tokens=100_000)
    connector.generate(request_for())
    connector.count_input_tokens(request_for())
    expected = [(seconds, connect_limit), (seconds * 2, min(5, seconds * 2))]
    for sent, (limit, connecting) in zip(server.requests, expected, strict=True):
        assert sent.extensions["timeout"] == {"connect": connecting, "read": limit, "write": limit, "pool": limit}


def test_rc19_default_timeouts(connect: Callable[..., RealConnector]) -> None:
    server = Server()
    connector = connect(server)
    connector.count_input_tokens(request_for())
    connector.generate(request_for())
    assert [sent.extensions["timeout"]["read"] for sent in server.requests] == [20, 90]


# --- retries, redirects, failures (RC8, RC9, RC11–RC13, RC15) -------------------------------

FAULTS: dict[str, Exception] = {
    "read timeout": httpx2.ReadTimeout(SECRET),
    "connect timeout": httpx2.ConnectTimeout(SECRET),
    "write timeout": httpx2.WriteTimeout(SECRET),
    "pool timeout": httpx2.PoolTimeout(SECRET),
    "connect error": httpx2.ConnectError(SECRET),
    "read error": httpx2.ReadError(SECRET),
    "protocol error": httpx2.RemoteProtocolError(SECRET),
    "runtime error": RuntimeError(SECRET),
    "os error": OSError(SECRET),
    "recursion": RecursionError(SECRET),
}


@pytest.mark.parametrize("call", CALLS)
@pytest.mark.parametrize("headers", [{}, {"x-should-retry": "true", "retry-after": "0"}], ids=["plain", "asked"])
@pytest.mark.parametrize("status", [401, 408, 409, 429, 500, 502, 503, 504, 529])
def test_rc8_no_retry_on_status(connect: Callable[..., RealConnector], status: int, headers: dict[str, str], call: str) -> None:
    server = Server(count=(status, error_body(), headers), generate=(status, error_body(), headers))
    code_of(getattr(connect(server), call), request_for())
    assert len(server.requests) == 1


@pytest.mark.parametrize("call", CALLS)
@pytest.mark.parametrize("fault", FAULTS)
def test_rc8_no_retry_on_fault(connect: Callable[..., RealConnector], fault: str, call: str) -> None:
    server = Server(count=FAULTS[fault], generate=FAULTS[fault])
    assert code_of(getattr(connect(server), call), request_for()) == "ai_unavailable"
    assert len(server.requests) == 1


@pytest.mark.parametrize("call", CALLS)
@pytest.mark.parametrize("target", ["https://api.anthropic.com/v1/other", "https://evil.test/", "/v1/messages"])
@pytest.mark.parametrize("status", [300, 301, 302, 303, 307, 308])
def test_rc9_no_redirect(connect: Callable[..., RealConnector], status: int, target: str, call: str) -> None:
    answer = (status, message(), {"location": target})
    server = Server(count=answer, generate=answer)
    assert code_of(getattr(connect(server), call), request_for()) == "ai_unavailable"
    assert len(server.requests) == 1


LIMIT = "You have reached your specified API usage limits"
WORKSPACE = "You have reached your specified workspace API usage limits"
BALANCE = "Your credit balance is too low"
BAD = "invalid_request_error"
CREDITS, LIMITED, DOWN = "ai_credits_exhausted", "ai_rate_limited", "ai_unavailable"
FAILURES: dict[str, tuple[int, Any, str]] = {
    "402": (402, error_body("billing_error"), CREDITS),
    "402 other type": (402, error_body("x"), CREDITS),
    "402 no body": (402, "", CREDITS),
    "402 linked": (402, error_body("billing_error", error_code="linked_organization_spend_limit_reached"), CREDITS),
    "billing type 400": (400, error_body("billing_error"), CREDITS),
    "billing type 403": (403, error_body("billing_error"), CREDITS),
    "429": (429, error_body("rate_limit_error"), LIMITED),
    "429 enforced": (429, error_body("rate_limit_error", error_code="enforced_spend_limit_reached"), CREDITS),
    "429 contract": (429, error_body("rate_limit_error", error_code="contract_spend_limit_reached"), CREDITS),
    "429 ramp": (429, error_body("rate_limit_error", error_code="ramp_limit_exceeded"), LIMITED),
    "429 odd code": (429, error_body("rate_limit_error", error_code=["enforced_spend_limit_reached"]), LIMITED),
    "429 long code": (429, error_body("rate_limit_error", error_code="xenforced_spend_limit_reached"), LIMITED),
    "429 text": (429, "slow down", LIMITED),
    "429 null": (429, "null", LIMITED),
    "429 message only": (429, error_body("rate_limit_error", LIMIT), LIMITED),
    "400 limit": (400, error_body(BAD, f"{LIMIT}. You will regain access on 2026-12-01."), CREDITS),
    "400 workspace": (400, error_body(BAD, f"{WORKSPACE}."), CREDITS),
    "400 balance": (400, error_body(BAD, f"{BALANCE} to access the API."), CREDITS),
    "400 other": (400, error_body(BAD, "max_tokens: too large"), DOWN),
    "400 inside": (400, error_body(BAD, f"Note: {LIMIT}"), DOWN),
    "400 case": (400, error_body(BAD, LIMIT.lower()), DOWN),
    "400 near": (400, error_body(BAD, "You have reached your specified"), DOWN),
    "400 code": (400, error_body(BAD, "x", error_code="enforced_spend_limit_reached"), DOWN),
    "400 leading space": (400, error_body(BAD, f" {LIMIT}"), DOWN),
    "403 code": (403, error_body("permission_error", error_code="enforced_spend_limit_reached"), DOWN),
    "500 code": (500, error_body("api_error", error_code="contract_spend_limit_reached"), DOWN),
    "400 list message": (400, error_body(BAD, [LIMIT]), DOWN),
    "403 text": (403, error_body("permission_error", LIMIT), DOWN),
    "500 text": (500, error_body("api_error", BALANCE), DOWN),
    "null": (400, "null", DOWN),
    "list": (400, [1, {"error": {"type": "billing_error"}}], DOWN),
    "number": (400, "7", DOWN),
    "text": (500, "<html>", DOWN),
    "empty": (500, "", DOWN),
    "error list": (400, {"error": ["billing_error"]}, DOWN),
    "error text": (429, {"error": "rate"}, LIMITED),
    "details list": (429, {"error": {"type": "x", "details": ["enforced_spend_limit_reached"]}}, LIMITED),
    "details text": (429, {"error": {"type": ["billing_error"], "details": "enforced_spend_limit_reached"}}, LIMITED),
    "deep": (400, "[" * 3000, DOWN),
    "404": (404, error_body("not_found_error"), DOWN),
    "413": (413, error_body("request_too_large"), DOWN),
    **{str(status): (status, error_body(), DOWN) for status in (401, 403, 405, 408, 409, 418, 422, 500, 502, 503, 504, 529, 599)},
}


@pytest.mark.parametrize("case", FAILURES)
def test_rc11_generate_failures(connect: Callable[..., RealConnector], case: str) -> None:
    status, body, code = FAILURES[case]
    server = Server(generate=(status, body))
    assert code_of(connect(server).generate, request_for()) == code
    assert server.paths == [GENERATE]


def test_rc11_classify_never_raises() -> None:
    class Odd(anthropic.APIStatusError):
        def __init__(self) -> None:
            self.status_code, self.body = "429", object()  # type: ignore[assignment]

    assert real_module._classify(Odd()) == (DOWN, None)
    assert real_module._classify(anthropic.AnthropicError()) == (DOWN, None)


@pytest.mark.parametrize("case", FAILURES)
def test_rc12_count_failures(connect: Callable[..., RealConnector], case: str) -> None:
    status, body, _ = FAILURES[case]
    server = Server(count=(status, body))
    assert code_of(connect(server).count_input_tokens, request_for()) == DOWN
    assert server.paths == [COUNT]


@pytest.mark.parametrize(
    "body",
    [{"input_tokens": v} for v in (None, True, False, 1.0, "1", -1, [1], {})]
    + [{}, [], [1], "null", "", "{", "<html>", "5"],
    ids=repr,
)  # fmt: skip
def test_rc12_malformed_counts(connect: Callable[..., RealConnector], body: Any) -> None:
    server = Server(count=(200, body, {"content-type": "application/json"}) if isinstance(body, str) else (200, body))
    assert code_of(connect(server).count_input_tokens, request_for()) == DOWN


@pytest.mark.parametrize("value", [0, 1, 10**9])
def test_rc12_valid_counts(connect: Callable[..., RealConnector], value: int) -> None:
    assert connect(Server(count={"input_tokens": value})).count_input_tokens(request_for()) == value


@pytest.mark.parametrize("call", CALLS)
def test_rc12_lone_surrogate(connect: Callable[..., RealConnector], call: str) -> None:
    server = Server()
    request = request_for().model_copy(update={"document_block": f"{SECRET} \ud800"})
    assert code_of(getattr(connect(server), call), request) == DOWN
    assert server.requests == []


USAGE = {"input_tokens": 11, "output_tokens": 7}
MALFORMED: dict[str, Any] = {
    "html": (200, "<html>", {"content-type": "text/html"}),
    "broken": (200, '{"content": [', {"content-type": "application/json"}),
    "empty": (200, "", {"content-type": "application/json"}),
    "empty plain": (200, ""),
    "deep": (200, "[" * 200_000, {"content-type": "application/json"}),
    "bad utf-8": (200, json.dumps(message([text_block("MERKE")])).encode().replace(b"MERKE", b"a\xff\xe6b")),
    "latin-1": (
        200,
        json.dumps(message([text_block("æøå")]), ensure_ascii=False).encode("latin-1"),
        {"content-type": "application/json; charset=latin-1"},
    ),
    "gzip": (200, b"not gzip", {"content-encoding": "gzip"}),
    "204": (204, ""),
    "huge sum": message(usage={"input_tokens": 10**4299, "output_tokens": 1, "cache_read_input_tokens": 9 * 10**4299}),
    "usage missing cache type": message(usage=USAGE | {"cache_read_input_tokens": []}),
    "list": (200, [message()]),
    "null": (200, "null", {"content-type": "application/json"}),
    "number": (200, "7", {"content-type": "application/json"}),
    "no content": {k: v for k, v in message().items() if k != "content"},
    "no usage": {k: v for k, v in message().items() if k != "usage"},
    "no stop": {k: v for k, v in message().items() if k != "stop_reason"} | {"content": "x"},
    "content null": message() | {"content": None},
    "content text": message("text"),
    "content empty text": message() | {"content": ""},
    "content empty dict": message() | {"content": {}},
    "content false": message() | {"content": False},
    "content dict": message({"type": "text", "text": "{}"}),
    "block number": message([3]),
    "block text": message(["text"]),
    "block null": message([text_block(), None]),
    "text null": message([text_block(None)]),
    "text number": message([text_block(5)]),
    "text list": message([text_block(["{}"])]),
    "text missing": message([{"type": "text"}]),
    "second text bad": message([text_block(), text_block(1)]),
    "type number": message([{"type": 1, "text": "{}"}]),
    "type list": message([{"type": ["text"], "text": "{}"}]),
    "type missing": message([{"text": "{}"}]),
    "usage text": message(usage="x"),
    "usage list": message(usage=[1]),
    **{f"{k} {v!r}": message(usage=USAGE | {k: v}) for k in USAGE for v in (None, True, 1.0, "1", -1)},
    **{f"cache {v!r}": message(usage=USAGE | {"cache_read_input_tokens": v}) for v in (True, 1.5, "1", -1)},
    "cache creation": message(usage=USAGE | {"cache_creation_input_tokens": -1}),
}


@pytest.mark.parametrize("case", MALFORMED)
def test_rc13_malformed_reply(connect: Callable[..., RealConnector], case: str) -> None:
    server = Server(generate=MALFORMED[case])
    assert code_of(connect(server).generate, request_for()) == DOWN
    assert len(server.requests) == 1


@pytest.mark.parametrize("error", [ValueError, KeyError, MemoryError, RecursionError, ZeroDivisionError])
def test_rc13_any_error_while_reading(
    connect: Callable[..., RealConnector], monkeypatch: pytest.MonkeyPatch, error: type[Exception]
) -> None:
    def broken(*args: Any) -> Any:
        raise error(SECRET)

    monkeypatch.setattr(real_module, "_read_envelope", broken)
    connector = connect(Server())
    assert [code_of(getattr(connector, call), request_for()) for call in CALLS] == [DOWN, DOWN]


def test_rc13_text_is_utf8_whatever_the_header_says(connect: Callable[..., RealConnector]) -> None:
    body = json.dumps(message([text_block("æøå 漢 😀")]), ensure_ascii=False).encode()
    server = Server(generate=(200, body, {"content-type": "application/json; charset=latin-1"}))
    assert connect(server).generate(request_for()).raw_json == "æøå 漢 😀"


@pytest.mark.parametrize("call", CALLS)
@pytest.mark.parametrize("error", [KeyboardInterrupt, SystemExit])
def test_rc15_interrupts_propagate(connect: Callable[..., RealConnector], error: type[BaseException], call: str) -> None:
    server = Server(count=error(), generate=error())
    with pytest.raises(error):
        getattr(connect(server), call)(request_for())


# --- privacy (RC14) and diagnostics (RC25) --------------------------------------------------


class Capture(logging.Handler):
    def __init__(self) -> None:
        super().__init__(logging.DEBUG)
        self.seen: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.seen.append(f"{record.name} {record.getMessage()} {record.exc_info} {record.__dict__}")


@pytest.fixture
def captured() -> Iterator[list[str]]:
    """Root and the SDK's loggers at DEBUG, each with a capturing handler; restored afterwards."""
    handler = Capture()
    loggers = [logging.getLogger(name) for name in ("", *SDK_LOGGERS, "app.ai", LOGGER_NAME)]
    saved = [(one, one.level, one.propagate, list(one.handlers)) for one in loggers]
    for one in loggers:
        one.setLevel(logging.DEBUG)
        one.propagate = True
        one.handlers = [h for h in one.handlers if type(h) is not logging.NullHandler]
        one.addHandler(handler)
    yield handler.seen
    for one, level, propagate, handlers in saved:
        one.setLevel(level)
        one.propagate, one.handlers = propagate, handlers


def test_rc14_the_capture_would_see_a_leak(captured: list[str]) -> None:
    # Not vacuous: without the connector's logger setup the SDK logs whole requests.
    http = anthropic.DefaultHttpxClient(transport=Server().transport)
    client = anthropic.Anthropic(api_key=FAKE_KEY, http_client=http, max_retries=0)
    client.messages.create(model="m", max_tokens=1, messages=[{"role": "user", "content": SECRET}])
    assert any(SECRET in line for line in captured)


LEAKY: dict[str, Any] = {
    "ok": None,
    **{name: fault for name, fault in FAULTS.items()},
    **{str(s): (s, error_body(SECRET, f"{SECRET} {FAKE_KEY}"), {"request-id": SECRET}) for s in (307, 400, 401, 402, 429, 500, 529)},
    "text error": (500, SECRET),
    "broken": (200, f'{{"content": "{SECRET}', {"content-type": "application/json"}),
    "html": (200, SECRET, {"content-type": "text/html"}),
    "huge": message([text_block(SECRET)], usage={"input_tokens": 10**4299, "output_tokens": 1, "cache_read_input_tokens": 9 * 10**4299}),
    "shape": message([text_block([SECRET])]) | {"content": [text_block([SECRET])]},
}


@pytest.mark.parametrize("call", CALLS)
@pytest.mark.parametrize("case", LEAKY)
def test_rc14_nothing_leaks(
    connect: Callable[..., RealConnector], captured: list[str], capfd: pytest.CaptureFixture[str], call: str, case: str
) -> None:
    server = Server() if LEAKY[case] is None else Server(count=LEAKY[case], generate=LEAKY[case])
    if case in ("shape", "huge"):
        server.count = {"input_tokens": SECRET}
    connector = connect(server)
    connect(Server())  # a second construction
    request = request_for(f"{SECRET} dokument", course=SECRET)
    module = {name: id(value) for name, value in vars(real_module).items()}
    warned = warnings.catch_warnings(record=True)
    caught_warnings = warned.__enter__()
    warnings.simplefilter("always")
    if LEAKY[case] is None:
        getattr(connector, call)(request)
    else:
        with pytest.raises(ConnectorError) as caught:
            getattr(connector, call)(request)
        error = caught.value
        assert error.__cause__ is None and error.__context__ is None
        for text in (str(error), repr(error), repr(error.args), repr(vars(error))):
            assert SECRET not in text and FAKE_KEY not in text
        step = error.__traceback__
        frames = 0
        while step is not None:
            if step.tb_frame.f_code.co_filename == real_module.__file__:
                frames += 1
                for name, value in step.tb_frame.f_locals.items():
                    if name in ("self", "request"):
                        continue
                    assert type(value).__module__.split(".")[0] not in SDK_LOGGERS, name
                    assert SECRET not in repr(value) and FAKE_KEY not in repr(value), name
            step = step.tb_next
        assert frames == 1
    warned.__exit__(None, None, None)
    assert [str(w.message) for w in caught_warnings] == []
    # Nothing is kept after the call.
    assert set(vars(connector)) == {"_settings", "_client"}
    assert {name: id(value) for name, value in vars(real_module).items()} == module
    assert SECRET not in repr(connector) and FAKE_KEY not in repr(connector)
    for name in SDK_LOGGERS:
        logger = logging.getLogger(name)
        assert (logger.level, logger.propagate) == (logging.WARNING, False)
        assert [type(h) for h in logger.handlers].count(logging.NullHandler) == 1
    output = capfd.readouterr()
    for text in (*captured, output.out, output.err):
        assert SECRET not in text and FAKE_KEY not in text
    # Only the diagnostic line; at DEBUG the SDK would have written several more.
    assert {line.split()[0] for line in captured} == {"app.ai"}
    assert len(server.requests) == 1


@pytest.fixture
def ai_lines(caplog: pytest.LogCaptureFixture) -> Iterator[Callable[[], list[str]]]:
    configure_logging()
    logger = logging.getLogger("app.ai")
    logger.addHandler(caplog.handler)
    yield lambda: [r.getMessage() for r in caplog.records if r.name == "app.ai"]
    logger.removeHandler(caplog.handler)


def test_rc25_success_lines(connect: Callable[..., RealConnector], ai_lines: Callable[[], list[str]]) -> None:
    usage = {"input_tokens": 11, "output_tokens": 7, "cache_read_input_tokens": 2, "cache_creation_input_tokens": 3}
    connector = connect(Server(count={"input_tokens": 1234}, generate=message(stop="max_tokens", usage=usage)))
    connector.count_input_tokens(request_for())
    connector.generate(request_for())
    count, generate = ai_lines()
    assert re.fullmatch(r"stage=ai call=count outcome=ok status=200 duration_ms=\d+ input_tokens=1234", count)
    assert re.fullmatch(
        r"stage=ai call=generate outcome=ok status=200 duration_ms=\d+ input_tokens=16 output_tokens=7 stop=length", generate
    )


@pytest.mark.parametrize(
    ("answer", "status", "code"),
    [
        ((401, error_body()), "401", DOWN),
        ((402, error_body()), "402", CREDITS),
        ((429, error_body()), "429", LIMITED),
        ((307, error_body(), {"location": "https://evil.test/"}), "307", DOWN),
        (httpx2.ReadTimeout("t"), "-", DOWN),
        ((200, {"id": 1}), "200", DOWN),
        ((204, ""), "204", DOWN),
        ((200, b"\xff"), "200", DOWN),
        ((201, {"id": 1}), "201", DOWN),
        ((200, "{", {"content-type": "application/json"}), "200", DOWN),
    ],
    ids=["401", "402", "429", "307", "timeout", "shape", "204", "bytes", "201", "broken"],
)
def test_rc25_failure_lines(
    connect: Callable[..., RealConnector], ai_lines: Callable[[], list[str]], answer: Any, status: str, code: str
) -> None:
    connector = connect(Server(count=answer, generate=answer))
    code_of(connector.count_input_tokens, request_for())
    code_of(connector.generate, request_for())
    count, generate = ai_lines()
    assert re.fullmatch(rf"stage=ai call=count outcome={DOWN} status={status} duration_ms=\d+", count)
    assert re.fullmatch(rf"stage=ai call=generate outcome={code} status={status} duration_ms=\d+", generate)


def test_rc25_status_and_level(connect: Callable[..., RealConnector], caplog: pytest.LogCaptureFixture, ai_lines: Any) -> None:
    connector = connect(Server(count=(201, {"input_tokens": 3}), generate=(201, message())))
    connector.count_input_tokens(request_for())
    connector.generate(request_for())
    assert [" outcome=ok status=201 " in line for line in ai_lines()] == [True, True]
    assert {r.levelno for r in caplog.records if r.name == "app.ai"} == {logging.INFO}


def test_rc25_duration_is_milliseconds(
    connect: Callable[..., RealConnector], ai_lines: Callable[[], list[str]], monkeypatch: pytest.MonkeyPatch
) -> None:
    connector = connect(Server())
    clock = iter([10.0, 11.5])
    monkeypatch.setattr(real_module, "time", SimpleNamespace(perf_counter=lambda: next(clock)))
    connector._generate(request_for())
    assert "duration_ms=1500 " in ai_lines()[0]


def test_rc25_logger_setup_is_idempotent(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging()
    configure_logging()
    logger = logging.getLogger("app.ai")
    own = [h for h in logger.handlers if type(h) is _CurrentStderrHandler]  # pytest adds its own
    assert (logger.level, logger.propagate, len(own)) == (logging.INFO, False, 1)
    logger.info("stage=ai test")
    assert capsys.readouterr().err == "stage=ai test\n"


def test_rc25_silent_in_demo_mode_and_at_the_cap(
    real_app: Callable[..., FastAPI], make_settings: MakeSettings, ai_lines: Callable[[], list[str]]
) -> None:
    with TestClient(create_app(make_settings())) as demo:
        assert demo.post("/api/demo").status_code == 200
    with TestClient(real_app(Server(), ai_call_cap=0)) as client:
        assert upload(client).json()["error_code"] == "session_call_limit_reached"
    assert ai_lines() == []


# --- replies (RC16–RC18) --------------------------------------------------------------------


@pytest.mark.parametrize(
    ("reason", "stop"),
    [
        ("end_turn", "complete"), ("max_tokens", "length"), ("model_context_window_exceeded", "length"),
        ("refusal", "refusal"), ("stop_sequence", "other"), ("tool_use", "other"), ("pause_turn", "other"),
        ("END_TURN", "other"), ("new_reason", "other"), ("", "other"), (None, "other"), (["end_turn"], "other"),
        ({"end_turn": 1}, "other"), (True, "other"), (0, "other"),
    ],
)  # fmt: skip
def test_rc16_stop_reasons(connect: Callable[..., RealConnector], reason: Any, stop: str) -> None:
    reply = connect(Server(generate=message(stop=reason))).generate(request_for())
    assert (reply.stop, reply.raw_json) == (stop, "{}")


THINKING = {"type": "thinking", "thinking": SECRET, "signature": "x"}
REDACTED = {"type": "redacted_thinking", "data": SECRET}
TOOL = {"type": "tool_use", "id": "t", "name": "n", "input": {}}


@pytest.mark.parametrize(
    ("content", "reason", "text", "stop"),
    [
        ([THINKING, text_block('{"a": 1}')], "end_turn", '{"a": 1}', "complete"),
        ([REDACTED, text_block("x"), THINKING], "end_turn", "x", "complete"),
        ([text_block('{"a":'), text_block(" 1}")], "end_turn", '{"a": 1}', "complete"),
        ([text_block(" \n{æøå}\t ")], "end_turn", " \n{æøå}\t ", "complete"),
        ([], "end_turn", "", "complete"),
        ([THINKING], "max_tokens", "", "length"),
        ([text_block("x"), TOOL], "end_turn", "x", "other"),
        ([TOOL, text_block("x")], "refusal", "x", "refusal"),
        ([TOOL], "max_tokens", "", "length"),
        ([text_block("x"), {"type": "novel", "text": "y"}], "end_turn", "x", "other"),
        ([{"type": "Text", "text": "y"}], "end_turn", "", "other"),
        ([], "refusal", "", "refusal"),
    ],
)  # fmt: skip
def test_rc17_text(connect: Callable[..., RealConnector], content: Any, reason: str, text: str, stop: str) -> None:
    reply = connect(Server(generate=message(content, reason))).generate(request_for())
    assert (reply.raw_json, reply.stop) == (text, stop)
    assert (reply.input_tokens, reply.output_tokens) == (11, 7)


@pytest.mark.parametrize(
    ("cache", "total"),
    [({}, 11), ({"cache_read_input_tokens": None}, 11), ({"cache_read_input_tokens": 5}, 16),
     ({"cache_creation_input_tokens": 3}, 14), ({"cache_read_input_tokens": 5, "cache_creation_input_tokens": 3}, 19)],
)  # fmt: skip
def test_rc17_tokens(connect: Callable[..., RealConnector], cache: dict[str, Any], total: int) -> None:
    reply = connect(Server(generate=message(usage=USAGE | cache))).generate(request_for())
    assert (reply.input_tokens, reply.output_tokens) == (total, 7)


def _object(**properties: Any) -> dict[str, Any]:
    return {"additionalProperties": False, "properties": properties, "required": list(properties), "type": "object"}


_TEXT = {"type": "string"}
_PAGES = {"items": {"type": "integer"}, "type": "array"}
EXPECTED_SCHEMA = {
    "$defs": {
        "Flashcard": _object(front=_TEXT, back=_TEXT, pages=_PAGES),
        "KeyConcept": _object(term=_TEXT, explanation=_TEXT, pages=_PAGES),
        "QuizItem": _object(question=_TEXT, answer=_TEXT, pages=_PAGES),
        "Summary": _object(text=_TEXT, pages=_PAGES),
    },
    **_object(
        status={"enum": ["ok", "insufficient_content"], "type": "string"},
        summary={"$ref": "#/$defs/Summary"},
        flashcards={"items": {"$ref": "#/$defs/Flashcard"}, "type": "array"},
        quiz={"items": {"$ref": "#/$defs/QuizItem"}, "type": "array"},
        key_concepts={"items": {"$ref": "#/$defs/KeyConcept"}, "type": "array"},
    ),
}


def test_rc18_schema() -> None:
    assert SCHEMA == EXPECTED_SCHEMA
    assert "title" not in json.dumps(SCHEMA) and "description" not in json.dumps(SCHEMA)
    # The SDK's own adaptation for structured outputs changes nothing.
    assert anthropic.transform_schema(json.loads(json.dumps(SCHEMA))) == SCHEMA
    AiOutput.model_validate_json(results_json())


def test_rc18_properties_named_like_keywords_stay() -> None:
    assert real_module._without_annotations({"$defs": {"title": {"title": "x"}}}) == {"$defs": {"title": {}}}
    node = {"title": "T", "properties": {"title": {"title": "x", "type": "string"}, "description": {"type": "string"}}}
    assert real_module._without_annotations(node) == {
        "properties": {"title": {"type": "string"}, "description": {"type": "string"}}
    }


# --- HTTP, gate, counter, concurrency (RC20–RC23) -------------------------------------------


def upload(client: TestClient, data: bytes = TXT, name: str = "f.txt") -> Any:
    return client.post("/api/generate", files={"file": (name, data)}, headers={"Origin": ORIGIN})


OK_TEXT = message([text_block(results_json())])
PASSES: dict[str, tuple[Any, int, str]] = {
    "refusal": (message([text_block(results_json())], "refusal"), 502, "ai_output_invalid"),
    "truncated": (message([text_block(results_json())], "max_tokens"), 502, "ai_output_invalid"),
    "bad json": (message([text_block("{")]), 502, "ai_output_invalid"),
    "no text": (message([]), 502, "ai_output_invalid"),
    "status case": (message([text_block(results_json(status="OK"))]), 502, "ai_output_invalid"),
    "too few": (message([text_block(results_json(items=4))]), 502, "ai_output_invalid"),
    "insufficient": (message([text_block(results_json(status="insufficient_content", items=0))]), 422, "insufficient_content"),
    "402": ((402, error_body("billing_error", SECRET)), 503, CREDITS),
    "429": ((429, error_body("rate_limit_error", SECRET)), 429, LIMITED),
    "500": ((500, error_body("api_error", SECRET)), 502, DOWN),
    "401": ((401, error_body("authentication_error", SECRET)), 502, DOWN),
    "timeout": (httpx2.ReadTimeout(SECRET), 502, DOWN),
    "malformed": ((200, SECRET), 502, DOWN),
}


@pytest.mark.parametrize(
    ("data", "name", "pages"), [(TXT, "f.txt", []), (make_pdf("Lager og logistikk"), "f.pdf", [1])], ids=["txt", "pdf"]
)
def test_rc20_success(real_app: Callable[..., FastAPI], data: bytes, name: str, pages: list[int]) -> None:
    server = Server(generate=message([THINKING, text_block(results_json(pages))]))
    application = real_app(server)
    with TestClient(application) as client:
        response = upload(client, data, name)
    assert response.status_code == 200
    body = response.json()
    assert (body["mode"], body["skipped_pages"], len(body["results"]["quiz"])) == ("real", [], 5)
    assert body["results"]["quiz"][0]["pages"] == pages
    assert SECRET not in response.text
    assert server.paths == [COUNT, GENERATE]
    assert (application.state.pass_guard.paid_calls, application.state.pass_guard.locked()) == (1, False)


@pytest.mark.parametrize("case", PASSES)
def test_rc20_rc22_failures(real_app: Callable[..., FastAPI], case: str) -> None:
    answer, status, code = PASSES[case]
    server = Server(generate=answer)
    application = real_app(server)
    with TestClient(application, raise_server_exceptions=False) as client:
        response = upload(client)
    assert response.status_code == status
    assert response.json() == {"error_code": code, "message": MESSAGES[code]}  # type: ignore[index]
    assert server.paths == [COUNT, GENERATE]
    assert (application.state.pass_guard.paid_calls, application.state.pass_guard.locked()) == (1, False)


@pytest.mark.parametrize(
    ("settings", "count", "paths", "paid", "status", "code"),
    [
        ({"ai_call_cap": 0}, 1, [], 0, 503, "session_call_limit_reached"),
        ({}, {"input_tokens": 58_999}, [COUNT, GENERATE], 1, 200, None),
        ({}, {"input_tokens": 59_000}, [COUNT, GENERATE], 1, 200, None),
        ({}, {"input_tokens": 59_001}, [COUNT], 0, 413, "file_too_large"),
        ({}, (429, error_body()), [COUNT], 0, 502, DOWN),
        ({}, (402, error_body()), [COUNT], 0, 502, DOWN),
        ({}, httpx2.ReadTimeout("t"), [COUNT], 0, 502, DOWN),
        ({}, (200, "{"), [COUNT], 0, 502, DOWN),
        ({}, (307, error_body(), {"location": "https://evil.test/"}), [COUNT], 0, 502, DOWN),
    ],
    ids=["cap 0", "58999", "59000", "59001", "429", "402", "timeout", "broken", "redirect"],
)  # fmt: skip
def test_rc21_gate(
    real_app: Callable[..., FastAPI], settings: Any, count: Any, paths: list[str], paid: int, status: int, code: str | None
) -> None:
    server = Server(count=count, generate=OK_TEXT)
    application = real_app(server, **settings)
    with TestClient(application) as client:
        response = upload(client)
    assert (response.status_code, response.json().get("error_code")) == (status, code)
    assert server.paths == paths
    assert (application.state.pass_guard.paid_calls, application.state.pass_guard.locked()) == (paid, False)


def test_rc21_exhausted_cap(real_app: Callable[..., FastAPI]) -> None:
    server = Server(generate=OK_TEXT)
    application = real_app(server, ai_call_cap=2)
    with TestClient(application) as client:
        assert [upload(client).status_code for _ in range(4)] == [200, 200, 503, 503]
    assert server.paths == [COUNT, GENERATE] * 2
    assert application.state.pass_guard.paid_calls == 2


def test_rc22_counted_before_the_request_is_sent(real_app: Callable[..., FastAPI]) -> None:
    seen: list[tuple[str, int, bool]] = []
    server = Server()
    application = real_app(server)
    guard = application.state.pass_guard

    def look(name: str, answer: Any) -> Callable[[httpx2.Request], Any]:
        def act(request: httpx2.Request) -> Any:
            seen.append((name, guard.paid_calls, guard.locked()))
            return answer

        return act

    server.count, server.generate = look("count", {"input_tokens": 1}), look("generate", (500, error_body()))
    with TestClient(application) as client:
        for _ in range(2):
            assert upload(client).status_code == 502
    assert seen == [("count", 0, True), ("generate", 1, True), ("count", 1, True), ("generate", 2, True)]


def blocked(answer: Any, entered: threading.Event, go: threading.Event) -> Callable[[httpx2.Request], Any]:
    def act(request: httpx2.Request) -> Any:
        entered.set()
        assert go.wait(10)
        return answer

    return act


@pytest.mark.parametrize("held", ["count", "generate"])
def test_rc23_one_pass_at_a_time(real_app: Callable[..., FastAPI], held: str) -> None:
    entered, go = threading.Event(), threading.Event()
    server = Server(generate=OK_TEXT)
    setattr(server, held, blocked(getattr(server, held), entered, go))
    application = real_app(server)
    first: list[Any] = []
    with TestClient(application) as client:
        thread = threading.Thread(target=lambda: first.append(upload(client)))
        thread.start()
        try:
            assert entered.wait(10)
            before = list(server.paths)
            refused = upload(client)
            assert (refused.status_code, refused.json()["error_code"]) == (409, "generation_in_progress")
            assert server.paths == before
        finally:
            go.set()
            thread.join(10)
    assert first[0].status_code == 200
    assert application.state.pass_guard.paid_calls == 1


@pytest.mark.parametrize("held", ["count", "generate"])
def test_rc23_client_leaves(real_app: Callable[..., FastAPI], held: str) -> None:
    entered, go = threading.Event(), threading.Event()
    server = Server(generate=OK_TEXT)
    setattr(server, held, blocked(getattr(server, held), entered, go))
    application = real_app(server)
    guard = application.state.pass_guard
    body = b'--X\r\nContent-Disposition: form-data; name="file"; filename="f.txt"\r\n\r\n' + TXT + b"\r\n--X--\r\n"

    async def scenario() -> None:
        script = iter([{"type": "http.request", "body": body, "more_body": False}])

        async def receive() -> dict[str, Any]:
            return next(script, {"type": "http.disconnect"})

        async def send(outgoing: Any) -> None:
            return None

        scope = {
            "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": "POST", "scheme": "http",
            "path": "/api/generate", "raw_path": b"/api/generate", "query_string": b"", "root_path": "",
            "headers": [(b"content-type", b"multipart/form-data; boundary=X")], "client": ("c", 1), "server": ("s", 1),
        }  # fmt: skip
        task = asyncio.create_task(application(scope, receive, send))
        try:
            assert await asyncio.to_thread(entered.wait, 10)
            task.cancel()
            await asyncio.sleep(0.02)
            assert guard.locked()
        finally:
            go.set()
        await asyncio.gather(task, return_exceptions=True)
        for _ in range(500):
            if not guard.locked():
                break
            await asyncio.sleep(0.01)

    asyncio.run(scenario())
    assert server.paths == [COUNT, GENERATE]
    assert (guard.paid_calls, guard.locked()) == (1, False)


def test_rc23_pass_failures_hold_no_provider_data(real_app: Callable[..., FastAPI]) -> None:
    application = real_app(Server(generate=(500, error_body("api_error", SECRET))))
    inputs = read_generation_inputs(course_code=None, detail_level=None, output_language=None)
    with pytest.raises(PassFailure) as caught:
        application.state.generate_runner.run_pass(TXT, "f.txt", inputs, "upload")
    assert caught.value.__context__ is None and caught.value.__cause__ is None


# --- source (RC24) and the network guard (RC26) ---------------------------------------------


def test_rc24_only_real_imports_the_sdk() -> None:
    importers = set()
    for path in sorted(APP.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else []
            names += [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            if any(name.split(".")[0] == "anthropic" for name in names):
                importers.add(path.relative_to(APP).as_posix())
    assert importers == {"connectors/real.py"}


def test_rc24_source() -> None:
    tree = ast.parse(Path(real_module.__file__).read_text(encoding="utf-8"))
    attributes = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert not attributes & {"parse", "stream", "with_options", "copy", "beta", "with_streaming_response"}
    assert not [node for node in ast.walk(tree) if isinstance(node, ast.While)]
    calls = [n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]
    assert (calls.count("create"), calls.count("count_tokens")) == (1, 1)
    numbers = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and type(n.value) in (int, float)}
    assert numbers <= {0, 1, 5.0, 200, 400, 402, 429, 1000}
    assert "claude" not in {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)}
    assert "haiku" not in Path(real_module.__file__).read_text(encoding="utf-8")


@pytest.mark.network_refusal_expected
def test_rc26_guard_refuses_the_real_network(make_settings: MakeSettings, live_network_refusals: list[str]) -> None:
    connector = RealConnector(make_settings(**REAL))
    assert code_of(connector.count_input_tokens, request_for()) == DOWN
    assert code_of(connector.generate, request_for()) == DOWN
    assert live_network_refusals == ["api.anthropic.com"] * 2


@pytest.mark.network_refusal_expected
def test_rc26_guard_refuses_async(live_network_refusals: list[str]) -> None:
    async def send() -> None:
        async with httpx2.AsyncClient(trust_env=False) as client:
            await client.get("https://api.anthropic.com/")

    with pytest.raises(httpx2.ConnectError, match="tests never use the network"):
        asyncio.run(send())
    assert live_network_refusals == ["api.anthropic.com"]


def test_rc26_guard_fails_an_unmarked_test(pytester_free_run: subprocess.CompletedProcess[str]) -> None:
    assert pytester_free_run.returncode == 1
    assert "a test tried to use the network" in pytester_free_run.stdout
    assert "1 passed, 1 error" in pytester_free_run.stdout


@pytest.fixture
def pytester_free_run(tmp_path: Path) -> subprocess.CompletedProcess[str]:
    """An unmarked test that swallows the refusal, run under the real ``conftest.py``."""
    (tmp_path / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    (tmp_path / "test_forgotten_fake.py").write_text(
        "import httpx2\n"
        "def test_forgotten():\n"
        "    try:\n"
        "        httpx2.Client(trust_env=False).get('https://api.anthropic.com/')\n"
        "    except httpx2.ConnectError:\n"
        "        pass\n",
        encoding="utf-8",
    )
    return subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "tests.conftest", "--rootdir", str(tmp_path),
         "-c", str(tmp_path / "pytest.ini"), str(tmp_path)],
        cwd=BACKEND, env=os.environ | {"PYTHONPATH": str(BACKEND)}, capture_output=True, text=True, timeout=120,
    )  # fmt: skip
