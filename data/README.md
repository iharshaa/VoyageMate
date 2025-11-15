# VoyageMate Data Directory

## 🚀 100% Dynamic Data Approach

**VoyageMate uses NO static data files.** All travel information is fetched dynamically in real-time from:

- **Gemini AI LLM** - For intelligent research and recommendations
- **Google Custom Search API** (optional) - For live web search results
- **Real-time Internet Knowledge** - Always current, never outdated

---

## Why No Static Data?

### ✅ Advantages of Dynamic Approach:

1. **Global Coverage** - Any destination worldwide, not limited to pre-loaded cities
2. **Always Current** - Live pricing, real-time travel info, up-to-date attractions
3. **No Maintenance** - No CSV updates needed, no data staleness
4. **Scalable** - Works for ANY city/country without adding data files
5. **Smart** - LLM understands context, preferences, and nuances

### ❌ Problems with Static Data (Now Eliminated):

- ~~Limited to pre-defined cities only~~
- ~~Outdated prices and attraction info~~
- ~~Manual data updates required~~
- ~~Large CSV files to maintain~~
- ~~Cannot handle new destinations~~

---

## How Dynamic Search Works

When you ask VoyageMate to plan a trip to **any destination**:

1. **DynamicSearchTool** generates intelligent search queries
2. **Gemini LLM** researches attractions, pricing, travel times
3. **Real-time knowledge** provides current, accurate information
4. **No pre-stored data** - everything is fetched on demand

### Example: Planning Tokyo Trip

```
User Input: "Tokyo, Japan, 5 days, $2000 budget, interested in culture & tech"

Dynamic Process:
1. ResearchAgent → Uses Gemini to find current Tokyo attractions
2. BudgetAgent → Researches live pricing for hotels, food, transit
3. LogisticsAgent → Looks up real travel times between locations
4. ItineraryAgent → Creates optimized schedule
5. Result → Personalized, current, accurate Tokyo itinerary
```

**No Tokyo CSV needed. Works for Auckland, Bangkok, Dubai, anywhere!**

---

## Configuration

### Required:
- **GEMINI_API_KEY** in `.env` file
  - Get your key: https://makersuite.google.com/app/apikey
  - Free tier available

### Optional (Enhanced Search):
- **GOOGLE_SEARCH_API_KEY** - For Google Custom Search API
- **GOOGLE_SEARCH_ENGINE_ID** - Your search engine ID

Without Google Search API, VoyageMate uses Gemini's knowledge (still very effective!).

---

## Legacy Data Files (REMOVED)

The following files have been **permanently removed** in favor of 100% dynamic search:

- ~~`attractions_sample.csv`~~ - Static attraction database (replaced by live search)
- ~~`city_distances.csv`~~ - Pre-calculated distances (replaced by real-time lookup)
- ~~`tools/mcp_search.py`~~ - CSV search tool (replaced by DynamicSearchTool)
- ~~`tools/travel_time.py`~~ - Static time estimates (replaced by dynamic research)
- ~~`tools/mock_pricing.py`~~ - Hardcoded prices (replaced by live pricing)

All functionality now handled by: **`tools/dynamic_search.py`**

---

## File Purpose

This directory contains only:

- **`.keep`** - Preserves directory structure in git
- **`README.md`** - This file (documentation)

**No data files = No limitations!** 🌍✨

---

## Testing Dynamic Search

Run the diagnostic script to verify your setup:

```powershell
python check_llm.py
```

Or test the full system:

```powershell
python orchestrator/run_demo.py
```

Try ANY destination - Tokyo, Reykjavik, Marrakech, anywhere in the world!

---

## Architecture

```
VoyageMate (Dynamic Data Flow)
├─ User Request (ANY destination)
│
├─ DynamicSearchTool
│  ├─ Generates search queries
│  ├─ Uses Gemini LLM for research
│  └─ Returns current, accurate results
│
├─ Agents Process Data
│  ├─ ResearchAgent → Live attractions
│  ├─ BudgetAgent → Real-time pricing
│  └─ LogisticsAgent → Current travel times
│
└─ Final Itinerary (Personalized & Current)
```

**Result:** Production-ready travel planner with unlimited global coverage! 🚀
