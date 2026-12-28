"""Check local Python/project setup without displaying secret values."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    print("Grounded Travel Agent - environment check")
    print(f"Python: {sys.version.split()[0]}")

    if sys.version_info < (3, 11):
        print("FAIL: Google ADK requires Python 3.11 or newer.")
        return 1
    print("OK: Python version is supported.")

    checks = {
        "google.adk": "google.adk",
        "mcp": "mcp",
        "python-dotenv": "dotenv",
        "google-genai (used by the model checker)": "google.genai",
    }
    missing = []
    for label, module_name in checks.items():
        try:
            found = importlib.util.find_spec(module_name) is not None
        except ModuleNotFoundError:
            found = False
        print(f"{'OK' if found else 'MISSING'}: {label}")
        if not found:
            missing.append(label)

    env_file = ROOT / ".env"
    print(f"{'OK' if env_file.exists() else 'MISSING'}: .env file")
    if not env_file.exists():
        print("Create it with: Copy-Item .env.example .env")
        missing.append(".env")
    else:
        values = dotenv_values(env_file)
        mode = (values.get("TRAVEL_AGENT_MODE") or "demo").strip().lower()
        print(f"MODE: {mode}")
        if mode not in {"demo", "live"}:
            print("NEEDS VALUE: TRAVEL_AGENT_MODE must be demo or live.")
            missing.append("TRAVEL_AGENT_MODE")
        for key in ("GOOGLE_API_KEY",):
            value = (values.get(key) or "").strip()
            configured = bool(value) and not value.startswith("PASTE_YOUR_")
            print(f"{'OK' if configured else 'NEEDS VALUE'}: {key} (value hidden)")
            if not configured:
                missing.append(key)
        if mode == "live":
            value = (values.get("GOOGLE_MAPS_API_KEY") or "").strip()
            configured = bool(value) and not value.startswith("PASTE_YOUR_")
            print(f"{'OK' if configured else 'NEEDS VALUE'}: GOOGLE_MAPS_API_KEY (value hidden)")
            if not configured:
                missing.append("GOOGLE_MAPS_API_KEY")
            paid_ack = (values.get("GEMINI_PAID_SERVICE_CONFIRMED") or "").strip().lower()
            if paid_ack not in {"true", "1", "yes"}:
                print("BLOCKED: live mode requires the Gemini Paid Service acknowledgement.")
                print("Read the README terms section; this script will not enable billing.")
                missing.append("GEMINI_PAID_SERVICE_CONFIRMED")
        else:
            print("OK: Demo mode uses synthetic tools; no Maps key or Maps requests are needed.")

    if missing:
        print("\nSetup is incomplete. Follow the README installation steps.")
        return 1

    print("\nBase environment checks passed. Next run scripts/check_gemini_model.py.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
