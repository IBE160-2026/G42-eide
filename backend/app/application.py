"""Application factory and the settings-loading entry point.

Tests import from here; only ``app.main`` builds the app from the real environment.
"""

from collections.abc import Callable

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.demo import router as demo_router
from app.api.errors import CatchAllMiddleware, configure_logging, register_error_handlers
from app.api.generate import router as generate_router
from app.api.status import router as status_router
from app.config import Settings, SettingsRefused, load_settings, refuse_unsafe_sdk_environment
from app.connectors.demo import DemoConnector
from app.contracts.connector import Connector
from app.pipeline.pass_guard import PassGuard
from app.pipeline.pass_runner import PassRunner
from app.samples import DEMO_FIXTURE, SAMPLE_PDF, SAMPLES_DIR


def build_real_runner(
    settings: Settings,
    guard: PassGuard,
    *,
    wrap_connector: Callable[[Connector], Connector] | None = None,
) -> PassRunner:
    """The only way to build a runner on the real connector (Story 2.3, D10).

    The spending safeguards follow the runner's settings, so the connector and the runner get
    the same object. The SDK is imported here, in real mode only, after its environment has
    been checked.

    ``wrap_connector`` (Story 3.1, D2) lets the developer-run recording script wrap the real
    connector; it is called once with it, after the environment check, and must return a
    ``Connector``, otherwise ``TypeError`` and no runner. ``create_app`` never passes it.
    """
    refuse_unsafe_sdk_environment()
    from app.connectors.real import RealConnector

    connector: Connector = RealConnector(settings)
    if wrap_connector is not None:
        connector = wrap_connector(connector)
        if not isinstance(connector, Connector):
            raise TypeError("wrap_connector must return a Connector")
    return PassRunner(connector=connector, settings=settings, guard=guard)


def create_app(settings: Settings) -> FastAPI:
    configure_logging()
    application = FastAPI(title="AI Study Buddy", redirect_slashes=False)
    application.state.settings = settings
    # One pass lock per app instance, shared by every route's PassRunner (AD-16, D6).
    application.state.pass_guard = PassGuard()
    # Demo mode: one demo runner on the shared guard (Story 1.13, D1). Real mode builds
    # no demo connector; ``POST /api/demo`` then refuses with ``demo_not_enabled``.
    if settings.ai_mode == "demo":
        application.state.demo_runner = PassRunner(
            connector=DemoConnector(SAMPLES_DIR / DEMO_FIXTURE),
            settings=settings,
            guard=application.state.pass_guard,
        )
        application.state.demo_sample_pdf = SAMPLES_DIR / SAMPLE_PDF
    else:
        application.state.demo_runner = None
        application.state.demo_sample_pdf = None
    # Uploads (Story 2.1): the real connector behind the cost gate, in real mode only.
    application.state.generate_runner = (
        build_real_runner(settings, application.state.pass_guard) if settings.ai_mode == "real" else None
    )
    register_error_handlers(application)
    # The last-added middleware is outermost: CORS → catch-all → exception handlers → router.
    application.add_middleware(CatchAllMiddleware)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.allowed_origin],
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
        allow_credentials=False,
    )
    application.include_router(status_router)
    application.include_router(demo_router)
    application.include_router(generate_router)
    return application


def load_settings_or_exit() -> Settings:
    """Load the settings; on refusal exit non-zero printing only the Norwegian message."""
    try:
        return load_settings()
    except SettingsRefused as refusal:
        raise SystemExit(str(refusal)) from None


def build_app() -> FastAPI:
    """Build the app from the environment and ``backend/.env``."""
    settings = load_settings_or_exit()
    try:
        return create_app(settings)
    except SettingsRefused as refusal:
        message = str(refusal)
    raise SystemExit(message)
