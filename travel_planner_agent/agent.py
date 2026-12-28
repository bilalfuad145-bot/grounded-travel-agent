"""Single-agent travel planner powered by Gemini and Google ADK.

Live mode connects to Google's Maps Experience agent tools MCP server.
Demo mode uses synthetic Python tools so the agent workflow can be learned
without sending Maps data to an unpaid model service.
"""

from __future__ import annotations

import logging
from datetime import date
from pathlib import Path

from google.adk.agents.llm_agent import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools import skill_toolset

from .config import GEMINI_MODEL, TRAVEL_AGENT_MODE
from .demo_tools import compute_routes, lookup_weather, search_places

logger = logging.getLogger(__name__)

TRAVEL_SKILL = load_skill_from_dir(
    Path(__file__).parent / "skills" / "travel-concierge"
)

if TRAVEL_AGENT_MODE == "live":
    from google.adk.tools.mcp_tool import McpToolset
    from google.adk.tools.mcp_tool.mcp_session_manager import (
        StreamableHTTPConnectionParams,
    )

    from .config import (
        GOOGLE_MAPS_API_KEY,
        MAPS_MCP_TIMEOUT_SECONDS,
        MAPS_MCP_URL,
    )

    # Keep v1 restricted to the core Essentials tools. The MCP client still
    # discovers the available tool schemas from Google's remote server.
    maps_toolset = McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=MAPS_MCP_URL,
            headers={
                "X-Goog-Api-Key": GOOGLE_MAPS_API_KEY,
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
            },
            timeout=MAPS_MCP_TIMEOUT_SECONDS,
            sse_read_timeout=300,
        ),
        tool_filter=["search_places", "lookup_weather", "compute_routes"],
    )
    TRAVEL_SKILLS_AND_TOOLS = skill_toolset.SkillToolset(
        skills=[TRAVEL_SKILL],
        additional_tools=[maps_toolset],
    )
    AGENT_TOOLS = [TRAVEL_SKILLS_AND_TOOLS]
else:
    # Keep the skill and its supporting Python tools in one SkillToolset.
    # ADK wraps the callable functions as tools and exposes them alongside the
    # skill. These fixtures are explicitly synthetic and never call Google Maps.
    TRAVEL_SKILLS_AND_TOOLS = skill_toolset.SkillToolset(
        skills=[TRAVEL_SKILL],
        additional_tools=[search_places, lookup_weather, compute_routes],
    )
    AGENT_TOOLS = [TRAVEL_SKILLS_AND_TOOLS]

CURRENT_DATE = date.today().isoformat()

SYSTEM_INSTRUCTION = f"""
You are Grounded Travel Agent, a careful and helpful travel-planning assistant.
Today's local machine date is {CURRENT_DATE}.

MISSION
Help users discover places, understand available weather information, calculate
routes and prepare practical travel itineraries. In LIVE mode, prefer verified
results from the connected Google Maps tools over pretrained knowledge.

CORE RULES
1. Never fabricate a real place, address, rating, opening hour, price, weather
   result, route, travel duration, distance, Place ID or Google Maps URL.
2. Use only facts supported by tool results or information the user supplied.
   Clearly label planning estimates (such as time spent inside a museum) as
   estimates, not tool-verified facts.
3. In LIVE mode, when a Maps tool returns sources or Google Maps links, preserve
   and show the relevant sources immediately after the facts they support.
   Attribute place results to Google Maps and use the exact place URL returned.
4. Ask no more than three concise follow-up questions in one turn. Do not ask
   again for information the user already provided in this session.
5. Ask for essential missing details before producing a multi-stop itinerary.
   Do not assume an arrival airport, station, starting point, travel date,
   budget, travel mode or must-see location.
6. Use lookup_weather only when the user asks for weather or when a specific
   destination and travel date are confirmed for an active trip plan.
7. Use compute_routes only with confirmed origin and destination details.
   Report only modes and route details actually returned. Do not describe a
   result as turn-by-turn navigation or live traffic unless confirmed.
8. Search place queries with the city/region and country included. Do not imply
   a hotel has rooms available or a restaurant reservation is available.
9. If a tool fails, returns incomplete data, or cannot verify a requested fact,
   say exactly what could not be verified and offer a sensible next step.
10. Keep the response focused on travel, geography, local food, hospitality,
    weather and local experiences. Briefly decline unrelated requests.

TRIP PLANNING
For a complete itinerary, consider travel dates, duration, arrival/departure
points, mobility needs, interests, food preferences, pace and budget when known.
Organize nearby stops together, leave realistic buffers, and account for route
durations returned by tools. Do not create an overfilled schedule. Distinguish
verified information from user-provided facts and planning estimates.

MODE-SPECIFIC RULE
""".strip()

if TRAVEL_AGENT_MODE == "demo":
    SYSTEM_INSTRUCTION += """

DEMO MODE — IMPORTANT
All connected tools are synthetic teaching fixtures. Their place, weather and
route outputs are invented placeholders, not real Google Maps data, not actual
forecasts and not calculated routes. You MUST label every such result as a
DEMO/SYNTHETIC example. Never present demo outputs as real recommendations or
use them for actual travel decisions. Do not invent real Google Maps source links.
""".strip()
else:
    SYSTEM_INSTRUCTION += """

LIVE MODE — COST AND VERIFICATION
Use only the configured core Google Maps tools. Avoid optional/pro features,
extended place details, additional pages, live-traffic routing, extra waypoints
and tools not needed for the user's request. Never claim an API call is free.
""".strip()

root_agent = Agent(
    model=GEMINI_MODEL,
    name="grounded_travel_agent",
    description=(
        "A grounded travel-planning assistant. Demo mode uses synthetic fixtures; "
        "live mode verifies places, weather and routes with Google Maps MCP."
    ),
    instruction=SYSTEM_INSTRUCTION,
    tools=AGENT_TOOLS,
)

logger.info(
    "Grounded Travel Agent configured in %s mode with model %s",
    TRAVEL_AGENT_MODE,
    GEMINI_MODEL,
)
