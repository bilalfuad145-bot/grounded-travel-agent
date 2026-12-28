"""Environment loading and validation for Grounded Travel Agent."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"

# Load only the project root .env. Existing process environment values win.
load_dotenv(ENV_FILE, override=False)
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "FALSE")


def _required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value or value.startswith("PASTE_YOUR_"):
        raise RuntimeError(
            f"Missing configuration: {name}. Copy .env.example to .env and "
            "fill in the required value. Never paste API keys into chat or source code."
        )
    return value


GOOGLE_API_KEY = _required_env("GOOGLE_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
if not GEMINI_MODEL:
    raise RuntimeError("GEMINI_MODEL must not be empty.")

TRAVEL_AGENT_MODE = os.getenv("TRAVEL_AGENT_MODE", "demo").strip().lower()
if TRAVEL_AGENT_MODE not in {"demo", "live"}:
    raise RuntimeError("TRAVEL_AGENT_MODE must be either 'demo' or 'live'.")

MAPS_MCP_URL = os.getenv(
    "MAPS_MCP_URL", "https://mapstools.googleapis.com/mcp"
).strip()

try:
    MAPS_MCP_TIMEOUT_SECONDS = int(os.getenv("MAPS_MCP_TIMEOUT_SECONDS", "10"))
except ValueError as exc:
    raise RuntimeError("MAPS_MCP_TIMEOUT_SECONDS must be a whole number.") from exc

if MAPS_MCP_TIMEOUT_SECONDS < 1 or MAPS_MCP_TIMEOUT_SECONDS > 120:
    raise RuntimeError("MAPS_MCP_TIMEOUT_SECONDS must be between 1 and 120.")

GOOGLE_MAPS_API_KEY: str | None = None

if TRAVEL_AGENT_MODE == "live":
    GOOGLE_MAPS_API_KEY = _required_env("GOOGLE_MAPS_API_KEY")

    if MAPS_MCP_URL != "https://mapstools.googleapis.com/mcp":
        raise RuntimeError(
            "MAPS_MCP_URL differs from the official Google endpoint. This starter "
            "project intentionally restricts the endpoint to Google's official MCP server."
        )

    paid_service_confirmed = os.getenv(
        "GEMINI_PAID_SERVICE_CONFIRMED", "false"
    ).strip().lower() in {"1", "true", "yes"}

    if not paid_service_confirmed:
        raise RuntimeError(
            "Live Google Maps + Gemini mode is blocked until you confirm the Gemini API "
            "project has an active Cloud Billing account. Google's current Gemini API "
            "terms classify API use through a project with active Cloud Billing as a "
            "Paid Service; unpaid Gemini requests may be used to improve Google products. "
            "Google Maps terms prohibit sending Maps content to an LLM that uses input "
            "for model training or improvement. Read README.md before changing "
            "GEMINI_PAID_SERVICE_CONFIRMED=true. This flag does not enable billing for you."
        )
