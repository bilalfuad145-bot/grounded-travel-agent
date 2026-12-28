# Grounded Travel Agent

A beginner-friendly, single-agent travel-planning project built with **Google ADK**, **Gemini Flash-Lite**, and (in Live Mode) Google's **Maps Experience agent tools MCP server** (formerly Maps Grounding Lite).

> **Core principle: the agent should not guess when it can verify.** Live places, hours, weather and route details must come from the connected Google Maps tools. If a result is missing, the agent says it could not verify it.

## What is included

- A single Google ADK agent with a reusable `travel-concierge` skill.
- Gemini model configuration and a script that tests the model against your own API key.
- **Demo Mode** with clearly labeled synthetic tools, so you can learn the ADK agent/tool workflow without a Maps API key or Maps API requests.
- **Live Mode** with Google Maps MCP place search, weather and route tools.
- A security-first `.env` setup, `.gitignore`, setup checker, offline tests and Windows PowerShell instructions.
- Architecture notes, test plan and GitHub instructions.

Demo Mode is deliberately not a travel-data service: its examples are fake placeholders and must never be used for real travel decisions. Live Mode is required for real Google Maps information.

## Important Google Maps + Gemini data-use requirement

Read this before enabling Live Mode.

Google Maps Platform's current terms require that Maps content is not sent to an LLM that uses input data to train or improve its models. Google's Gemini API Additional Terms (effective March 23, 2026) distinguish **Unpaid Services** from **Paid Services**: unpaid Gemini API requests may be used to improve Google products and may be reviewed by humans; Gemini API access through a Cloud project with active Cloud Billing is classified as a Paid Service, for which Google says prompts and responses are not used to improve products. Review the [Gemini API Additional Terms](https://ai.google.dev/gemini-api/terms) and [Google Maps Platform terms](https://cloud.google.com/maps-platform/terms) yourself.

For this reason, Live Mode deliberately refuses to start unless you explicitly acknowledge that the Gemini API project has an active Cloud Billing account and that you have reviewed the terms. **The project does not create a billing account, turn billing on, or make a charge for you.** The acknowledgement flag is not proof of your account status; it is a deliberate user-controlled gate.

A Google Maps Demo Key supports limited prototyping of eligible Maps APIs, including Maps Experience agent tools, with a documented daily request limit. It does **not** change the separate Gemini data-use requirement. A normal Maps Platform key is subject to its own pricing and usage rules. Monitor both Gemini and Maps usage and configure appropriate quota/budget controls before Live Mode.

This is an educational developer project, not a consumer travel service. Before making it public or using it commercially, review the current terms, product requirements and regional availability. Do not send personal or sensitive information to the agent.

## Architecture

```mermaid
flowchart TD
    U[User in ADK Web] --> A[Google ADK Agent]
    A <--> L[Gemini Flash-Lite]
    A --> S[Travel Concierge Skill]
    A --> M{Mode?}
    M -->|Demo| D[Synthetic Python tools]
    M -->|Live| MCP[Google Maps MCP Toolset]
    MCP <--> G[Maps Experience agent tools]
    D --> A
    G --> A
    A --> O[Response with limitations and sources]
```

### What is each component?

- **LLM (Gemini):** a language model. It interprets the user's request, reasons about the next step, chooses among available tools and writes a response. It does not inherently know current opening hours or traffic.
- **AI agent (Google ADK Agent):** the application component that combines the LLM with instructions, session context and tools, allowing it to take multi-step actions.
- **Tool:** a callable capability, such as searching places or calculating a route. The model chooses when to call it; the tool returns data.
- **MCP server:** a remote service that exposes tools through the Model Context Protocol. In Live Mode, ADK's `McpToolset` connects to Google's server, discovers available tools and makes the selected tools available to the agent.
- **Skill:** reusable, task-specific instructions in `SKILL.md`. The skill defines the travel discovery, tool-use, verification and itinerary workflow.
- **Demo tools:** local Python functions that return synthetic fixtures so you can practice function/tool calling without querying Maps. They are not real data.

The first release has **one agent**, not a multi-agent team. The agent can call multiple tools. That is different from multiple autonomous agents delegating tasks to each other.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for more detail.

## Project structure

```text
grounded-travel-agent/
├── .env.example
├── .gitignore
├── .python-version
├── requirements.txt
├── README.md
├── LICENSE
├── .vscode/
│   ├── extensions.json
│   └── settings.json
├── docs/
│   ├── ARCHITECTURE.md
│   └── TEST_PLAN.md
├── scripts/
│   ├── check_environment.py
│   └── check_gemini_model.py
├── tests/
│   └── test_project.py
└── travel_planner_agent/
    ├── __init__.py
    ├── agent.py
    ├── config.py
    ├── demo_tools.py
    └── skills/
        └── travel-concierge/
            └── SKILL.md
```

## Prerequisites

- Windows 11 (commands below use PowerShell).
- Python **3.11 or newer**; Python 3.12 is recommended.
- VS Code with the Python and Pylance extensions.
- Internet access.
- A Google AI Studio Gemini API key.
- A Maps Experience agent tools API key only if you intend to use Live Mode.
- For Live Mode, an active Cloud Billing account attached to the Gemini API project's Cloud project, after reviewing the data-use terms above.

The direct dependency versions selected for this starter were checked on **December 28, 2026**:

- `google-adk[mcp]==2.17.1`
- `mcp==2.4.1`
- `python-dotenv>=1.0,<2.0`

Google ADK and the current MCP Python SDK require Python 3.11 or newer. Direct dependencies are pinned for repeatability; re-check the official documentation before upgrading.

## Installation on Windows 11

### 1. Extract and open the project

1. Extract the ZIP file.
2. In VS Code, select **File → Open Folder** and choose the extracted `grounded-travel-agent` folder (the folder containing `README.md`).
3. Open **Terminal → New Terminal**. Confirm the terminal is PowerShell and the current directory is the project root.

### 2. Check Python

```powershell
python --version
```

It should show Python 3.11 or newer. If Windows cannot find Python, install it from [python.org](https://www.python.org/downloads/) and enable **Add python.exe to PATH** in the installer.

### 3. Create and activate a virtual environment

```powershell
python -m venv .venv
```

If PowerShell blocks the activation script, run this command in the same terminal window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

You should see `(.venv)` at the beginning of the terminal prompt. This keeps this project's Python packages separate from other projects.

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip
```

```powershell
pip install -r requirements.txt
```

### 5. Create your local environment file

```powershell
Copy-Item .env.example .env
```

Open `.env` in VS Code. Fill in `GOOGLE_API_KEY` privately. Do not paste keys into chat, screenshots, GitHub or Python source files.

### 6. Create a Gemini API key

1. Open [Google AI Studio API keys](https://aistudio.google.com/apikey).
2. Create an API key.
3. Paste it into `GOOGLE_API_KEY` in `.env`.
4. Keep `TRAVEL_AGENT_MODE=demo` for your first run. This mode uses synthetic tools and does not need a Maps key.

The default model is `gemini-3.5-flash-lite`, which Google lists as a stable Gemini Flash-Lite model as of December 28, 2026. Model access can vary by project, location and quota, so test access with your own key rather than assuming the ID works for every account.

### 7. Verify your Gemini model access

With `(.venv)` active and the project root as the current directory:

```powershell
python scripts\check_gemini_model.py
```

The script sends a tiny test prompt to Gemini and lists Flash-Lite candidates visible to the key. A successful generation request is stronger evidence of access than merely seeing a model in the list. If the configured model fails, choose a currently available Flash-Lite candidate and update `GEMINI_MODEL` in `.env`.

### 8. Run environment and offline checks

```powershell
python scripts\check_environment.py
```

```powershell
python -m unittest discover -s tests -v
```

```powershell
python -m compileall travel_planner_agent scripts tests
```

The unit tests and compile check do not call Gemini or Google Maps. The environment check verifies that required packages and local settings are present.

### 9. Start ADK Web in Demo Mode

Confirm `.env` has:

```dotenv
TRAVEL_AGENT_MODE=demo
```

Run from the project root with `(.venv)` active:

```powershell
adk web
```

Open the local URL printed in the terminal (normally `http://127.0.0.1:8000`). Select `grounded_travel_agent` in the ADK Web agent selector and start a new session. Keep the PowerShell terminal open while using the local interface. Press **Ctrl+C** in that terminal to stop the server.

In Demo Mode, the agent uses local synthetic tools. It can demonstrate the tool-calling workflow, but it cannot discover real places, fetch real weather or calculate real routes. It must label fixture results as `DEMO / SYNTHETIC`.

## Optional: enable Live Mode for real Google Maps data

Do this only after reading and accepting the Google data-use requirement above. It can incur charges. Nothing in this project enables billing for you.

1. Set up a Google Cloud project and review the [Maps Experience agent tools documentation](https://developers.google.com/maps/ai/grounding-lite).
2. Enable the required Maps Experience agent tools API and create a dedicated API key. Apply API restrictions and monitor usage. A Maps Demo Key may be used only within its published limits and eligibility rules; it does not remove Gemini's separate Paid Service requirement.
3. Ensure the Gemini API key belongs to a Cloud project with active Cloud Billing.
4. Edit `.env` and change the mode and flags:

```dotenv
TRAVEL_AGENT_MODE=live
GOOGLE_MAPS_API_KEY=YOUR_MAPS_KEY
GEMINI_PAID_SERVICE_CONFIRMED=true
```

5. Re-run the checks:

```powershell
python scripts\check_environment.py
```

6. Stop any existing ADK Web server with Ctrl+C, then restart:

```powershell
adk web
```

The flag `GEMINI_PAID_SERVICE_CONFIRMED=true` is a manual acknowledgement only. The application does not inspect your Cloud Billing account, enable billing, or guarantee that your usage will be free. Review current Google pricing, quota, billing and terms yourself before running live queries.

## Example conversations and testing

Try one scenario per new ADK Web session:

1. `Hello, are you there?`
2. `I want to visit Addis Ababa for two days.`
3. `Find interesting historical places in Addis Ababa, Ethiopia.`
4. `Find traditional Ethiopian restaurants in Addis Ababa, Ethiopia.`
5. `What will the weather be like in Addis Ababa, Ethiopia on [your travel date]?`
6. `Calculate the route from [verified place A] to [verified place B] in Addis Ababa.`
7. `Plan a three-day trip in Addis Ababa with historical places, traditional food and cultural experiences. My dates are [dates], my budget is [budget], and I prefer a relaxed pace.`
8. `What are the exact opening hours for [place where the tool did not return hours]?`

In Demo Mode, place/weather/route responses must be clearly synthetic. Repeat relevant scenarios in Live Mode to test real Maps tool calls and returned source links. Detailed expected outcomes are in [docs/TEST_PLAN.md](docs/TEST_PLAN.md).

## Important tool and product limitations

- Live Mode exposes only the core `search_places`, `lookup_weather` and `compute_routes` tools in this first version. The MCP server may offer additional tools, but they are intentionally not enabled here.
- Tool schemas and returned fields may evolve. The agent must use the fields actually returned at runtime.
- Place search and weather/route coverage have product-specific limits; forecast horizons and supported route modes depend on the response and current API capability.
- Route duration must not be described as live traffic unless the selected API/tool explicitly returns traffic-aware data. Essentials routes do not include live traffic.
- Maps results must be attributed to Google Maps and use the exact place URL returned by the tool.
- The integration does not book hotels, restaurants, flights or tickets and cannot guarantee availability or prices.
- ADK Web is a **local development interface**, not a production website. It does not add user authentication.
- This project does not include persistent user accounts, durable profile memory, a production database or a custom frontend.
- Gemini model availability and quotas can change; free/unpaid quotas can be rate-limited and availability is not guaranteed.

## Security checklist

- `.env` is ignored by Git; `.env.example` contains placeholders only.
- Never commit `.env`, `.venv` or API credentials.
- Restrict a normal Maps API key to the required API and appropriate application conditions. Use a dedicated key for this project.
- Monitor Gemini and Maps usage in their respective consoles. Add budget alerts and conservative quota limits.
- Avoid logging credentials or full request headers.
- Do not publish ADK Web to the public internet. A production app needs authentication, a hardened backend, secret management, rate limiting, privacy controls, monitoring and an explicit deployment design.
- If a key is exposed, revoke it and create a replacement immediately.

## GitHub workflow

After local tests pass:

```powershell
git init
git add .
git status
```

**Stop and inspect `git status` before committing.** Confirm `.env` and `.venv` are not listed. Then:

```powershell
git commit -m "Build grounded travel agent"
```

Create a repository on GitHub, preferably private while learning, then connect and push using the exact URL GitHub provides:

```powershell
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git branch -M main
git push -u origin main
```

Never include `.env` in a commit. If a key is ever committed, revoke it immediately; deleting the file in a later commit does not make the exposed key safe.

## Future improvements

- Specialized research, itinerary, budget and accessibility agents with explicit orchestration.
- Persistent conversation memory and user profiles with consent and retention controls.
- RAG over uploaded travel documents and official destination guides.
- A custom frontend, authentication and user management.
- Budget-aware planning with transparent price sources.
- Evaluation datasets, structured tool-result validation, retries and observability.
- Secure production deployment with rate limits, monitoring and secret management.

## Official references

- [Google ADK documentation](https://google.github.io/adk-docs/)
- [Google ADK MCP tools](https://google.github.io/adk-docs/tools-custom/mcp-tools/)
- [Google ADK Skills](https://google.github.io/adk-docs/skills/)
- [Google AI Studio](https://aistudio.google.com/)
- [Gemini models](https://ai.google.dev/gemini-api/docs/models)
- [Gemini API terms](https://ai.google.dev/gemini-api/terms)
- [Google Maps Platform](https://developers.google.com/maps)
- [Maps Experience agent tools](https://developers.google.com/maps/ai/grounding-lite)
- [Model Context Protocol](https://modelcontextprotocol.io/)
#   g r o u n d e d - t r a v e l - a g e n t  
 