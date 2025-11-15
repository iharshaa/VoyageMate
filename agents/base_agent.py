"""
Base Agent Class
All agents inherit from this base
"""

import logging
from typing import Dict, Any, Optional
from abc import ABC, abstractmethod
import time

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all VoyageMate agents"""
    
    def __init__(self, name: str, llm: Any):
        """
        Initialize base agent
        
        Args:
            name: Agent name
            llm: LLM instance (GeminiLLM or MockLLM)
        """
        self.name = name
        self.llm = llm
        self.metrics = {
            "calls": 0,
            "total_time": 0.0,
            "errors": 0
        }
        logger.info(f"Initialized agent: {self.name}")
        
    @abstractmethod
    def process(self, session: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process agent task
        
        Args:
            session: Session state
            payload: Input payload
            
        Returns:
            A2A protocol message
        """
        pass
        
    def _create_a2a_message(
        self,
        status: str,
        data: Any,
        next_agent: Optional[str] = None,
        error: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create standardized A2A protocol message
        
        Args:
            status: Status (success, error, pending)
            data: Response data
            next_agent: Next agent to route to
            error: Error message if any
            
        Returns:
            A2A message
        """
        message = {
            "agent": self.name,
            "status": status,
            "data": data,
            "timestamp": time.time()
        }
        
        if next_agent:
            message["next_agent"] = next_agent
            
        if error:
            message["error"] = error
            
        return message
        
    def _log_metrics(self, execution_time: float, success: bool = True):
        """Log execution metrics"""
        self.metrics["calls"] += 1
        self.metrics["total_time"] += execution_time
        if not success:
            self.metrics["errors"] += 1
            
        logger.info(
            f"{self.name} - Calls: {self.metrics['calls']}, "
            f"Avg Time: {self.metrics['total_time']/self.metrics['calls']:.2f}s, "
            f"Errors: {self.metrics['errors']}"
        )
        
    def get_metrics(self) -> Dict[str, Any]:
        """Get agent metrics"""
        return self.metrics.copy()
