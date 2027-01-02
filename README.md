<div align="center">

# ✈️ TripMate AI

### A multi-agent travel planner built with LangGraph and MCP

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?logo=langchain&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Groq](https://img.shields.io/badge/LLM-Groq-F55036)
![MCP](https://img.shields.io/badge/Protocol-MCP-6E56CF)

*Describe your trip, review the draft, and get a polished travel plan.*

</div>

---

## ✨ Features

- 🧠 **Supervisor agent** picks only the specialists each request needs
- 🛡️ **Input guardrail** blocks off-topic and harmful requests (it allows the request if the check itself fails)
- 🙋 **Human-in-the-loop**: approve the draft or ask for changes
- 🔌 **MCP tools** for flights, web search and weather
- 💾 **PostgreSQL checkpoints** save each thread’s state, so a paused run can resume
- 🌙 **Web UI** with Copy and Download PDF

## 🏗️ How it works

```mermaid
flowchart TD
    U([User request]) --> S{Guardrail + Supervisor}
    S -- blocked --> X[Explain why and stop]
    S -- allowed --> A
    subgraph A [Selected specialists, run in order]
        direction LR
        F[✈️ Flight] --> H[🏨 Hotel] --> W[🌦️ Weather] --> B[💰 Budget]
    end
    A --> I[🗺️ Itinerary draft]
    I --> R{{🙋 Human review}}
    R -- approve or give feedback --> Z[✅ Final plan]
```

The supervisor can skip any of the first four specialists. The itinerary agent always runs. Feedback is applied once by the final agent.

| Agent | Job | Powered by |
|---|---|---|
| Flight | Routes, airlines, fare guidance | AviationStack MCP + LLM |
| Hotel | Places to stay | Tavily MCP |
| Weather | Current conditions and forecast | Custom Weather MCP |
| Budget | Costs, risks, savings | LLM |
| Itinerary | Day-by-day draft | LLM |
| Final | Polished answer using your feedback | LLM |

> ℹ️ Fares and costs are estimates, not live quotes. Check prices and availability before booking.

## 🧰 Tech stack

**Backend:** FastAPI, LangGraph, LangChain, Groq (`qwen/qwen3.8-27b`)
**Tools:** Model Context Protocol (Tavily, AviationStack, Weather)
**Storage:** PostgreSQL
**Frontend:** HTML, CSS, JavaScript, marked, DOMPurify, html2pdf.js

## 🚀 Getting started

You need Python 3.10+, a PostgreSQL database and API keys for the services below.

```bash
git clone <your-repo-url>
cd <your-repo-folder>

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_key
DATABASE_URL=postgresql://user:password@host:5432/dbname
TAVILY_API_KEY=your_tavily_key
AVIATIONSTACK_API_KEY=your_aviationstack_key
# Add your weather provider's key, as named in your weather MCP server
```

The app adds `sslmode=require` to the database URL. For a local database without SSL, append `?sslmode=disable`.

```bash
python app.py
```

Open **http://127.0.0.1:8000** 🎉

## 💬 Try these

- *Plan a 7 days Japan trip from India under 2 lakhs.*
- *Plan a 5 days Dubai trip with flights, hotels and sightseeing.*
- *What should I pack for Thailand next week?*

## 🔗 API

| Method | Endpoint | Body | Purpose |
|---|---|---|---|
| POST | `/api/travel` | `message`, `thread_id?` | Start a plan |
| POST | `/api/travel/approve` | `thread_id`, `approved`, `feedback?` | Approve or revise |
| GET | `/health` | none | Health check |

## 📁 Project structure

```
├── app.py            # FastAPI routes
├── backend.py        # LangGraph agents and workflow
├── mcp_client.py     # MCP connections
├── templates/index.html
├── static/           # style.css, script.js
├── docs/             # Diagrams
└── requirements.txt
```

## 📈 Project evolution

<details>
<summary><b>Part 1:</b> Multi-agent system without MCP</summary>

![Part 1](docs/part1.png)
</details>

<details>
<summary><b>Part 2:</b> Adding MCP</summary>

![Part 2](docs/part2.png)
</details>

<details>
<summary><b>Part 3:</b> Supervisor, guardrails and human-in-the-loop</summary>

![Part 3](docs/part3.png)

*Design diagram. The flow under “How it works” reflects the current code.*
</details>

## 🛣️ Roadmap

- [ ] Loop revisions back to the relevant agents for another review
- [ ] Live flight pricing
- [ ] Run specialists in parallel

## 🤝 Contributing

Issues and pull requests are welcome.
