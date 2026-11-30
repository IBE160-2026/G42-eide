"""Shared test isolation.

Tests never read ``backend/.env`` or the real environment, never import ``app.main``,
and never use a real key.
"""

import os
import sys
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import httpx2
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.application import create_app
from app.config import Settings, load_settings

SETTINGS_FIELDS = frozenset(Settings.model_fields)


@pytest.fixture(scope="session", autouse=True)
def _main_never_imported() -> Iterator[None]:
    # ``app.main`` builds the app from the real environment and ``backend/.env``.
    yield
    assert "app.main" not in sys.modules, "a test imported app.main"


@pytest.fixture(autouse=True)
def _isolate_settings(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # pydantic-settings matches names case-insensitively, so clear every letter case.
    for name in list(os.environ):
        if name.lower() in SETTINGS_FIELDS or name.upper().startswith("ANTHROPIC_"):
            monkeypatch.delenv(name, raising=False)
    # Even a settings load without ``_env_file=None`` never sees ``backend/.env``.
    monkeypatch.setitem(Settings.model_config, "env_file", tmp_path / "absent.env")


@pytest.fixture(autouse=True)
def live_network_refusals(monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest) -> Iterator[list[str]]:
    """No test reaches a provider (Story 2.3, D12): the HTTP client's network transports refuse.

    A refusal can look like an expected ``ai_unavailable``, so it also fails the test at
    teardown unless the test is marked ``network_refusal_expected``.
    """
    refusals: list[str] = []

    def refuse(self: Any, outgoing: httpx2.Request) -> Any:
        refusals.append(outgoing.url.host)
        raise httpx2.ConnectError("tests never use the network")

    async def refuse_async(self: Any, outgoing: httpx2.Request) -> Any:
        refuse(self, outgoing)

    monkeypatch.setattr(httpx2.HTTPTransport, "handle_request", refuse)
    monkeypatch.setattr(httpx2.AsyncHTTPTransport, "handle_async_request", refuse_async)
    yield refusals
    if request.node.get_closest_marker("network_refusal_expected") is None:
        assert refusals == [], "a test tried to use the network"


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "network_refusal_expected: the test expects the network guard to refuse")


@pytest.fixture
def make_settings() -> Callable[..., Settings]:
    def _make(**overrides: object) -> Settings:
        return load_settings(_env_file=None, **overrides)

    return _make


@pytest.fixture
def demo_app(make_settings: Callable[..., Settings]) -> FastAPI:
    return create_app(make_settings())


@pytest.fixture
def client(demo_app: FastAPI) -> Iterator[TestClient]:
    with TestClient(demo_app) as test_client:
        yield test_client
