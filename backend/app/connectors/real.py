"""The real connector: the Anthropic Claude API (Story 2.3; AD-4, AD-5, AD-6, AD-9).

The only module that imports the provider SDK. ``build_real_runner`` in ``application.py``
imports it in real mode only and puts it behind the spending safeguards (Story 2.2), which
follow the settings, not the connector. So the connector refuses demo settings, and it must
be given the same ``Settings`` object as its runner.

One call makes one HTTP request: no SDK retry and no redirect, because either would send the
document, and possibly a paid request, outside the paid-call counter. Counting and generating
send the same token-bearing payload; generating only adds ``max_tokens``.

The timeouts limit each network operation; they are not a deadline for the whole call.

Privacy: an SDK exception holds the key, the document and the provider's reply. None leaves
this module: only a code is raised, after the ``except`` clause has ended and outside the
frame that held the payload. One ``app.ai`` line per call carries no content.
"""

import json
import logging
import time
from typing import Any

from anthropic import Anthropic, APIStatusError, DefaultHttpxClient, Timeout

from app.config import (
    INVALID_SETTINGS_MESSAGE,
    MISSING_KEY_MESSAGE,
    Settings,
    SettingsRefused,
    refuse_unsafe_sdk_environment,
)
from app.contracts.ai_output import AiOutput
from app.contracts.connector import ConnectorError, ConnectorErrorCode, ConnectorReply, ConnectorRequest, StopReason

PROVIDER = "anthropic"
BASE_URL = "https://api.anthropic.com"
EFFORTS = ("low", "medium", "high", "xhigh", "max")
CONNECT_TIMEOUT_SECONDS = 5.0

_logger = logging.getLogger("app.ai")

# Their DEBUG records hold whole requests.
_SDK_LOGGERS = ("anthropic", "httpx2", "httpcore2")

_STOPS: dict[str, StopReason] = {
    "end_turn": "complete",
    "max_tokens": "length",
    "model_context_window_exceeded": "length",
    "refusal": "refusal",
}

_SPEND_LIMIT_CODES = ("enforced_spend_limit_reached", "contract_spend_limit_reached")
# A 400 for a spend limit or an empty balance differs from a bad request only by its message.
# The last text is not in the provider's documentation (Q3).
_SPEND_LIMIT_MESSAGES = (
    "You have reached your specified API usage limits",
    "You have reached your specified workspace API usage limits",
    "Your credit balance is too low",
)


def _without_annotations(node: Any) -> Any:
    """The schema without ``title`` and ``description`` keywords (never a property's name)."""
    if isinstance(node, list):
        return [_without_annotations(item) for item in node]
    if not isinstance(node, dict):
        return node
    return {
        key: {name: _without_annotations(schema) for name, schema in value.items()}
        if key in ("properties", "$defs")
        else _without_annotations(value)
        for key, value in node.items()
        if key not in ("title", "description")
    }


SCHEMA: dict[str, Any] = _without_annotations(AiOutput.model_json_schema())


class _Malformed(Exception):
    """A 200 reply of another shape than documented; carries nothing."""


def _http_client(transport: Any = None) -> Any:
    """The production HTTP client; ``transport`` is a test seam."""
    extra = {} if transport is None else {"transport": transport}
    return DefaultHttpxClient(follow_redirects=False, trust_env=False, **extra)


def _client(settings: Settings, transport: Any) -> Anthropic | None:
    """The SDK client; ``None`` when the key or the environment (a proxy) is unusable.

    The key stays in this frame, which is gone when the refusal is raised.
    """
    secret = settings.anthropic_api_key
    key = "" if secret is None else secret.get_secret_value().strip()
    if not key or not all("!" <= char <= "~" for char in key):
        return None
    try:
        return Anthropic(
            api_key=key,
            base_url=BASE_URL,
            max_retries=0,
            open_telemetry={"traces": False, "propagation": False},
            http_client=_http_client(transport),
        )
    except Exception:
        return None


def _silence_sdk_loggers() -> None:
    for name in _SDK_LOGGERS:
        logger = logging.getLogger(name)
        logger.setLevel(logging.WARNING)
        logger.propagate = False
        if not any(type(handler) is logging.NullHandler for handler in logger.handlers):
            logger.addHandler(logging.NullHandler())


def _timeout(seconds: float) -> Timeout:
    return Timeout(seconds, connect=min(CONNECT_TIMEOUT_SECONDS, seconds))


def _count(value: object) -> int:
    if type(value) is not int or value < 0:
        raise _Malformed
    return value


def _read_envelope(response: Any) -> dict[str, Any]:
    """The reply's JSON object as sent. The SDK's own models leave some wrong types and convert
    others, so they are not used; every type is checked here. The bytes must be UTF-8 (the SDK
    would replace wrong ones). The AI's text stays unparsed.
    """
    envelope = json.loads(response.read().decode("utf-8"))
    if type(envelope) is not dict:
        raise _Malformed
    return envelope


def _read_reply(message: dict[str, Any]) -> ConnectorReply:
    reason = message.get("stop_reason")
    stop: StopReason = _STOPS.get(reason, "other") if type(reason) is str else "other"
    content, usage = message.get("content"), message.get("usage")
    if type(content) is not list or type(usage) is not dict:
        raise _Malformed
    texts: list[str] = []
    for block in content:
        if type(block) is not dict:
            raise _Malformed
        kind = block.get("type")
        if type(kind) is not str:
            raise _Malformed
        if kind == "text":
            text = block.get("text")
            if type(text) is not str:
                raise _Malformed
            texts.append(text)
        elif kind not in ("thinking", "redacted_thinking") and stop == "complete":
            stop = "other"
    cached = (usage.get("cache_creation_input_tokens"), usage.get("cache_read_input_tokens"))
    return ConnectorReply(
        raw_json="".join(texts),
        stop=stop,
        input_tokens=_count(usage.get("input_tokens")) + sum(_count(value) for value in cached if value is not None),
        output_tokens=_count(usage.get("output_tokens")),
    )


def _classify(error: Exception) -> tuple[ConnectorErrorCode, int | None]:
    """The code and HTTP status of a failed generation; never raises."""
    if not isinstance(error, APIStatusError) or type(error.status_code) is not int:
        return "ai_unavailable", None
    status = error.status_code
    body = error.body if isinstance(error.body, dict) else {}
    detail = body.get("error")
    detail = detail if isinstance(detail, dict) else {}
    extra = detail.get("details")
    extra = extra if isinstance(extra, dict) else {}
    message = detail.get("message")
    if (
        status == 402
        or detail.get("type") == "billing_error"
        or (status == 429 and extra.get("error_code") in _SPEND_LIMIT_CODES)
        or (status == 400 and type(message) is str and message.startswith(_SPEND_LIMIT_MESSAGES))
    ):
        return "ai_credits_exhausted", status
    return ("ai_rate_limited" if status == 429 else "ai_unavailable"), status


class RealConnector:
    """Implements ``Connector`` on the Anthropic API; one client for the app's lifetime."""

    def __init__(self, settings: Settings, *, transport: Any = None) -> None:
        if settings.ai_mode != "real":
            raise ValueError("the real connector needs real-mode settings")
        refuse_unsafe_sdk_environment()
        if settings.anthropic_api_key is None:
            raise SettingsRefused(MISSING_KEY_MESSAGE)
        if settings.ai_provider != PROVIDER or settings.ai_effort not in EFFORTS or not settings.ai_model.strip():
            raise SettingsRefused(INVALID_SETTINGS_MESSAGE)
        _silence_sdk_loggers()
        client = _client(settings, transport)
        if client is None:
            raise SettingsRefused(INVALID_SETTINGS_MESSAGE)
        self._settings = settings
        self._client = client

    def count_input_tokens(self, request: ConnectorRequest) -> int:
        """The provider's estimate for exactly what ``generate`` sends; free, not paid."""
        tokens = self._count_tokens(request)
        if tokens is None:
            raise ConnectorError("ai_unavailable")
        return tokens

    def generate(self, request: ConnectorRequest) -> ConnectorReply:
        """One paid request; the reply's text is returned unparsed."""
        result = self._generate(request)
        if not isinstance(result, ConnectorReply):
            raise ConnectorError(result)
        return result

    def _payload(self, request: ConnectorRequest) -> dict[str, Any]:
        """Everything that costs input tokens, the same for both calls."""
        return {
            "model": self._settings.ai_model,
            "system": request.system,
            "messages": [{"role": "user", "content": request.document_block}],
            "output_config": {
                "effort": self._settings.ai_effort,
                "format": {"type": "json_schema", "schema": SCHEMA},
            },
        }

    def _count_tokens(self, request: ConnectorRequest) -> int | None:
        started = time.perf_counter()
        status: int | None = None
        usage = ""
        tokens: int | None = None
        try:
            response = self._client.messages.with_raw_response.count_tokens(
                **self._payload(request), timeout=_timeout(self._settings.ai_count_timeout_seconds)
            )
            status = response.status_code
            tokens = _count(_read_envelope(response).get("input_tokens"))
            usage = f" input_tokens={tokens}"
        except Exception as error:
            status = _classify(error)[1] or status
        if tokens is None:
            _log("count", "ai_unavailable", status, started)
        else:
            _log("count", "ok", status, started, usage)
        return tokens

    def _generate(self, request: ConnectorRequest) -> ConnectorReply | ConnectorErrorCode:
        started = time.perf_counter()
        status: int | None = None
        usage = ""
        result: ConnectorReply | ConnectorErrorCode
        try:
            response = self._client.messages.with_raw_response.create(
                **self._payload(request),
                max_tokens=self._settings.ai_max_tokens,
                timeout=_timeout(self._settings.ai_timeout_seconds),
            )
            status = response.status_code
            result = _read_reply(_read_envelope(response))
            usage = f" input_tokens={result.input_tokens} output_tokens={result.output_tokens} stop={result.stop}"
        except Exception as error:
            result, failed = _classify(error)
            status = failed or status
        if isinstance(result, ConnectorReply):
            _log("generate", "ok", status, started, usage)
        else:
            _log("generate", result, status, started)
        return result


def _log(call: str, outcome: str, status: int | None, started: float, usage: str = "") -> None:
    duration = max(0, round((time.perf_counter() - started) * 1000))
    shown = "-" if status is None else status
    _logger.info(f"stage=ai call={call} outcome={outcome} status={shown} duration_ms={duration}{usage}")
