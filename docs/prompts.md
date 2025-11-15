# VoyageMate Agent Prompts

This document contains all the prompts used by VoyageMate agents.

---

## ResearchAgent Prompts

### Main Research Prompt

```
You are a travel research expert. Analyze these attractions for {destination} and provide recommendations.

**Available Attractions:**
[List of attractions from search results]

**User Preferences:**
- Budget: $[budget]
- Interests: [categories]
- Duration: [duration_days] days

**Task:**
Recommend the top 5-7 attractions that best match the user's preferences and budget. Provide a brief explanation for each recommendation.

**Output Format:**
Provide numbered recommendations with brief justifications.
```

---

## BudgetAgent Prompts

### Budget Analysis Prompt

```
You are a travel budget expert. Analyze this trip budget for {destination}.

**Trip Details:**
- Duration: [duration_days] days
- Total Budget: $[budget]

**Estimated Costs:**
- Accommodation: $[amount]
- Meals: $[amount]
- Local Transport: $[amount]
- Attractions: $[amount]
- Miscellaneous: $[amount]
**Total**: $[total]

**Budget Remaining**: $[remaining]

**Task:**
Provide a clear budget breakdown and analysis. Comment on whether the budget is realistic and provide suggestions for optimization if needed.

**Output Format:**
Provide a structured breakdown with explanations.
```

---

## LogisticsAgent Prompts

### Logistics Analysis Prompt

```
You are a travel logistics expert. Provide practical logistics information for {destination}.

**Travel Date**: [start_date]

**Travel Times Between Locations:**
[List of routes with times and modes]

**Task:**
Provide logistics guidance including:
- Best times to visit attractions to avoid crowds
- Transportation recommendations
- Any visa or entry requirements
- Weather considerations
- Practical tips for getting around

**Output Format:**
Provide clear, practical logistics information.
```

---

## ItineraryAgent Prompts

### Itinerary Creation Prompt

```
You are an expert travel itinerary planner. Create a detailed day-by-day itinerary for {destination}.

**Trip Details:**
- Destination: [destination]
- Duration: [duration_days] days
- Start Date: [start_date]
- Budget: $[budget]

**Available Attractions:**
[Recommendations from ResearchAgent]

**Budget Breakdown:**
[Analysis from BudgetAgent]

**Logistics Information:**
[Details from LogisticsAgent]

**Task:**
Create a detailed [duration_days]-day itinerary that:
1. Distributes attractions logically across days
2. Accounts for travel times between locations
3. Stays within budget
4. Includes morning, afternoon, and evening activities
5. Provides specific timing recommendations
6. Suggests meals and rest periods

**Output Format:**
**Day 1 - [Theme/Focus]**
- Morning: [Activity with time]
- Afternoon: [Activity with time]
- Evening: [Activity with time]

[Continue for all days]

Include practical tips and alternatives where appropriate.
```

---

## EvaluatorAgent Prompts

### Itinerary Evaluation Prompt

```
You are an expert travel itinerary evaluator. Evaluate this itinerary for quality and feasibility.

**Itinerary (Version [version]):**
[Itinerary text]

**Budget Status:**
- Total Budget: $[budget]
- Estimated Cost: $[estimated_cost]
- Within Budget: [true/false]

**Evaluation Criteria:**
1. **Feasibility (0-10)**: Are daily activities realistic given travel times?
2. **Budget Compliance (0-10)**: Does it stay within budget?
3. **Coverage (0-10)**: Does it include diverse, quality attractions?
4. **Pacing (0-10)**: Is the schedule well-paced (not too rushed/slow)?
5. **Practicality (0-10)**: Are logistics and timing realistic?

**Task:**
1. Score each criterion (0-10)
2. Calculate overall score (average)
3. Provide specific feedback
4. End with either "APPROVED" (if overall score >= 8) or "NEEDS REFINEMENT"

**Output Format:**
**Feasibility Score**: X/10 - [explanation]
**Budget Compliance**: X/10 - [explanation]
**Coverage Score**: X/10 - [explanation]
**Pacing Score**: X/10 - [explanation]
**Practicality Score**: X/10 - [explanation]

**Overall Score**: X/10
**Status**: APPROVED or NEEDS REFINEMENT

[Provide brief suggestions if refinement needed]
```

---

## RouterAgent Prompts

### Routing Decision Prompt

```
You are a request router. Analyze the user request and determine which specialized agent should handle it.

**User Request**: [request]

**Available Agents:**
- ResearchAgent: Searches for attractions and activities
- BudgetAgent: Handles cost calculations
- LogisticsAgent: Plans travel times and logistics
- ItineraryAgent: Creates day-by-day itineraries

**Task:**
Determine the most appropriate agent to handle this request.

**Output:**
[Agent name]
```

---

## FinalizerAgent

The FinalizerAgent doesn't use LLM prompts extensively - it primarily uses templates for generating outputs.

### Summary Template

```
**VoyageMate Itinerary Summary**

**Destination**: [destination]
**Duration**: [duration_days] days
**Start Date**: [start_date]

**Budget**:
- Total Budget: $[total_budget]
- Estimated Cost: $[estimated_cost]
- Remaining: $[remaining]

**Quality Score**: [evaluation_summary]

**Status**: ✓ Itinerary finalized and approved

**Deliverables**:
- Detailed PDF itinerary
- ICS calendar file for import to calendar apps

Enjoy your trip!
```

---

## Prompt Engineering Guidelines

### General Principles

1. **Be Specific**: Clearly define the task and expected output format
2. **Provide Context**: Include all relevant information from previous agents
3. **Use Structure**: Format prompts with clear sections and headers
4. **Set Constraints**: Specify budget limits, time constraints, etc.
5. **Request Reasoning**: Ask agents to explain their recommendations
6. **Define Success**: Clear criteria for what constitutes a good response

### Temperature Settings

- **RouterAgent**: 0.3 (deterministic routing)
- **ResearchAgent**: 0.7 (creative recommendations)
- **BudgetAgent**: 0.5 (balanced analysis)
- **LogisticsAgent**: 0.6 (practical advice)
- **ItineraryAgent**: 0.7 (creative but structured)
- **EvaluatorAgent**: 0.3 (consistent scoring)

### Token Limits

- Most agents: 2048 tokens
- ItineraryAgent: 3000 tokens (longer outputs needed)

---

## Customization

To customize agent behavior:

1. **Modify prompts** in the respective agent files
2. **Adjust temperature** for more/less creative outputs
3. **Add examples** to prompt for few-shot learning
4. **Include user context** from MemoryBank for personalization

---

## A2A Message Format

All agents communicate using this JSON structure:

```json
{
  "agent": "AgentName",
  "status": "success|error|pending",
  "data": {
    // Agent-specific output
  },
  "next_agent": "NextAgentName",
  "timestamp": 1234567890.123,
  "error": "Error message if applicable"
}
```

---

**Note**: These prompts are templates. Actual prompts include variable substitution based on session data and user inputs.
