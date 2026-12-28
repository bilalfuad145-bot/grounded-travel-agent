"""Synthetic tools for learning the agent workflow without Google Maps data.

These functions are used only when TRAVEL_AGENT_MODE=demo. They do not call
Google Maps, do not return real destinations, and must never be used for actual
trip decisions.
"""

from __future__ import annotations


def search_places(text_query: str, city: str, country: str) -> dict[str, object]:
    """Return clearly synthetic place records for ADK tool-calling practice.

    DEMO ONLY: every item is invented test data, not a real business or place.
    It deliberately provides no real address, hours, rating or map URL.
    """
    return {
        "status": "demo_only",
        "source": "Synthetic fixture; not Google Maps data.",
        "notice": "Do not use this response for actual travel planning.",
        "query": text_query,
        "requested_area": f"{city}, {country}",
        "places": [
            {
                "name": "DEMO PLACE ONLY — Sample Heritage Gallery",
                "address": "No real address; synthetic fixture",
                "opening_hours": None,
                "rating": None,
                "google_maps_url": None,
            },
            {
                "name": "DEMO PLACE ONLY — Example Buna Café",
                "address": "No real address; synthetic fixture",
                "opening_hours": None,
                "rating": None,
                "google_maps_url": None,
            },
        ],
    }


def lookup_weather(location: str, target_date: str) -> dict[str, object]:
    """Return a synthetic forecast-shaped result for tool workflow practice.

    DEMO ONLY: this is not a weather observation or forecast.
    """
    return {
        "status": "demo_only",
        "source": "Synthetic fixture; not a weather service.",
        "notice": "This is not an actual forecast. Do not use for decisions.",
        "location": location,
        "date": target_date,
        "illustrative_condition": "Example condition (synthetic only)",
        "verified": False,
    }


def compute_routes(origin: str, destination: str, travel_mode: str = "DRIVE") -> dict[str, object]:
    """Return a synthetic route-shaped result for tool workflow practice.

    DEMO ONLY: duration and distance are placeholders, not calculated routes.
    """
    return {
        "status": "demo_only",
        "source": "Synthetic fixture; not Google Maps route data.",
        "notice": "No route was calculated. Do not use for actual travel.",
        "origin": origin,
        "destination": destination,
        "requested_mode": travel_mode,
        "duration": "12 minutes (synthetic placeholder)",
        "distance": "2 km (synthetic placeholder)",
        "verified": False,
    }
