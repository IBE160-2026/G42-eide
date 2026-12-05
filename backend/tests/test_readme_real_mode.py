"""README's real-mode section (Story 2.11, rows RA1–RA4, RA6, RA7; AR-8, AR-16, AR-23, G-5).

The claims are checked against the settings and the frontend where they name a value, so the
README cannot drift from the implementation unnoticed. Text only; nothing is started.
"""

import json
import re
from pathlib import Path

from app.config import Settings

REPO_ROOT = Path(__file__).resolve().parents[2]
RETENTION_URL = "https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data"
TRAINING_URL = "https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training"


def _readme() -> str:
    """README.md with line endings, emphasis and code markers removed, whitespace collapsed."""
    raw = (REPO_ROOT / "README.md").read_bytes().decode("utf-8")
    return " ".join(raw.replace("*", "").replace("`", "").split())


def _default(name: str) -> object:
    return Settings.model_fields[name].default


def _norwegian(number: object) -> str:
    """20 → "20", 60000 → "60 000" (Norwegian thousands separator)."""
    return f"{number:,}".replace(",", " ")


def test_key_and_mode() -> None:  # RA1
    text = _readme()
    assert "Ekte modus (valgfritt, med egen API-nøkkel)" in text
    assert "backend/.env ignoreres av Git og skal aldri committes" in text
    assert "AI_MODE=real" in text and "ANTHROPIC_API_KEY=" in text
    assert "uten --reload" in text
    assert "Sett AI_MODE=demo og start backend på nytt" in text


def test_cost_controls_match_the_settings() -> None:  # RA2
    text = _readme()
    assert "ikke en budsjettgaranti" in text
    assert f"høyst {_default('ai_call_cap')} betalte kall per backend-kjøring (AI_CALL_CAP" in text
    assert "telleren nullstilles når backend startes på nytt" in text
    assert f"høyst {_norwegian(_default('max_input_tokens'))} input-tokens per kall (dokument og instruksjoner" in text
    assert f"høyst {_norwegian(_default('ai_max_tokens'))} output-tokens per kall" in text
    assert "ingen automatiske nye forsøk" in text
    assert f"{_default('ai_timeout_seconds')} sekunder per nettverksoperasjon (ikke for hele kallet)" in text
    assert "kan likevel bli fakturert" in text
    assert "forbruksgrense og forhåndsbetalte kreditter med automatisk påfylling slått av" in text
    assert "modellen Claude Haiku 5.5" in text and _default("ai_model") == "claude-haiku-5-5"


def test_retry_and_replay() -> None:  # RA3, G-5
    text = _readme()
    assert "Hvert nytt trykk på Generer etter en feil kan gi et nytt betalt kall" in text
    assert "et gjentatt kall koster like mye som det første" in text
    assert "Mistet svar betyr ikke at kallet var gratis" in text
    assert "Appen hindrer heller ikke at nettleseren i sjeldne tilfeller sender en forespørsel på nytt" in text
    assert "sjekk forbruket i Anthropic Console før du prøver igjen" in text
    lowered = text.lower()
    for claim in ("nøyaktig én gang", "nøyaktig ett kall", "aldri betale to ganger"):
        assert claim not in lowered


def test_privacy_statement() -> None:  # RA4, AR-8
    text = _readme()
    assert "Dokumentet ditt og resultatene sendes til Anthropic" in text
    assert "Appen lagrer ikke opplastede filer eller resultater" in text
    assert "slettes inndata og utdata innen 30 dager og brukes ikke til å trene modeller, med unntak" in text
    assert RETENTION_URL in text and TRAINING_URL in text
    assert re.search(r"\(sjekket \d{1,2}\. (januar|februar|mars|april|mai|juni|juli|august|september|oktober|november|desember) \d{4}\)", text)
    lowered = text.lower()
    for promise in ("slettes alltid", "garantert slettet", "slettes uten unntak", "aldri lagret hos anthropic"):
        assert promise not in lowered
    # The page the app links in its external-AI notice is the one the README cites.
    notice = (REPO_ROOT / "frontend" / "components" / "ExternalAiNotice.tsx").read_text("utf-8")
    assert RETENTION_URL in notice


def test_limits_and_known_limitations() -> None:  # RA6, AR-23
    text = _readme()
    mib = _default("max_upload_bytes")
    assert mib == 10 * 1024 * 1024
    pages, chars = _default("max_pdf_pages"), _norwegian(_default("max_text_chars"))
    assert f"høyst 10 MB, {pages} sider og {chars} tegn" in text
    assert "kommer i senere stories" not in text
    assert "Ingen tekstgjenkjenning (OCR)" in text
    assert "Tabeller og figurer kan bli lest dårlig eller ikke i det hele tatt" in text
    assert "Resultatene lagres ikke" in text
    assert "(de tas i bruk i en senere story)" not in text


def test_local_only_startup() -> None:  # RA7, AD-3
    text = _readme()
    assert "uv run uvicorn app.main:app --host 127.0.0.1 --port 8000" in text
    scripts = json.loads((REPO_ROOT / "frontend" / "package.json").read_text("utf-8"))["scripts"]
    assert scripts["dev"] == "next dev -H localhost"
