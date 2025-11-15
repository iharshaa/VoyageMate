# VoyageMate Quick Reference

## 🚀 Getting Started (5 Minutes)

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Set API Key
Create `.env` file:
```env
GEMINI_API_KEY=your_key_here
```

Get key: https://makersuite.google.com/app/apikey

### 3. Run Demo
```powershell
python orchestrator/run_demo.py
```

---

## 🎯 100% Dynamic Data Approach

VoyageMate uses **ZERO static data files** - all information is fetched in real-time!

### What This Means:
- ✅ **Unlimited Coverage** - Works for ANY destination worldwide
- ✅ **Always Current** - Real-time pricing, live attraction info
- ✅ **Zero Maintenance** - No CSV files to update
- ✅ **Infinitely Scalable** - Add destinations without touching code

### How It Works:
1. User requests trip to ANY city (Tokyo, Reykjavik, Marrakech, anywhere!)
2. DynamicSearchTool generates intelligent search queries
3. Gemini LLM researches attractions, pricing, travel times
4. System creates personalized itinerary with CURRENT information

### Requirements:
**Required:**
```env
GEMINI_API_KEY=your_key_here
```
Get free key: https://makersuite.google.com/app/apikey

**Optional (Enhanced Search):**
```env
GOOGLE_SEARCH_API_KEY=your_search_key
GOOGLE_SEARCH_ENGINE_ID=your_engine_id
```

**Without Google Search**: System still works excellently using Gemini's knowledge!

---

## 📍 Supported Destinations

**ALL destinations worldwide!** 🌍

### Examples That Work:
- Tokyo, Japan 🇯🇵
- Paris, France 🇫🇷
- London, UK 🇬🇧
- Sydney, Australia 🇦🇺
- New York, USA 🇺🇸
- Dubai, UAE 🇦🇪
- Bangkok, Thailand 🇹🇭
- Reykjavik, Iceland 🇮🇸
- Marrakech, Morocco 🇲🇦
- Auckland, New Zealand 🇳🇿
- Cairo, Egypt 🇪🇬
- Lima, Peru 🇵🇪
- **Literally ANY city in the world!**

**No pre-loading required. No CSV files. Just ask and it works!** ✨

---

## 💬 Usage Examples

### Interactive CLI

```
> python orchestrator/run_demo.py

Choose destination: Tokyo
Start date: 2024-06-01
Duration: 5 days
Budget: $3000
Interests: culture, food, temples
Pace: moderate
```

**Output**: Complete 5-day itinerary with PDF!

### Example Requests

**Adventure Trip**:
- Destination: New Zealand
- Duration: 10 days
- Budget: $5000
- Interests: hiking, nature, photography

**Cultural Tour**:
- Destination: Italy
- Duration: 7 days
- Budget: $4000
- Interests: art, history, food

**Beach Vacation**:
- Destination: Bali
- Duration: 6 days
- Budget: $2500
- Interests: beaches, temples, relaxation

---

## 🛠️ Google ADK (Optional)

### Why Use ADK?
- 🌐 **Browser-based testing** - better UI than CLI
- 📊 **Monitor agents** - see multi-agent flow visually
- ☁️ **Deploy to GCP** - production deployment made easy

### Install
```powershell
npm install -g @google-cloud/adk
```

### Run Locally
```powershell
adk web
```
Opens at: http://localhost:8080

### Deploy to Cloud
```powershell
adk deploy --platform gcp
```

See `docs/ADK_DEPLOYMENT.md` for full guide

---

## 📊 What You Get

### Outputs

1. **Console Output**: Full itinerary with day-by-day breakdown
2. **PDF File**: `demos/itinerary_YYYYMMDD_HHMMSS.txt`
3. **Calendar File**: `demos/itinerary_YYYYMMDD_HHMMSS.ics` (import to Google Calendar)

### Itinerary Includes

- 📍 Top attractions matching your interests
- 💰 Budget breakdown with costs
- 🚇 Travel times and transportation recommendations
- ⏰ Day-by-day schedule with timing
- 🌤️ Weather and seasonal tips
- 📋 Practical logistics (visa, currency, local tips)
- 🎯 Personalized recommendations

---

## 🔧 Configuration

### Environment Variables

| Variable | Required? | Purpose |
|----------|-----------|---------|
| `GEMINI_API_KEY` | ✅ Required | Powers AI agents |
| `GOOGLE_SEARCH_API_KEY` | ⬜ Optional | Enables real web search |
| `GOOGLE_SEARCH_ENGINE_ID` | ⬜ Optional | Search engine config |

### User Preferences

Edit during demo run or via prompts:

- **Destination**: Any city worldwide
- **Dates**: YYYY-MM-DD format
- **Duration**: 1-30 days
- **Budget**: Any amount in USD
- **Categories**: culture, nature, food, adventure, shopping, nightlife, relaxation, family
- **Pace**: relaxed, moderate, fast
- **LLM Mode**: online (Gemini) or offline (Mock)

---

## 📝 Files & Folders

```
voyagemate/
├── agents/              # 7 AI agents
├── tools/               # Dynamic search, PDF, pricing
├── orchestrator/        # run_demo.py - START HERE
├── docs/                # All documentation
├── demos/               # Generated itineraries
├── requirements.txt     # Dependencies
├── adk.json            # Google ADK config
└── .env                # API keys (create this)
```

---

## 🆘 Troubleshooting

### Error: "No module named 'google.generativeai'"
```powershell
pip install -r requirements.txt
```

### Error: "GEMINI_API_KEY not set"
Create `.env` file with your API key or:
```powershell
$env:GEMINI_API_KEY="your_key_here"
python orchestrator/run_demo.py
```

### Error: "adk command not found"
```powershell
npm install -g @google-cloud/adk
```

### Dynamic Search Not Working
- Check `.env` has `GEMINI_API_KEY`
- System automatically falls back to static mode (200+ attractions)
- For full dynamic mode, add Google Search API keys

---

## 📚 Documentation

- `README.md` - Full project overview
- `QUICKSTART.md` - Getting started guide
- `docs/INTERACTIVE_GUIDE.md` - Interactive features guide
- `docs/ADK_DEPLOYMENT.md` - Google ADK deployment
- `docs/DYNAMIC_SEARCH_TRANSFORMATION.md` - Technical details
- `docs/GLOBAL_COVERAGE.md` - Supported destinations
- `docs/IMPLEMENTATION_SUMMARY.md` - Architecture details

---

## 💡 Tips

### Get Best Results

1. **Be specific**: "Tokyo, focus on traditional temples and authentic ramen" > "Japan"
2. **Set realistic budget**: Include flights, accommodation, food, activities
3. **Choose interests**: Select 2-3 categories for focused recommendations
4. **Use dynamic mode**: Enable Google Search API for current information
5. **Test locally first**: Use `adk web` before deploying to GCP

### Save Money

- Set "relaxed" pace - fewer daily activities = lower costs
- Choose budget-friendly destinations
- Travel off-peak seasons
- Review budget breakdown and adjust

### Power User Features

- **Memory System**: Stores preferences across sessions
- **Refinement Loop**: Evaluator agent improves itinerary automatically
- **Multi-format Output**: PDF, ICS calendar, plain text
- **REST API**: Deploy as web service (see `orchestrator/api_server.py`)

---

## 🎓 Learning Path

### Beginner (Day 1)
1. Install and run demo
2. Create first itinerary
3. Download PDF and calendar

### Intermediate (Day 2-3)
1. Add Google Search API keys
2. Test dynamic mode
3. Try `adk web` interface
4. Customize preferences

### Advanced (Week 1)
1. Deploy to GCP Agent Space
2. Integrate with your app via REST API
3. Customize agent behaviors
4. Add new tools or search types

---

## 📞 Support

- **Documentation**: See `docs/` folder
- **Issues**: Check troubleshooting section above
- **Google ADK**: https://cloud.google.com/agent-builder/docs
- **Gemini API**: https://ai.google.dev/

---

## 🎉 Quick Wins

### 5-Minute Test
```powershell
pip install -r requirements.txt
$env:GEMINI_API_KEY="your_key"
python orchestrator/run_demo.py
```
Follow prompts → Get itinerary!

### 10-Minute Browser Test
```powershell
npm install -g @google-cloud/adk
adk web
```
Open browser → Chat with agents → Download PDF!

### 30-Minute Production Deploy
```powershell
gcloud auth login
adk deploy --platform gcp
```
Your travel planner is live on Google Cloud!

---

**Ready to plan your next adventure?** 🌍✈️

Start with: `python orchestrator/run_demo.py`
