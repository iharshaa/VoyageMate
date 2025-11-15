"""
Router Agent
Routes incoming requests to appropriate agents
"""

import logging
from typing import Dict, Any
import time
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class RouterAgent(BaseAgent):
    """Routes requests to appropriate specialized agents"""
    
    def __init__(self, llm: Any):
        """Initialize Router Agent"""
        super().__init__("RouterAgent", llm)
        
    def process(self, session: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Route request to appropriate agent
        
        Args:
            session: Session state
            payload: User request
            
        Returns:
            A2A message with routing decision
        """
        start_time = time.time()
        logger.info(f"{self.name} processing request")
        
        try:
            user_request = payload.get("user_request", "")
            
            # Simple keyword-based routing (can be LLM-enhanced)
            route = self._determine_route(user_request)
            
            result = {
                "route": route,
                "request": user_request
            }
            
            execution_time = time.time() - start_time
            self._log_metrics(execution_time, True)
            
            return self._create_a2a_message(
                status="success",
                data=result,
                next_agent=route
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
            
    def _determine_route(self, request: str) -> str:
        """
        Determine which agent should handle request
        
        Args:
            request: User request text
            
        Returns:
            Agent name to route to
        """
        # Default flow starts with research
        # Can use LLM for more intelligent routing
        return "ResearchAgent"
