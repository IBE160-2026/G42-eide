"""Story 2.2: the cost gate and the paid-call counter (rows CG1–CG23 of the spec).

``Probe`` is a connector that records the order of its calls and can be told what to do.
"No paid call" always means both: zero ``generate`` calls and an unchanged counter. No
provider, no key, no network.
"""

import ast
import asyncio
import inspect
import json
import logging
import re
import threading
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import app.config as app_config
import app.pipeline.cost_gate as cost_gate
import app.pipeline.pass_guard as pass_guard
import app.pipeline.pass_runner as pass_runner
from app.api.errors import LOGGER_NAME
from app.application import create_app
from app.config import INVALID_SETTINGS_MESSAGE, Settings, SettingsRefused
from app.connectors.demo import DemoConnector
from app.contracts.connector import CONNECTOR_ERROR_CODES, ConnectorError, ConnectorReply, ConnectorRequest
from app.contracts.errors import MESSAGES
from app.contracts.responses import GenerationResponse
from app.pipeline.failures import PassFailure
from app.pipeline.pass_guard import PassGuard
from app.pipeline.pass_runner import PassRunner
from app.pipeline.stage3_prompt import read_generation_inputs
from app.samples import DEMO_RESPONSE, SAMPLES_DIR
from tests._fakes import FAKE_KEY
from tests._pdf import BROKEN_PDF, IMAGE, make_pdf

ORIGIN = "http://localhost:3000"
SECRET = "HEMMELIG"
REAL = {"ai_mode": "real", "anthropic_api_key": FAKE_KEY}
TXT = "Lager og innkjøp".encode()
MakeSettings = Callable[..., Settings]


def reply_json(pages: list[int], *, status: str = "ok", count: int = 5) -> str:
    def items(a: str, b: str) -> list[dict[str, Any]]:
        return [{a: f"{a} {n}", b: f"{b} {n}", "pages": pages} for n in range(1, count + 1)]

    return json.dumps(
        {
            "status": status,
            "summary": {"text": "Sammendrag", "pages": pages},
            "flashcards": items("front", "back"),
            "quiz": items("question", "answer"),
            "key_concepts": items("term", "explanation"),
        }
    )


def reply(raw: str | None = None, stop: Any = "complete") -> ConnectorReply:
    return ConnectorReply(raw_json=raw or reply_json([]), stop=stop, input_tokens=1, output_tokens=1)


def raiser(error: BaseException) -> Callable[..., Any]:
    def act(*args: Any, **kwargs: Any) -> Any:
        raise error

    return act


class Probe:
    """Records ``count``/``generate`` in order; each acts through a replaceable function."""

    def __init__(self, count: Any = 1000, generate: Any = None, events: list[str] | None = None) -> None:
        self.count = count if callable(count) else (lambda request: count)
        self.act = generate if callable(generate) else (lambda request: generate or reply())
        self.events = [] if events is None else events
        self.requests: list[ConnectorRequest] = []

    def count_input_tokens(self, request: ConnectorRequest) -> Any:
        self.events.append("count")
        self.requests.append(request)
        return self.count(request)

    def generate(self, request: ConnectorRequest) -> Any:
        self.events.append("generate")
        self.requests.append(request)
        return self.act(request)

    @property
    def counts(self) -> int:
        return self.events.count("count")

    @property
    def generates(self) -> int:
        return self.events.count("generate")


class Pass:
    """One runner, its guard and its probe; runs passes on plain text by default."""

    def __init__(self, settings: Settings, probe: Probe, guard: PassGuard | None = None) -> None:
        self.probe = probe
        self.guard = guard or PassGuard()
        self.runner = PassRunner(connector=probe, settings=settings, guard=self.guard)

    def run(self, doc: bytes = TXT, name: str = "f.txt", source: Any = "upload") -> GenerationResponse:
        inputs = read_generation_inputs(course_code=None, detail_level=None, output_language=None)
        return self.runner.run_pass(doc, name, inputs, source)

    def fails(self, *args: Any, **kwargs: Any) -> tuple[str, str | None]:
        with pytest.raises(PassFailure) as caught:
            self.run(*args, **kwargs)
        assert not self.guard.locked()
        return caught.value.code, caught.value.limit

    def seed(self, paid: int) -> None:
        """Bring the counter to ``paid`` the only way there is: under the lock."""
        assert self.guard.try_acquire()
        for _ in range(paid):
            assert self.guard.try_count_paid_call(10**9)
        self.guard.release()


@pytest.fixture
def real(make_settings: MakeSettings) -> Callable[..., Pass]:
    def build(probe: Probe | None = None, guard: PassGuard | None = None, **settings: Any) -> Pass:
        return Pass(make_settings(**(REAL | settings)), probe or Probe(), guard)

    return build


LIMIT = ("session_call_limit_reached", None)
TOKENS = ("file_too_large", "tokens")


def assert_no_paid_call(one: Pass, *, counts: int, paid: int = 0) -> None:
    assert (one.probe.generates, one.guard.paid_calls, one.probe.counts) == (0, paid, counts)
    assert not one.guard.locked()


# --- order (CG1) ----------------------------------------------------------------------------


@pytest.mark.parametrize("source", ["upload", "sample"])
@pytest.mark.parametrize(
    ("doc", "name", "pages"), [(make_pdf("Lager", "Vareflyt"), "f.pdf", [1, 2]), (TXT, "f.txt", [])], ids=["pdf", "txt"]
)
def test_cg1_order(
    real: Callable[..., Pass], monkeypatch: pytest.MonkeyPatch, doc: bytes, name: str, pages: list[int], source: str
) -> None:
    events: list[str] = []
    for stage in ("validate_bytes", "extract_document", "build_request", "validate_output", "respond"):

        def recorded(*args: Any, _stage: str = stage, _real: Any = getattr(pass_runner, stage), **kwargs: Any) -> Any:
            events.append(_stage)
            return _real(*args, **kwargs)

        monkeypatch.setattr(pass_runner, stage, recorded)
    one = real(Probe(generate=reply(reply_json(pages)), events=events))
    assert one.run(doc, name, source).mode == "real"
    assert events == [
        "validate_bytes", "extract_document", "build_request", "count", "generate", "validate_output", "respond",
    ]  # fmt: skip
    counted, generated = one.probe.requests
    assert counted is generated
    assert one.guard.paid_calls == 1
    assert not one.guard.locked()


# --- call cap (CG2–CG4, CG7, CG8) -----------------------------------------------------------


@pytest.mark.parametrize("source", ["upload", "sample"])
def test_cg2_cap_zero(real: Callable[..., Pass], source: str) -> None:
    one = real(ai_call_cap=0)
    for _ in range(3):
        assert one.fails(source=source) == LIMIT
        assert_no_paid_call(one, counts=0)


@pytest.mark.parametrize("cap", [1, 3])
def test_cg3_exact_and_exhausted_cap(real: Callable[..., Pass], cap: int) -> None:
    one = real(ai_call_cap=cap)
    for done in range(cap):
        assert one.guard.paid_calls == done
        one.run()
    for _ in range(2):
        assert one.fails() == LIMIT
        assert (one.probe.counts, one.probe.generates, one.guard.paid_calls) == (cap, cap, cap)


@pytest.mark.parametrize(("seed", "allowed"), [(0, True), (4, True), (5, False), (6, False), (50, False)])
def test_cg4_around_the_cap(real: Callable[..., Pass], seed: int, allowed: bool) -> None:
    one = real(ai_call_cap=5)
    one.seed(seed)
    if allowed:
        one.run()
        assert (one.probe.events, one.guard.paid_calls) == (["count", "generate"], seed + 1)
    else:
        assert one.fails() == LIMIT
        assert_no_paid_call(one, counts=0, paid=seed)


@pytest.mark.parametrize("count", [10**6, raiser(ConnectorError("ai_unavailable")), -1, 1], ids=["over", "fails", "bad", "ok"])
def test_cg7_the_cap_comes_first(real: Callable[..., Pass], count: Any) -> None:
    one = real(Probe(count=count), ai_call_cap=2)
    one.seed(2)
    assert one.fails() == LIMIT
    assert_no_paid_call(one, counts=0, paid=2)


@pytest.mark.parametrize(
    ("doc", "name", "expected"),
    [
        (b"\x89PNG\r\n\x1a\n", "f.txt", ("unsupported_file_type", None)),
        (b"\xff\xfe", "f.txt", ("bad_text_encoding", None)),
        (BROKEN_PDF, "f.pdf", ("unreadable_file", None)),
        (make_pdf("en", "to", "tre"), "f.pdf", ("file_too_large", "pages")),
        (make_pdf(IMAGE), "f.pdf", ("no_extractable_text", None)),
        (b"  ", "f.txt", ("no_extractable_text", None)),
        (b"a" * 101, "f.txt", ("file_too_large", "characters")),
    ],
)
def test_cg8_earlier_refusals(real: Callable[..., Pass], doc: bytes, name: str, expected: tuple[str, str | None]) -> None:
    one = real(max_pdf_pages=2, max_text_chars=100)
    assert one.fails(doc, name) == expected
    assert_no_paid_call(one, counts=0)


def test_cg8_stage3_error_and_busy_lock(real: Callable[..., Pass], monkeypatch: pytest.MonkeyPatch) -> None:
    busy = real()
    assert busy.guard.try_acquire()
    with pytest.raises(PassFailure) as caught:
        busy.run()
    assert caught.value.code == "generation_in_progress"
    assert busy.guard.locked()  # still its owner's
    busy.guard.release()
    assert_no_paid_call(busy, counts=0)

    one = real()
    monkeypatch.setattr(pass_runner, "build_request", raiser(RuntimeError("stage 3")))
    with pytest.raises(RuntimeError, match="stage 3"):
        one.run()
    assert_no_paid_call(one, counts=0)


# --- token ceiling (CG5, CG6) ---------------------------------------------------------------

BOUNDS: list[tuple[dict[str, int], int, bool]] = [
    ({}, 0, True),
    ({}, 58_999, True),
    ({}, 59_000, True),
    ({}, 59_001, False),
    ({}, 60_000, False),
    ({}, 10**9, False),
    ({"max_input_tokens": 10, "ai_token_margin": 3}, 7, True),
    ({"max_input_tokens": 10, "ai_token_margin": 3}, 8, False),
    ({"max_input_tokens": 10, "ai_token_margin": 10}, 0, True),
    ({"max_input_tokens": 10, "ai_token_margin": 10}, 1, False),
    ({"max_input_tokens": 10, "ai_token_margin": 11}, 0, False),
]


@pytest.mark.parametrize("source", ["upload", "sample"])
@pytest.mark.parametrize(("settings", "count", "allowed"), BOUNDS)
def test_cg5_cg6_token_boundaries(
    real: Callable[..., Pass], settings: dict[str, int], count: int, allowed: bool, source: str
) -> None:
    one = real(Probe(count=count), **settings)
    if allowed:
        one.run(source=source)
        assert (one.probe.events, one.guard.paid_calls) == (["count", "generate"], 1)
    else:
        assert one.fails(source=source) == TOKENS
        assert_no_paid_call(one, counts=1)


# --- counting failures (CG9, CG10, CG14) ----------------------------------------------------


def bad_code_error() -> ConnectorError:
    error = ConnectorError("ai_unavailable")
    error.code = SECRET  # type: ignore[assignment]
    return error


@pytest.mark.parametrize("error", [*map(ConnectorError, CONNECTOR_ERROR_CODES), bad_code_error()], ids=[*CONNECTOR_ERROR_CODES, "invalid"])
def test_cg9_counting_failure(real: Callable[..., Pass], error: ConnectorError) -> None:
    one = real(Probe(count=raiser(error)))
    with pytest.raises(PassFailure) as caught:
        one.run()
    assert (caught.value.code, caught.value.limit) == ("ai_unavailable", None)
    assert (caught.value.__context__, caught.value.__cause__) == (None, None)
    assert_no_paid_call(one, counts=1)


class SubInt(int):
    pass


@pytest.mark.parametrize("value", [None, True, False, 1.0, "1", -1, SubInt(1), [1]], ids=repr)
def test_cg10_malformed_count(real: Callable[..., Pass], value: Any) -> None:
    one = real(Probe(count=lambda request: value))
    with pytest.raises(TypeError) as caught:
        one.run()
    assert str(caught.value) == "connector must return a non-negative token count"
    assert_no_paid_call(one, counts=1)


@pytest.mark.parametrize("error", [RuntimeError("x"), OSError("x"), TimeoutError(), KeyboardInterrupt()], ids=repr)
def test_cg10_other_exceptions(real: Callable[..., Pass], error: BaseException) -> None:
    one = real(Probe(count=raiser(error)))
    with pytest.raises(type(error)) as caught:
        one.run()
    assert caught.value is error
    assert_no_paid_call(one, counts=1)


def test_cg14_refused_passes_cost_nothing(real: Callable[..., Pass]) -> None:
    one = real(ai_call_cap=1)
    for round_ in range(50):
        one.probe.count = (lambda r: 10**6) if round_ % 2 else raiser(ConnectorError("ai_rate_limited"))
        assert one.fails() == (TOKENS if round_ % 2 else ("ai_unavailable", None))
        assert_no_paid_call(one, counts=round_ + 1)
    one.probe.count = lambda request: 1000
    one.run()
    assert (one.probe.generates, one.guard.paid_calls) == (1, 1)


# --- what counts, and when (CG11–CG13, CG21) ------------------------------------------------


def test_cg11_counted_immediately_before_generate(real: Callable[..., Pass]) -> None:
    seen: list[tuple[str, int, bool]] = []
    one = real()

    def look(name: str, result: Any) -> Any:
        def act(request: ConnectorRequest) -> Any:
            seen.append((name, one.guard.paid_calls, one.guard.locked()))
            return result

        return act

    one.probe.count, one.probe.act = look("count", 1000), look("generate", reply())
    one.run()
    one.run()
    assert seen == [("count", 0, True), ("generate", 1, True), ("count", 1, True), ("generate", 2, True)]


def test_cg11_nothing_between_the_counter_and_generate(
    real: Callable[..., Pass], monkeypatch: pytest.MonkeyPatch
) -> None:
    one = real()
    methods = {"try_acquire": "acquire", "try_count_paid_call": "counter", "release": "release"}
    for name, event in methods.items():

        def recorded(*args: Any, _event: str = event, _real: Any = getattr(PassGuard, name)) -> Any:
            one.probe.events.append(_event)
            return _real(*args)

        monkeypatch.setattr(PassGuard, name, recorded)
    one.run()
    # One acquisition covers the cap check, the count, the counter and the generation.
    assert one.probe.events == ["acquire", "count", "counter", "generate", "release"]


OUTCOMES: dict[str, tuple[Any, Any]] = {
    "ai_unavailable": (raiser(ConnectorError("ai_unavailable")), "ai_unavailable"),
    "ai_rate_limited": (raiser(ConnectorError("ai_rate_limited")), "ai_rate_limited"),
    "ai_credits_exhausted": (raiser(ConnectorError("ai_credits_exhausted")), "ai_credits_exhausted"),
    "invalid code": (raiser(bad_code_error()), TypeError),
    "RuntimeError": (raiser(RuntimeError("x")), RuntimeError),
    "KeyboardInterrupt": (raiser(KeyboardInterrupt()), KeyboardInterrupt),
    "invalid reply": (lambda request: "text", TypeError),
    "length": (reply(stop="length"), "ai_output_invalid"),
    "refusal": (reply(stop="refusal"), "ai_output_invalid"),
    "invalid json": (reply("{"), "ai_output_invalid"),
    "too few": (reply(reply_json([], count=4)), "ai_output_invalid"),
    "insufficient": (reply(reply_json([], status="insufficient_content")), "insufficient_content"),
}


def run_outcome(one: Pass, expected: Any) -> None:
    if isinstance(expected, str):
        assert one.fails() == (expected, None)
    else:
        with pytest.raises(expected):
            one.run()
    assert not one.guard.locked()


@pytest.mark.parametrize("name", OUTCOMES)
def test_cg12_every_started_generation_counts(real: Callable[..., Pass], name: str) -> None:
    act, expected = OUTCOMES[name]
    one = real(Probe(generate=act))
    run_outcome(one, expected)
    assert (one.probe.events, one.guard.paid_calls) == (["count", "generate"], 1)


@pytest.mark.parametrize("name", OUTCOMES)
def test_cg13_user_retries_until_the_cap(real: Callable[..., Pass], name: str) -> None:
    act, expected = OUTCOMES[name]
    one = real(Probe(generate=act), ai_call_cap=3)
    for done in range(1, 4):
        run_outcome(one, expected)
        assert (one.probe.generates, one.guard.paid_calls) == (done, done)
    assert one.fails() == LIMIT
    assert (one.probe.counts, one.probe.generates, one.guard.paid_calls) == (3, 3, 3)


def test_cg21_cap_reached_while_counting(real: Callable[..., Pass]) -> None:
    one = real(ai_call_cap=1)

    def count(request: ConnectorRequest) -> int:
        assert one.guard.try_count_paid_call(1)
        return 1000

    one.probe.count = count
    assert one.fails() == LIMIT
    assert_no_paid_call(one, counts=1, paid=1)


# --- demo mode (CG15) -----------------------------------------------------------------------


@pytest.mark.parametrize("source", ["upload", "sample"])
def test_cg15_demo_skips_gate_and_counter(
    make_settings: MakeSettings, monkeypatch: pytest.MonkeyPatch, source: str
) -> None:
    monkeypatch.setattr(pass_runner, "check_cost_gate", raiser(AssertionError("gate in demo mode")))
    monkeypatch.setattr(PassGuard, "try_count_paid_call", raiser(AssertionError("counter in demo mode")))
    one = Pass(make_settings(ai_call_cap=0, max_input_tokens=1), Probe(count=raiser(ConnectorError("ai_unavailable"))))
    for _ in range(3):
        assert one.run(source=source).mode == "demo"
    assert (one.probe.events, one.guard.paid_calls) == (["generate"] * 3, 0)


def test_cg15_demo_routes_leave_the_counter(make_settings: MakeSettings, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(DemoConnector, "count_input_tokens", raiser(AssertionError("counted in demo mode")))
    application = create_app(make_settings(ai_call_cap=0, max_input_tokens=1))
    guard = application.state.pass_guard
    with TestClient(application) as client:
        first = client.post("/api/demo")
        assert first.status_code == 200
        assert first.json() == json.loads((SAMPLES_DIR / DEMO_RESPONSE).read_text(encoding="utf-8"))
        assert client.get("/api/demo/sample.pdf").status_code == 200
        assert client.get("/api/status").status_code == 200
        refused = client.post("/api/generate", files={"file": ("f.txt", TXT)})
        assert refused.json()["error_code"] == "demo_mode_no_uploads"
    assert guard.paid_calls == 0


# --- settings and what leaves the backend (CG16, CG17) --------------------------------------


@pytest.mark.parametrize(
    ("name", "value", "expected"),
    [("AI_CALL_CAP", v, int(v)) for v in ("0", "1", "20")] + [("AI_TOKEN_MARGIN", v, int(v)) for v in ("1", "1000")],
)
def test_cg16_accepted(
    monkeypatch: pytest.MonkeyPatch, make_settings: MakeSettings, name: str, value: str, expected: int
) -> None:
    monkeypatch.setenv(name, value)
    assert getattr(make_settings(), name.lower()) == expected


def test_cg16_defaults(make_settings: MakeSettings) -> None:
    settings = make_settings()
    assert (settings.ai_call_cap, settings.ai_token_margin, settings.max_input_tokens) == (20, 1000, 60000)


POSITIVE = ["AI_TOKEN_MARGIN", "MAX_INPUT_TOKENS", "AI_MAX_TOKENS", "MAX_UPLOAD_BYTES", "MAX_UPLOAD_OVERHEAD_BYTES", "MAX_PDF_PAGES", "MAX_TEXT_CHARS"]


@pytest.mark.parametrize(
    ("name", "value"),
    [("AI_CALL_CAP", v) for v in ("-1", "-20", "1.5", "ingen", "")] + [(n, v) for n in POSITIVE for v in ("0", "-1", "1.5")],
)
def test_cg16_refused(monkeypatch: pytest.MonkeyPatch, make_settings: MakeSettings, name: str, value: str) -> None:
    monkeypatch.setenv(name, value)
    with pytest.raises(SettingsRefused) as refusal:
        make_settings()
    assert str(refusal.value) == INVALID_SETTINGS_MESSAGE


# Values that occur nowhere else, so finding one in a reply or a log is a leak.
DISTINCT = {"ai_call_cap": 77_003, "ai_token_margin": 81_017, "max_input_tokens": 93_019}


def real_app(make_settings: MakeSettings, probe: Probe, **settings: Any) -> FastAPI:
    application = create_app(make_settings(**(REAL | settings)))
    application.state.generate_runner = PassRunner(
        connector=probe, settings=application.state.settings, guard=application.state.pass_guard
    )
    return application


def upload(client: TestClient, data: bytes = TXT, name: str = "f.txt", course: str = "") -> Any:
    return client.post("/api/generate", files={"file": (name, data)}, data={"course_code": course}, headers={"Origin": ORIGIN})


def test_cg17_status_is_unchanged(make_settings: MakeSettings) -> None:
    with TestClient(create_app(make_settings(**(REAL | DISTINCT)))) as changed, TestClient(create_app(make_settings(**REAL))) as default:
        assert changed.get("/api/status").json() == default.get("/api/status").json()
        assert set(default.get("/api/status").json()["limits"]) == {"max_upload_bytes", "max_pdf_pages", "max_text_chars"}


# --- privacy (CG18) and HTTP (CG22) ---------------------------------------------------------

COUNT = 65_027
PAID = 4_111
HTTP_CASES: dict[str, tuple[Probe, dict[str, Any], int, str | None, str | None]] = {
    "success": (Probe(count=5), {}, 200, None, None),
    "cap": (Probe(), {"ai_call_cap": PAID}, 503, "session_call_limit_reached", None),
    "tokens": (Probe(count=COUNT), {}, 413, "file_too_large", "tokens"),
    "count fails": (Probe(count=raiser(ConnectorError("ai_credits_exhausted"))), {}, 502, "ai_unavailable", None),
    "malformed": (Probe(count=lambda r: SECRET), {}, 500, "internal_error", None),
    "count raises": (Probe(count=raiser(RuntimeError(f"{SECRET} {COUNT}"))), {}, 500, "internal_error", None),
    "generate fails": (Probe(count=5, generate=raiser(ConnectorError("ai_rate_limited"))), {}, 429, "ai_rate_limited", None),
}


@pytest.fixture
def records(caplog: pytest.LogCaptureFixture) -> Iterator[Callable[[], list[logging.LogRecord]]]:
    caplog.set_level(logging.DEBUG)
    error_logger = logging.getLogger(LOGGER_NAME)
    added = caplog.handler not in error_logger.handlers
    if added:
        error_logger.addHandler(caplog.handler)
    yield lambda: [r for r in caplog.records if r.name.split(".")[0] == "app"]
    if added:
        error_logger.removeHandler(caplog.handler)


@pytest.mark.parametrize("case", HTTP_CASES)
def test_cg17_cg18_cg22_http(
    make_settings: MakeSettings,
    records: Callable[[], list[logging.LogRecord]],
    capfd: pytest.CaptureFixture[str],
    case: str,
) -> None:
    template, settings, status, code, limit = HTTP_CASES[case]
    probe = Probe(count=template.count, generate=template.act)
    application = real_app(make_settings, probe, **(DISTINCT | settings))
    guard = application.state.pass_guard
    assert guard.try_acquire()
    for _ in range(PAID):
        assert guard.try_count_paid_call(10**9)
    guard.release()
    with TestClient(application, raise_server_exceptions=False) as client:
        response = upload(client, f"{SECRET} {TXT.decode()}".encode(), f"{SECRET}.txt", SECRET)
    paid = status in (200, 429)
    assert (probe.generates, guard.paid_calls) == (int(paid), PAID + int(paid))
    assert probe.counts == (0 if case == "cap" else 1)
    assert not guard.locked()

    logged = records()
    output = capfd.readouterr()
    if code is None:
        assert response.status_code == 200 and set(response.json()) == {"mode", "results", "skipped_pages"}
        assert logged == []
    else:
        body = response.json()
        assert response.status_code == status
        assert body.pop("reference_id", "") == "" or code == "internal_error"
        assert body == {"error_code": code, "message": MESSAGES[code]} | ({"limit": limit} if limit else {})  # type: ignore[index]
        assert len(logged) == 1 and logged[0].name == LOGGER_NAME
        assert re.fullmatch(rf"stage=api code={code} duration_ms=\d+( reference_id=[0-9a-f]{{8}})?", logged[0].getMessage())
    text = " ".join([response.text, output.out, output.err, *(r.getMessage() for r in logged)])
    text = re.sub(r"duration_ms=\d+|\"?reference_id\"?[=:]\s*\"?[0-9a-f]{8}", "", text)
    for value in (SECRET, *map(str, DISTINCT.values()), str(COUNT), str(PAID), str(PAID + 1)):
        assert value not in text, value


def step5_refusal(one: Pass) -> None:
    """Make the cap be reached while this pass counts (D2 step 5)."""

    def count(request: ConnectorRequest) -> int:
        while one.guard.try_count_paid_call(1):
            pass
        return COUNT - 30_000

    one.probe.count = count


QUIET: dict[str, tuple[Any, dict[str, Any], Any, int]] = {
    "success": (COUNT - 30_000, {}, None, 1),
    "cap": (1, {"ai_call_cap": 0}, PassFailure, 0),
    "tokens": (COUNT, {}, PassFailure, 0),
    "count fails": (raiser(ConnectorError("ai_unavailable")), {}, PassFailure, 0),
    "malformed": (lambda request: SECRET, {}, TypeError, 0),
    "count raises": (raiser(RuntimeError(SECRET)), {}, RuntimeError, 0),
    "step 5": (1, {"ai_call_cap": 1}, PassFailure, 1),
}


@pytest.mark.parametrize("case", QUIET)
def test_cg18_gate_and_counter_never_log_or_keep(
    real: Callable[..., Pass], caplog: pytest.LogCaptureFixture, capfd: pytest.CaptureFixture[str], case: str
) -> None:
    caplog.set_level(logging.DEBUG)
    count, settings, error, paid = QUIET[case]
    one = real(Probe(count=count), **settings)
    if case == "step 5":
        step5_refusal(one)

    def state() -> list[dict[str, int]]:
        holders = (cost_gate, pass_guard, pass_runner, PassGuard, PassRunner, one.runner)
        return [{key: id(value) for key, value in vars(holder).items()} for holder in holders]

    before = state()
    document = f"{SECRET} {TXT.decode()}".encode()
    if error is None:
        one.run(document)
    else:
        with pytest.raises(error):
            one.run(document)
    # Neither keeps the request or the count: nothing but the counter's own value changes.
    assert state() == before
    assert set(vars(one.guard)) == {"_lock", "_paid_calls"}
    assert (one.guard.paid_calls, one.guard.locked()) == (paid, False)
    assert caplog.records == []  # every logger, not only the app's
    output = capfd.readouterr()
    assert output.out + output.err == ""


def multipart() -> bytes:
    return b'--X\r\nContent-Disposition: form-data; name="file"; filename="f.txt"\r\n\r\n' + TXT + b"\r\n--X--\r\n"


def test_cg22_client_leaves_while_counting(make_settings: MakeSettings) -> None:
    entered, go = threading.Event(), threading.Event()

    def count(request: ConnectorRequest) -> int:
        entered.set()
        assert go.wait(10)
        return 1000

    probe = Probe(count=count)
    application = real_app(make_settings, probe)
    guard = application.state.pass_guard

    async def scenario() -> None:
        script = iter([{"type": "http.request", "body": multipart(), "more_body": False}])

        async def receive() -> dict[str, Any]:
            return next(script, {"type": "http.disconnect"})

        async def send(message: dict[str, Any]) -> None:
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
            assert guard.locked() and guard.paid_calls == 0
        finally:
            go.set()
        await asyncio.gather(task, return_exceptions=True)
        for _ in range(500):
            if not guard.locked():
                break
            await asyncio.sleep(0.01)

    asyncio.run(scenario())
    assert (probe.events, guard.paid_calls, guard.locked()) == (["count", "generate"], 1, False)


# --- concurrency (CG19) ---------------------------------------------------------------------


@pytest.mark.parametrize("attempt", range(5))
def test_cg19_threads_released_together(real: Callable[..., Pass], attempt: int) -> None:
    one = real(ai_call_cap=1)
    barrier = threading.Barrier(8)
    codes: list[str] = []

    def work(source: str) -> None:
        barrier.wait(10)
        try:
            one.run(source=source)
            codes.append("ok")
        except PassFailure as failure:
            codes.append(failure.code)

    threads = [threading.Thread(target=work, args=(("upload", "sample")[i % 2],)) for i in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(20)
    assert len(codes) == 8 and codes.count("ok") == 1
    assert set(codes) <= {"ok", "generation_in_progress", "session_call_limit_reached"}
    assert (one.probe.generates, one.guard.paid_calls) == (1, 1)
    assert one.fails() == LIMIT
    assert one.probe.events == ["count", "generate"]  # no refusal counted anything


@pytest.mark.parametrize("held", ["count", "generate"])
@pytest.mark.parametrize("first", ["upload", "sample"])
def test_cg19_held_pass_blocks_every_other(real: Callable[..., Pass], held: str, first: str) -> None:
    entered, go = threading.Event(), threading.Event()

    def hold(result: Any) -> Callable[[ConnectorRequest], Any]:
        def act(request: ConnectorRequest) -> Any:
            entered.set()
            assert go.wait(10)
            return result

        return act

    probe = Probe(count=hold(1000)) if held == "count" else Probe(generate=hold(reply()))
    one = real(probe, ai_call_cap=1)
    other = real(Probe(), one.guard, ai_call_cap=1)  # a second runner on the same guard
    done: list[Any] = []
    thread = threading.Thread(target=lambda: done.append(one.run(source=first)))
    thread.start()
    try:
        assert entered.wait(10)
        for source in ("upload", "sample"):
            for runner in (one, other):
                with pytest.raises(PassFailure) as caught:
                    runner.run(source=source)
                assert caught.value.code == "generation_in_progress"
        assert one.guard.paid_calls == (0 if held == "count" else 1)
    finally:
        go.set()
        thread.join(20)
    assert len(done) == 1
    assert other.fails() == LIMIT
    assert one.fails() == LIMIT
    assert (probe.events, other.probe.events, one.guard.paid_calls) == (["count", "generate"], [], 1)


# --- the counter itself and the wording (CG20) ----------------------------------------------


def test_cg20_counter_needs_the_lock() -> None:
    guard = PassGuard()
    with pytest.raises(RuntimeError):
        guard.try_count_paid_call(5)
    assert guard.paid_calls == 0
    assert guard.try_acquire()
    assert [guard.try_count_paid_call(0), guard.paid_calls] == [False, 0]
    assert [guard.try_count_paid_call(1), guard.paid_calls] == [True, 1]
    assert [guard.try_count_paid_call(1), guard.paid_calls] == [False, 1]
    assert [guard.try_count_paid_call(0), guard.paid_calls] == [False, 1]
    assert [guard.try_count_paid_call(3), guard.try_count_paid_call(3), guard.try_count_paid_call(3)] == [True, True, False]
    guard.release()
    assert guard.paid_calls == 3  # releasing the lock does not reset it
    with pytest.raises(RuntimeError):
        guard.try_count_paid_call(5)
    assert guard.paid_calls == 3


def test_cg20_read_only_and_independent() -> None:
    first, second = PassGuard(), PassGuard()
    with pytest.raises(AttributeError):
        first.paid_calls = 5  # type: ignore[misc]
    assert first.try_acquire() and first.try_count_paid_call(1)
    assert (first.paid_calls, second.paid_calls) == (1, 0)


def test_cg20_wording() -> None:
    documented = [cost_gate, cost_gate.check_cost_gate, pass_guard, PassGuard.try_count_paid_call]
    for item in documented:
        assert "spending safeguard" in " ".join((item.__doc__ or "").lower().split()), item
    for module in (cost_gate, pass_guard, pass_runner):
        source = " ".join(inspect.getsource(module).lower().split())
        assert "budget guarantee" not in source and "guarantee" not in source
    assert "budget guarantee" not in " ".join(inspect.getsource(app_config).lower().split())


# --- wiring and imports (CG23) --------------------------------------------------------------


@pytest.mark.parametrize("mode", [{}, REAL], ids=["demo", "real"])
def test_cg23_app_wiring(make_settings: MakeSettings, mode: dict[str, Any]) -> None:
    application = create_app(make_settings(**mode))
    assert type(application.state.pass_guard) is PassGuard
    assert application.state.pass_guard.paid_calls == 0
    assert (application.state.generate_runner is None) == (not mode)
    if not mode:
        assert application.state.demo_runner._guard is application.state.pass_guard


def test_cg23_imports() -> None:
    tree = ast.parse(Path(cost_gate.__file__).read_text(encoding="utf-8"))
    assert not [node for node in ast.walk(tree) if isinstance(node, ast.Import)]
    modules = [node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
    assert modules
    assert all(m == "app.config" or m.startswith(("app.contracts.", "app.pipeline.")) for m in modules), modules
