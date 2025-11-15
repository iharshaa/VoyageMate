"""
Logistics Agent
Handles travel logistics, distances, times, and practical details
"""

import logging
from typing import Dict, Any
import time
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class LogisticsAgent(BaseAgent):
    """Manages travel logistics and practical arrangements"""
    
    def __init__(self, llm: Any, travel_time_tool: Any):
        """
        Initialize Logistics Agent
        
        Args:
            llm: LLM instance
            travel_time_tool: Travel time calculation tool
        """
        super().__init__("LogisticsAgent", llm)
        self.travel_time_tool = travel_time_tool
        
    def process(self, session: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate logistics and travel times
        
        Args:
            session: Session state
            payload: Request with destination details
            
        Returns:
            A2A message with logistics info
        """
        start_time = time.time()
        logger.info(f"{self.name} processing request")
        
        try:
            destination = payload.get("destination", "")
            start_date = payload.get("start_date", "")
            research_data = session.get("research_data", {})
            attractions = research_data.get("attractions", [])
            
            # Calculate travel times between attractions
            travel_times = self.travel_time_tool.calculate_travel_times(
                destination, attractions[:7]
            )
            
            # Check if using dynamic search - get real-time travel time research context
            dynamic_context = None
            if hasattr(self.travel_time_tool, 'search_travel_times'):
                # Dynamic search tool available - get current travel time research context
                search_result = self.travel_time_tool.search_travel_times(
                    destination=destination,
                    locations=[a.get('name', '') for a in attractions[:7]]
                )
                if search_result and isinstance(search_result, list) and search_result:
                    dynamic_context = search_result[0]
            
            # Build prompt for LLM logistics analysis
            prompt = self._build_logistics_prompt(
                destination, start_date, travel_times, dynamic_context
            )
            
            # Get LLM analysis
            llm_response = self.llm.generate(prompt, temperature=0.6)
            
            result = {
                "destination": destination,
                "travel_times": travel_times,
                "logistics_info": llm_response,
                "total_locations": len(attractions)
            }
            
            # Store in session
            session["logistics_data"] = result
            
            execution_time = time.time() - start_time
            self._log_metrics(execution_time, True)
            
            return self._create_a2a_message(
                status="success",
                data=result,
                next_agent="ItineraryAgent"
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
            
    def _build_logistics_prompt(
        self,
        destination: str,
        start_date: str,
        travel_times: Dict[str, Any],
        dynamic_context: Dict = None
    ) -> str:
        """Build prompt for logistics analysis - 100% dynamic travel time research"""
        
        times_text = "\n".join([
            f"- {route}: {info.get('duration', 'N/A')} ({info.get('mode', 'N/A')})"
            for route, info in travel_times.items()
        ])
        
        base_info = f"""You are a travel logistics expert. Provide practical logistics information for {destination}.

**Travel Date**: {start_date}

**Travel Times Between Locations (Baseline):**
{times_text}"""

        if not dynamic_context or 'instructions' not in dynamic_context:
            raise ValueError("LogisticsAgent requires dynamic travel context with instructions")
        
        # Dynamic mode: add real-time travel time research
        return f"""{base_info}

**REAL-TIME TRAVEL INFORMATION RESEARCH REQUIRED:**
{dynamic_context['instructions']}

**Search Queries:**
{chr(10).join(f'- {q}' for q in dynamic_context.get('search_queries', []))}

**Task:**
Using your knowledge and access to current information for {destination}:
1. Research actual travel times between major attractions using Google Maps or similar
2. Find current public transportation options (metro, bus, tram schedules)
3. Check ride-sharing availability and typical costs
4. Verify walking distances and pedestrian routes
5. Look up current traffic patterns and congestion times
6. Compare baseline estimates above with real current conditions
7. Provide updated travel time estimates based on actual routes

Additionally provide:
- Best times to visit attractions to avoid crowds
- Transportation recommendations (which mode for which routes)
- Any visa or entry requirements
- Weather considerations for {start_date}
- Practical tips for getting around
- Peak/off-peak travel time differences

**Output Format:**
Provide detailed logistics information with current, accurate travel times and transportation guidance."""
