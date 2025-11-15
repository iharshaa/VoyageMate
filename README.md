# VoyageMate 🌍

**100% Dynamic Multi-Agent Travel Planning System**

A production-ready, Gemini-powered multi-agent system for intelligent travel itinerary planning with **ZERO static data** - all information fetched in real-time from the internet.

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Google ADK](https://img.shields.io/badge/Google-ADK%20Compatible-4285F4.svg)](https://cloud.google.com/agent-builder)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Dynamic Data](https://img.shields.io/badge/Data-100%25%20Dynamic-brightgreen.svg)]()

---

## 🎯 Overview

VoyageMate is an advanced travel planning system that uses **7 specialized AI agents** working in concert to create personalized, feasible, and budget-conscious travel itineraries. The system leverages Google's Gemini LLM with **100% dynamic web research** - NO static CSV files, NO pre-defined data, NO limitations!

### Key Features

✅ **100% Dynamic Data** - ZERO static files, all information from real-time internet research  
✅ **Unlimited Global Coverage** - ANY destination worldwide, not limited to pre-loaded cities  
✅ **Google ADK Compatible** - Test locally with `adk web`, deploy to GCP Agent Space  
✅ **Gemini LLM Only** - Powered by `google-generativeai` (gemini-2.0-flash-exp)  
✅ **Real-Time Everything** - Live attractions, current pricing, actual travel times  
✅ **Multi-Agent Architecture** - 7 specialized agents with distinct responsibilities  
✅ **Interactive CLI** - User-friendly prompts for destination, dates, budget, and preferences  
✅ **Always Current** - No outdated data, no manual CSV updates required  
✅ **Budget Management** - Intelligent cost calculation with real-time pricing research  
✅ **Logistics Planning** - Current travel times via web search, not static estimates  
✅ **Iterative Refinement** - Automatic quality evaluation with refinement loops  
✅ **Memory Systems** - Session state + long-term user preference storage  
✅ **Observability** - Comprehensive logging, metrics, and tracing  
✅ **Multiple Interfaces** - Interactive CLI, REST API (FastAPI), and Jupyter Notebook  
✅ **Output Generation** - PDF itineraries and ICS calendar files  
✅ **A2A Protocol** - Structured JSON inter-agent communication  

---

## 🚀 Quick Start

### Option 1: Google ADK (Recommended for Production)

```powershell
# 1. Install Google ADK
npm install -g @google-cloud/adk

# 2. Set up environment
echo "GEMINI_API_KEY=your_key_here" > .env

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start local testing
adk web
```

**Access at**: `http://localhost:8080` - Full browser-based testing interface!

### Option 2: Traditional Python Demo

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set environment variable
$env:GEMINI_API_KEY="your_key_here"

# 3. Run interactive demo
python orchestrator/run_demo.py
```

See **[ADK_DEPLOYMENT.md](docs/ADK_DEPLOYMENT.md)** for complete deployment guide.

---

## 🌐 100% Dynamic Data Approach

### Why No Static Data?

VoyageMate uses **ZERO static data files**. All travel information is fetched dynamically:

**✅ Advantages:**
- 🌍 **Unlimited Coverage** - Works for ANY destination worldwide (Tokyo, Reykjavik, Marrakech, anywhere!)
- 📅 **Always Current** - Live pricing, real-time attractions, up-to-date travel info
- 🚀 **Zero Maintenance** - No CSV updates, no data staleness, no manual curation
- 📈 **Infinitely Scalable** - Add destinations without touching code
- 🧠 **Context-Aware** - Gemini understands nuances, preferences, and local context

**❌ Static Data Problems (Eliminated):**
- ~~Limited to 60-200 pre-defined cities~~
- ~~Outdated pricing and attraction information~~
- ~~Requires manual CSV updates~~
- ~~Large static files to maintain~~
- ~~Cannot handle new/emerging destinations~~

### How Dynamic Research Works

When you request a trip to **ANY destination**:

1. **DynamicSearchTool** generates intelligent search queries
2. **Gemini LLM** researches attractions, pricing, travel times using its knowledge
3. **Optional Google Search API** enhances results with live web data
4. **Agents process** real-time information for personalized recommendations
5. **Result**: Current, accurate itinerary for any city in the world

**Requirements:**
- `GEMINI_API_KEY` (required) - Get free key: https://makersuite.google.com/app/apikey
- `GOOGLE_SEARCH_API_KEY` (optional) - Enhances search with live web results
- `GOOGLE_SEARCH_ENGINE_ID` (optional) - Your custom search engine

**Without Google Search API**: System still works excellently using Gemini's extensive knowledge base!

### Example: Dynamic vs Static

**❌ OLD Static Approach:**
```
User: "Plan trip to Reykjavik"
System: "Error: Reykjavik not in database"
```

**✅ NEW Dynamic Approach:**
```
User: "Plan trip to Reykjavik"
System: ✓ Researches current Reykjavik attractions
        ✓ Finds live hotel pricing
        ✓ Calculates real travel times
        ✓ Creates personalized itinerary
Result: Perfect 5-day Reykjavik trip with Blue Lagoon, Northern Lights tours, etc.
```

**No Reykjavik CSV needed. Works for literally ANY destination!** 🚀

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    VoyageMate System                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐              │
│  │  Router  │──▶│ Research │──▶│  Budget  │              │
│  │  Agent   │   │  Agent   │   │  Agent   │              │
│  └──────────┘   └──────────┘   └──────────┘              │
│                       │                │                   │
│                       ▼                ▼                   │
│                 ┌──────────┐   ┌──────────┐              │
│                 │Logistics │──▶│Itinerary │              │
│                 │  Agent   │   │  Agent   │              │
│                 └──────────┘   └──────────┘              │
│                                      │                     │
│                                      ▼                     │
│                              ┌──────────────┐             │
│                              │  Evaluator   │             │
│                              │    Agent     │             │
│                              └──────┬───────┘             │
│                                     │                     │
│                        ┌────────────┴────────────┐        │
│                        ▼                         ▼        │
│                 ┌──────────┐            ┌────────────┐    │
│                 │Finalizer │            │ Refinement │    │
│                 │  Agent   │            │    Loop    │    │
│                 └──────────┘            └────────────┘    │
│                                                            │
│  ┌──────────────────────────────────────────────────┐    │
│  │              Tools & Infrastructure              │    │
│  ├──────────────────────────────────────────────────┤    │
│  │ • MCP Search  • Pricing  • Travel Time  • PDF   │    │
│  │ • SessionStore  • MemoryBank  • Gemini/MockLLM  │    │
│  └──────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 Project Structure

```
voyagemate/
├── agents/              # 7 specialized AI agents
│   ├── base_agent.py
│   ├── router_agent.py
│   ├── research_agent.py  (100% dynamic)
│   ├── budget_agent.py    (100% dynamic)
│   ├── logistics_agent.py (100% dynamic)
│   ├── itinerary_agent.py
│   ├── evaluator_agent.py
│   └── finalizer_agent.py
├── tools/               # Dynamic tools only
│   ├── dynamic_search.py  # Real-time web search + LLM research
│   └── pdf_generator.py   # PDF/ICS export
├── llm/                 # Gemini LLM only
│   ├── gemini_llm.py      # Google Gemini integration
│   └── mock_llm.py        # (Deprecated, not used)
├── memory/              # State management
│   ├── session_store.py   # Per-session state
│   └── memory_bank.py     # Long-term preferences
├── orchestrator/        # Main entry points
│   ├── run_demo.py        # Interactive CLI
│   └── api_server.py      # FastAPI REST API
├── data/                # NO DATA FILES (dynamic only)
│   └── README.md          # Explanation of dynamic approach
├── notebooks/           # Jupyter demos
│   └── demo.ipynb
├── docs/                # Documentation
│   ├── ADK_DEPLOYMENT.md
│   ├── DYNAMIC_SEARCH_TRANSFORMATION.md
│   └── GLOBAL_COVERAGE.md
├── adk.json             # Google ADK configuration
├── requirements.txt     # Python dependencies
├── Dockerfile           # Container deployment
└── .env                 # GEMINI_API_KEY (required)
│   ├── research_agent.py
│   ├── budget_agent.py
│   ├── logistics_agent.py
│   ├── itinerary_agent.py
│   ├── evaluator_agent.py
│   └── finalizer_agent.py
├── tools/               # MCP-like tools
│   ├── mcp_search.py
│   ├── mock_pricing.py
│   ├── travel_time.py
│   └── pdf_generator.py
├── llm/                 # LLM implementations
│   ├── gemini_llm.py
│   └── mock_llm.py
├── memory/              # State & memory management
│   ├── session_store.py
│   └── memory_bank.py
├── orchestrator/        # Workflow orchestration
│   ├── run_demo.py
│   └── api_server.py
├── data/                # Sample datasets
│   ├── attractions_sample.csv
│   └── city_distances.csv
├── notebooks/           # Jupyter demos
│   └── demo.ipynb
├── docs/                # Documentation
│   ├── report.md
│   ├── prompts.md
│   ├── architecture.puml
│   └── architecture.png
├── tests/               # Unit tests
│   ├── test_agents.py
│   └── test_tools.py
└── demos/               # Sample outputs
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- pip or conda

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd Voyagemate

# Install dependencies
pip install -r requirements.txt

# (Optional) Set Gemini API key
export GEMINI_API_KEY="your-api-key-here"
```

---

### Option 1: Interactive CLI (Recommended) 🎯

Run the interactive demo with user-friendly prompts:

```bash
python orchestrator/run_demo.py
```

**You'll be guided through:**
- 📍 Destination selection
- 📅 Travel dates
- ⏱️ Trip duration
- 💰 Budget planning
- 🎯 Activity preferences
- 🚶 Travel pace

**See [`docs/INTERACTIVE_GUIDE.md`](docs/INTERACTIVE_GUIDE.md) for detailed examples!**

---

### Option 2: Run API Server 🌐

```bash
# Start FastAPI server
python orchestrator/api_server.py

# Server runs on http://localhost:8000
# API docs at http://localhost:8000/docs
```

### Example API Request

```bash
curl -X POST "http://localhost:8000/plan-trip" \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Paris",
    "start_date": "2025-06-15",
    "duration_days": 4,
    "budget": 2000,
    "preferences": {
      "categories": ["Museum", "Landmark"],
      "pace": "moderate"
    }
  }'
```

---

## 📓 Kaggle Notebook

The project includes a comprehensive Jupyter notebook (`notebooks/demo.ipynb`) that demonstrates:

1. System architecture and agent design
2. Data loading and exploration
3. Agent initialization and A2A messaging
4. Full pipeline execution
5. Refinement loop demonstration
6. PDF and ICS generation
7. Observability and metrics

**To run in Kaggle:**

1. Upload the entire project folder
2. Open `notebooks/demo.ipynb`
3. Run all cells (uses MockLLM by default)

---

## 🐳 Docker Deployment

### Build and Run Locally

```bash
# Build Docker image
docker build -t voyagemate:latest .

# Run container
docker run -p 8000:8000 voyagemate:latest

# Access at http://localhost:8000
```

### Deploy to Google Cloud Run

```bash
# Authenticate with Google Cloud
gcloud auth login

# Set project
gcloud config set project YOUR_PROJECT_ID

# Build and deploy
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/voyagemate
gcloud run deploy voyagemate \
  --image gcr.io/YOUR_PROJECT_ID/voyagemate \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

---

## 🧪 Testing

```bash
# Run all tests
python -m unittest discover tests

# Run specific test file
python -m unittest tests/test_agents.py

# Run with verbose output
python -m unittest discover tests -v
```

---

## 📊 Agent Details

| Agent | Purpose | Tools Used | Output |
|-------|---------|------------|--------|
| **RouterAgent** | Routes requests to appropriate agents | LLM | Routing decision |
| **ResearchAgent** | Finds attractions and activities | MCP Search, LLM | Attraction recommendations |
| **BudgetAgent** | Calculates costs and manages budget | Pricing Tool, LLM | Budget breakdown |
| **LogisticsAgent** | Plans travel times and logistics | Travel Time Tool, LLM | Logistics info |
| **ItineraryAgent** | Creates day-by-day itinerary | LLM | Complete itinerary |
| **EvaluatorAgent** | Scores and evaluates itinerary | LLM | Quality score + feedback |
| **FinalizerAgent** | Generates final deliverables | PDF Generator | PDF + ICS files |

---

## 🔧 Configuration

### Environment Variables

```bash
# LLM Configuration
GEMINI_API_KEY=your-api-key        # Gemini API key
USE_MOCK_LLM=true                  # Force MockLLM mode

# Server Configuration
PORT=8000                          # API server port
```

### Customization

- **Add new destinations**: Edit `data/attractions_sample.csv`
- **Adjust pricing**: Modify `tools/mock_pricing.py`
- **Change agent behavior**: Update prompt templates in `docs/prompts.md`

---

## 📈 Observability

The system includes comprehensive observability:

- **Logging**: Structured logs with timestamps and severity levels
- **Metrics**: Agent call counts, execution times, error rates
- **Tracing**: A2A message flow tracking
- **Session Management**: Complete conversation history

Access metrics via:

```bash
GET /metrics
```

---

## 🎓 Learning Concepts Implemented

✅ Multi-agent system  
✅ LLM-powered agents (Gemini)  
✅ Parallel agent execution  
✅ Sequential agent workflows  
✅ Loop/refinement agents  
✅ Tool integration (MCP-like search, custom tools)  
✅ Session state management  
✅ Long-term memory (Memory Bank)  
✅ Context compaction  
✅ Observability (logging, metrics, tracing)  
✅ Agent evaluation and scoring  
✅ A2A protocol (structured JSON messages)  
✅ Deployment (Docker, FastAPI, Cloud Run)  

---

## 📄 Documentation

- **Architecture**: `docs/architecture.puml` and `docs/architecture.png`
- **Detailed Report**: `docs/report.md`
- **Agent Prompts**: `docs/prompts.md`
- **API Documentation**: http://localhost:8000/docs (when server running)

---

## 🤝 Contributing

Contributions welcome! Areas for enhancement:

- Additional destination data
- More sophisticated pricing models
- Real-time API integrations (weather, flights)
- Enhanced evaluation metrics
- Multi-language support

---

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details

---

## 🙏 Acknowledgments

- Google Gemini API
- FastAPI framework
- Pandas for data processing
- The open-source community

---

**VoyageMate** - Intelligent Travel Planning Through Multi-Agent Collaboration

For questions or issues, please open a GitHub issue or contact the maintainers.
