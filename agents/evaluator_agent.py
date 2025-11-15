"""
Evaluator Agent
Evaluates itinerary quality and provides feedback for refinement
"""

import logging
from typing import Dict, Any
import time
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class EvaluatorAgent(BaseAgent):
    """Evaluates and scores itineraries for quality and feasibility"""
    
    def __init__(self, llm: Any, max_iterations: int = 3):
        """
        Initialize Evaluator Agent
        
        Args:
            llm: LLM instance
            max_iterations: Maximum refinement iterations
        """
        super().__init__("EvaluatorAgent", llm)
        self.max_iterations = max_iterations
        
    def process(self, session: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate itinerary quality
        
        Args:
            session: Session state with itinerary
            payload: Evaluation criteria
            
        Returns:
            A2A message with evaluation and routing decision
        """
        start_time = time.time()
        logger.info(f"{self.name} processing request")
        
        try:
            itinerary_data = session.get("itinerary_data", {})
            budget_data = session.get("budget_data", {})
            logistics_data = session.get("logistics_data", {})
            
            current_version = itinerary_data.get("version", 0)
            
            # Build evaluation prompt
            prompt = self._build_evaluation_prompt(
                itinerary_data, budget_data, logistics_data
            )
            
            # Get LLM evaluation
            llm_response = self.llm.generate(prompt, temperature=0.3)
            
            # Parse score (simple check for "APPROVED" or score >= threshold)
            approved = self._check_approval(llm_response, current_version)
            
            result = {
                "version": current_version,
                "evaluation": llm_response,
                "approved": approved,
                "iteration": current_version
            }
            
            # Store in session
            session["evaluation_data"] = result
            
            # Determine next agent
            if approved or current_version >= self.max_iterations:
                next_agent = "FinalizerAgent"
                status = "approved"
            else:
                next_agent = "ItineraryAgent"
                status = "needs_refinement"
                
            logger.info(f"{self.name} - Status: {status}, Next: {next_agent}")
            
            execution_time = time.time() - start_time
            self._log_metrics(execution_time, True)
            
            return self._create_a2a_message(
                status=status,
                data=result,
                next_agent=next_agent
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
            
    def _build_evaluation_prompt(
        self,
        itinerary_data: Dict,
        budget_data: Dict,
        logistics_data: Dict
    ) -> str:
        """Build evaluation prompt"""
        return f"""You are an expert travel itinerary evaluator. Evaluate this itinerary for quality and feasibility.

**Itinerary (Version {itinerary_data.get('version', 0)}):**
{itinerary_data.get('itinerary', 'No itinerary available')}

**Budget Status:**
- Total Budget: ${budget_data.get('total_budget', 0)}
- Estimated Cost: ${budget_data.get('estimated_cost', 0)}
- Within Budget: {budget_data.get('within_budget', 'Unknown')}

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

[Provide brief suggestions if refinement needed]"""

    def _check_approval(self, evaluation: str, version: int) -> bool:
        """
        Check if itinerary is approved
        
        Args:
            evaluation: LLM evaluation text
            version: Current iteration number
            
        Returns:
            True if approved
        """
        # Simple approval check
        if "APPROVED" in evaluation.upper():
            return True
            
        # Auto-approve after max iterations
        if version >= self.max_iterations:
            logger.warning(f"Auto-approving after {self.max_iterations} iterations")
            return True
            
        return False
