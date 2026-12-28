# Architecture

## Runtime flow

```mermaid
flowchart TD
    U[User in ADK Web] --> A[Google ADK Agent]
    A <--> L[Gemini Flash-Lite]
    A --> S[Travel Concierge Skill]
    A --> MODE{Mode}
    MODE -->|Demo| D[Local synthetic Python tools]
    MODE -->|Live| M[MCP Toolset]
    M <--> G[Google Maps Experience agent tools]
    D --> A
    G --> A
    A --> O[Response with limitations and source links]
```

## Component responsibilities

- **Gemini (LLM):** interprets user language, identifies missing details, selects tools and writes responses. It is not the source of truth for current place, weather or route facts.
- **Google ADK:** hosts the agent, system instructions, skill/toolset, optional MCP connection and ADK Web runtime.
- **MCP:** standardizes the client/server interface ADK uses to discover and call remote tools.
- **Maps Experience agent tools:** Google-hosted MCP server that returns Maps-backed place, weather and route information in Live Mode.
- **Travel skill:** domain procedure loaded by ADK. It defines discovery, tool-use, verification, attribution and itinerary rules.
- **Demo tools:** local Python functions that return synthetic examples to demonstrate tool calling. They never contact Google Maps and must never be presented as actual travel information.
- **Configuration:** loads credentials from the project-root `.env`. No credentials are placed in Python source.

## Single agent, multiple tools

The first release has one `root_agent`. It delegates specific operations to tools rather than other agents. This is easier to debug and cheaper to operate. Later, dedicated research, itinerary, budget and accessibility agents can be introduced when there is a clear need for agent-to-agent delegation.

## Modes

### Demo Mode (default)

- Requires a Gemini API key only.
- Uses local synthetic Python tools.
- Makes no Maps MCP requests and does not require a Maps key.
- All fixture results are visibly marked as synthetic and are unsuitable for real travel decisions.

### Live Mode (explicit opt-in)

- Requires a Maps API key and the user-controlled Gemini Paid Service acknowledgement.
- Connects to `https://mapstools.googleapis.com/mcp` using ADK's `McpToolset` and Streamable HTTP.
- Filters to `search_places`, `lookup_weather` and `compute_routes`.
- Uses the tool schemas/results actually discovered at runtime; returned fields can evolve.
- Preserves Google Maps source attribution and exact returned place links.

The Paid Service acknowledgement is not an API check and does not enable billing. Read the terms and README before using Live Mode.

## Data and memory boundaries

ADK Web sessions provide conversation context while the local service is running. This starter does not implement user accounts, durable profile memory or a production database. It does not cache Maps results to build a place database. Google Maps content must be attributed and used in accordance with Google Maps Platform terms.

## Failure handling and validation

- Missing required environment variables fail early with a clear configuration message.
- Demo tool data is synthetic and explicitly labeled.
- Live tool definitions are discovered over MCP; this project does not hard-code a tool schema.
- Missing fields are reported as unavailable rather than inferred.
- A model-check script validates the configured Gemini model independently from Maps.
