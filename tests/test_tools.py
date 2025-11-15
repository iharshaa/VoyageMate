"""
Unit tests for VoyageMate tools
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from tools import MCPSearchTool, MockPricingTool, TravelTimeTool, PDFGenerator


class TestTools(unittest.TestCase):
    """Test suite for tools"""
    
    def test_mcp_search_tool(self):
        """Test MCP Search Tool"""
        tool = MCPSearchTool()
        
        # Test search
        results = tool.search("Paris", limit=5)
        self.assertIsInstance(results, list)
        
        if len(results) > 0:
            self.assertIn("name", results[0])
            self.assertIn("city", results[0])
            
    def test_mcp_search_with_categories(self):
        """Test MCP Search with category filter"""
        tool = MCPSearchTool()
        
        results = tool.search("Paris", categories=["Museum"], limit=3)
        self.assertIsInstance(results, list)
        
    def test_get_categories(self):
        """Test getting available categories"""
        tool = MCPSearchTool()
        
        categories = tool.get_categories()
        self.assertIsInstance(categories, list)
        
    def test_search_by_name(self):
        """Test searching by name"""
        tool = MCPSearchTool()
        
        result = tool.search_by_name("Eiffel")
        # May be None if data not loaded
        if result:
            self.assertIn("name", result)
            
    def test_pricing_tool(self):
        """Test Mock Pricing Tool"""
        tool = MockPricingTool()
        
        costs = tool.calculate_trip_cost(
            destination="Paris",
            duration_days=3,
            num_attractions=5
        )
        
        self.assertIn("total", costs)
        self.assertIn("accommodation", costs)
        self.assertIn("meals", costs)
        self.assertIn("local_transport", costs)
        self.assertIn("attractions", costs)
        self.assertGreater(costs["total"], 0)
        
    def test_pricing_multipliers(self):
        """Test pricing multipliers for different cities"""
        tool = MockPricingTool()
        
        paris_cost = tool.calculate_trip_cost("Paris", 3, 5)
        bangkok_cost = tool.calculate_trip_cost("Bangkok", 3, 5)
        
        # Bangkok should be cheaper
        self.assertLess(bangkok_cost["total"], paris_cost["total"])
        
    def test_get_cost_estimate(self):
        """Test individual cost estimates"""
        tool = MockPricingTool()
        
        cost = tool.get_cost_estimate("accommodation", 3, "Paris")
        self.assertGreater(cost, 0)
        
    def test_travel_time_tool(self):
        """Test Travel Time Tool"""
        tool = TravelTimeTool()
        
        attractions = [
            {"name": "Eiffel Tower"},
            {"name": "Louvre Museum"},
            {"name": "Notre-Dame"}
        ]
        
        times = tool.calculate_travel_times("Paris", attractions)
        
        self.assertIsInstance(times, dict)
        if len(times) > 0:
            first_route = list(times.values())[0]
            self.assertIn("duration", first_route)
            self.assertIn("mode", first_route)
            
    def test_get_total_travel_time(self):
        """Test calculating total travel time"""
        tool = TravelTimeTool()
        
        travel_times = {
            "A → B": {"duration": "25 minutes", "mode": "metro"},
            "B → C": {"duration": "15 minutes", "mode": "walk"}
        }
        
        total = tool.get_total_travel_time(travel_times)
        self.assertEqual(total, 40)
        
    def test_pdf_generator(self):
        """Test PDF Generator"""
        tool = PDFGenerator()
        
        itinerary_data = {
            "destination": "Paris",
            "duration_days": 3,
            "start_date": "2025-06-15",
            "itinerary": "Day 1: Eiffel Tower"
        }
        budget_data = {"total_budget": 2000, "breakdown": {}}
        research_data = {"recommendations": "Top sites"}
        evaluation_data = {"evaluation": "Approved"}
        
        # Generate PDF (text format)
        pdf_path = tool.generate_pdf(
            itinerary_data, budget_data, research_data, evaluation_data
        )
        
        self.assertTrue(os.path.exists(pdf_path))
        
        # Cleanup
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
            
    def test_ics_generator(self):
        """Test ICS Calendar Generator"""
        tool = PDFGenerator()
        
        itinerary_data = {
            "destination": "Paris",
            "duration_days": 3,
            "start_date": "2025-06-15"
        }
        
        ics_path = tool.generate_ics(itinerary_data)
        
        self.assertTrue(os.path.exists(ics_path))
        
        # Verify ICS format
        with open(ics_path, "r") as f:
            content = f.read()
            self.assertIn("BEGIN:VCALENDAR", content)
            self.assertIn("BEGIN:VEVENT", content)
            
        # Cleanup
        if os.path.exists(ics_path):
            os.remove(ics_path)


if __name__ == "__main__":
    unittest.main()
