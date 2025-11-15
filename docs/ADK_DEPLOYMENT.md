# Google ADK Deployment Guide

This guide explains how to test VoyageMate locally using Google ADK (Agent Development Kit) and deploy it to GCP Agent Space.

## Overview

VoyageMate is configured for Google ADK compatibility, enabling:
- **Local Testing**: Use `adk web` command for browser-based testing
- **GCP Deployment**: Deploy to Google Cloud Platform Agent Space for production use
- **Dynamic Search**: Real-time internet research for attractions, pricing, and travel times

## Prerequisites

### 1. Install Google ADK

```powershell
# Install Google ADK CLI (check official Google documentation for latest method)
# Example installation (verify with Google's official docs):
npm install -g @google-cloud/adk
```

### 2. Set Up Environment Variables

Create a `.env` file in the project root:

```env
# Required
GEMINI_API_KEY=your_gemini_api_key_here

# Optional (enables Google Custom Search API for enhanced dynamic search)
GOOGLE_SEARCH_API_KEY=your_google_search_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id_here
```

**Getting API Keys:**

1. **Gemini API Key** (Required):
   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key
   - Copy to `.env` file

2. **Google Search API** (Optional):
   - Visit [Google Cloud Console](https://console.cloud.google.com/)
   - Enable Custom Search API
   - Create credentials (API key)
   - Create a Custom Search Engine at [Programmable Search Engine](https://programmablesearchengine.google.com/)
   - Copy both keys to `.env`

**Note**: Without Google Search API keys, VoyageMate will use Gemini LLM's knowledge for research (still works well, but not real-time web search).

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

## Local Testing with ADK Web

### 1. Start ADK Web Interface

```powershell
# Navigate to project directory
cd c:\Users\ameda\OneDrive\Documents\Voyagemate

# Start ADK web interface
adk web
```

This will:
- Start a local web server
- Open your browser to the ADK testing interface
- Load all 7 agents defined in `adk.json`

### 2. Test in Browser

The ADK web interface provides:
- **Chat Interface**: Interact with VoyageMate multi-agent system
- **Agent Monitoring**: See which agents are active
- **Message Flow**: View A2A (Agent-to-Agent) communication
- **Tool Execution**: Monitor dynamic search and PDF generation

**Example Test Conversation:**

```
User: Plan a 5-day trip to Tokyo for 2 people with a budget of $3000. 
      We're interested in culture, food, and temples.

VoyageMate will:
1. RouterAgent: Classify request and route to ResearchAgent
2. ResearchAgent: Search internet for Tokyo attractions matching preferences
3. BudgetAgent: Research current Tokyo prices and calculate costs
4. LogisticsAgent: Find real travel times between locations
5. ItineraryAgent: Create day-by-day schedule
6. EvaluatorAgent: Review and optimize plan
7. FinalizerAgent: Generate final report and PDF
```

### 3. Verify Dynamic Search

Check the agent logs to confirm dynamic search is working:

- ResearchAgent should show "Using dynamic search context"
- BudgetAgent should show "REAL-TIME PRICING RESEARCH"
- LogisticsAgent should show "REAL-TIME TRAVEL INFORMATION RESEARCH"

If you see these messages, dynamic search is active!

## ADK Configuration

The `adk.json` file configures the multi-agent system:

```json
{
  "name": "voyagemate",
  "version": "1.0.0",
  "description": "Multi-agent travel planner with dynamic web search",
  
  "agents": [
    {
      "name": "RouterAgent",
      "description": "Routes requests to appropriate agents",
      "entry_point": true
    },
    // ... 6 more agents
  ],
  
  "tools": [
    {
      "name": "dynamic_search",
      "description": "Real-time web search for travel information",
      "module": "tools.dynamic_search",
      "class": "DynamicSearchTool"
    },
    {
      "name": "pdf_generator",
      "description": "Generate PDF itineraries",
      "module": "tools.pdf_generator",
      "class": "PDFGenerator"
    }
  ],
  
  "deployment": {
    "gcp": {
      "agent_space": true,
      "region": "us-central1"
    }
  }
}
```

## Deploy to GCP Agent Space

Once local testing succeeds, deploy to production:

### 1. Authenticate with GCP

```powershell
gcloud auth login
gcloud config set project YOUR_GCP_PROJECT_ID
```

### 2. Deploy Using ADK

```powershell
# Deploy to Agent Space
adk deploy --platform gcp

# Or specify region
adk deploy --platform gcp --region us-central1
```

### 3. Set Production Environment Variables

In GCP Agent Space console:

1. Navigate to your deployed agent
2. Go to Configuration > Environment Variables
3. Add:
   - `GEMINI_API_KEY`: Your production Gemini key
   - `GOOGLE_SEARCH_API_KEY`: (Optional) Your Search API key
   - `GOOGLE_SEARCH_ENGINE_ID`: (Optional) Your Search Engine ID

### 4. Test Production Deployment

```powershell
# Test deployed agent
adk test --environment production
```

## Architecture

### Multi-Agent Flow

```
User Request
    ↓
RouterAgent (classifies and routes)
    ↓
ResearchAgent (dynamic web search for attractions)
    ↓
BudgetAgent (real-time pricing research)
    ↓
LogisticsAgent (current travel times)
    ↓
ItineraryAgent (build schedule)
    ↓
EvaluatorAgent (quality check)
    ↓
FinalizerAgent (PDF report)
    ↓
User receives complete travel plan
```

### Dynamic Search Flow

When ResearchAgent needs attractions:

1. **With Google Search API**:
   - DynamicSearchTool calls Google Custom Search API
   - Gets real web results for current attractions
   - Returns search context to agent
   - Agent processes with Gemini LLM

2. **Without Google Search API**:
   - DynamicSearchTool creates research instructions
   - Gemini LLM uses its knowledge to research
   - Returns recommendations based on training data

Both modes work well - API provides real-time data, fallback uses comprehensive LLM knowledge.

## Monitoring and Debugging

### Local Debugging

```powershell
# Enable verbose logging
$env:LOG_LEVEL="DEBUG"
adk web
```

### View Logs

```powershell
# ADK logs
adk logs --tail 100

# Python application logs
Get-Content memory\memory_bank.json
```

### Common Issues

**1. "adk command not found"**
- Install Google ADK CLI
- Verify installation: `adk --version`

**2. "GEMINI_API_KEY not set"**
- Create `.env` file with API key
- Or set environment variable: `$env:GEMINI_API_KEY="your_key"`

**3. "Dynamic search not working"**
- Check if `requests` library is installed: `pip install requests>=2.31.0`
- Verify `.env` file contains API keys
- Check agent logs for "Using dynamic search context" messages

**4. "No attractions found"**
- If using Google Search API, verify keys are correct
- If not using API, Gemini will still provide recommendations from knowledge
- Check destination spelling matches common names

## Performance

### Response Times

- **Local (adk web)**: 5-15 seconds per agent
- **GCP Agent Space**: 3-10 seconds per agent (faster infrastructure)

### Optimization Tips

1. **Enable Google Search API**: Faster than LLM-only research
2. **Use GCP deployment**: Better performance than local
3. **Cache frequently requested destinations**: Reduce API calls
4. **Set appropriate temperature**: 0.7 for creative, 0.3 for factual

## API Endpoints

When deployed to GCP Agent Space, VoyageMate exposes:

- `POST /chat`: Send travel planning requests
- `GET /health`: Health check endpoint
- `GET /agents`: List all active agents
- `GET /sessions/{id}`: Get session history

Example request:

```json
POST /chat
{
  "message": "Plan a 7-day trip to Paris for $4000",
  "session_id": "user123",
  "preferences": {
    "interests": ["art", "food", "history"],
    "pace": "moderate"
  }
}
```

## Cost Estimation

### API Costs (Approximate)

- **Gemini API**: $0.001 per request (very cheap)
- **Google Search API**: Free tier 100 queries/day, $5/1000 after
- **GCP Agent Space**: Pay-per-use, ~$0.10-0.50 per travel plan

**Typical 5-day itinerary cost**: $0.15-0.75 total

## Best Practices

1. **Always test locally first**: Use `adk web` before deploying
2. **Start without Search API**: Test with LLM-only mode first
3. **Monitor costs**: Set GCP billing alerts
4. **Use session management**: Track user conversations
5. **Enable error logging**: Capture issues for debugging
6. **Version your agents**: Use git tags for production deploys

## Support

- **Google ADK Docs**: [Official Documentation](https://cloud.google.com/agent-builder/docs)
- **Gemini API**: [Google AI Studio](https://makersuite.google.com/)
- **GCP Agent Space**: [Agent Space Console](https://console.cloud.google.com/agent-space)

## Next Steps

1. Install Google ADK CLI
2. Set up `.env` file with GEMINI_API_KEY
3. Run `adk web` for local testing
4. Verify dynamic search is working
5. Deploy to GCP Agent Space
6. Set production environment variables
7. Monitor performance and costs

Happy travels with VoyageMate! 🌍✈️
