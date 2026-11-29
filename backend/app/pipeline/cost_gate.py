"""The cost gate: the spending safeguards checked before a paid AI call (Story 2.2, AD-15).

``run_pass`` calls ``check_cost_gate`` between stage 3 and stage 4, with the pass lock held
and only in real mode. The order is fixed:

1. the call cap. Once it is reached nothing is sent to the provider, not even the token
   count, because counting sends the document too;
2. the token count, requested exactly once, plus the margin, against the ceiling. The
   provider's count is an estimate, hence the margin.

Afterwards ``run_pass`` counts the paid call (``PassGuard``) and generates.

A spending safeguard limits mistakes, loops and repeated clicks; it cannot promise an amount.
The hard limits are outside the app: the provider console's spend limit and prepaid credit.

Nothing here logs or keeps the request or the count. Failures carry only a code, and the
counting failure is raised after the ``except`` clause has ended.
"""

from app.config import Settings
from app.contracts.connector import Connector, ConnectorError, ConnectorRequest
from app.pipeline.failures import PassFailure
from app.pipeline.pass_guard import PassGuard


def check_cost_gate(
    connector: Connector, request: ConnectorRequest, settings: Settings, guard: PassGuard
) -> None:
    """Raise ``PassFailure`` unless the pass may go on to a paid call (a spending safeguard)."""
    if guard.paid_calls >= settings.ai_call_cap:
        raise PassFailure("session_call_limit_reached")
    tokens = _count_tokens(connector, request)
    if tokens is None:
        raise PassFailure("ai_unavailable")
    if tokens + settings.ai_token_margin > settings.max_input_tokens:
        raise PassFailure("file_too_large", limit="tokens")


def _count_tokens(connector: Connector, request: ConnectorRequest) -> int | None:
    """The request's token count; ``None`` when the connector reports a failure.

    Anything else than a ``ConnectorError`` or a plain non-negative ``int`` is a programming
    error and propagates; the pass then ends without a paid call.
    """
    try:
        tokens = connector.count_input_tokens(request)
    except ConnectorError:
        return None
    if type(tokens) is not int or tokens < 0:
        raise TypeError("connector must return a non-negative token count")
    return tokens
