"""
Budget Agent
Calculates costs and manages budget constraints
"""

import logging
from typing import Dict, Any
import time
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class BudgetAgent(BaseAgent):
    """Manages budget calculations and cost estimates"""
    
    def __init__(self, llm: Any, pricing_tool: Any):
        """
        Initialize Budget Agent
        
        Args:
            llm: LLM instance
            pricing_tool: Pricing calculation tool
        """
        super().__init__("BudgetAgent", llm)
        self.pricing_tool = pricing_tool
        
    def process(self, session: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate budget and costs
        
        Args:
            session: Session state
            payload: Request with travel details
            
        Returns:
            A2A message with budget breakdown
        """
        start_time = time.time()
        logger.info(f"{self.name} processing request")
        
        try:
            destination = payload.get("destination", "")
            duration_days = payload.get("duration_days", 3)
            budget = payload.get("budget", 1000)
            research_data = session.get("research_data", {})
            
            # Calculate costs
            costs = self.pricing_tool.calculate_trip_cost(
                destination=destination,
                duration_days=duration_days,
                num_attractions=len(research_data.get("attractions", []))
            )
            
            # Check if using dynamic search - get real-time pricing context
            dynamic_context = None
            if hasattr(self.pricing_tool, 'search_pricing'):
                # Dynamic search tool available - get current pricing research context
                search_result = self.pricing_tool.search_pricing(
                    destination=destination,
                    duration_days=duration_days
                )
                if search_result and isinstance(search_result, list) and search_result:
                    dynamic_context = search_result[0]
            
            # Build prompt for LLM analysis
            prompt = self._build_budget_prompt(
                destination, duration_days, budget, costs, dynamic_context
            )
            
            # Get LLM analysis
            llm_response = self.llm.generate(prompt, temperature=0.5)
            
            result = {
                "destination": destination,
                "total_budget": budget,
                "estimated_cost": costs["total"],
                "breakdown": costs,
                "remaining": budget - costs["total"],
                "analysis": llm_response,
                "within_budget": costs["total"] <= budget
            }
            
            # Store in session
            session["budget_data"] = result
            
            execution_time = time.time() - start_time
            self._log_metrics(execution_time, True)
            
            return self._create_a2a_message(
                status="success",
                data=result,
                next_agent="LogisticsAgent"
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
            
    def _build_budget_prompt(
        self,
        destination: str,
        duration_days: int,
        budget: float,
        costs: Dict[str, float],
        dynamic_context: Dict = None
    ) -> str:
        """Build prompt for budget analysis - 100% dynamic pricing research"""
        
        breakdown_text = "\n".join([
            f"- {k.replace('_', ' ').title()}: ${v:.2f}"
            for k, v in costs.items() if k != "total"
        ])
        
        base_info = f"""You are a travel budget expert. Analyze this trip budget for {destination}.

**Trip Details:**
- Duration: {duration_days} days
- Total Budget: ${budget:.2f}

**Estimated Costs (Baseline):**
{breakdown_text}
**Total**: ${costs['total']:.2f}

**Budget Remaining**: ${budget - costs['total']:.2f}"""

        if not dynamic_context or 'instructions' not in dynamic_context:
            raise ValueError("BudgetAgent requires dynamic pricing context with instructions")
        
        # Dynamic mode: add real-time pricing research instructions
        return f"""{base_info}

**REAL-TIME PRICING RESEARCH REQUIRED:**
{dynamic_context['instructions']}

**Search Queries:**
{chr(10).join(f'- {q}' for q in dynamic_context.get('search_queries', []))}

**Task:**
Using your knowledge and access to current pricing information for {destination}:
1. Research current accommodation costs (hotels, hostels, Airbnb)
2. Find typical daily food/dining costs
3. Check local transportation prices (metro, taxi, buses)
4. Verify attraction entry fees and activity costs
5. Compare baseline estimates above with real current prices
6. Provide adjusted budget breakdown with actual market rates
7. Include money-saving tips and budget optimization advice

**Output Format:**
Provide a detailed budget analysis with:
- Adjusted cost breakdown (use real current prices)
- Budget feasibility assessment
- Recommendations for staying within budget
- Cost-saving strategies specific to {destination}"""
