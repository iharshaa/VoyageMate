"""
Itinerary Agent
Combines research, budget, and logistics into day-by-day itinerary
"""

import logging
from typing import Dict, Any
import time
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class ItineraryAgent(BaseAgent):
    """Creates comprehensive day-by-day travel itinerary"""
    
    def __init__(self, llm: Any):
        """Initialize Itinerary Agent"""
        super().__init__("ItineraryAgent", llm)
        
    def process(self, session: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate day-by-day itinerary
        
        Args:
            session: Session state with research, budget, logistics data
            payload: Request parameters
            
        Returns:
            A2A message with complete itinerary
        """
        start_time = time.time()
        logger.info(f"{self.name} processing request")
        
        try:
            destination = payload.get("destination", "")
            duration_days = payload.get("duration_days", 3)
            start_date = payload.get("start_date", "")
            
            # Get data from previous agents
            research_data = session.get("research_data", {})
            budget_data = session.get("budget_data", {})
            logistics_data = session.get("logistics_data", {})
            
            # Build comprehensive prompt
            prompt = self._build_itinerary_prompt(
                destination,
                duration_days,
                start_date,
                research_data,
                budget_data,
                logistics_data
            )
            
            # Generate itinerary with LLM
            llm_response = self.llm.generate(prompt, temperature=0.7, max_tokens=3000)
            
            result = {
                "destination": destination,
                "duration_days": duration_days,
                "start_date": start_date,
                "itinerary": llm_response,
                "version": session.get("itinerary_version", 0) + 1
            }
            
            # Store in session
            session["itinerary_data"] = result
            session["itinerary_version"] = result["version"]
            
            execution_time = time.time() - start_time
            self._log_metrics(execution_time, True)
            
            return self._create_a2a_message(
                status="success",
                data=result,
                next_agent="EvaluatorAgent"
            )
            
        except Exception as e:
            logger.error(f"{self.name} error: {e}")
            execution_time = time.time() - start_time
            self._log_metrics(execution_time, False)
            
            return self._create_a2a_message(
                status="error",
                data={},
                error=str(e)
            )
            
    def _build_itinerary_prompt(
        self,
        destination: str,
        duration_days: int,
        start_date: str,
        research_data: Dict,
        budget_data: Dict,
        logistics_data: Dict
    ) -> str:
        """Build comprehensive itinerary prompt"""
        return f"""You are an expert travel itinerary planner. Create a detailed day-by-day itinerary for {destination}.

**Trip Details:**
- Destination: {destination}
- Duration: {duration_days} days
- Start Date: {start_date}
- Budget: ${budget_data.get('total_budget', 'N/A')}

**Available Attractions:**
{research_data.get('recommendations', 'See search results')}

**Budget Breakdown:**
{budget_data.get('analysis', 'Budget analysis pending')}

**Logistics Information:**
{logistics_data.get('logistics_info', 'Logistics details pending')}

**Task:**
Create a detailed {duration_days}-day itinerary that:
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

[Continue for all {duration_days} days]

Include practical tips and alternatives where appropriate."""
