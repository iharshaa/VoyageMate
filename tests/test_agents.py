"""
Unit tests for VoyageMate agents
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from llm import MockLLM
from agents import (
    RouterAgent, ResearchAgent, BudgetAgent,
    LogisticsAgent, ItineraryAgent, EvaluatorAgent, FinalizerAgent
)
from tools import MCPSearchTool, MockPricingTool, TravelTimeTool, PDFGenerator
from memory import SessionStore


class TestAgents(unittest.TestCase):
    """Test suite for agents"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.llm = MockLLM()
        self.session_store = SessionStore()
        self.session_id = self.session_store.create_session("test_user")
        self.session = self.session_store.get_session(self.session_id)
        
        # Initialize tools
        self.search_tool = MCPSearchTool()
        self.pricing_tool = MockPricingTool()
        self.travel_time_tool = TravelTimeTool()
        self.pdf_generator = PDFGenerator()
        
    def test_router_agent(self):
        """Test RouterAgent"""
        agent = RouterAgent(self.llm)
        payload = {"user_request": "Plan a trip to Paris"}
        
        result = agent.process(self.session, payload)
        
        self.assertEqual(result["status"], "success")
        self.assertIn("route", result["data"])
        self.assertIn("next_agent", result)
        
    def test_research_agent(self):
        """Test ResearchAgent"""
        agent = ResearchAgent(self.llm, self.search_tool)
        payload = {
            "destination": "Paris",
            "budget": 2000,
            "preferences": {"categories": ["Museum", "Landmark"]}
        }
        
        result = agent.process(self.session, payload)
        
        self.assertEqual(result["status"], "success")
        self.assertIn("attractions", result["data"])
        self.assertIn("recommendations", result["data"])
        
    def test_budget_agent(self):
        """Test BudgetAgent"""
        agent = BudgetAgent(self.llm, self.pricing_tool)
        payload = {
            "destination": "Paris",
            "duration_days": 3,
            "budget": 2000
        }
        
        # Add research data to session
        self.session["research_data"] = {"attractions": [{"name": "Eiffel Tower"}]}
        
        result = agent.process(self.session, payload)
        
        self.assertEqual(result["status"], "success")
        self.assertIn("breakdown", result["data"])
        self.assertIn("within_budget", result["data"])
        
    def test_logistics_agent(self):
        """Test LogisticsAgent"""
        agent = LogisticsAgent(self.llm, self.travel_time_tool)
        payload = {
            "destination": "Paris",
            "start_date": "2025-06-15"
        }
        
        # Add research data
        self.session["research_data"] = {
            "attractions": [
                {"name": "Eiffel Tower"},
                {"name": "Louvre Museum"}
            ]
        }
        
        result = agent.process(self.session, payload)
        
        self.assertEqual(result["status"], "success")
        self.assertIn("travel_times", result["data"])
        
    def test_itinerary_agent(self):
        """Test ItineraryAgent"""
        agent = ItineraryAgent(self.llm)
        payload = {
            "destination": "Paris",
            "duration_days": 3,
            "start_date": "2025-06-15"
        }
        
        # Add required session data
        self.session["research_data"] = {"recommendations": "Visit Eiffel Tower"}
        self.session["budget_data"] = {"total_budget": 2000, "analysis": "Budget OK"}
        self.session["logistics_data"] = {"logistics_info": "Metro recommended"}
        
        result = agent.process(self.session, payload)
        
        self.assertEqual(result["status"], "success")
        self.assertIn("itinerary", result["data"])
        self.assertEqual(result["next_agent"], "EvaluatorAgent")
        
    def test_evaluator_agent(self):
        """Test EvaluatorAgent"""
        agent = EvaluatorAgent(self.llm, max_iterations=2)
        payload = {}
        
        # Add required session data
        self.session["itinerary_data"] = {
            "itinerary": "Day 1: Eiffel Tower",
            "version": 1
        }
        self.session["budget_data"] = {"total_budget": 2000, "within_budget": True}
        self.session["logistics_data"] = {}
        
        result = agent.process(self.session, payload)
        
        self.assertIn(result["status"], ["approved", "needs_refinement", "success"])
        self.assertIn("evaluation", result["data"])
        
    def test_finalizer_agent(self):
        """Test FinalizerAgent"""
        agent = FinalizerAgent(self.llm, self.pdf_generator)
        payload = {}
        
        # Add required session data
        self.session["itinerary_data"] = {
            "destination": "Paris",
            "duration_days": 3,
            "start_date": "2025-06-15",
            "itinerary": "Day 1: Eiffel Tower"
        }
        self.session["budget_data"] = {"total_budget": 2000}
        self.session["research_data"] = {"recommendations": "Top attractions"}
        self.session["evaluation_data"] = {"evaluation": "Approved"}
        
        result = agent.process(self.session, payload)
        
        self.assertEqual(result["status"], "success")
        self.assertIn("pdf_path", result["data"])
        self.assertIn("ics_path", result["data"])
        self.assertIsNone(result.get("next_agent"))
        

if __name__ == "__main__":
    unittest.main()
