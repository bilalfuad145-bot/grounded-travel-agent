"""Verify that the configured Gemini model can answer with this API key.

This sends a tiny test prompt to Gemini. It does not call Google Maps tools.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env", override=False)


def main() -> int:
    api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()

    if not api_key or api_key.startswith("PASTE_YOUR_"):
        print("ERROR: Set GOOGLE_API_KEY in the root .env file first.")
        return 1

    print(f"Checking configured model: {model}")
    client = genai.Client(api_key=api_key)

    try:
        response = client.models.generate_content(
            model=model,
            contents="Reply with the single word OK.",
        )
    except Exception as exc:  # SDK exceptions vary by transport/API version.
        print(f"MODEL CHECK FAILED: {type(exc).__name__}: {exc}")
        print("Check the model ID, key, project access and AI Studio rate limits.")
        print("Do not share your API key or an unredacted error log.")
        return 1

    print("SUCCESS: Gemini accepted the configured model and returned a response.")
    print(f"Response: {(response.text or '').strip()[:200]}")

    # Display currently listed Flash-Lite candidates for troubleshooting.
    print("\nFlash-Lite models visible to this API key:")
    try:
        candidates = []
        for item in client.models.list():
            name = getattr(item, "name", "") or ""
            if "flash-lite" in name.lower():
                candidates.append(name.removeprefix("models/"))
        if candidates:
            for name in sorted(set(candidates)):
                print(f"- {name}")
        else:
            print("- No Flash-Lite model names were returned by models.list().")
    except Exception as exc:
        print(f"- Could not list models: {type(exc).__name__}: {exc}")

    print("\nThe generation test is stronger evidence of access than the model list alone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
