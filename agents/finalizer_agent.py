"""
Finalizer Agent
Generates final deliverables: PDF itinerary and ICS calendar
"""

import logging
from typing import Dict, Any
import time
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class FinalizerAgent(BaseAgent):
    """Generates final outputs and deliverables"""
    
    def __init__(self, llm: Any, pdf_generator: Any):
        """
        Initialize Finalizer Agent
        
        Args:
            llm: LLM instance
            pdf_generator: PDF generation tool
        """
        super().__init__("FinalizerAgent", llm)
        self.pdf_generator = pdf_generator
        
    def process(self, session: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate final deliverables
        
        Args:
            session: Session state with complete itinerary
            payload: Output preferences
            
        Returns:
            A2A message with file paths to generated documents
        """
        start_time = time.time()
        logger.info(f"{self.name} processing request")
        
        try:
            itinerary_data = session.get("itinerary_data", {})
            budget_data = session.get("budget_data", {})
            research_data = session.get("research_data", {})
            evaluation_data = session.get("evaluation_data", {})
            
            # Generate PDF
            pdf_path = self.pdf_generator.generate_pdf(
                itinerary_data=itinerary_data,
                budget_data=budget_data,
                research_data=research_data,
                evaluation_data=evaluation_data
            )
            
            # Generate ICS calendar
            ics_path = self.pdf_generator.generate_ics(
                itinerary_data=itinerary_data
            )
            
            # Create summary
            summary = self._generate_summary(
                itinerary_data, budget_data, evaluation_data
            )
            
            result = {
                "pdf_path": pdf_path,
                "ics_path": ics_path,
                "summary": summary,
                "session_id": session.get("session_id", "unknown"),
                "status": "completed"
            }
            
            # Store final result in session
            session["final_output"] = result
            
            execution_time = time.time() - start_time
            self._log_metrics(execution_time, True)
            
            logger.info(f"Generated outputs: PDF={pdf_path}, ICS={ics_path}")
            
            return self._create_a2a_message(
                status="success",
                data=result,
                next_agent=None  # Terminal agent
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
            
    def _generate_summary(
        self,
        itinerary_data: Dict,
        budget_data: Dict,
        evaluation_data: Dict
    ) -> str:
        """Generate executive summary"""
        return f"""
**VoyageMate Itinerary Summary**

**Destination**: {itinerary_data.get('destination', 'N/A')}
**Duration**: {itinerary_data.get('duration_days', 'N/A')} days
**Start Date**: {itinerary_data.get('start_date', 'N/A')}

**Budget**:
- Total Budget: ${budget_data.get('total_budget', 0):.2f}
- Estimated Cost: ${budget_data.get('estimated_cost', 0):.2f}
- Remaining: ${budget_data.get('remaining', 0):.2f}

**Quality Score**: {evaluation_data.get('evaluation', 'Evaluation completed')}

**Status**: ✓ Itinerary finalized and approved

**Deliverables**:
- Detailed PDF itinerary
- ICS calendar file for import to calendar apps

Enjoy your trip!
"""
