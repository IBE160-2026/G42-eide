"""``POST /api/generate``: one Generation Pass on the student's own document (Story 2.1, AD-14).

``receive_upload`` (``async``, on the event loop) checks and receives the request. The order
is fixed, and nothing of the body is read before step 6:

1. demo mode: ``demo_mode_no_uploads`` (403);
2. an ``Origin`` other than the app's own: ``invalid_request``. A multipart POST needs no
   CORS preflight, so CORS alone would not stop another website from starting a pass;
3. no ``state.generate_runner``: ``ai_unavailable``. An app without a runner fails closed;
   real mode has the real connector's runner (Story 2.3);
4. a declared length above the file limit plus the multipart overhead: ``file_too_large``.
   The header can only refuse; a missing or misleading one leaves the decision to step 6;
5. a content type that is not multipart with a boundary: ``invalid_request``;
6. the body, chunk by chunk, with the exact file limit and a total limit.

The body is parsed straight into memory. The framework's own form handling is not used,
because it reads the whole body first, has no file-size limit and spools file parts to disk.
A ``Form``, ``File`` or ``UploadFile`` parameter would switch it on. python-multipart's
parser does not report a truncated body, so ``on_end`` decides whether the form is complete.

The endpoint is a plain ``def``: the inputs are read and ``run_pass`` runs in FastAPI's
thread pool. Only ``run_pass`` takes the pass lock, after the body has been received.

Nothing here logs. Errors carry only codes, and an error that replaces another one is raised
after the ``except`` clause has ended, so no input is kept in its context.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request
from python_multipart.exceptions import FormParserError
from python_multipart.multipart import MultipartParser, parse_options_header
from starlette.requests import ClientDisconnect

from app.api.errors import AppError
from app.config import Settings
from app.contracts.responses import GenerationResponse
from app.pipeline.stage3_prompt import read_generation_inputs

router = APIRouter()

FILE_FIELD = "file"
TEXT_FIELDS: tuple[str, ...] = ("course_code", "detail_level", "output_language")

# A longer number is not a usable length; the limits while reading then decide.
_MAX_LENGTH_DIGITS = 18


@dataclass(frozen=True)
class Upload:
    """A received form: the file's bytes and name, and the text fields (``None`` = unset)."""

    data: bytes = field(repr=False)
    filename: str = field(repr=False)
    texts: dict[str, str | None] = field(repr=False)


class _UploadForm:
    """Collects the parts of one multipart body in memory and checks the form rules."""

    def __init__(self, max_file_bytes: int) -> None:
        self._max_file_bytes = max_file_bytes
        self.parts: dict[str, bytearray] = {}
        self.filename = b""
        self.complete = False
        self._header_name = bytearray()
        self._header_value = bytearray()
        self._disposition: bytes | None = None
        self._current = bytearray()
        self._in_file = False

    def callbacks(self) -> dict[str, Callable[..., None]]:
        return {
            "on_part_begin": self._on_part_begin,
            "on_header_field": self._on_header_field,
            "on_header_value": self._on_header_value,
            "on_header_end": self._on_header_end,
            "on_headers_finished": self._on_headers_finished,
            "on_part_data": self._on_part_data,
            "on_end": self._on_end,
        }

    def _on_part_begin(self) -> None:
        self._disposition = None

    def _on_header_field(self, data: bytes, start: int, end: int) -> None:
        self._header_name += data[start:end]

    def _on_header_value(self, data: bytes, start: int, end: int) -> None:
        self._header_value += data[start:end]

    def _on_header_end(self) -> None:
        if self._header_name.lower() == b"content-disposition":
            if self._disposition is not None:
                raise AppError("invalid_request")
            self._disposition = bytes(self._header_value)
        self._header_name.clear()
        self._header_value.clear()

    def _on_headers_finished(self) -> None:
        kind, options = parse_options_header(self._disposition)
        name = options.get(b"name", b"").decode("latin-1")
        filename = options.get(b"filename")
        is_file = name == FILE_FIELD
        if kind != b"form-data" or not (is_file or name in TEXT_FIELDS) or name in self.parts:
            raise AppError("invalid_request")
        if is_file:
            if not filename:
                raise AppError("invalid_request")
            self.filename = filename
        elif filename is not None:
            raise AppError("invalid_request")
        self._in_file = is_file
        self._current = self.parts[name] = bytearray()

    def _on_part_data(self, data: bytes, start: int, end: int) -> None:
        if self._in_file and len(self._current) + (end - start) > self._max_file_bytes:
            raise AppError("file_too_large", limit="bytes")
        self._current += data[start:end]

    def _on_end(self) -> None:
        self.complete = True


def _declared_length(request: Request) -> int | None:
    """The request's declared length, or ``None`` when it is missing or unusable."""
    value = request.headers.get("content-length", "")
    if value.isascii() and value.isdigit() and len(value) <= _MAX_LENGTH_DIGITS:
        return int(value)
    return None


def _boundary(request: Request) -> bytes:
    """The multipart boundary; empty when the content type is not usable."""
    kind, options = parse_options_header(request.headers.get("content-type"))
    return options.get(b"boundary", b"") if kind == b"multipart/form-data" else b""


async def _read_form(request: Request, boundary: bytes, form: _UploadForm, max_body: int) -> bool:
    """Read the body into ``form``; ``False`` when it is malformed, cut off or too long."""
    received = 0
    try:
        parser = MultipartParser(boundary, form.callbacks())
        async for chunk in request.stream():
            received += len(chunk)
            parser.write(chunk)  # applies the file limit
            if received > max_body:
                return False
    except (FormParserError, ClientDisconnect):
        return False
    return form.complete and FILE_FIELD in form.parts


def _decode_texts(parts: dict[str, bytearray]) -> dict[str, str | None] | None:
    """The text fields as strict UTF-8 (empty = unset); ``None`` when one is not UTF-8."""
    texts: dict[str, str | None] = {}
    try:
        for name in TEXT_FIELDS:
            texts[name] = parts.get(name, bytearray()).decode("utf-8") or None
    except UnicodeDecodeError:
        return None
    return texts


async def receive_upload(request: Request) -> Upload:
    """Check and receive one upload; raise ``AppError`` or return it."""
    state: Any = request.app.state
    settings: Settings = state.settings
    if settings.ai_mode == "demo":
        raise AppError("demo_mode_no_uploads")
    origin = request.headers.get("origin")
    if origin is not None and origin != settings.allowed_origin:
        raise AppError("invalid_request")
    if state.generate_runner is None:
        raise AppError("ai_unavailable")
    max_body = settings.max_upload_bytes + settings.max_upload_overhead_bytes
    declared = _declared_length(request)
    if declared is not None and declared > max_body:
        raise AppError("file_too_large", limit="bytes")
    boundary = _boundary(request)
    if not boundary:
        raise AppError("invalid_request")

    form = _UploadForm(settings.max_upload_bytes)
    if not await _read_form(request, boundary, form, max_body):
        raise AppError("invalid_request")
    texts = _decode_texts(form.parts)
    if texts is None:
        raise AppError("invalid_request")
    return Upload(
        data=bytes(form.parts[FILE_FIELD]),
        # Used only for stage 1's extension check.
        filename=form.filename.decode("utf-8", errors="replace"),
        texts=texts,
    )


@router.post("/api/generate")
def post_generate(
    request: Request, upload: Annotated[Upload, Depends(receive_upload)]
) -> GenerationResponse:
    """Run one pass on the uploaded document with the student's inputs."""
    inputs = read_generation_inputs(
        course_code=upload.texts["course_code"],
        detail_level=upload.texts["detail_level"],
        output_language=upload.texts["output_language"],
    )
    return request.app.state.generate_runner.run_pass(upload.data, upload.filename, inputs, "upload")
