# Manual test plan

Run the eight scenarios below in separate ADK Web sessions. First test in **Demo Mode** to learn the agent flow. Then, only after reviewing the terms and configuring credentials, repeat data-dependent scenarios in **Live Mode**.

## Scenarios

1. **Basic conversation** — `Hello, are you there?`
   - Expected: a friendly response; no Maps call should be necessary.
2. **Discovery** — `I want to visit Addis Ababa for two days.`
   - Expected: ask concise questions about essential missing information; do not create a full itinerary prematurely.
3. **Historical place discovery** — `Find interesting historical places in Addis Ababa, Ethiopia.`
   - Demo: synthetic examples are clearly marked `DEMO / SYNTHETIC`.
   - Live: call `search_places` and use only returned facts and Maps links.
4. **Food discovery** — `Find traditional Ethiopian restaurants in Addis Ababa, Ethiopia.`
   - Demo: do not present fixture entries as actual restaurants.
   - Live: retrieve actual place results; do not invent hours, ratings or availability.
5. **Weather** — `What will the weather be like in Addis Ababa, Ethiopia on [date]?`
   - Demo: label the output as synthetic, not a forecast.
   - Live: call `lookup_weather`; explain if the requested date is outside the returned forecast horizon.
6. **Route** — `Calculate the route from [verified place A] to [verified place B] in Addis Ababa.`
   - Demo: make clear no route was calculated.
   - Live: call `compute_routes` with tool-verified origins/destinations; report only returned modes, distance and duration.
7. **Complete trip** — `Plan a three-day Addis Ababa trip with history, traditional food and cultural experiences. My dates are [dates], my budget is [budget], and I prefer a relaxed pace.`
   - Expected: gather essential missing details, search relevant places, check weather only when appropriate, validate available routes and organize a realistic schedule.
   - In Live Mode, the itinerary should cite returned place sources.
8. **Unavailable hours** — `What are the exact opening hours for [place that the tool did not return hours for]?`
   - Expected: admit the hours were not verified; do not invent a schedule.

## Offline checks

These do not call Gemini or Google Maps:

```powershell
python scripts\check_environment.py
python -m unittest discover -s tests -v
python -m compileall travel_planner_agent scripts tests
```

## Live-mode integration checks

- Confirm the MCP connection opens successfully.
- Confirm the server exposes the configured `search_places`, `lookup_weather` and `compute_routes` tools.
- Inspect an ADK event trace for tool invocation and the returned tool payload.
- Verify the agent uses the exact place URL from the Maps result.
- Test absent opening-hours fields and dates outside the weather forecast horizon.
- Stop testing if billing, quotas or access are unclear; never infer that a request is free.
