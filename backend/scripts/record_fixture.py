"""Record a demo-fixture candidate from one approved real AI run, and promote it (Story 3.1).

Developer-run only: no endpoint, never imported by the app, refused under CI. Run from
``backend/`` in PowerShell or Windows Terminal (Git Bash's mintty may be detected as
non-interactive, and both commands then refuse)::

    uv run python -m scripts.record_fixture record
    uv run python -m scripts.record_fixture promote <path-to-candidate-file>

``record`` runs ONE Generation Pass on the bundled sample with the demo inputs (``standard``,
``nb``) through the app's own pipeline: the cost gate, the real connector and Gates 1-3. It
makes one token count (free, but it sends the document to the provider) and one paid
generation, with no retry, and only after the developer types exactly ``RECORD`` at the
prompt; anything else cancels before any provider contact. Settings are forced to
``AI_MODE=real`` and a call cap of 1, and every other model, token, timeout and limit
setting must equal its declared default. Output that passes the gates is written only as a
candidate to the Git-ignored ``backend/recordings/`` folder
(``candidate-<UTC YYYYMMDDTHHMMSSZ>.json``, the reply text exactly as received, plus a
``.meta.json`` file with no content). Failed output is discarded and never printed.

``promote`` needs no API key and contacts no provider. It checks the candidate and its
metadata, re-runs the gates on the sample in demo settings, requires the compatibility
checks C0-C7 with the existing fixture tests, and asks for the candidate's full SHA-256
(64 lower-case hexadecimal characters) before it replaces ``samples/demo-ai-output.json``
with a mechanical re-serialisation (UTF-8, ``indent=2``, key order kept, LF, one final
newline). A failed verification restores the original bytes. ``PROVENANCE.md`` and
``samples/demo-response.json`` are updated in Story 3.2 and verified independently in Story 3.3.

The approval, the call cap of 1, the once-per-process rule, the cost gate and the paid-call
counter are spending safeguards, not a budget guarantee. The Console's spend limits and the
prepaid credit are external limits whose enforcement was not verified in this project.

Exit codes (both commands):

- 0: success.
- 2: refused or cancelled before any provider contact (``record``) or before any change to
  the fixture (``promote``).
- 3: ``record`` only: the pass ended without a candidate after approval; a paid call may
  have been made.
- 4: a file operation failed or was interrupted and the cleanup or restore is complete and
  verified.
- 5: state not verified (cleanup or restore incomplete, or an unexpected error): inspect the
  printed paths before any further run.

Output holds only fixed messages, file names, hashes, counts, setting names, codes and token
counts: never document text, AI output or the key, and never a traceback.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import stat
import sys
import unicodedata
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from app.api.errors import configure_logging
from app.application import build_real_runner
from app.config import Settings, SettingsRefused, load_settings
from app.connectors.demo import DemoConnector
from app.contracts.ai_output import AiOutput
from app.contracts.connector import Connector, ConnectorReply, ConnectorRequest
from app.contracts.results import ValidatedResults, is_valid_result_text
from app.pipeline.failures import PassFailure
from app.pipeline.pass_guard import PassGuard
from app.pipeline.pass_runner import PassRunner
from app.pipeline.stage3_prompt import read_generation_inputs
from app.samples import DEMO_FIXTURE, SAMPLE_PDF, SAMPLES_DIR

# --- fixed paths and values (D1, D7) ------------------------------------------------------

BACKEND_DIR = Path(__file__).resolve().parents[1]
RECORDINGS_DIR = BACKEND_DIR / "recordings"
SAMPLE_PATH = SAMPLES_DIR / SAMPLE_PDF
FIXTURE_PATH = SAMPLES_DIR / DEMO_FIXTURE
SAMPLE_SHA256 = "2e831fac413529b552fe97dae13b58f41947d2e99f41b306a3e3cd8686f45e63"
TEXT_PAGES = frozenset({1, 2, 3, 5, 6})
APPROVAL_WORD = "RECORD"
METADATA_FORMAT = "g42-fixture-candidate/1"
CANDIDATE_NAME = re.compile(r"\Acandidate-[0-9]{8}T[0-9]{6}Z\.json\Z")
TEMP_SUFFIX = ".promote-tmp"
TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
CI_VARIABLES = ("CI", "GITHUB_ACTIONS")

EXIT_OK, EXIT_REFUSED, EXIT_PASS_FAILED, EXIT_CLEANED, EXIT_UNVERIFIED = 0, 2, 3, 4, 5

# D4a: compared by value with the declared defaults; ai_mode and ai_call_cap are forced.
APPROVED_DEFAULT_SETTINGS = (
    "ai_provider",
    "ai_model",
    "ai_effort",
    "ai_max_tokens",
    "ai_timeout_seconds",
    "ai_count_timeout_seconds",
    "ai_token_margin",
    "max_upload_bytes",
    "max_pdf_pages",
    "max_text_chars",
    "max_input_tokens",
)

ITEM_KINDS = ("flashcards", "quiz", "key_concepts")
MIN_ITEMS_PER_LIST = 5  # C1 (Story 3.2 A1): at least this many items in each list, no maximum
TOP_KEYS = frozenset({"status", "summary", "flashcards", "quiz", "key_concepts"})
SUMMARY_KEYS = frozenset({"text", "pages"})
ITEM_KEYS = {
    "flashcards": frozenset({"front", "back", "pages"}),
    "quiz": frozenset({"question", "answer", "pages"}),
    "key_concepts": frozenset({"term", "explanation", "pages"}),
}
CHECK_NAMES = ("C0", "C1", "C2", "C3", "C4", "C5", "C6", "C7")
_MARKUP = re.compile(r"[<>`]|\*\*")
_REPARSE_POINT = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
_SHA256 = re.compile(r"\A[0-9a-f]{64}\Z")
_TIME = re.compile(r"\A[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z")
_METADATA_KEYS = frozenset({
    "format", "candidate_file", "candidate_sha256", "candidate_bytes", "recorded_at_utc",
    "model", "effort", "max_tokens", "inputs", "sample_file", "sample_sha256", "stop",
    "counted_input_tokens", "input_tokens", "output_tokens", "gates", "item_counts",
    "compatibility",
})
_INPUTS = {"detail_level": "standard", "output_language": "nb", "course_code": None}

# D4: set by the first `record` of a process and never reset by production code.
_RECORD_STARTED = False


# --- control flow -------------------------------------------------------------------------


class _Stop(Exception):
    """Ends a command with an exit code and a fixed message (never content)."""

    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.exit_code = code
        self.message = message


@dataclass
class _Run:
    """What a command has done so far, for the top-level fallback (D12) and D19 diagnostics."""

    say: Callable[[str], None]
    contacted: bool = False  # the provider may have been contacted
    changed: bool = False  # a file was created, changed or deleted (not the empty folder)
    own_files: list[Path] = field(default_factory=list)  # files this run created
    inspect: list[Path] = field(default_factory=list)  # files to name on exit 5

    def remaining(self) -> list[Path]:
        seen: list[Path] = []
        for path in [*self.inspect, *self.own_files]:
            if path not in seen and (path in self.inspect or os.path.lexists(path)):
                seen.append(path)
        return seen

    def unverified(self, message: str) -> int:
        self.say(message)
        for path in self.remaining():
            self.say(f"  inspect: {path}")
        self.say("manual inspection required before any further run")
        return EXIT_UNVERIFIED


def _guarded(run: _Run, body: Callable[[], int]) -> int:
    """Map refusals, interruptions and unexpected errors to exit codes; never a traceback."""
    try:
        return body()
    except _Stop as stop:
        run.say(stop.message)
        return stop.exit_code
    except KeyboardInterrupt:
        if run.contacted or run.changed:
            return run.unverified("interrupted; the outcome could not be established")
        run.say("interrupted; nothing changed")
        return EXIT_REFUSED
    except Exception as error:  # SystemExit and other BaseException subclasses pass through
        name = type(error).__name__
        del error
        return run.unverified(f"internal error: {name}")


# --- file system (injectable for tests) ---------------------------------------------------


class FileSystem:
    """The file operations the commands use; tests replace single methods."""

    def lstat(self, path: Path) -> os.stat_result:
        return os.lstat(path)

    def exists(self, path: Path) -> bool:
        return os.path.lexists(path)

    def read_bytes(self, path: Path) -> bytes:
        with open(path, "rb") as handle:
            return handle.read()

    def make_dir(self, path: Path) -> bool:
        """Create the folder if absent; ``True`` when it was created now."""
        if os.path.lexists(path):
            return False
        os.mkdir(path)
        return True

    def write_exclusive(self, path: Path, data: bytes, created: list[Path]) -> None:
        """Create ``path`` (never overwrite), write, flush and sync; record it once created."""
        flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0)
        descriptor = os.open(path, flags, 0o644)
        created.append(path)
        try:
            self.write_all(descriptor, data)
            os.fsync(descriptor)
        finally:
            os.close(descriptor)

    def write_all(self, descriptor: int, data: bytes) -> None:
        view = memoryview(data)
        while view:
            view = view[os.write(descriptor, view):]

    def replace(self, source: Path, target: Path) -> None:
        os.replace(source, target)

    def unlink(self, path: Path) -> None:
        os.unlink(path)

    def list_names(self, folder: Path) -> list[str]:
        return os.listdir(folder)

    def token(self) -> str:
        return secrets.token_hex(16)


def _same_path(first: Path, second: Path) -> bool:
    return os.path.normcase(str(first)) == os.path.normcase(str(second))


def _check_entry(fs: FileSystem, path: Path, kind: str, label: str) -> None:
    """D17: the expected kind, no link, junction or reparse point, and the expected location."""
    try:
        info = fs.lstat(path)
    except OSError:
        raise _Stop(EXIT_REFUSED, f"refused: {label} not found or not readable") from None
    if (
        stat.S_ISLNK(info.st_mode)
        or getattr(info, "st_file_attributes", 0) & _REPARSE_POINT
        or os.path.isjunction(path)
    ):
        raise _Stop(EXIT_REFUSED, f"refused: {label} is a link, junction or reparse point")
    expected_kind = stat.S_ISDIR(info.st_mode) if kind == "dir" else stat.S_ISREG(info.st_mode)
    if not expected_kind:
        raise _Stop(EXIT_REFUSED, f"refused: {label} is not a {'folder' if kind == 'dir' else 'regular file'}")
    try:
        resolved = Path(path).resolve(strict=True)
        expected = Path(path).parent.resolve(strict=True) / Path(path).name
    except OSError:
        raise _Stop(EXIT_REFUSED, f"refused: {label} cannot be resolved") from None
    if not _same_path(resolved, expected):
        raise _Stop(EXIT_REFUSED, f"refused: {label} resolves to an unexpected location")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _lf(data: bytes) -> bytes:
    """LF-normalised content (D18), as the fixture tests compare it."""
    return data.replace(b"\r\n", b"\n")


# --- environment checks (D6, D7) ----------------------------------------------------------


def _interactive() -> bool:
    try:
        return bool(sys.stdin and sys.stdin.isatty() and sys.stdout and sys.stdout.isatty())
    except (AttributeError, ValueError, OSError):
        return False


def _check_environment(environ: Mapping[str, str], interactive: Callable[[], bool]) -> None:
    if any(environ.get(name) for name in CI_VARIABLES):
        raise _Stop(EXIT_REFUSED, "refused: CI environment detected (CI or GITHUB_ACTIONS is set)")
    if not interactive():
        raise _Stop(
            EXIT_REFUSED,
            "refused: input and output must be an interactive terminal (use PowerShell or Windows Terminal)",
        )


def _read_sample(fs: FileSystem, sample_path: Path) -> bytes:
    _check_entry(fs, sample_path.parent, "dir", "samples folder")
    _check_entry(fs, sample_path, "file", "sample PDF")
    data = fs.read_bytes(sample_path)
    actual = _sha256(data)
    if actual != SAMPLE_SHA256:
        raise _Stop(EXIT_REFUSED, f"refused: sample SHA-256 {actual} differs from the pinned {SAMPLE_SHA256}")
    return data


def _ask(ask: Callable[[str], str], prompt: str) -> str | None:
    try:
        return ask(prompt)
    except (EOFError, KeyboardInterrupt):
        return None


def _demo_inputs() -> Any:
    return read_generation_inputs(course_code=None, detail_level="standard", output_language="nb")


# --- strict parsing, equality and compatibility (C0-C7, D11) -------------------------------


class _Strict(ValueError):
    pass


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    keys = [key for key, _ in pairs]
    if len(set(keys)) != len(keys):
        raise _Strict("duplicate key")
    return dict(pairs)


def _refuse_number(_: str) -> Any:
    raise _Strict("number not allowed")


def _strings_encodable(value: Any) -> bool:
    if isinstance(value, str):
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            return False
        return True
    if isinstance(value, dict):
        return all(_strings_encodable(key) and _strings_encodable(item) for key, item in value.items())
    if isinstance(value, list):
        return all(_strings_encodable(item) for item in value)
    return True


def strict_parse(raw: bytes) -> Any:
    """C0: the parsed object, or ``None`` when the bytes break any strict-parse rule."""
    if raw.startswith(b"\xef\xbb\xbf"):
        return None
    try:
        text = raw.decode("utf-8")
        value = json.loads(
            text, object_pairs_hook=_pairs, parse_float=_refuse_number, parse_constant=_refuse_number
        )
        # Inside the try: a deeply nested value can exhaust the recursion of the check (R402-04).
        if not isinstance(value, dict) or not _strings_encodable(value):
            return None
    except (ValueError, RecursionError):
        return None
    return value


def strict_equal(first: Any, second: Any) -> bool:
    """D11: identical types, key order, list order and values at every level."""
    if type(first) is not type(second):
        return False
    if isinstance(first, dict):
        return list(first) == list(second) and all(strict_equal(first[key], second[key]) for key in first)
    if isinstance(first, list):
        return len(first) == len(second) and all(strict_equal(a, b) for a, b in zip(first, second))
    return first == second


def canonical_bytes(value: Any) -> bytes:
    """D11: the mechanical re-serialisation written by `promote`."""
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _raw_entries(value: dict[str, Any]) -> list[dict[str, Any]]:
    entries = [value["summary"]]
    for kind in ITEM_KINDS:
        entries.extend(value[kind])
    if not all(isinstance(entry, dict) for entry in entries):
        raise TypeError("entry")
    return entries


def _validated_entries(results: ValidatedResults) -> list[Any]:
    return [results.summary, *results.flashcards, *results.quiz, *results.key_concepts]


def _is_page_list(pages: Any) -> bool:
    return isinstance(pages, list) and all(type(page) is int for page in pages)


def _c1(value: dict[str, Any]) -> bool:
    if set(value) != TOP_KEYS or value.get("status") != "ok":
        return False
    summary = value["summary"]
    if not isinstance(summary, dict) or set(summary) != SUMMARY_KEYS:
        return False
    for kind in ITEM_KINDS:
        items = value[kind]
        if not isinstance(items, list) or len(items) < MIN_ITEMS_PER_LIST:
            return False
        if not all(isinstance(item, dict) and set(item) == ITEM_KEYS[kind] for item in items):
            return False
    try:
        AiOutput.model_validate(value)
    except ValidationError:
        return False
    return True


def _texts(entries: list[dict[str, Any]]) -> list[Any]:
    return [text for entry in entries for key, text in entry.items() if key != "pages"]


def _c2(entries: list[dict[str, Any]]) -> bool:
    for text in _texts(entries):
        if not isinstance(text, str) or not is_valid_result_text(text):
            return False
        if any(unicodedata.category(char) == "Cc" for char in text) or _MARKUP.search(text):
            return False
    return True


def _c3(entries: list[dict[str, Any]]) -> bool:
    for entry in entries:
        pages = entry.get("pages")
        if not _is_page_list(pages) or not pages:
            return False
        if any(earlier >= later for earlier, later in zip(pages, pages[1:])):
            return False
    return True


def compatibility(raw: bytes, results: ValidatedResults | None) -> dict[str, bool]:
    """C0-C7 on the raw candidate (booleans only); ``results`` from the pass, if it passed."""
    checks = dict.fromkeys(CHECK_NAMES, False)
    value = strict_parse(raw)
    if value is None:
        return checks
    checks["C0"] = True
    checks["C1"] = _c1(value)
    try:
        entries = _raw_entries(value)
    except (KeyError, TypeError, AttributeError):
        return checks
    checks["C2"] = _c2(entries)
    checks["C3"] = _c3(entries)
    page_lists = [entry.get("pages") for entry in entries]
    if all(_is_page_list(pages) for pages in page_lists):
        cited = {page for pages in page_lists for page in pages}
        checks["C4"] = cited <= TEXT_PAGES
        checks["C5"] = cited == TEXT_PAGES
        if results is not None:
            validated = _validated_entries(results)
            checks["C7"] = len(validated) == len(page_lists) and all(
                list(entry.pages) == pages for entry, pages in zip(validated, page_lists)
            )
    texts = _texts(entries)
    checks["C6"] = all(isinstance(text, str) for text in texts) and any(
        letter in "".join(texts) for letter in "æøå"
    )
    return checks


def _item_counts(results: ValidatedResults) -> dict[str, int]:
    return {kind: len(getattr(results, kind)) for kind in ITEM_KINDS}


def _declared_default(name: str) -> Any:
    return Settings.model_fields[name].get_default(call_default_factory=True)


# --- the recording wrapper (D3) -----------------------------------------------------------


class _RecordingConnector:
    """Wraps the real connector: disarmed until approval, then one count and one generate."""

    def __init__(self) -> None:
        self._inner: Connector | None = None
        self._armed = False
        self.count_invoked = False
        self.generate_invoked = False
        self.counted: int | None = None
        self.reply: ConnectorReply | None = None

    def wrap(self, inner: Connector) -> _RecordingConnector:
        if self._inner is not None:
            raise RuntimeError("the recording connector wraps one connector")
        self._inner = inner
        return self

    def arm(self) -> None:
        self._armed = True

    def count_input_tokens(self, request: ConnectorRequest) -> int:
        if not self._armed or self.count_invoked or self._inner is None:
            raise RuntimeError("token count not allowed")
        self.count_invoked = True
        tokens = self._inner.count_input_tokens(request)
        self.counted = tokens
        return tokens

    def generate(self, request: ConnectorRequest) -> ConnectorReply:
        if not self._armed or self.generate_invoked or self._inner is None:
            raise RuntimeError("generation not allowed")
        self.generate_invoked = True
        reply = self._inner.generate(request)
        self.reply = reply
        return reply


def _load_record_settings() -> Settings:
    """D4: real mode and a call cap of 1, over the environment and ``backend/.env``."""
    return load_settings(ai_mode="real", ai_call_cap=1)


def _build_runner(settings: Settings, guard: PassGuard, wrap: Callable[[Connector], Connector]) -> PassRunner:
    return build_real_runner(settings, guard, wrap_connector=wrap)


# --- record -------------------------------------------------------------------------------


def _write_candidate(run: _Run, fs: FileSystem, candidate: Path, raw: bytes, metadata: Path, meta: bytes) -> int | None:
    """D8, D19: raw candidate, then metadata; on failure delete what this attempt created.

    Returns ``None`` on success, otherwise the exit code (4 cleanup complete, 5 cleanup failed).
    """
    created: list[Path] = []
    try:
        try:
            fs.write_exclusive(candidate, raw, created)
        finally:
            run.own_files.extend(path for path in created if path not in run.own_files)
            if created:
                run.changed = True
        try:
            fs.write_exclusive(metadata, meta, created)
        finally:
            run.own_files.extend(path for path in created if path not in run.own_files)
    except (Exception, KeyboardInterrupt) as error:
        interrupted = isinstance(error, KeyboardInterrupt)
        del error
        for path in created:
            try:
                fs.unlink(path)
            except OSError:
                pass
        left = [path for path in created if fs.exists(path)]
        cause = "interrupted" if interrupted else "failed"
        if left:
            run.inspect.extend(left)
            return run.unverified(f"writing the candidate {cause}; cleanup failed (the paid output is lost)")
        run.say(f"writing the candidate {cause}; cleanup complete (the paid output is lost)")
        return EXIT_CLEANED
    return None


def record(
    *,
    environ: Mapping[str, str] = os.environ,
    interactive: Callable[[], bool] = _interactive,
    ask: Callable[[str], str] = input,
    say: Callable[[str], None] = print,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    sample_path: Path = SAMPLE_PATH,
    recordings_dir: Path = RECORDINGS_DIR,
    settings_loader: Callable[[], Settings] = _load_record_settings,
    runner_builder: Callable[[Settings, PassGuard, Callable[[Connector], Connector]], PassRunner] = _build_runner,
    fs: FileSystem | None = None,
) -> int:
    """The `record` command; returns the exit code."""
    run = _Run(say)
    files = fs or FileSystem()
    return _guarded(
        run,
        lambda: _record(run, environ, interactive, ask, clock, sample_path, recordings_dir, settings_loader, runner_builder, files),
    )


def _record(
    run: _Run,
    environ: Mapping[str, str],
    interactive: Callable[[], bool],
    ask: Callable[[str], str],
    clock: Callable[[], datetime],
    sample_path: Path,
    recordings_dir: Path,
    settings_loader: Callable[[], Settings],
    runner_builder: Callable[[Settings, PassGuard, Callable[[Connector], Connector]], PassRunner],
    fs: FileSystem,
) -> int:
    global _RECORD_STARTED
    say = run.say
    if _RECORD_STARTED:
        raise _Stop(EXIT_REFUSED, "refused: record already ran in this process (one attempt per process)")
    _RECORD_STARTED = True
    _check_environment(environ, interactive)
    sample = _read_sample(fs, sample_path)

    fs.make_dir(recordings_dir)
    _check_entry(fs, recordings_dir, "dir", "recordings folder")
    stamp = clock().strftime("%Y%m%dT%H%M%SZ")
    candidate = recordings_dir / f"candidate-{stamp}.json"
    metadata = recordings_dir / f"candidate-{stamp}.meta.json"
    if fs.exists(candidate) or fs.exists(metadata):
        raise _Stop(EXIT_REFUSED, f"refused: {candidate.name} or its metadata already exists")

    try:
        settings = settings_loader()
    except SettingsRefused as refusal:
        raise _Stop(EXIT_REFUSED, str(refusal)) from None
    if settings.ai_mode != "real" or settings.ai_call_cap != 1:
        raise _Stop(EXIT_REFUSED, "refused: recording needs real mode with a call cap of 1")
    differing = [name for name in APPROVED_DEFAULT_SETTINGS if getattr(settings, name) != _declared_default(name)]
    if differing:
        raise _Stop(EXIT_REFUSED, "refused: settings differ from the approved defaults: " + ", ".join(differing))

    configure_logging()
    wrapper = _RecordingConnector()
    try:
        runner = runner_builder(settings, PassGuard(), wrapper.wrap)
    except SettingsRefused as refusal:
        raise _Stop(EXIT_REFUSED, str(refusal)) from None

    say("One recording attempt on the bundled sample:")
    say(f"  mode real; model {settings.ai_model}; effort {settings.ai_effort}; max_tokens {settings.ai_max_tokens}")
    say(f"  token ceiling {settings.max_input_tokens} with margin {settings.ai_token_margin}; call cap 1; API key: present")
    say(f"  sample {SAMPLE_PDF} SHA-256 {SAMPLE_SHA256}; inputs standard, nb; no course code")
    say("  Approval allows one token count (free; it sends the document to the provider) and one paid")
    say("  generation, with no retry. These are spending safeguards, not a budget guarantee.")
    answer = _ask(ask, f"Type {APPROVAL_WORD} to make this one attempt; anything else cancels: ")
    if answer != APPROVAL_WORD:
        say("cancelled; nothing sent")
        return EXIT_REFUSED

    wrapper.arm()
    run.contacted = True
    try:
        response = runner.run_pass(sample, SAMPLE_PDF, _demo_inputs(), "sample")
    except PassFailure as failure:
        code, limit = failure.code, failure.limit
        del failure
        detail = f" ({limit})" if limit else ""
        counted = "" if wrapper.counted is None else f"; counted input tokens {wrapper.counted}"
        say(f"pass failed: {code}{detail}{counted}; nothing written")
        return EXIT_PASS_FAILED
    except KeyboardInterrupt:
        say("interrupted; nothing written")
        if wrapper.generate_invoked:
            say("a paid call may have been made; check the Console")
        return EXIT_PASS_FAILED

    reply = wrapper.reply
    if reply is None:
        raise RuntimeError("no reply captured")
    raw = reply.raw_json.encode("utf-8")
    checks = compatibility(raw, response.results)
    counts = _item_counts(response.results)
    meta = {
        "format": METADATA_FORMAT,
        "candidate_file": candidate.name,
        "candidate_sha256": _sha256(raw),
        "candidate_bytes": len(raw),
        "recorded_at_utc": clock().astimezone(UTC).strftime(TIME_FORMAT),
        "model": settings.ai_model,
        "effort": settings.ai_effort,
        "max_tokens": settings.ai_max_tokens,
        "inputs": dict(_INPUTS),
        "sample_file": SAMPLE_PDF,
        "sample_sha256": SAMPLE_SHA256,
        "stop": reply.stop,
        "counted_input_tokens": wrapper.counted,
        "input_tokens": reply.input_tokens,
        "output_tokens": reply.output_tokens,
        "gates": "passed",
        "item_counts": counts,
        "compatibility": checks,
    }
    failed = _write_candidate(run, fs, candidate, raw, metadata, canonical_bytes(meta))
    if failed is not None:
        return failed

    say(f"candidate written: {candidate.name}")
    say(f"metadata written: {metadata.name}")
    say("folder: backend/recordings/ (Git-ignored)")
    say(f"candidate SHA-256: {meta['candidate_sha256']} ({len(raw)} bytes)")
    say(f"tokens: counted {wrapper.counted}, input {reply.input_tokens}, output {reply.output_tokens}")
    say("items: " + ", ".join(f"{kind} {count}" for kind, count in counts.items()))
    say("compatibility: " + ", ".join(f"{name} {'pass' if ok else 'FAIL'}" for name, ok in checks.items()))
    if not all(checks.values()):
        say("warning: promote will refuse this candidate while a compatibility check fails")
    return EXIT_OK


# --- promote ------------------------------------------------------------------------------


class _TextConnector:
    """Returns the candidate text as the demo connector would read it from a file (D10)."""

    def __init__(self, text: str) -> None:
        self._text = text

    def count_input_tokens(self, request: ConnectorRequest) -> int:
        return 0

    def generate(self, request: ConnectorRequest) -> ConnectorReply:
        return ConnectorReply(raw_json=self._text, stop="complete", input_tokens=0, output_tokens=0)


def _as_read_text(raw: bytes) -> str:
    """Strict UTF-8 decoding, then universal-newline translation, as ``read_text`` does."""
    return raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")


def _demo_pass(connector: Connector, sample: bytes) -> ValidatedResults:
    from scripts.write_fixtures import default_settings

    runner = PassRunner(connector=connector, settings=default_settings(), guard=PassGuard())
    return runner.run_pass(sample, SAMPLE_PDF, _demo_inputs(), "sample").results


def _metadata_path(candidate: Path) -> Path:
    return candidate.with_name(candidate.name[: -len(".json")] + ".meta.json")


def _is_count(value: Any) -> bool:
    return type(value) is int and value >= 0


def _check_integrity(raw: bytes, meta_bytes: bytes, name: str) -> None:
    """I1-I8 (I1's name and existence were checked with the paths)."""

    def refuse(check: str) -> _Stop:
        return _Stop(EXIT_REFUSED, f"refused: metadata check {check} failed")

    meta = strict_parse(meta_bytes)
    if not isinstance(meta, dict):
        raise refuse("I1")
    if set(meta) != _METADATA_KEYS or meta["format"] != METADATA_FORMAT:
        raise refuse("I2")
    nested = (
        (meta["inputs"], set(_INPUTS), lambda v: v is None or isinstance(v, str)),
        (meta["item_counts"], set(ITEM_KINDS), _is_count),
        (meta["compatibility"], set(CHECK_NAMES), lambda v: type(v) is bool),
    )
    for value, keys, valid in nested:
        if not isinstance(value, dict) or set(value) != keys or not all(valid(item) for item in value.values()):
            raise refuse("I2")
    strings = ("candidate_file", "candidate_sha256", "recorded_at_utc", "model", "effort", "sample_file", "sample_sha256", "stop", "gates")
    counts = ("candidate_bytes", "max_tokens", "counted_input_tokens", "input_tokens", "output_tokens")
    if not all(isinstance(meta[key], str) for key in strings) or not all(_is_count(meta[key]) for key in counts):
        raise refuse("I2")
    if meta["candidate_file"] != name:
        raise refuse("I3")
    if meta["candidate_sha256"] != _sha256(raw) or meta["candidate_bytes"] != len(raw):
        raise refuse("I4")
    if meta["sample_file"] != SAMPLE_PDF or meta["sample_sha256"] != SAMPLE_SHA256:
        raise refuse("I5")
    if meta["inputs"] != _INPUTS or meta["stop"] != "complete" or meta["gates"] != "passed":
        raise refuse("I6")
    if (
        meta["model"] != _declared_default("ai_model")
        or meta["effort"] != _declared_default("ai_effort")
        or meta["max_tokens"] != _declared_default("ai_max_tokens")
    ):
        raise refuse("I7")
    if not _TIME.match(meta["recorded_at_utc"]):
        raise refuse("I8")
    try:
        datetime.strptime(meta["recorded_at_utc"], TIME_FORMAT)
    except ValueError:
        raise refuse("I8") from None


def promote(
    candidate_arg: str | Path,
    *,
    environ: Mapping[str, str] = os.environ,
    interactive: Callable[[], bool] = _interactive,
    ask: Callable[[str], str] = input,
    say: Callable[[str], None] = print,
    sample_path: Path = SAMPLE_PATH,
    fixture_path: Path = FIXTURE_PATH,
    recordings_dir: Path = RECORDINGS_DIR,
    fs: FileSystem | None = None,
) -> int:
    """The `promote` command; returns the exit code."""
    run = _Run(say)
    files = fs or FileSystem()
    return _guarded(
        run, lambda: _promote(run, Path(candidate_arg), environ, interactive, ask, sample_path, fixture_path, recordings_dir, files)
    )


def _check_promotion_paths(fs: FileSystem, candidate: Path, recordings_dir: Path, fixture_path: Path) -> Path:
    if not CANDIDATE_NAME.match(candidate.name):
        raise _Stop(EXIT_REFUSED, "refused: the argument is not a candidate file name")
    _check_entry(fs, recordings_dir, "dir", "recordings folder")
    _check_entry(fs, candidate, "file", "candidate")
    try:
        parent = candidate.resolve(strict=True).parent
        folder = recordings_dir.resolve(strict=True)
    except OSError:
        raise _Stop(EXIT_REFUSED, "refused: candidate cannot be resolved") from None
    if not _same_path(parent, folder):
        raise _Stop(EXIT_REFUSED, "refused: the candidate is not directly inside the recordings folder")
    metadata = _metadata_path(candidate)
    _check_entry(fs, metadata, "file", "candidate metadata (I1)")
    _check_entry(fs, fixture_path.parent, "dir", "samples folder")
    _check_entry(fs, fixture_path, "file", "fixture")
    return metadata


def _promote(
    run: _Run,
    candidate: Path,
    environ: Mapping[str, str],
    interactive: Callable[[], bool],
    ask: Callable[[str], str],
    sample_path: Path,
    fixture_path: Path,
    recordings_dir: Path,
    fs: FileSystem,
) -> int:
    say = run.say
    _check_environment(environ, interactive)
    metadata = _check_promotion_paths(fs, candidate, recordings_dir, fixture_path)
    raw = fs.read_bytes(candidate)
    meta = fs.read_bytes(metadata)
    _check_integrity(raw, meta, candidate.name)
    sample = _read_sample(fs, sample_path)
    original = fs.read_bytes(fixture_path)

    value = strict_parse(raw)
    if value is None:
        raise _Stop(EXIT_REFUSED, "refused: the candidate fails the strict parse (C0)")
    try:
        text = _as_read_text(raw)
        results = _demo_pass(_TextConnector(text), sample)
    except PassFailure as failure:
        code = failure.code
        del failure
        raise _Stop(EXIT_REFUSED, f"refused: the candidate fails the gates: {code}") from None
    checks = compatibility(raw, results)
    failing = [name for name, ok in checks.items() if not ok]
    if failing:
        raise _Stop(EXIT_REFUSED, "refused: incompatible with the existing fixture tests: " + ", ".join(failing))

    canonical = canonical_bytes(value)
    reparsed = strict_parse(canonical)
    if reparsed is None or not strict_equal(reparsed, value):
        raise _Stop(EXIT_REFUSED, "refused: the re-serialisation is not semantically equal")
    try:
        canonical_results = _demo_pass(_TextConnector(_as_read_text(canonical)), sample)
    except PassFailure:
        raise _Stop(EXIT_REFUSED, "refused: the re-serialisation fails the gates") from None
    if canonical_results != results:
        raise _Stop(EXIT_REFUSED, "refused: the re-serialisation gives other results")
    if _lf(original) == canonical:
        raise _Stop(EXIT_REFUSED, "no change: the fixture already has this content; nothing written")

    candidate_sha = _sha256(raw)
    say(f"candidate SHA-256 (raw bytes): {candidate_sha}")
    say(f"fixture to be written, SHA-256: {_sha256(canonical)}")
    say(f"current fixture SHA-256 (LF-normalised): {_sha256(_lf(original))}")
    say("items: " + ", ".join(f"{kind} {count}" for kind, count in _item_counts(results).items()))
    say("compatibility: " + ", ".join(f"{name} pass" for name in checks))
    answer = _ask(ask, f"Type the candidate's full SHA-256 to replace {fixture_path.name}; anything else cancels: ")
    if answer != candidate_sha:
        say("cancelled; fixture unchanged")
        return EXIT_REFUSED

    # Step 10: everything re-read and re-checked against what was validated.
    _check_promotion_paths(fs, candidate, recordings_dir, fixture_path)
    if fs.read_bytes(candidate) != raw or fs.read_bytes(metadata) != meta:
        raise _Stop(EXIT_REFUSED, "refused: the candidate or its metadata changed; fixture unchanged")
    if fs.read_bytes(fixture_path) != original:
        raise _Stop(EXIT_REFUSED, "refused: the fixture changed; fixture unchanged")
    try:
        _read_sample(fs, sample_path)  # paths (D17) and the pinned hash again (R402-05)
    except _Stop:
        raise _Stop(EXIT_REFUSED, "refused: the sample changed; fixture unchanged") from None

    return _replace_fixture(run, fs, fixture_path, original, canonical, sample, results)


def _temp_path(fs: FileSystem, fixture_path: Path) -> Path:
    return fixture_path.parent / f".{fixture_path.name}.{fs.token()}{TEMP_SUFFIX}"


def _stale_count(fs: FileSystem, fixture_path: Path) -> int:
    pattern = re.compile(r"\A\." + re.escape(fixture_path.name) + r"\.[0-9a-f]{32}" + re.escape(TEMP_SUFFIX) + r"\Z")
    try:
        return sum(1 for name in fs.list_names(fixture_path.parent) if pattern.match(name))
    except OSError:
        return 0


def _remove_own(run: _Run, fs: FileSystem, paths: list[Path]) -> list[Path]:
    """Delete this run's temporary files; return those still present."""
    for path in paths:
        if fs.exists(path):
            try:
                fs.unlink(path)
            except OSError:
                pass
    return [path for path in paths if fs.exists(path)]


def _write_and_replace(run: _Run, fs: FileSystem, fixture_path: Path, data: bytes, temps: list[Path]) -> None:
    temp = _temp_path(fs, fixture_path)
    created: list[Path] = []
    try:
        fs.write_exclusive(temp, data, created)
    finally:
        temps.extend(created)
        run.own_files.extend(created)
        if created:
            run.changed = True
    fs.replace(temp, fixture_path)


def _replace_fixture(
    run: _Run,
    fs: FileSystem,
    fixture_path: Path,
    original: bytes,
    canonical: bytes,
    sample: bytes,
    results: ValidatedResults,
) -> int:
    say = run.say
    stale = _stale_count(fs, fixture_path)
    if stale:
        say(f"note: {stale} temporary file(s) from earlier runs left untouched")
    temps: list[Path] = []
    run.inspect.append(fixture_path)

    # Step 11: temporary file and replace.
    try:
        _write_and_replace(run, fs, fixture_path, canonical, temps)
    except (Exception, KeyboardInterrupt) as error:
        interrupted = isinstance(error, KeyboardInterrupt)
        del error
        try:
            current: bytes | None = fs.read_bytes(fixture_path)
        except OSError:  # cannot be verified (R402-07)
            current = None
        if current is None:
            return run.unverified("state unknown: the fixture could not be re-read")
        if current == original:
            left = _remove_own(run, fs, temps)
            cause = "interrupted" if interrupted else "failed"
            if left:
                return run.unverified(f"replacing the fixture {cause}; fixture unchanged; cleanup failed")
            say(f"replacing the fixture {cause}; fixture unchanged; cleanup complete")
            return EXIT_CLEANED
        if current != canonical:
            return run.unverified("state unknown: the fixture is neither the original nor the new content")
        return _restore(run, fs, fixture_path, original, temps, "the replace was interrupted after it took effect")

    # Step 12: verify the written bytes and the demo pass through the demo connector.
    try:
        verified = fs.read_bytes(fixture_path) == canonical and _demo_pass(DemoConnector(fixture_path), sample) == results
    except (Exception, KeyboardInterrupt):
        verified = False
    if not verified:
        return _restore(run, fs, fixture_path, original, temps, "verification failed")

    left = _remove_own(run, fs, temps)
    if left:
        run.inspect.remove(fixture_path)
        return run.unverified("fixture replaced and verified, but a temporary file of this run remains")
    say(f"fixture replaced: {fixture_path.name}")
    say(f"new fixture SHA-256 (LF): {_sha256(canonical)}")
    say("PROVENANCE.md and samples/demo-response.json are now out of date; the existing tests fail until Story 3.2")
    say("updates the provenance note and regenerates the envelope; Story 3.3 then verifies the envelope independently.")
    return EXIT_OK


def _restore(run: _Run, fs: FileSystem, fixture_path: Path, original: bytes, temps: list[Path], reason: str) -> int:
    """Put the original bytes back and verify them by a re-read (D19)."""
    try:
        _write_and_replace(run, fs, fixture_path, original, temps)
    except (Exception, KeyboardInterrupt):
        pass
    try:
        restored = fs.read_bytes(fixture_path) == original
    except OSError:  # cannot be verified: state unknown (R402-07)
        restored = False
    left = _remove_own(run, fs, temps)
    if not restored:
        return run.unverified(f"{reason}; state unknown: the fixture could not be verified as the original")
    if left:
        return run.unverified(f"{reason}; fixture restored, but a temporary file of this run remains")
    run.say(f"{reason}; fixture restored to its original bytes")
    return EXIT_CLEANED


# --- entry point --------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["record"]:
        return record()
    if len(args) == 2 and args[0] == "promote":
        return promote(args[1])
    print("usage: python -m scripts.record_fixture record | promote <candidate-file>")
    return EXIT_REFUSED


if __name__ == "__main__":
    raise SystemExit(main())
