"""
Research Agent
Searches for attractions and activities using MCP-like search
"""

import logging
from typing import Dict, Any, List
import time
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class ResearchAgent(BaseAgent):
    """Researches attractions and activities for destination"""
    
    def __init__(self, llm: Any, search_tool: Any):
        """
        Initialize Research Agent
        
        Args:
            llm: LLM instance
            search_tool: MCP search tool
        """
        super().__init__("ResearchAgent", llm)
        self.search_tool = search_tool
        
    def process(self, session: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Research attractions for destination
        
        Args:
            session: Session state
            payload: Request with destination and preferences
            
        Returns:
            A2A message with attractions
        """
        start_time = time.time()
        logger.info(f"{self.name} processing request")
        
        try:
            destination = payload.get("destination", "")
            preferences = payload.get("preferences", {})
            budget = payload.get("budget", 1000)
            
            # Search for attractions
            search_results = self.search_tool.search(
                destination=destination,
                categories=preferences.get("categories", [])
            )
            
            # Build prompt for LLM to analyze and recommend
            prompt = self._build_research_prompt(
                destination, search_results, preferences, budget
            )
            
            # Debug: Log the destination being researched
            logger.info(f"ResearchAgent researching destination: {destination}")
            logger.debug(f"Search context: {search_results[0] if search_results else 'No results'}")
            
            # Get LLM recommendations with lower temperature for factual accuracy
            llm_response = self.llm.generate(prompt, temperature=0.3)
            
            result = {
                "destination": destination,
                "attractions": search_results,
                "recommendations": llm_response,
                "search_count": len(search_results)
            }
            
            # Store in session
            session["research_data"] = result
            
            execution_time = time.time() - start_time
            self._log_metrics(execution_time, True)
            
            return self._create_a2a_message(
                status="success",
                data=result,
                next_agent="BudgetAgent"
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
            
    def _build_research_prompt(
        self,
        destination: str,
        attractions: List[Dict],
        preferences: Dict,
        budget: float
    ) -> str:
        """Build prompt for LLM - 100% dynamic mode only"""
        
        # Dynamic search context (contains instructions)
        if not attractions or not isinstance(attractions[0], dict) or 'instructions' not in attractions[0]:
            raise ValueError("ResearchAgent requires dynamic search context with instructions")
        
        context = attractions[0]
        return f"""You are a travel research expert with access to real-time internet information about {destination}.

**CRITICAL: You MUST research and recommend attractions specifically in {destination.upper()}, NOT any other city.**

**Research Task:**
{context['instructions']}

**Destination:** {destination.upper()} ← THIS IS THE DESTINATION, NOT PARIS OR ANY OTHER CITY
**User Preferences:**
- Budget: ${budget}
- Interests: {preferences.get('categories', [])}
- Duration: {preferences.get('duration_days', 'Not specified')} days

**Search Queries to Execute:**
{chr(10).join(f'- {q}' for q in context.get('search_queries', []))}

**IMPORTANT RULES:**
1. ALL attractions MUST be located in {destination}, not in Paris, London, or any other city
2. Use your knowledge of {destination} specifically
3. If you don't know attractions in {destination}, research based on the city's actual characteristics
4. DO NOT provide generic or placeholder responses
5. Each attraction name must include the city name for verification

**Task:**
Research and recommend the top 5-7 REAL attractions specifically in {destination} that best match the user's preferences and budget. For each attraction, provide:
1. Name (must include {destination} for verification)
2. Specific location in {destination}
3. Detailed description of what makes it special in {destination}
4. Why it matches the user's interests
5. Estimated cost/entry fee
6. Recommended visit duration

**Output Format:**
Provide numbered recommendations with complete details. Start your response with "FOR {destination.upper()}:" to confirm you're providing attractions for the correct destination.

Example format:
FOR {destination.upper()}:
1. [Attraction Name, {destination}] - [Detailed description including why it's in {destination}] (Category: [category], Cost: $X, Duration: X hours)"""
        
