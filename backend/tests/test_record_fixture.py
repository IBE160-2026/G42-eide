"""Story 3.1: the fixture-recording script (spec T1-T40, T42; T41 is the full regression).

Fakes, the mock transport and temporary paths only: no key, no network, no paid call. The
real sample is only read; the real fixture, PROVENANCE.md, demo-response.json and
``backend/recordings/`` are checked unchanged around every test (T39). Markers stand in for
document text and AI output and are never printed.
"""

import ast
import fnmatch
import hashlib
import json
import logging
import os
import re
import stat
import subprocess
import sys
import urllib.request
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import httpx2
import pytest

import anthropic._utils._httpx as sdk_httpx
import app.connectors.real as real_module
from app import application
from app.application import build_real_runner, create_app
from app.config import MISSING_KEY_MESSAGE, Settings, SettingsRefused
from app.connectors.demo import DemoConnector
from app.connectors.real import RealConnector
from app.contracts.connector import ConnectorRequest
from app.pipeline.pass_guard import PassGuard
from app.pipeline.pass_runner import PassRunner
from app.pipeline.stage3_prompt import read_generation_inputs
from app.samples import DEMO_FIXTURE, DEMO_RESPONSE, SAMPLE_PDF, SAMPLES_DIR
from scripts import record_fixture as rf
from tests._fake_connectors import FakeConnector
from tests._fakes import FAKE_KEY

BACKEND = Path(__file__).resolve().parents[1]
REPO = BACKEND.parent
GENERATE, COUNT = "/v1/messages", "/v1/messages/count_tokens"
SAMPLE_BYTES = (SAMPLES_DIR / SAMPLE_PDF).read_bytes()
# Story 3.2 A5 and DS2: every variant and fake reply derives from the frozen test-data copy of
# the temporary Story 1.13 fixture (Git blob d96a20da), never from the live fixture.
TEST_DATA = BACKEND / "tests" / "data" / "story-1-13-temporary-demo-ai-output.json"
TEST_DATA_SHA256 = "cc18e9f290a3f2ef6d6df74cda0ca921c551e81b397af524f28c8779a4a5ce60"
FIXTURE_TEXT = TEST_DATA.read_bytes().replace(b"\r\n", b"\n").decode("utf-8")
NOW = datetime(2026, 12, 5, 12, 0, 0, tzinfo=UTC)
CANDIDATE = "candidate-20261205T120000Z.json"
METADATA = "candidate-20261205T120000Z.meta.json"
MARKER = "PRIVATMARKOR-7731-hemmelig"
SETTINGS_FIELDS = frozenset(Settings.model_fields)
MakeSettings = Callable[..., Settings]


# --- content variants ---------------------------------------------------------------------


def variant(change: Callable[[dict[str, Any]], None]) -> str:
    data = json.loads(FIXTURE_TEXT)
    change(data)
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def _changed(data: dict[str, Any]) -> None:
    data["flashcards"][0]["front"] += " (ny)"


def _key_order(data: dict[str, Any]) -> None:
    _changed(data)
    data["summary"] = {"pages": data["summary"]["pages"], "text": data["summary"]["text"]}


def _marker(data: dict[str, Any]) -> None:
    data["flashcards"][1]["back"] += f" {MARKER}"


CHANGED_RAW = variant(_changed)
KEY_ORDER_RAW = variant(_key_order)
MARKER_RAW = variant(_marker)


def six_items(data: dict[str, Any]) -> None:
    extra = dict(data["flashcards"][0])
    extra["front"] += " (ekstra)"
    data["flashcards"].append(extra)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# --- isolation (D14, T39) -----------------------------------------------------------------

REAL_FILES = (SAMPLES_DIR / DEMO_FIXTURE, SAMPLES_DIR / "PROVENANCE.md", SAMPLES_DIR / DEMO_RESPONSE)


def _recordings_state() -> Any:
    folder = rf.RECORDINGS_DIR
    return sorted(os.listdir(folder)) if folder.exists() else None


@pytest.fixture(autouse=True)
def _story31_isolation(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setattr(rf, "_RECORD_STARTED", False)
    before = [path.read_bytes() for path in REAL_FILES]
    recordings = _recordings_state()
    yield
    assert [path.read_bytes() for path in REAL_FILES] == before
    assert _recordings_state() == recordings


@pytest.fixture(autouse=True)
def _no_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in list(os.environ):
        if name.upper().endswith("_PROXY"):
            monkeypatch.delenv(name, raising=False)
    # The SDK binds getproxies at import (anthropic/_utils/_httpx.py), so patch that reference too
    # (R402-03); fail loudly if a future SDK no longer binds it there.
    assert sdk_httpx.getproxies is urllib.request.getproxies
    monkeypatch.setattr(urllib.request, "getproxies", urllib.request.getproxies_environment)
    monkeypatch.setattr(sdk_httpx, "getproxies", urllib.request.getproxies_environment)


@dataclass
class Paths:
    sample: Path
    fixture: Path
    recordings: Path


@pytest.fixture
def paths(tmp_path: Path) -> Paths:
    samples = tmp_path / "samples"
    samples.mkdir()
    (tmp_path / "backend").mkdir()
    sample = samples / SAMPLE_PDF
    sample.write_bytes(SAMPLE_BYTES)
    fixture = samples / DEMO_FIXTURE
    fixture.write_bytes(FIXTURE_TEXT.encode("utf-8"))
    return Paths(sample, fixture, tmp_path / "backend" / "recordings")


@pytest.fixture
def real_settings(make_settings: MakeSettings) -> Settings:
    return make_settings(ai_mode="real", anthropic_api_key=FAKE_KEY, ai_call_cap=1)


class Console:
    """Scripted answers (strings, exceptions or callables) and collected output."""

    def __init__(self, *answers: Any) -> None:
        self.answers = list(answers)
        self.lines: list[str] = []

    def ask(self, prompt: str) -> str:
        answer = self.answers.pop(0)
        if isinstance(answer, BaseException):
            raise answer
        return answer() if callable(answer) else answer

    def say(self, line: str) -> None:
        self.lines.append(line)

    @property
    def text(self) -> str:
        return "\n".join(self.lines)


def boom(*args: Any, **kwargs: Any) -> Any:
    raise AssertionError("must not be called")


class _InjectedInterrupt(KeyboardInterrupt):
    """The Ctrl+C a test injects; a real Ctrl+C (a plain KeyboardInterrupt) still stops pytest."""


def _no_escape(command: Callable[[], int]) -> int:
    """Run a command; an injected Ctrl+C escaping it fails the test (M7) instead of ending the session.

    Only the injected sentinel is caught: other exceptions, ``SystemExit`` and a real Ctrl+C pass.
    """
    try:
        return command()
    except _InjectedInterrupt:
        pass
    pytest.fail("the injected KeyboardInterrupt escaped the command: no handler or top-level fallback (D12)", pytrace=False)


def fake_builder(connector: Any, seen: list[Any] | None = None) -> Callable[..., PassRunner]:
    def build(settings: Settings, guard: PassGuard, wrap: Callable[[Any], Any]) -> PassRunner:
        if seen is not None:
            seen.append((settings, guard))
        return PassRunner(connector=wrap(connector), settings=settings, guard=guard)

    return build


def do_record(paths: Paths, console: Console, **overrides: Any) -> int:
    options: dict[str, Any] = {
        "environ": {},
        "interactive": lambda: True,
        "ask": console.ask,
        "say": console.say,
        "clock": lambda: NOW,
        "sample_path": paths.sample,
        "recordings_dir": paths.recordings,
    }
    options.update(overrides)
    return _no_escape(lambda: rf.record(**options))


def do_promote(paths: Paths, console: Console, candidate: Path | str, **overrides: Any) -> int:
    options: dict[str, Any] = {
        "environ": {},
        "interactive": lambda: True,
        "ask": console.ask,
        "say": console.say,
        "sample_path": paths.sample,
        "fixture_path": paths.fixture,
        "recordings_dir": paths.recordings,
    }
    options.update(overrides)
    return _no_escape(lambda: rf.promote(candidate, **options))


def recorded(paths: Paths) -> list[str]:
    return sorted(os.listdir(paths.recordings)) if paths.recordings.exists() else []


_DELETE = object()


def _candidate_counts(data: bytes) -> dict[str, int]:
    """The candidate's own item counts (SR36), or 5/5/5 when it is not an object with the three lists."""
    try:
        value = json.loads(data)
    except ValueError:
        value = None
    if isinstance(value, dict) and all(isinstance(value.get(kind), list) for kind in rf.ITEM_KINDS):
        return {kind: len(value[kind]) for kind in rf.ITEM_KINDS}
    return {"flashcards": 5, "quiz": 5, "key_concepts": 5}


def make_candidate(folder: Path, raw: str | bytes, name: str = CANDIDATE, **overrides: Any) -> Path:
    """A candidate and consistent metadata, written directly (for promotion tests)."""
    data = raw.encode("utf-8") if isinstance(raw, str) else raw
    folder.mkdir(parents=True, exist_ok=True)
    candidate = folder / name
    candidate.write_bytes(data)
    meta: dict[str, Any] = {
        "format": rf.METADATA_FORMAT,
        "candidate_file": name,
        "candidate_sha256": sha(data),
        "candidate_bytes": len(data),
        "recorded_at_utc": "2026-12-05T12:00:01Z",
        "model": "claude-haiku-5-5",
        "effort": "low",
        "max_tokens": 16000,
        "inputs": {"detail_level": "standard", "output_language": "nb", "course_code": None},
        "sample_file": SAMPLE_PDF,
        "sample_sha256": rf.SAMPLE_SHA256,
        "stop": "complete",
        "counted_input_tokens": 1200,
        "input_tokens": 1200,
        "output_tokens": 900,
        "gates": "passed",
        "item_counts": _candidate_counts(data),
        "compatibility": dict.fromkeys(rf.CHECK_NAMES, True),
    }
    for key, value in overrides.items():
        if value is _DELETE:
            del meta[key]
        else:
            meta[key] = value
    (folder / name.replace(".json", ".meta.json")).write_bytes(rf.canonical_bytes(meta))
    return candidate


def temp_files(folder: Path) -> list[str]:
    return sorted(name for name in os.listdir(folder) if name.endswith(rf.TEMP_SUFFIX))


class ScriptedFS(rf.FileSystem):
    """A real file system with scripted failures."""

    def __init__(
        self,
        fixture: Path | None = None,
        *,
        fail_write: Callable[[Path], BaseException | None] | None = None,
        replace_script: list[Any] | None = None,
        unlink_exc: BaseException | None = None,
        post_replace_reads: list[Any] | None = None,
    ) -> None:
        self.fixture = fixture
        self.fail_write = fail_write
        self.replace_script = list(replace_script or [])
        self.unlink_exc = unlink_exc
        self.post_replace_reads = list(post_replace_reads or [])
        self.replace_calls = 0
        self.written: list[Path] = []
        self._exc: BaseException | None = None

    def write_exclusive(self, path: Path, data: bytes, created: list[Path]) -> None:
        self.written.append(path)
        self._exc = self.fail_write(path) if self.fail_write else None
        try:
            super().write_exclusive(path, data, created)
        finally:
            self._exc = None

    def write_all(self, descriptor: int, data: bytes) -> None:
        if self._exc is not None:
            os.write(descriptor, data[:5])
            raise self._exc
        super().write_all(descriptor, data)

    def replace(self, source: Path, target: Path) -> None:
        index = self.replace_calls
        self.replace_calls += 1
        action = self.replace_script[index] if index < len(self.replace_script) else None
        if action == "garbage":
            Path(target).write_bytes(b"garbage")
            raise OSError("scripted")
        if isinstance(action, BaseException):
            raise action
        super().replace(source, target)

    def read_bytes(self, path: Path) -> bytes:
        if self.replace_calls and self.post_replace_reads and self.fixture is not None and Path(path) == self.fixture:
            action = self.post_replace_reads.pop(0)
            if isinstance(action, BaseException):
                raise action
            return action
        return super().read_bytes(path)

    def unlink(self, path: Path) -> None:
        if self.unlink_exc is not None:
            raise self.unlink_exc
        super().unlink(path)


# --- a mock provider for RealConnector (D14) ----------------------------------------------


def message(texts: tuple[str, ...] = (FIXTURE_TEXT,), stop: str = "end_turn", thinking: bool = False) -> dict[str, Any]:
    content: list[dict[str, Any]] = [{"type": "text", "text": text, "citations": None} for text in texts]
    if thinking:
        content.insert(1, {"type": "thinking", "thinking": "tenker", "signature": "sig"})
    return {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "model": "claude-haiku-5-5",
        "content": content,
        "stop_reason": stop,
        "stop_sequence": None,
        "usage": {"input_tokens": 1200, "output_tokens": 900},
    }


def error_body(kind: str = "api_error", text: str = "m") -> dict[str, Any]:
    return {"type": "error", "error": {"type": kind, "message": text}, "request_id": "req_1"}


def read_timeout(request: httpx2.Request) -> Any:
    raise httpx2.ReadTimeout("scripted", request=request)


def connect_error(request: httpx2.Request) -> Any:
    raise httpx2.ConnectError("scripted", request=request)


class Server:
    def __init__(self, count: Any = None, generate: Any = None) -> None:
        self.count = (200, {"input_tokens": 1200}) if count is None else count
        self.generate = (200, message()) if generate is None else generate
        self.requests: list[httpx2.Request] = []

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        request.read()
        self.requests.append(request)
        answer = self.count if request.url.path == COUNT else self.generate
        if callable(answer):
            answer = answer(request)
        status, body, *rest = answer
        return httpx2.Response(status, json=body, headers=rest[0] if rest else {})

    @property
    def paths(self) -> list[str]:
        return [request.url.path for request in self.requests]


@pytest.fixture
def real_server(monkeypatch: pytest.MonkeyPatch) -> Callable[[Server], Server]:
    build = real_module._http_client

    def install(server: Server) -> Server:
        monkeypatch.setattr(real_module, "_http_client", lambda transport=None: build(httpx2.MockTransport(server)))
        return server

    return install


def real_record(paths: Paths, console: Console, settings: Settings, **overrides: Any) -> int:
    """`record` through the production runner builder (build_real_runner + RealConnector)."""
    return do_record(paths, console, settings_loader=lambda: settings, **overrides)


# === T1-T5: build_real_runner (D2) ========================================================


def test_t1_without_wrapper(real_settings: Settings) -> None:
    runner = build_real_runner(real_settings, PassGuard())
    assert type(runner._connector) is RealConnector
    assert runner._connector._settings is real_settings and runner._settings is real_settings


def test_t2_with_wrapper(real_settings: Settings) -> None:
    calls: list[Any] = []
    replacement = FakeConnector(raw_json="{}")

    def wrap(inner: Any) -> Any:
        calls.append(inner)
        return replacement

    runner = build_real_runner(real_settings, PassGuard(), wrap_connector=wrap)
    assert len(calls) == 1 and type(calls[0]) is RealConnector
    assert calls[0]._settings is real_settings and runner._settings is real_settings
    assert runner._connector is replacement


def test_t3_wrapper_must_return_a_connector(real_settings: Settings) -> None:
    with pytest.raises(TypeError):
        build_real_runner(real_settings, PassGuard(), wrap_connector=lambda inner: object())


def test_t4_unsafe_environment_before_wrapper(real_settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_LOG", "debug")
    with pytest.raises(SettingsRefused):
        build_real_runner(real_settings, PassGuard(), wrap_connector=boom)


def test_t5_create_app_passes_no_wrapper(real_settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[dict[str, Any]] = []
    original = application.build_real_runner

    def spy(*args: Any, **kwargs: Any) -> PassRunner:
        seen.append(kwargs)
        return original(*args, **kwargs)

    monkeypatch.setattr(application, "build_real_runner", spy)
    create_app(real_settings)
    assert seen == [{}]


# === T6: isolation (RF3) ==================================================================


def test_t6_static_isolation(make_settings: MakeSettings) -> None:
    for path in (BACKEND / "app").rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            assert not any(name == "scripts" or name.startswith("scripts.") for name in names), path
    for settings in (make_settings(), make_settings(ai_mode="real", anthropic_api_key=FAKE_KEY)):
        for route in create_app(settings).routes:
            assert "record" not in getattr(route, "path", "").lower()
            endpoint = getattr(route, "endpoint", None)
            assert not getattr(endpoint, "__module__", "").startswith("scripts")
    assert "record_fixture" not in (REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")


# === T7-T12: refusals before provider contact =============================================


@pytest.mark.parametrize("variable", ["CI", "GITHUB_ACTIONS"])
def test_t7_ci_refused(paths: Paths, variable: str, tmp_path: Path) -> None:
    console = Console()
    missing = tmp_path / "missing.pdf"
    code = do_record(paths, console, environ={variable: "true"}, sample_path=missing, settings_loader=boom, runner_builder=boom)
    assert code == rf.EXIT_REFUSED and "CI environment" in console.text
    console = Console()
    assert do_promote(paths, console, paths.recordings / CANDIDATE, environ={variable: "true"}) == rf.EXIT_REFUSED
    assert "CI environment" in console.text


def test_t8_not_interactive(paths: Paths) -> None:
    console = Console()
    code = do_record(paths, console, interactive=lambda: False, settings_loader=boom, runner_builder=boom)
    assert code == rf.EXIT_REFUSED and "interactive terminal" in console.text and recorded(paths) == []
    console = Console()
    assert do_promote(paths, console, paths.recordings / CANDIDATE, interactive=lambda: False) == rf.EXIT_REFUSED
    assert "interactive terminal" in console.text


def test_t9_sample_mismatch(paths: Paths) -> None:
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    original = paths.fixture.read_bytes()
    data = bytearray(SAMPLE_BYTES)
    data[-10] ^= 0x01
    paths.sample.write_bytes(bytes(data))
    console = Console()
    assert do_record(paths, console, settings_loader=boom, runner_builder=boom) == rf.EXIT_REFUSED
    assert "sample SHA-256" in console.text
    console = Console()
    assert do_promote(paths, console, candidate) == rf.EXIT_REFUSED and "sample SHA-256" in console.text
    assert paths.fixture.read_bytes() == original


def test_t10_production_settings_loader(paths: Paths, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AI_MODE", "demo")
    monkeypatch.setenv("AI_CALL_CAP", "20")
    monkeypatch.setenv("ANTHROPIC_API_KEY", FAKE_KEY)
    calls: list[dict[str, Any]] = []
    loaded: list[Settings] = []
    original = rf.load_settings

    def spy(**kwargs: Any) -> Settings:
        calls.append(kwargs)
        loaded.append(original(**kwargs))
        return loaded[-1]

    monkeypatch.setattr(rf, "load_settings", spy)
    seen: list[Any] = []
    console = Console("n")
    code = do_record(paths, console, runner_builder=fake_builder(FakeConnector(raw_json=FIXTURE_TEXT), seen))
    assert code == rf.EXIT_REFUSED and "cancelled" in console.text
    assert calls == [{"ai_mode": "real", "ai_call_cap": 1}]
    assert loaded[0].ai_mode == "real" and loaded[0].ai_call_cap == 1
    assert seen[0][0] is loaded[0]


def test_t11_settings_refused(paths: Paths) -> None:
    console = Console()
    assert do_record(paths, console, runner_builder=boom) == rf.EXIT_REFUSED
    assert MISSING_KEY_MESSAGE in console.text and FAKE_KEY not in console.text


@pytest.mark.parametrize(
    ("variable", "value", "field_name"),
    [
        ("AI_PROVIDER", "other-provider", "ai_provider"),
        ("AI_MODEL", "claude-other-model", "ai_model"),
        ("AI_EFFORT", "medium", "ai_effort"),
        ("AI_MAX_TOKENS", "1234", "ai_max_tokens"),
        ("AI_TIMEOUT_SECONDS", "31", "ai_timeout_seconds"),
        ("AI_COUNT_TIMEOUT_SECONDS", "7", "ai_count_timeout_seconds"),
        ("AI_TOKEN_MARGIN", "11", "ai_token_margin"),
        ("MAX_UPLOAD_BYTES", "4321", "max_upload_bytes"),
        ("MAX_PDF_PAGES", "13", "max_pdf_pages"),
        ("MAX_TEXT_CHARS", "5432", "max_text_chars"),
        ("MAX_INPUT_TOKENS", "6543", "max_input_tokens"),
    ],
)
def test_t12_approved_defaults_only(paths: Paths, monkeypatch: pytest.MonkeyPatch, variable: str, value: str, field_name: str) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", FAKE_KEY)
    monkeypatch.setenv(variable, value)
    console = Console()
    assert do_record(paths, console, runner_builder=boom) == rf.EXIT_REFUSED
    assert field_name in console.text and value not in console.text


def test_t12_allowed_differences_and_value_comparison(paths: Paths, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", FAKE_KEY)
    monkeypatch.setenv("ALLOWED_ORIGIN", "http://localhost:3001")
    monkeypatch.setenv("MAX_UPLOAD_OVERHEAD_BYTES", "1000")
    monkeypatch.setenv("AI_TIMEOUT_SECONDS", "90")
    monkeypatch.setenv("AI_COUNT_TIMEOUT_SECONDS", "20")
    seen: list[Any] = []
    console = Console("n")
    code = do_record(paths, console, runner_builder=fake_builder(FakeConnector(raw_json=FIXTURE_TEXT), seen))
    assert code == rf.EXIT_REFUSED and "cancelled" in console.text
    loaded = seen[0][0]
    assert type(loaded.ai_timeout_seconds) is float and loaded.ai_timeout_seconds == 90


# === T13-T23: the approval, the attempt and its failures ==================================


@pytest.mark.parametrize("answer", ["", "n", "record", " RECORD", "RECORD ", EOFError(), _InjectedInterrupt()])
def test_t13_declined(paths: Paths, real_settings: Settings, answer: Any) -> None:
    fake = FakeConnector(raw_json=FIXTURE_TEXT)
    console = Console(answer)
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=fake_builder(fake)) == rf.EXIT_REFUSED
    assert fake.count_calls == 0 and fake.generate_calls == 0
    assert "cancelled; nothing sent" in console.text and recorded(paths) == []


def test_t13_declined_real_connector_sends_nothing(paths: Paths, real_settings: Settings, real_server: Callable[[Server], Server]) -> None:
    server = real_server(Server())
    console = Console("no")
    assert real_record(paths, console, real_settings) == rf.EXIT_REFUSED
    assert server.requests == [] and recorded(paths) == []


def test_t14_approved_fake(paths: Paths, real_settings: Settings) -> None:
    fake = FakeConnector(raw_json=FIXTURE_TEXT)
    seen: list[Any] = []
    before = paths.fixture.read_bytes()
    console = Console("RECORD")
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=fake_builder(fake, seen)) == rf.EXIT_OK
    assert fake.count_calls == 1 and fake.generate_calls == 1
    assert seen[0][1].paid_calls == 1
    assert recorded(paths) == [CANDIDATE, METADATA]
    assert (paths.recordings / CANDIDATE).read_bytes() == FIXTURE_TEXT.encode("utf-8")
    assert paths.fixture.read_bytes() == before
    assert "compatibility: C0 pass" in console.text


def test_t15_real_connector_two_text_blocks(paths: Paths, real_settings: Settings, real_server: Callable[[Server], Server]) -> None:
    half = len(FIXTURE_TEXT) // 2
    parts = (FIXTURE_TEXT[:half], FIXTURE_TEXT[half:])
    server = real_server(Server(generate=(200, message(parts, thinking=True))))
    assert real_record(paths, Console("RECORD"), real_settings) == rf.EXIT_OK
    assert server.paths == [COUNT, GENERATE]
    assert (paths.recordings / CANDIDATE).read_bytes() == "".join(parts).encode("utf-8")


ELSEWHERE = {"location": "https://elsewhere.example/v1/messages"}


@pytest.mark.parametrize(
    ("answer", "code"),
    [
        ((500, error_body()), "ai_unavailable"),
        ((529, error_body("overloaded_error")), "ai_unavailable"),
        ((429, error_body("rate_limit_error")), "ai_rate_limited"),
        ((400, error_body("invalid_request_error", "Your credit balance is too low to access the API")), "ai_credits_exhausted"),
        ((307, {}, ELSEWHERE), "ai_unavailable"),
        ((308, {}, ELSEWHERE), "ai_unavailable"),
        (read_timeout, "ai_unavailable"),
        (connect_error, "ai_unavailable"),
    ],
    ids=["500", "529", "429", "400-credit", "307", "308", "read-timeout", "connect-error"],
)
def test_t16_one_generation_request(
    paths: Paths, real_settings: Settings, real_server: Callable[[Server], Server], answer: Any, code: str
) -> None:
    server = real_server(Server(generate=answer))
    console = Console("RECORD")
    assert real_record(paths, console, real_settings) == rf.EXIT_PASS_FAILED
    assert server.paths.count(GENERATE) == 1 and server.paths.count(COUNT) == 1
    assert all(request.url.host != "elsewhere.example" for request in server.requests)
    assert f"pass failed: {code}" in console.text and recorded(paths) == []


@pytest.mark.parametrize(
    "answer",
    [(401, error_body("authentication_error")), (500, error_body()), (307, {}, ELSEWHERE), read_timeout],
    ids=["401", "500", "307", "read-timeout"],
)
def test_t17_one_count_request(paths: Paths, real_settings: Settings, real_server: Callable[[Server], Server], answer: Any) -> None:
    server = real_server(Server(count=answer))
    console = Console("RECORD")
    assert real_record(paths, console, real_settings) == rf.EXIT_PASS_FAILED
    assert server.paths == [COUNT]
    assert "pass failed: ai_unavailable" in console.text and recorded(paths) == []


def test_t18_once_per_process(paths: Paths, real_settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    fake = FakeConnector(raw_json=FIXTURE_TEXT)
    console = Console("n")
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=fake_builder(fake)) == rf.EXIT_REFUSED
    console = Console("RECORD")
    assert do_record(paths, console, settings_loader=boom, runner_builder=boom) == rf.EXIT_REFUSED
    assert "already ran in this process" in console.text
    monkeypatch.setattr(rf, "_RECORD_STARTED", True)
    assert do_record(paths, Console("RECORD"), settings_loader=boom, runner_builder=boom) == rf.EXIT_REFUSED
    assert fake.count_calls == 0 and fake.generate_calls == 0


def _request() -> ConnectorRequest:
    inputs = read_generation_inputs(course_code=None, detail_level=None, output_language=None)
    return ConnectorRequest(system="s", document_block="d", inputs=inputs)


def test_t19_wrapper() -> None:
    inner = FakeConnector(raw_json="{}")
    wrapper = rf._RecordingConnector()
    assert wrapper.wrap(inner) is wrapper
    request = _request()
    for call in (wrapper.count_input_tokens, wrapper.generate):
        with pytest.raises(RuntimeError):
            call(request)
    assert inner.count_calls == 0 and inner.generate_calls == 0
    wrapper.arm()
    assert wrapper.count_input_tokens(request) == 1000
    with pytest.raises(RuntimeError):
        wrapper.count_input_tokens(request)
    assert wrapper.generate(request) is inner._reply
    with pytest.raises(RuntimeError):
        wrapper.generate(request)
    assert inner.count_calls == 1 and inner.generate_calls == 1


def test_t20_cost_gate_kept(paths: Paths, real_settings: Settings) -> None:
    fake = FakeConnector(raw_json=FIXTURE_TEXT, token_count=59001)
    console = Console("RECORD")
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=fake_builder(fake)) == rf.EXIT_PASS_FAILED
    assert "file_too_large (tokens)" in console.text and fake.generate_calls == 0


def test_t20_cap_reached(paths: Paths, real_settings: Settings) -> None:
    fake = FakeConnector(raw_json=FIXTURE_TEXT)

    def build(settings: Settings, guard: PassGuard, wrap: Callable[[Any], Any]) -> PassRunner:
        assert guard.try_acquire()
        assert guard.try_count_paid_call(1)
        guard.release()
        return PassRunner(connector=wrap(fake), settings=settings, guard=guard)

    console = Console("RECORD")
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=build) == rf.EXIT_PASS_FAILED
    assert "session_call_limit_reached" in console.text and fake.count_calls == 0 and fake.generate_calls == 0


INSUFFICIENT = json.dumps(
    {"status": "insufficient_content", "summary": {"text": "x", "pages": []}, "flashcards": [], "quiz": [], "key_concepts": []}
)


def _four(data: dict[str, Any]) -> None:
    data["flashcards"].pop()


def _page4(data: dict[str, Any]) -> None:
    data["flashcards"][0]["pages"] = [4]


@pytest.mark.parametrize(
    ("raw", "stop", "code"),
    [
        (FIXTURE_TEXT, "length", "ai_output_invalid"),
        (FIXTURE_TEXT, "refusal", "ai_output_invalid"),
        (FIXTURE_TEXT, "other", "ai_output_invalid"),
        ("{", "complete", "ai_output_invalid"),
        (INSUFFICIENT, "complete", "insufficient_content"),
        (variant(_four), "complete", "ai_output_invalid"),
        (variant(_page4), "complete", "ai_output_invalid"),
    ],
    ids=["length", "refusal", "other", "invalid-json", "insufficient", "four-items", "only-page-4"],
)
def test_t21_gate_failures(paths: Paths, real_settings: Settings, raw: str, stop: str, code: str) -> None:
    fake = FakeConnector(raw_json=raw, stop=stop)  # type: ignore[arg-type]
    console = Console("RECORD")
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=fake_builder(fake)) == rf.EXIT_PASS_FAILED
    assert f"pass failed: {code}" in console.text and recorded(paths) == []


@pytest.mark.parametrize("code", ["ai_unavailable", "ai_rate_limited", "ai_credits_exhausted"])
def test_t22_connector_errors(paths: Paths, real_settings: Settings, code: str) -> None:
    fake = FakeConnector(raw_json=FIXTURE_TEXT, generate_error=code)  # type: ignore[arg-type]
    console = Console("RECORD")
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=fake_builder(fake)) == rf.EXIT_PASS_FAILED
    assert f"pass failed: {code}" in console.text and recorded(paths) == []


class Raising:
    """A connector that raises at the count or at the generation."""

    def __init__(self, where: str, error: BaseException) -> None:
        self.where, self.error = where, error

    def count_input_tokens(self, request: ConnectorRequest) -> int:
        if self.where == "count":
            raise self.error
        return 1000

    def generate(self, request: ConnectorRequest) -> Any:
        raise self.error


@pytest.mark.parametrize(
    ("where", "error", "code", "paid_note"),
    [
        ("count", _InjectedInterrupt(), rf.EXIT_PASS_FAILED, False),
        ("generate", _InjectedInterrupt(), rf.EXIT_PASS_FAILED, True),
        ("generate", ValueError(MARKER), rf.EXIT_UNVERIFIED, False),
    ],
    ids=["ctrl-c-count", "ctrl-c-generate", "other-exception"],
)
def test_t23_interrupted_pass(paths: Paths, real_settings: Settings, where: str, error: BaseException, code: int, paid_note: bool) -> None:
    console = Console("RECORD")
    builder = fake_builder(Raising(where, error))
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=builder) == code
    assert recorded(paths) == []
    assert ("a paid call may have been made" in console.text) is paid_note
    if code == rf.EXIT_UNVERIFIED:
        assert "internal error: ValueError" in console.text
    else:
        assert "interrupted; nothing written" in console.text
    assert MARKER not in console.text


# === T24-T27: candidate files and compatibility ===========================================


@pytest.mark.parametrize("existing", [CANDIDATE, METADATA])
def test_t24_existing_names(paths: Paths, existing: str) -> None:
    paths.recordings.mkdir()
    (paths.recordings / existing).write_bytes(b"old")
    console = Console()
    assert do_record(paths, console, settings_loader=boom, runner_builder=boom) == rf.EXIT_REFUSED
    assert "already exists" in console.text
    assert recorded(paths) == [existing] and (paths.recordings / existing).read_bytes() == b"old"


def test_t24_exclusive_create_never_overwrites(tmp_path: Path) -> None:
    target = tmp_path / CANDIDATE
    target.write_bytes(b"old")
    created: list[Path] = []
    with pytest.raises(FileExistsError):
        rf.FileSystem().write_exclusive(target, b"new", created)
    assert target.read_bytes() == b"old" and created == []


def test_t24_name_taken_after_the_check(paths: Paths, real_settings: Settings) -> None:
    class RacingFS(rf.FileSystem):
        """Another run creates the candidate name between the check and the write."""

        def write_exclusive(self, path: Path, data: bytes, created: list[Path]) -> None:
            if path.name == CANDIDATE and not path.exists():
                path.write_bytes(b"other run")
            super().write_exclusive(path, data, created)

    console = Console("RECORD")
    builder = fake_builder(FakeConnector(raw_json=FIXTURE_TEXT))
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=builder, fs=RacingFS()) == rf.EXIT_CLEANED
    assert recorded(paths) == [CANDIDATE] and (paths.recordings / CANDIDATE).read_bytes() == b"other run"
    assert "cleanup complete" in console.text


@pytest.mark.parametrize("target", ["candidate", "metadata"])
@pytest.mark.parametrize("error", [OSError("disk full"), _InjectedInterrupt()], ids=["oserror", "ctrl-c"])
def test_t25_write_failure_cleans_up(paths: Paths, real_settings: Settings, target: str, error: BaseException) -> None:
    def fail(path: Path) -> BaseException | None:
        return error if path.name.endswith(".meta.json") == (target == "metadata") else None

    console = Console("RECORD")
    fs = ScriptedFS(fail_write=fail)
    builder = fake_builder(FakeConnector(raw_json=FIXTURE_TEXT))
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=builder, fs=fs) == rf.EXIT_CLEANED
    assert recorded(paths) == [] and "cleanup complete" in console.text


@pytest.mark.parametrize("target", ["candidate", "metadata"])
def test_t25_cleanup_failure_names_files(paths: Paths, real_settings: Settings, target: str) -> None:
    def fail(path: Path) -> BaseException | None:
        return OSError("disk full") if path.name.endswith(".meta.json") == (target == "metadata") else None

    console = Console("RECORD")
    fs = ScriptedFS(fail_write=fail, unlink_exc=OSError("locked"))
    builder = fake_builder(FakeConnector(raw_json=FIXTURE_TEXT))
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=builder, fs=fs) == rf.EXIT_UNVERIFIED
    assert "cleanup failed" in console.text and "manual inspection" in console.text
    for name in recorded(paths):
        assert name in console.text


def test_t26_metadata_contract(paths: Paths, real_settings: Settings) -> None:
    fake = FakeConnector(raw_json=MARKER_RAW)
    assert do_record(paths, Console("RECORD"), settings_loader=lambda: real_settings, runner_builder=fake_builder(fake)) == rf.EXIT_OK
    meta_bytes = (paths.recordings / METADATA).read_bytes()
    raw = (paths.recordings / CANDIDATE).read_bytes()
    assert MARKER.encode() not in meta_bytes and FAKE_KEY.encode() not in meta_bytes
    assert meta_bytes == rf.canonical_bytes(json.loads(meta_bytes))
    meta = json.loads(meta_bytes)
    assert set(meta) == rf._METADATA_KEYS
    assert meta["format"] == "g42-fixture-candidate/1" and meta["candidate_file"] == CANDIDATE
    assert meta["candidate_sha256"] == sha(raw) and meta["candidate_bytes"] == len(raw)
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", meta["recorded_at_utc"])
    assert (meta["model"], meta["effort"], meta["max_tokens"]) == ("claude-haiku-5-5", "low", 16000)
    assert meta["inputs"] == {"detail_level": "standard", "output_language": "nb", "course_code": None}
    assert (meta["sample_file"], meta["sample_sha256"], meta["stop"], meta["gates"]) == (SAMPLE_PDF, rf.SAMPLE_SHA256, "complete", "passed")
    assert (meta["counted_input_tokens"], meta["input_tokens"], meta["output_tokens"]) == (1000, 1000, 500)
    assert meta["item_counts"] == {"flashcards": 5, "quiz": 5, "key_concepts": 5}
    assert meta["compatibility"] == dict.fromkeys(rf.CHECK_NAMES, True)


def _duplicate_key(text: str) -> str:
    return text.replace('"status": "ok"', '"status": "ok",\n  "status": "ok"', 1)


def _lone_surrogate(text: str) -> str:
    data = json.loads(text)
    data["flashcards"][0]["front"] = "SURROGATE"
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").replace('"SURROGATE"', '"\\ud800"')


def _unsorted(data: dict[str, Any]) -> None:
    item = next(entry for entry in data["quiz"] if len(entry["pages"]) >= 2)
    item["pages"] = list(reversed(item["pages"]))


def _no_page_6(data: dict[str, Any]) -> None:
    for entry in [data["summary"], *data["flashcards"], *data["quiz"], *data["key_concepts"]]:
        entry["pages"] = sorted({5 if page == 6 else page for page in entry["pages"]})


def _upper_letters(data: dict[str, Any]) -> None:
    table = str.maketrans("æøå", "ÆØÅ")
    for entry in [data["summary"], *data["flashcards"], *data["quiz"], *data["key_concepts"]]:
        for key, value in entry.items():
            if key != "pages":
                entry[key] = value.translate(table)


ALL = set(rf.CHECK_NAMES)
COMPAT_VARIANTS = [
    ("fixture", FIXTURE_TEXT.encode(), set()),
    ("duplicate-key", _duplicate_key(FIXTURE_TEXT).encode(), ALL),
    ("nan", variant(lambda d: d["flashcards"][0].__setitem__("pages", [float("nan")])).encode(), ALL),
    ("float-page", variant(lambda d: d["flashcards"][0].__setitem__("pages", [2.0])).encode(), ALL),
    ("bom", b"\xef\xbb\xbf" + FIXTURE_TEXT.encode(), ALL),
    ("lone-surrogate", _lone_surrogate(FIXTURE_TEXT).encode(), ALL),
    # Story 3.2 A1-4: at least 5 items per list, no maximum, so 6 items fail no check.
    ("six-items", variant(six_items).encode(), set()),
    # The gates refuse an extra key, so the pass gives no results and C7 cannot pass either.
    ("extra-key", variant(lambda d: d["summary"].__setitem__("extra", "x")).encode(), {"C1", "C7"}),
    ("cc-character", variant(lambda d: d["flashcards"][0].__setitem__("front", d["flashcards"][0]["front"] + "\u0007")).encode(), {"C2"}),
    ("markup", variant(lambda d: d["flashcards"][0].__setitem__("front", d["flashcards"][0]["front"] + " **x**")).encode(), {"C2"}),
    ("empty-summary-pages", variant(lambda d: d["summary"].__setitem__("pages", [])).encode(), {"C3"}),
    # The gates sort the pages, so the validated pages differ from the raw ones (C7).
    ("unsorted-pages", variant(_unsorted).encode(), {"C3", "C7"}),
    # Citing page 4 also makes the union of cited pages differ from {1, 2, 3, 5, 6} (C5), as in
    # test_fixture_coverage; the gates drop page 4, so the validated pages differ too (C7).
    ("page-4-with-2", variant(lambda d: d["flashcards"][0].__setitem__("pages", [2, 4])).encode(), {"C4", "C5", "C7"}),
    ("missing-page-6", variant(_no_page_6).encode(), {"C5"}),
    ("upper-case-letters", variant(_upper_letters).encode(), {"C6"}),
    # Parses, but the recursive string check runs out of recursion: refused by C0 (R402-04).
    ("deep-nesting", ('{"a": ' + "[" * 2000 + "]" * 2000 + "}\n").encode(), ALL),
]


def _results_or_none(raw: bytes) -> Any:
    try:
        return rf._demo_pass(rf._TextConnector(raw.decode("utf-8")), SAMPLE_BYTES)
    except Exception:
        return None


@pytest.mark.parametrize(("name", "raw", "failing"), COMPAT_VARIANTS, ids=[v[0] for v in COMPAT_VARIANTS])
def test_t27_compatibility_checks(name: str, raw: bytes, failing: set[str]) -> None:
    checks = rf.compatibility(raw, _results_or_none(raw))
    assert {check for check, ok in checks.items() if not ok} == failing
    assert all(type(ok) is bool for ok in checks.values())


def test_t27_failing_candidate_is_kept_and_flagged(paths: Paths, real_settings: Settings) -> None:
    # Story 3.2 ST8: a gate-passing candidate that fails C5 (page 6 not cited).
    console = Console("RECORD")
    builder = fake_builder(FakeConnector(raw_json=variant(_no_page_6)))
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=builder) == rf.EXIT_OK
    assert recorded(paths) == [CANDIDATE, METADATA]
    assert "C5 FAIL" in console.text and "promote will refuse" in console.text
    assert json.loads((paths.recordings / METADATA).read_bytes())["compatibility"]["C5"] is False


# === T28-T36: promotion ===================================================================


@pytest.mark.parametrize("answer", ["0" * 64, "prefix", "upper", "", EOFError(), _InjectedInterrupt()])
def test_t28_promotion_declined(paths: Paths, answer: Any) -> None:
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    digest = sha(CHANGED_RAW.encode())
    answer = {"prefix": digest[:12], "upper": digest.upper()}.get(answer, answer) if isinstance(answer, str) else answer
    before = paths.fixture.read_bytes()
    console = Console(answer)
    assert do_promote(paths, console, candidate) == rf.EXIT_REFUSED
    assert "cancelled; fixture unchanged" in console.text
    assert paths.fixture.read_bytes() == before and temp_files(paths.fixture.parent) == []


@pytest.mark.parametrize("line_ending", ["lf", "crlf"])
def test_t29_promotion_confirmed(paths: Paths, line_ending: str) -> None:
    if line_ending == "crlf":
        paths.fixture.write_bytes(paths.fixture.read_bytes().replace(b"\n", b"\r\n"))
    original = paths.fixture.read_bytes()
    raw = KEY_ORDER_RAW.encode()
    candidate = make_candidate(paths.recordings, raw)
    console = Console(sha(raw))
    assert do_promote(paths, console, candidate) == rf.EXIT_OK
    written = paths.fixture.read_bytes()
    assert written == rf.canonical_bytes(json.loads(raw))
    assert not written.startswith(b"\xef\xbb\xbf") and b"\r" not in written
    assert written.endswith(b"}\n") and not written.endswith(b"\n\n")
    assert "ø".encode() in written and b"\\u00f8" not in written
    assert list(json.loads(written)["summary"]) == ["pages", "text"]
    assert rf.strict_equal(json.loads(written), json.loads(raw))
    assert candidate.read_bytes() == raw
    assert sha(raw) in console.text and sha(written) in console.text
    assert sha(original.replace(b"\r\n", b"\n")) in console.text
    rf._demo_pass(DemoConnector(paths.fixture), SAMPLE_BYTES)
    assert temp_files(paths.fixture.parent) == []


def _meta_path(candidate: Path) -> Path:
    return candidate.with_name(candidate.name.replace(".json", ".meta.json"))


def _rewrite_meta(candidate: Path, **changes: Any) -> None:
    meta = json.loads(_meta_path(candidate).read_bytes())
    for key, value in changes.items():
        if value is _DELETE:
            del meta[key]
        else:
            meta[key] = value
    _meta_path(candidate).write_bytes(rf.canonical_bytes(meta))


PROMOTION_REFUSALS: list[tuple[str, Any, str]] = [
    ("I1-missing", lambda c: _meta_path(c).unlink(), "(I1)"),
    ("I1-not-json", lambda c: _meta_path(c).write_bytes(b"{"), "I1"),
    ("I2-extra-key", lambda c: _rewrite_meta(c, extra=1), "I2"),
    ("I2-missing-key", lambda c: _rewrite_meta(c, stop=_DELETE), "I2"),
    ("I2-format", lambda c: _rewrite_meta(c, format="other/1"), "I2"),
    ("I2-nested", lambda c: _rewrite_meta(c, item_counts={"flashcards": 5}), "I2"),
    ("I2-type", lambda c: _rewrite_meta(c, candidate_bytes="5"), "I2"),
    ("I3", lambda c: _rewrite_meta(c, candidate_file="candidate-20261205T120001Z.json"), "I3"),
    ("I4", lambda c: c.write_bytes(c.read_bytes() + b" "), "I4"),
    ("I5", lambda c: _rewrite_meta(c, sample_sha256="0" * 64), "I5"),
    ("I6-inputs", lambda c: _rewrite_meta(c, inputs={"detail_level": "brief", "output_language": "nb", "course_code": None}), "I6"),
    ("I6-stop", lambda c: _rewrite_meta(c, stop="length"), "I6"),
    ("I6-gates", lambda c: _rewrite_meta(c, gates="failed"), "I6"),
    ("I7", lambda c: _rewrite_meta(c, model="claude-other"), "I7"),
    ("I8", lambda c: _rewrite_meta(c, recorded_at_utc="2026-12-05 12:00:01"), "I8"),
]


@pytest.mark.parametrize(("name", "change", "message"), PROMOTION_REFUSALS, ids=[r[0] for r in PROMOTION_REFUSALS])
def test_t30_integrity_refusals(paths: Paths, name: str, change: Callable[[Path], None], message: str) -> None:
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    change(candidate)
    before = paths.fixture.read_bytes()
    console = Console(sha(candidate.read_bytes()))
    assert do_promote(paths, console, candidate) == rf.EXIT_REFUSED
    assert message in console.text and paths.fixture.read_bytes() == before


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        # Story 3.2 ST8 and A1-6: passes the gates but fails C5; the metadata says every check passed.
        (variant(_no_page_6), "incompatible with the existing fixture tests: C5"),
        (variant(_page4), "fails the gates: ai_output_invalid"),
        ("{", "strict parse (C0)"),
    ],
    ids=["recomputed-c5-false", "gate-failure", "c0"],
)
def test_t30_content_refusals(paths: Paths, raw: str, message: str) -> None:
    candidate = make_candidate(paths.recordings, raw)  # metadata says every check passed
    before = paths.fixture.read_bytes()
    console = Console(sha(raw.encode()))
    assert do_promote(paths, console, candidate) == rf.EXIT_REFUSED
    assert message in console.text and paths.fixture.read_bytes() == before


def test_t30_deep_nesting_refused(paths: Paths) -> None:
    deep = '{"a": ' + "[" * 2000 + "]" * 2000 + "}\n"
    candidate = make_candidate(paths.recordings, deep)
    before = (paths.fixture.read_bytes(), candidate.read_bytes(), _meta_path(candidate).read_bytes())
    console = Console(sha(deep.encode()))
    assert do_promote(paths, console, candidate) == rf.EXIT_REFUSED
    assert "strict parse (C0)" in console.text and "internal error" not in console.text
    assert (paths.fixture.read_bytes(), candidate.read_bytes(), _meta_path(candidate).read_bytes()) == before
    assert temp_files(paths.fixture.parent) == []


def test_t30_no_change_keeps_crlf(paths: Paths) -> None:
    crlf = FIXTURE_TEXT.encode().replace(b"\n", b"\r\n")
    paths.fixture.write_bytes(crlf)
    candidate = make_candidate(paths.recordings, FIXTURE_TEXT)
    console = Console(sha(FIXTURE_TEXT.encode()))
    assert do_promote(paths, console, candidate) == rf.EXIT_REFUSED
    assert "no change" in console.text and paths.fixture.read_bytes() == crlf


def test_t31_historical_compatibility_does_not_decide(paths: Paths) -> None:
    candidate = make_candidate(paths.recordings, CHANGED_RAW, compatibility=dict.fromkeys(rf.CHECK_NAMES, False))
    assert do_promote(paths, Console(sha(CHANGED_RAW.encode())), candidate) == rf.EXIT_OK
    assert paths.fixture.read_bytes() == rf.canonical_bytes(json.loads(CHANGED_RAW))


@pytest.mark.parametrize("target", ["candidate", "metadata", "fixture", "sample"])
def test_t32_changed_before_writing(paths: Paths, target: str) -> None:
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    digest = sha(CHANGED_RAW.encode())
    changed = {"fixture": b'{"changed": true}\n'}

    def change_then_answer() -> str:
        if target == "candidate":
            candidate.write_bytes(candidate.read_bytes() + b"\n")
        elif target == "metadata":
            _meta_path(candidate).write_bytes(_meta_path(candidate).read_bytes() + b"\n")
        elif target == "fixture":
            paths.fixture.write_bytes(changed["fixture"])
        else:
            data = bytearray(paths.sample.read_bytes())
            data[-10] ^= 0x01
            paths.sample.write_bytes(bytes(data))
        return digest

    before = paths.fixture.read_bytes()
    console = Console(change_then_answer)
    assert do_promote(paths, console, candidate) == rf.EXIT_REFUSED
    assert "changed" in console.text
    assert paths.fixture.read_bytes() == changed.get(target, before)
    assert temp_files(paths.fixture.parent) == []


def test_t32_sample_replaced_by_prohibited_entry(paths: Paths) -> None:
    """Step 10 re-checks the sample's path (D17), not only its hash (R402-05)."""
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    swapped = {"on": False}

    class SwapFS(rf.FileSystem):
        def lstat(self, path: Path) -> Any:
            info = super().lstat(path)
            if swapped["on"] and Path(path) == paths.sample:
                return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=0x400)
            return info

    def swap_then_answer() -> str:
        swapped["on"] = True
        return sha(CHANGED_RAW.encode())

    before = paths.fixture.read_bytes()
    console = Console(swap_then_answer)
    assert do_promote(paths, console, candidate, fs=SwapFS()) == rf.EXIT_REFUSED
    assert "the sample changed" in console.text
    assert paths.fixture.read_bytes() == before and temp_files(paths.fixture.parent) == []


TEMP_NAME = re.compile(r"^\.demo-ai-output\.json\.[0-9a-f]{32}\.promote-tmp$")


def test_t33_temporary_name_and_stale_files(paths: Paths) -> None:
    stale = [paths.fixture.parent / f".demo-ai-output.json.{n * 32}.promote-tmp" for n in "ab"]
    for path in stale:
        path.write_bytes(b"stale")
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    fs = ScriptedFS(paths.fixture)
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, candidate, fs=fs) == rf.EXIT_OK
    assert len(fs.written) == 1 and TEMP_NAME.match(fs.written[0].name)
    assert fnmatch.fnmatch(fs.written[0].name, ".*.promote-tmp")
    assert all(path.read_bytes() == b"stale" for path in stale)
    assert "2 temporary file(s) from earlier runs" in console.text


@pytest.mark.parametrize(
    "fs_options",
    [
        {"fail_write": lambda path: OSError("disk full")},
        {"replace_script": [OSError("failed")]},
        {"replace_script": [PermissionError(13, "locked")]},
        {"replace_script": [_InjectedInterrupt()]},
    ],
    ids=["write-fails", "replace-oserror", "replace-permission", "ctrl-c-replace"],
)
def test_t33_replace_failure_keeps_fixture(paths: Paths, fs_options: dict[str, Any]) -> None:
    paths.fixture.write_bytes(paths.fixture.read_bytes().replace(b"\n", b"\r\n"))
    before = paths.fixture.read_bytes()
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, candidate, fs=ScriptedFS(paths.fixture, **fs_options)) == rf.EXIT_CLEANED
    assert paths.fixture.read_bytes() == before and temp_files(paths.fixture.parent) == []
    assert "fixture unchanged; cleanup complete" in console.text


def test_t33_undeletable_temporary_file(paths: Paths) -> None:
    before = paths.fixture.read_bytes()
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    fs = ScriptedFS(paths.fixture, replace_script=[OSError("failed")], unlink_exc=OSError("locked"))
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, candidate, fs=fs) == rf.EXIT_UNVERIFIED
    assert paths.fixture.read_bytes() == before
    left = temp_files(paths.fixture.parent)
    assert len(left) == 1 and left[0] in console.text and "manual inspection" in console.text


@pytest.mark.parametrize("line_ending", ["lf", "crlf"])
@pytest.mark.parametrize(
    "fs_options",
    [{"post_replace_reads": [b"corrupt"]}, {"post_replace_reads": [_InjectedInterrupt()]}],
    ids=["verification-fails", "ctrl-c-before-verification"],
)
def test_t34_restored(paths: Paths, line_ending: str, fs_options: dict[str, Any]) -> None:
    if line_ending == "crlf":
        paths.fixture.write_bytes(paths.fixture.read_bytes().replace(b"\n", b"\r\n"))
    before = paths.fixture.read_bytes()
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, candidate, fs=ScriptedFS(paths.fixture, **fs_options)) == rf.EXIT_CLEANED
    assert paths.fixture.read_bytes() == before and "restored to its original bytes" in console.text
    assert temp_files(paths.fixture.parent) == []


@pytest.mark.parametrize(
    "fs_options",
    [
        {"post_replace_reads": [b"corrupt"], "replace_script": [None, OSError("locked")]},
        {"post_replace_reads": [b"corrupt"], "replace_script": [None, _InjectedInterrupt()]},
        {"replace_script": ["garbage"]},
        {"post_replace_reads": [b"corrupt"], "replace_script": [None, OSError("locked")], "unlink_exc": OSError("locked")},
    ],
    ids=["restore-fails", "ctrl-c-during-restore", "neither", "restore-temp-undeletable"],
)
def test_t34_state_unknown(paths: Paths, fs_options: dict[str, Any]) -> None:
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, candidate, fs=ScriptedFS(paths.fixture, **fs_options)) == rf.EXIT_UNVERIFIED
    assert "state unknown" in console.text and str(paths.fixture) in console.text
    assert "manual inspection" in console.text
    for name in temp_files(paths.fixture.parent):
        assert name in console.text
    assert FIXTURE_TEXT[:40] not in console.text


@pytest.mark.parametrize(
    "fs_options",
    [
        {"replace_script": [OSError("failed")], "post_replace_reads": [OSError("unreadable")]},
        {"post_replace_reads": [b"corrupt", OSError("unreadable")]},
    ],
    ids=["re-read-after-failed-replace", "restore-re-read"],
)
def test_t34_reread_oserror_is_state_unknown(paths: Paths, fs_options: dict[str, Any]) -> None:
    """An unreadable fixture during a re-read is reported as D19's state unknown (R402-07)."""
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, candidate, fs=ScriptedFS(paths.fixture, **fs_options)) == rf.EXIT_UNVERIFIED
    assert "state unknown" in console.text and "internal error" not in console.text
    assert str(paths.fixture) in console.text and "manual inspection" in console.text
    for name in temp_files(paths.fixture.parent):
        assert name in console.text


HARNESS = r"""
import builtins, io, json, os, pathlib, socket, sys
cfg = json.loads(sys.argv[1])
sys.path.insert(0, cfg["backend"])
real_env = os.path.normcase(os.path.join(cfg["backend"], ".env"))
control_env = os.path.normcase(os.path.abspath(cfg["control_env"]))  # synthetic file: positive control
touched = []
control_seen = []
_open = builtins.open
def watched(file, *args, **kwargs):
    try:
        if isinstance(file, (str, os.PathLike)):
            name = os.path.normcase(os.path.abspath(os.fspath(file)))
            if name == real_env:
                touched.append("open")
            elif name == control_env:
                control_seen.append("open")
    except Exception:
        pass
    return _open(file, *args, **kwargs)
builtins.open = watched
io.open = watched
attempts = []
def refuse(*args, **kwargs):
    attempts.append("connect")
    raise OSError("network refused by the test harness")
socket.socket.connect = refuse
socket.socket.connect_ex = refuse
socket.create_connection = refuse
from app.config import Settings
absent = pathlib.Path(cfg["absent_env"])
assert not absent.exists()
Settings.model_config["env_file"] = absent
from scripts import record_fixture as rf
from scripts.write_fixtures import default_settings
code = rf.promote(
    cfg["candidate"], environ={}, interactive=lambda: True, ask=lambda prompt: cfg["sha"], say=lambda line: None,
    sample_path=pathlib.Path(cfg["sample"]), fixture_path=pathlib.Path(cfg["fixture"]),
    recordings_dir=pathlib.Path(cfg["recordings"]),
)
with open(cfg["control_env"], "rb") as handle:  # the watcher must see both ways of opening
    handle.read()
pathlib.Path(cfg["control_env"]).read_bytes()
print(json.dumps({
    "code": code,
    "anthropic": "anthropic" in sys.modules,
    "real": "app.connectors.real" in sys.modules,
    "touched": touched,
    "control_seen": len(control_seen),
    "attempts": attempts,
    "key_in_env": any(name.upper().startswith("ANTHROPIC") for name in os.environ),
    "key_in_settings": default_settings().has_api_key,
    "no_bytecode": sys.flags.dont_write_bytecode == 1,
}))
"""


def test_t35_promotion_needs_no_key_or_provider(paths: Paths, tmp_path: Path) -> None:
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    env = {name: os.environ[name] for name in ("SYSTEMROOT", "PATH", "TEMP", "TMP") if name in os.environ}
    env["AI_MODE"] = "real"
    forbidden = [
        name for name in env
        if name != "AI_MODE"
        and (name.upper() in ("CI", "GITHUB_ACTIONS") or name.upper().startswith(("ANTHROPIC", "PYTHON")) or name.lower() in SETTINGS_FIELDS)
    ]
    assert forbidden == []
    control_env = tmp_path / "synthetic-control.env"
    control_env.write_bytes(b"SYNTHETIC=1\n")  # synthetic data only, never a real .env
    cfg = {
        "backend": str(BACKEND),
        "absent_env": str(tmp_path / "no-env-here" / "absent.env"),
        "control_env": str(control_env),
        "candidate": str(candidate),
        "sha": sha(CHANGED_RAW.encode()),
        "sample": str(paths.sample),
        "fixture": str(paths.fixture),
        "recordings": str(paths.recordings),
    }
    done = subprocess.run(
        [sys.executable, "-I", "-B", "-c", HARNESS, json.dumps(cfg)],
        cwd=BACKEND, env=env, capture_output=True, text=True, timeout=120, check=False,
    )
    assert done.returncode == 0, done.stderr[-2000:]
    result = json.loads(done.stdout.strip().splitlines()[-1])
    assert result == {
        "code": 0, "anthropic": False, "real": False, "touched": [], "control_seen": 2, "attempts": [],
        "key_in_env": False, "key_in_settings": False, "no_bytecode": True,
    }
    assert paths.fixture.read_bytes() == rf.canonical_bytes(json.loads(CHANGED_RAW))


def test_t36_strict_equality() -> None:
    assert not rf.strict_equal(1, 1.0) and not rf.strict_equal(1, True) and not rf.strict_equal(1.0, True)
    assert not rf.strict_equal({"a": 1, "b": 2}, {"b": 2, "a": 1})
    assert not rf.strict_equal([1, 2], [2, 1]) and not rf.strict_equal([1], [1, 1])
    assert rf.strict_equal({"a": [1, {"b": None}]}, {"a": [1, {"b": None}]})
    value = rf.strict_parse(FIXTURE_TEXT.encode())
    assert rf.strict_equal(rf.strict_parse(rf.canonical_bytes(value)), value)
    assert rf.canonical_bytes(value) == FIXTURE_TEXT.encode()


# === T37: paths, links and junctions (D17) ================================================


def test_t37_production_paths() -> None:
    assert rf.BACKEND_DIR == Path(rf.__file__).resolve().parents[1] == BACKEND
    assert rf.RECORDINGS_DIR == BACKEND / "recordings"
    assert rf.FIXTURE_PATH == SAMPLES_DIR / DEMO_FIXTURE and rf.SAMPLE_PATH == SAMPLES_DIR / SAMPLE_PDF


def test_t37_recordings_folder_is_a_file(paths: Paths) -> None:
    paths.recordings.write_bytes(b"not a folder")
    console = Console()
    assert do_record(paths, console, settings_loader=boom, runner_builder=boom) == rf.EXIT_REFUSED
    assert "not a folder" in console.text and paths.recordings.read_bytes() == b"not a folder"


def _symlink(target: Path, link: Path, directory: bool) -> None:
    try:
        os.symlink(target, link, target_is_directory=directory)
    except (OSError, NotImplementedError) as error:
        pytest.skip(f"cannot create a symbolic link on this platform: {type(error).__name__}")


def test_t37_recordings_folder_symlink(paths: Paths, tmp_path: Path) -> None:
    target = tmp_path / "elsewhere"
    target.mkdir()
    _symlink(target, paths.recordings, True)
    console = Console()
    assert do_record(paths, console, settings_loader=boom, runner_builder=boom) == rf.EXIT_REFUSED
    assert "link, junction or reparse point" in console.text and os.listdir(target) == []


@pytest.mark.skipif(sys.platform != "win32", reason="junctions exist only on Windows")
def test_t37_recordings_folder_junction(paths: Paths, tmp_path: Path) -> None:
    import _winapi

    target = tmp_path / "elsewhere"
    target.mkdir()
    _winapi.CreateJunction(str(target), str(paths.recordings))
    console = Console()
    assert do_record(paths, console, settings_loader=boom, runner_builder=boom) == rf.EXIT_REFUSED
    assert "link, junction or reparse point" in console.text and os.listdir(target) == []


def test_t37_reparse_point_attribute(tmp_path: Path) -> None:
    class ReparseFS(rf.FileSystem):
        def lstat(self, path: Path) -> Any:
            return SimpleNamespace(st_mode=stat.S_IFDIR | 0o755, st_file_attributes=0x400)

    with pytest.raises(rf._Stop) as stopped:
        rf._check_entry(ReparseFS(), tmp_path, "dir", "recordings folder")
    assert stopped.value.exit_code == rf.EXIT_REFUSED and "reparse point" in stopped.value.message


def test_t37_samples_folder_reparse_attribute(paths: Paths) -> None:
    """D17 checks the samples folder itself (R402-06); deterministic, all platforms."""

    class FolderFS(rf.FileSystem):
        def lstat(self, path: Path) -> Any:
            info = super().lstat(path)
            if Path(path) == paths.sample.parent:
                return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=0x400)
            return info

    console = Console()
    assert do_record(paths, console, settings_loader=boom, runner_builder=boom, fs=FolderFS()) == rf.EXIT_REFUSED
    assert "samples folder is a link, junction or reparse point" in console.text and recorded(paths) == []


def _linked_samples_folder(paths: Paths, tmp_path: Path, kind: str) -> Path:
    link = tmp_path / "samples-link"
    if kind == "junction":
        import _winapi

        _winapi.CreateJunction(str(paths.sample.parent), str(link))
    else:
        _symlink(paths.sample.parent, link, True)
    return link / SAMPLE_PDF


@pytest.mark.parametrize(
    "kind",
    [
        pytest.param("junction", marks=pytest.mark.skipif(sys.platform != "win32", reason="junctions exist only on Windows")),
        "symlink",
    ],
)
def test_t37_samples_folder_linked(paths: Paths, tmp_path: Path, kind: str) -> None:
    sample = _linked_samples_folder(paths, tmp_path, kind)
    console = Console()
    assert do_record(paths, console, sample_path=sample, settings_loader=boom, runner_builder=boom) == rf.EXIT_REFUSED
    assert "samples folder is a link, junction or reparse point" in console.text and recorded(paths) == []


def test_t37_candidate_symlink(paths: Paths, tmp_path: Path) -> None:
    real = make_candidate(tmp_path / "other", CHANGED_RAW)
    paths.recordings.mkdir()
    _symlink(real, paths.recordings / CANDIDATE, False)
    (paths.recordings / METADATA).write_bytes(_meta_path(real).read_bytes())
    before = paths.fixture.read_bytes()
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, paths.recordings / CANDIDATE) == rf.EXIT_REFUSED
    assert "link" in console.text and paths.fixture.read_bytes() == before


@pytest.mark.parametrize("form", ["outside", "dotdot"])
def test_t37_candidate_outside_folder(paths: Paths, tmp_path: Path, form: str) -> None:
    paths.recordings.mkdir()
    outside = make_candidate(tmp_path / "backend" / "other", CHANGED_RAW)
    argument = outside if form == "outside" else paths.recordings / ".." / "other" / CANDIDATE
    before = paths.fixture.read_bytes()
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, argument) == rf.EXIT_REFUSED
    assert "not directly inside the recordings folder" in console.text and paths.fixture.read_bytes() == before


def test_t37_fixture_symlink(paths: Paths, tmp_path: Path) -> None:
    target = tmp_path / "real-fixture.json"
    target.write_bytes(paths.fixture.read_bytes())
    paths.fixture.unlink()
    _symlink(target, paths.fixture, False)
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, candidate) == rf.EXIT_REFUSED
    assert "fixture is a link" in console.text and target.read_bytes() == FIXTURE_TEXT.encode()


# === T38: privacy (RF24) ==================================================================


class Lines(logging.Handler):
    def __init__(self) -> None:
        super().__init__()
        self.lines: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.lines.append(record.getMessage())


@pytest.fixture
def handlers() -> Iterator[tuple[Lines, Lines]]:
    ai, errors = Lines(), Lines()
    logging.getLogger("app.ai").addHandler(ai)
    logging.getLogger("app.errors").addHandler(errors)
    yield ai, errors
    logging.getLogger("app.ai").removeHandler(ai)
    logging.getLogger("app.errors").removeHandler(errors)


def _no_leak(texts: list[str]) -> None:
    joined = "\n".join(texts)
    assert MARKER not in joined and FAKE_KEY not in joined and "Traceback" not in joined


@pytest.mark.parametrize(
    ("generate", "code"),
    [((200, message((MARKER_RAW,))), rf.EXIT_OK), ((200, message((variant(lambda d: (_marker(d), _four(d))),))), rf.EXIT_PASS_FAILED)],
    ids=["success", "gate-failure"],
)
def test_t38_privacy_real_connector(
    paths: Paths,
    real_settings: Settings,
    real_server: Callable[[Server], Server],
    handlers: tuple[Lines, Lines],
    capsys: pytest.CaptureFixture[str],
    generate: Any,
    code: int,
) -> None:
    real_server(Server(generate=generate))
    console = Console("RECORD")
    assert real_record(paths, console, real_settings) == code
    ai, errors = handlers
    assert any("call=count" in line for line in ai.lines) and any("call=generate" in line for line in ai.lines)
    assert errors.lines == []
    captured = capsys.readouterr()
    meta = (paths.recordings / METADATA).read_text(encoding="utf-8") if code == rf.EXIT_OK else ""
    _no_leak([console.text, captured.out, captured.err, *ai.lines, meta])


@pytest.mark.parametrize("where", ["generate", "count"])
def test_t38_privacy_connector_errors(
    paths: Paths,
    real_settings: Settings,
    real_server: Callable[[Server], Server],
    handlers: tuple[Lines, Lines],
    capsys: pytest.CaptureFixture[str],
    where: str,
) -> None:
    """A provider error carrying markers leaks nowhere (R402-08, T16/T17 paths)."""
    body = (500, error_body("api_error", f"{MARKER} {FAKE_KEY}"))
    real_server(Server(count=body) if where == "count" else Server(generate=body))
    console = Console("RECORD")
    assert real_record(paths, console, real_settings) == rf.EXIT_PASS_FAILED
    ai, errors = handlers
    assert any(f"call={where}" in line for line in ai.lines) and errors.lines == []
    captured = capsys.readouterr()
    _no_leak([console.text, captured.out, captured.err, *ai.lines])
    assert recorded(paths) == []


def test_t38_privacy_exceptions(paths: Paths, real_settings: Settings, handlers: tuple[Lines, Lines], capsys: pytest.CaptureFixture[str]) -> None:
    console = Console("RECORD")
    builder = fake_builder(Raising("generate", ValueError(f"{MARKER} {FAKE_KEY}")))
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=builder) == rf.EXIT_UNVERIFIED
    assert "internal error: ValueError" in console.text
    captured = capsys.readouterr()
    _no_leak([console.text, captured.out, captured.err, *handlers[0].lines, *handlers[1].lines])
    assert handlers[1].lines == []


def test_t38_system_exit_not_swallowed(paths: Paths, real_settings: Settings) -> None:
    builder = fake_builder(Raising("generate", SystemExit(3)))
    with pytest.raises(SystemExit):
        do_record(paths, Console("RECORD"), settings_loader=lambda: real_settings, runner_builder=builder)


# === T39-T40: isolation, ignore rules and docstring =======================================


def test_t39_flag_starts_false() -> None:
    assert rf._RECORD_STARTED is False


def test_t40_gitignore_and_docstring() -> None:
    lines = (REPO / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "/backend/recordings/" in lines and "/samples/.*.promote-tmp" in lines
    doc = " ".join((rf.__doc__ or "").split())
    for text in (
        "python -m scripts.record_fixture record",
        "python -m scripts.record_fixture promote",
        "RECORD",
        "full SHA-256",
        "one token count",
        "one paid generation",
        "not a budget guarantee",
        "PowerShell or Windows Terminal",
    ):
        assert text in doc, text
    for code in ("- 0:", "- 2:", "- 3:", "- 4:", "- 5:"):
        assert code in doc, code


# === T42: the top-level interruption fallback (D12) =======================================


def _interrupt() -> bool:
    raise _InjectedInterrupt


def test_t42_before_any_change(paths: Paths) -> None:
    console = Console()
    assert do_record(paths, console, interactive=_interrupt, settings_loader=boom) == rf.EXIT_REFUSED
    assert "interrupted; nothing changed" in console.text
    console = Console()
    assert do_promote(paths, console, paths.recordings / CANDIDATE, interactive=_interrupt) == rf.EXIT_REFUSED
    assert "interrupted; nothing changed" in console.text


def test_t42_record_cleanup_interrupted(paths: Paths, real_settings: Settings) -> None:
    fs = ScriptedFS(fail_write=lambda path: OSError("disk full") if path.name.endswith(".meta.json") else None, unlink_exc=_InjectedInterrupt())
    console = Console("RECORD")
    builder = fake_builder(FakeConnector(raw_json=FIXTURE_TEXT))
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=builder, fs=fs) == rf.EXIT_UNVERIFIED
    assert "outcome could not be established" in console.text and "Traceback" not in console.text
    for name in recorded(paths):
        assert name in console.text


@pytest.mark.parametrize(
    "fs_options",
    [
        {"replace_script": [OSError("failed")], "post_replace_reads": [_InjectedInterrupt()]},
        {"post_replace_reads": [b"corrupt", _InjectedInterrupt()]},
    ],
    ids=["re-read-after-failed-replace", "restore-re-read"],
)
def test_t42_promotion_interrupted(paths: Paths, fs_options: dict[str, Any]) -> None:
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, candidate, fs=ScriptedFS(paths.fixture, **fs_options)) == rf.EXIT_UNVERIFIED
    assert "outcome could not be established" in console.text and str(paths.fixture) in console.text


@pytest.mark.parametrize("point", ["interactive", "record-cleanup", "promote-replace"])
def test_t42_system_exit_propagates(paths: Paths, real_settings: Settings, point: str) -> None:
    with pytest.raises(SystemExit):
        if point == "interactive":
            do_record(paths, Console(), interactive=lambda: (_ for _ in ()).throw(SystemExit(1)))
        elif point == "record-cleanup":
            fs = ScriptedFS(fail_write=lambda path: OSError("x") if path.name.endswith(".meta.json") else None, unlink_exc=SystemExit(1))
            builder = fake_builder(FakeConnector(raw_json=FIXTURE_TEXT))
            do_record(paths, Console("RECORD"), settings_loader=lambda: real_settings, runner_builder=builder, fs=fs)
        else:
            candidate = make_candidate(paths.recordings, CHANGED_RAW)
            fs = ScriptedFS(paths.fixture, replace_script=[SystemExit(1)])
            do_promote(paths, Console(sha(CHANGED_RAW.encode())), candidate, fs=fs)


# === Story 3.2: amendments A1, A2, A5, the CL1 message and SR36 ============================

ABSOLUTE_PATH = re.compile(r"[A-Za-z]:[\\/]|(?:^|[\s'\"(=])[\\/][^\s]", re.MULTILINE)


def _item_copy(item: dict[str, Any], number: int) -> dict[str, Any]:
    copy = json.loads(json.dumps(item))
    first_text = next(key for key in copy if key != "pages")
    copy[first_text] = f"{copy[first_text]} (ekstra {number})"
    return copy


def _cited_elsewhere(data: dict[str, Any], kind: str, index: int) -> bool:
    entries = [data["summary"], *data["flashcards"], *data["quiz"], *data["key_concepts"]]
    removed = data[kind][index]
    others = {page for entry in entries if entry is not removed for page in entry["pages"]}
    return set(removed["pages"]) <= others


def sized(**counts: int) -> str:
    """The frozen base with the given list sizes (the others stay at 5); removals keep page coverage."""

    def change(data: dict[str, Any]) -> None:
        for kind, count in counts.items():
            items = data[kind]
            while len(items) > count:
                index = max(i for i in range(len(items)) if _cited_elsewhere(data, kind, i))
                items.pop(index)
            base = list(items)
            while len(items) < count:
                items.append(_item_copy(base[len(items) % len(base)], len(items) + 1))

    return variant(change)


def test_st1_frozen_test_data() -> None:
    raw = TEST_DATA.read_bytes()
    text = raw.replace(b"\r\n", b"\n")
    assert TEST_DATA.is_file() and TEST_DATA.resolve() != (SAMPLES_DIR / DEMO_FIXTURE).resolve()
    assert sha(text) == TEST_DATA_SHA256 and len(text) == 5680
    assert FIXTURE_TEXT == text.decode("utf-8")
    assert variant(lambda data: None) == FIXTURE_TEXT  # every variant helper starts from this text
    assert FakeConnector(raw_json=FIXTURE_TEXT).generate(_request()).raw_json == FIXTURE_TEXT


@pytest.mark.parametrize("kind", rf.ITEM_KINDS)
@pytest.mark.parametrize("count", [4, 5, 6])
def test_st2_c1_boundaries(kind: str, count: int) -> None:
    raw = sized(**{kind: count})
    assert len(json.loads(raw)[kind]) == count
    assert rf._c1(json.loads(raw)) is (count >= 5)
    checks = rf.compatibility(raw.encode(), _results_or_none(raw.encode()))
    assert {check for check, ok in checks.items() if not ok} == ({"C1", "C7"} if count == 4 else set())


def test_st2_c1_eight_seven_seven() -> None:
    raw = sized(flashcards=8, quiz=7, key_concepts=7)
    assert rf._c1(json.loads(raw)) is True
    checks = rf.compatibility(raw.encode(), _results_or_none(raw.encode()))
    assert {check for check, ok in checks.items() if not ok} == set()


def test_st3_minimum_constant() -> None:
    from app.pipeline import stage5_gates

    assert rf.MIN_ITEMS_PER_LIST == stage5_gates.MIN_ITEMS == 5


@pytest.mark.parametrize("kind", rf.ITEM_KINDS)
def test_st4_record_four_items_refused_by_gate3(paths: Paths, real_settings: Settings, kind: str) -> None:
    fake = FakeConnector(raw_json=sized(**{kind: 4}))
    console = Console("RECORD")
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=fake_builder(fake)) == rf.EXIT_PASS_FAILED
    assert "pass failed: ai_output_invalid" in console.text and recorded(paths) == []


def test_st5_record_eight_seven_seven(paths: Paths, real_settings: Settings) -> None:
    raw = sized(flashcards=8, quiz=7, key_concepts=7)
    console = Console("RECORD")
    builder = fake_builder(FakeConnector(raw_json=raw))
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=builder) == rf.EXIT_OK
    assert recorded(paths) == [CANDIDATE, METADATA]
    meta = json.loads((paths.recordings / METADATA).read_bytes())
    assert meta["item_counts"] == {"flashcards": 8, "quiz": 7, "key_concepts": 7}
    assert meta["compatibility"] == dict.fromkeys(rf.CHECK_NAMES, True)
    assert "FAIL" not in console.text


@pytest.mark.parametrize("kind", rf.ITEM_KINDS)
def test_st6_promote_four_items_refused(paths: Paths, kind: str) -> None:
    raw = sized(**{kind: 4})
    candidate = make_candidate(paths.recordings, raw)
    before = paths.fixture.read_bytes()
    console = Console(sha(raw.encode()))
    assert do_promote(paths, console, candidate) == rf.EXIT_REFUSED
    assert "fails the gates: ai_output_invalid" in console.text and paths.fixture.read_bytes() == before


@pytest.mark.parametrize("counts", [(6, 6, 6), (8, 7, 7)], ids=["6-6-6", "8-7-7"])
def test_st7_promote_larger_candidates(paths: Paths, counts: tuple[int, int, int]) -> None:
    raw = sized(**dict(zip(rf.ITEM_KINDS, counts, strict=True))).encode()
    candidate = make_candidate(paths.recordings, raw)
    console = Console(sha(raw))
    assert do_promote(paths, console, candidate) == rf.EXIT_OK
    assert paths.fixture.read_bytes() == rf.canonical_bytes(json.loads(raw))
    rf._demo_pass(DemoConnector(paths.fixture), SAMPLE_BYTES)
    flashcards, quiz, concepts = counts
    assert f"items: flashcards {flashcards}, quiz {quiz}, key_concepts {concepts}" in console.text


def test_st9a_record_names_files_only(paths: Paths, real_settings: Settings, tmp_path: Path) -> None:
    console = Console("RECORD")
    builder = fake_builder(FakeConnector(raw_json=FIXTURE_TEXT))
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=builder) == rf.EXIT_OK
    assert f"candidate written: {CANDIDATE}" in console.lines
    assert f"metadata written: {METADATA}" in console.lines
    assert "folder: backend/recordings/ (Git-ignored)" in console.lines
    assert str(tmp_path) not in console.text and not ABSOLUTE_PATH.search(console.text), console.text


def test_st9b_promote_names_file_only(paths: Paths, tmp_path: Path) -> None:
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, candidate) == rf.EXIT_OK
    assert "fixture replaced: demo-ai-output.json" in console.lines
    assert str(tmp_path) not in console.text and not ABSOLUTE_PATH.search(console.text), console.text


def test_st11_new_lines_are_private(paths: Paths, real_settings: Settings) -> None:
    console = Console("RECORD")
    builder = fake_builder(FakeConnector(raw_json=MARKER_RAW))
    assert do_record(paths, console, settings_loader=lambda: real_settings, runner_builder=builder) == rf.EXIT_OK
    candidate = paths.recordings / CANDIDATE
    (paths.recordings / METADATA).unlink()
    candidate.unlink()
    candidate = make_candidate(paths.recordings, MARKER_RAW)
    promote_console = Console(sha(MARKER_RAW.encode()))
    assert do_promote(paths, promote_console, candidate) == rf.EXIT_OK
    _no_leak([console.text, promote_console.text])


def test_st12_promotion_closing_message(paths: Paths) -> None:
    candidate = make_candidate(paths.recordings, CHANGED_RAW)
    console = Console(sha(CHANGED_RAW.encode()))
    assert do_promote(paths, console, candidate) == rf.EXIT_OK
    assert console.lines[-2:] == [
        "PROVENANCE.md and samples/demo-response.json are now out of date; the existing tests fail until Story 3.2",
        "updates the provenance note and regenerates the envelope; Story 3.3 then verifies the envelope independently.",
    ]
    assert "until Stories 3.2 and 3.3 update them" not in console.text
    assert any(line.startswith("new fixture SHA-256 (LF): ") for line in console.lines)


def test_st29_metadata_counts_never_decide(paths: Paths) -> None:
    raw = sized(flashcards=8, quiz=7, key_concepts=7).encode()
    default = make_candidate(paths.recordings, raw)
    assert json.loads(_meta_path(default).read_bytes())["item_counts"] == {"flashcards": 8, "quiz": 7, "key_concepts": 7}
    candidate = make_candidate(paths.recordings, raw, item_counts={"flashcards": 5, "quiz": 5, "key_concepts": 5})
    console = Console(sha(raw))
    assert do_promote(paths, console, candidate) == rf.EXIT_OK
    assert "items: flashcards 8, quiz 7, key_concepts 7" in console.text
