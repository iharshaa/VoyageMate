"""
Demo Runner
Orchestrates the multi-agent travel planning workflow
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

import logging
from typing import Dict, Any
from llm import GeminiLLM
from agents import (
    RouterAgent, ResearchAgent, BudgetAgent,
    LogisticsAgent, ItineraryAgent, EvaluatorAgent, FinalizerAgent
)
from tools import DynamicSearchTool, PDFGenerator
from memory import SessionStore, MemoryBank

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class VoyageMateOrchestrator:
    """Orchestrates multi-agent travel planning workflow"""
    
    def __init__(self):
        """Initialize orchestrator with Gemini LLM"""
        logger.info("Initializing VoyageMate Orchestrator...")
        
        # Initialize LLM
        self.llm = self._initialize_llm()
        
        # Initialize tools - Use single DynamicSearchTool for all search operations
        self.dynamic_search = DynamicSearchTool()
        self.search_tool = self.dynamic_search  # For attractions
        self.pricing_tool = self.dynamic_search  # For pricing (has calculate_trip_cost + search_pricing)
        self.travel_time_tool = self.dynamic_search  # For travel times (has calculate_travel_times + search_travel_times)
        self.pdf_generator = PDFGenerator()
        
        # Initialize memory
        self.session_store = SessionStore()
        self.memory_bank = MemoryBank()
        
        # Initialize agents
        self.agents = {
            "RouterAgent": RouterAgent(self.llm),
            "ResearchAgent": ResearchAgent(self.llm, self.search_tool),
            "BudgetAgent": BudgetAgent(self.llm, self.pricing_tool),
            "LogisticsAgent": LogisticsAgent(self.llm, self.travel_time_tool),
            "ItineraryAgent": ItineraryAgent(self.llm),
            "EvaluatorAgent": EvaluatorAgent(self.llm, max_iterations=3),
            "FinalizerAgent": FinalizerAgent(self.llm, self.pdf_generator)
        }
        
        logger.info("VoyageMate Orchestrator initialized successfully")
        
    def _initialize_llm(self):
        """Initialize Gemini LLM"""
        try:
            gemini = GeminiLLM()
            if gemini.is_available():
                logger.info("Using Gemini LLM")
                return gemini
            else:
                logger.error("Gemini not available. Please check your GEMINI_API_KEY in .env file")
                raise RuntimeError("Gemini LLM not available. Check GEMINI_API_KEY environment variable.")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {e}")
            raise RuntimeError(f"Gemini LLM initialization failed: {e}")
            
    def plan_trip(self, request: Dict[str, Any], user_id: str = "demo_user") -> Dict[str, Any]:
        """
        Plan a trip using multi-agent workflow
        
        Args:
            request: User travel request
            user_id: User identifier
            
        Returns:
            Final planning result
        """
        logger.info(f"Starting trip planning for destination: {request.get('destination')}")
        
        # Create session
        session_id = self.session_store.create_session(user_id)
        session = self.session_store.get_session(session_id)
        
        # Get user context from memory
        user_context = self.memory_bank.get_recommendations_context(user_id)
        logger.info(f"Retrieved user context: {len(user_context)} characters")
        
        # Build initial payload
        payload = {
            "user_request": request.get("description", ""),
            "destination": request.get("destination"),
            "start_date": request.get("start_date"),
            "duration_days": request.get("duration_days", 3),
            "budget": request.get("budget", 1500),
            "preferences": request.get("preferences", {}),
            "user_context": user_context
        }
        
        # Agent execution flow
        current_agent = "ResearchAgent"  # Start with research
        max_steps = 15
        step = 0
        
        while current_agent and step < max_steps:
            step += 1
            logger.info(f"Step {step}: Executing {current_agent}")
            
            agent = self.agents.get(current_agent)
            if not agent:
                logger.error(f"Agent not found: {current_agent}")
                break
                
            # Execute agent
            result = agent.process(session, payload)
            
            # Store result in session
            self.session_store.add_message(session_id, result)
            
            # Update session with agent data
            if result["status"] == "success":
                session.update(result.get("data", {}))
                
            # Check for completion or error
            if result["status"] == "error":
                logger.error(f"Agent {current_agent} failed: {result.get('error')}")
                break
                
            # Get next agent
            current_agent = result.get("next_agent")
            
            # If FinalizerAgent completed, we're done
            if agent.name == "FinalizerAgent":
                logger.info("Trip planning completed successfully")
                
                # Save trip to memory
                self.memory_bank.add_trip(user_id, session.get("itinerary_data", {}))
                
                return {
                    "status": "success",
                    "session_id": session_id,
                    "result": session.get("final_output", {}),
                    "steps": step
                }
                
        # If we exit loop without completion
        logger.warning(f"Trip planning incomplete after {step} steps")
        return {
            "status": "incomplete",
            "session_id": session_id,
            "steps": step,
            "last_agent": current_agent
        }
        
    def get_metrics(self) -> Dict[str, Any]:
        """Get metrics from all agents"""
        metrics = {}
        for name, agent in self.agents.items():
            metrics[name] = agent.get_metrics()
        return metrics


def get_user_input():
    """Collect travel preferences from user"""
    print("\n" + "="*80)
    print("🌍 VOYAGEMATE - AI MULTI-AGENT TRAVEL PLANNER 🌍")
    print("="*80)
    print("\nWelcome! Let's plan your perfect trip.\n")
    
    # Available destinations - Worldwide coverage
    available_destinations = {
        "Europe": ["Paris", "London", "Rome", "Barcelona", "Amsterdam", "Berlin", "Vienna", "Prague", 
                   "Athens", "Istanbul", "Lisbon", "Madrid", "Venice", "Florence", "Santorini",
                   "Dubrovnik", "Budapest", "Copenhagen", "Stockholm", "Oslo", "Reykjavik",
                   "Edinburgh", "Dublin", "Brussels", "Zurich", "Monaco", "Milan", "Naples"],
        "Asia": ["Tokyo", "Bangkok", "Singapore", "Hong Kong", "Seoul", "Kyoto", "Dubai", 
                 "Bali", "Phuket", "Hanoi", "Ho Chi Minh City", "Mumbai", "Delhi", "Agra",
                 "Shanghai", "Beijing", "Taipei", "Kuala Lumpur", "Manila", "Jakarta",
                 "Kathmandu", "Maldives", "Colombo", "Angkor Wat", "Macau"],
        "Americas": ["New York", "Los Angeles", "San Francisco", "Las Vegas", "Miami", "Chicago",
                     "Boston", "Seattle", "New Orleans", "Washington DC", "Toronto", "Vancouver",
                     "Montreal", "Mexico City", "Cancun", "Rio de Janeiro", "Buenos Aires",
                     "Lima", "Cusco", "Bogota", "Cartagena", "Havana", "San Juan"],
        "Oceania": ["Sydney", "Melbourne", "Auckland", "Queenstown", "Fiji", "Brisbane",
                    "Perth", "Gold Coast", "Wellington", "Bora Bora", "Tahiti"],
        "Africa": ["Cairo", "Marrakech", "Cape Town", "Johannesburg", "Nairobi", "Zanzibar",
                   "Victoria Falls", "Casablanca", "Luxor", "Tunis", "Seychelles", "Mauritius"],
        "Middle East": ["Dubai", "Abu Dhabi", "Jerusalem", "Tel Aviv", "Petra", "Doha", "Muscat", "Beirut"]
    }
    
    # Get destination
    print("📍 DESTINATION")
    print("\n🌎 Choose from cities worldwide:")
    for region, cities in available_destinations.items():
        print(f"\n  {region}:")
        # Print cities in rows of 5
        for i in range(0, len(cities), 5):
            print(f"    {', '.join(cities[i:i+5])}")
    
    print("\n💡 Tip: Type any city name from above, or enter your own destination!")
    
    # Country to city mapping for common mistakes
    country_to_city = {
        "japan": "Tokyo",
        "france": "Paris",
        "italy": "Rome",
        "spain": "Barcelona",
        "uk": "London",
        "united kingdom": "London",
        "england": "London",
        "usa": "New York",
        "united states": "New York",
        "america": "New York",
        "australia": "Sydney",
        "china": "Beijing",
        "india": "Delhi",
        "germany": "Berlin",
        "thailand": "Bangkok",
        "brazil": "Rio de Janeiro",
        "mexico": "Mexico City",
        "canada": "Toronto",
        "new zealand": "Auckland"
    }
    
    while True:
        destination = input("\nWhere would you like to go? ").strip()
        if destination:
            # Check if user entered a country instead of city
            dest_lower = destination.lower()
            if dest_lower in country_to_city:
                suggested_city = country_to_city[dest_lower]
                print(f"\n💡 '{destination}' is a country. Using capital/major city: {suggested_city}")
                destination = suggested_city
            break
        print("❌ Please enter a destination.")
    
    # Get start date
    print("\n📅 TRAVEL DATES")
    print("Format: YYYY-MM-DD (e.g., 2025-12-25)")
    while True:
        start_date = input("Start date: ").strip()
        if start_date and len(start_date) == 10 and start_date.count('-') == 2:
            break
        print("❌ Please enter a valid date in YYYY-MM-DD format.")
    
    # Get duration
    print("\n⏱️ TRIP DURATION")
    while True:
        try:
            duration_days = int(input("How many days? (1-14): ").strip())
            if 1 <= duration_days <= 14:
                break
            print("❌ Please enter a number between 1 and 14.")
        except ValueError:
            print("❌ Please enter a valid number.")
    
    # Get budget
    print("\n💰 BUDGET")
    while True:
        try:
            budget = float(input("Total budget in USD ($): ").strip())
            if budget > 0:
                break
            print("❌ Budget must be greater than 0.")
        except ValueError:
            print("❌ Please enter a valid number.")
    
    # Get preferences
    print("\n🎯 PREFERENCES")
    print("Available categories:")
    categories_list = ["Museum", "Landmark", "Culture", "Food", "Nature", "Adventure", "Shopping", "Nightlife"]
    for i, cat in enumerate(categories_list, 1):
        print(f"  {i}. {cat}")
    
    print("\nEnter category numbers separated by commas (e.g., 1,2,3)")
    print("Or press Enter to include all categories")
    cat_input = input("Categories: ").strip()
    
    if cat_input:
        try:
            selected_indices = [int(x.strip()) - 1 for x in cat_input.split(',')]
            categories = [categories_list[i] for i in selected_indices if 0 <= i < len(categories_list)]
        except (ValueError, IndexError):
            print("⚠️ Invalid selection, using all categories")
            categories = categories_list
    else:
        categories = categories_list
    
    # Get pace
    print("\n🚶 TRAVEL PACE")
    print("1. Relaxed (2-3 activities per day)")
    print("2. Moderate (3-4 activities per day)")
    print("3. Fast-paced (5+ activities per day)")
    while True:
        pace_choice = input("Choose pace (1-3): ").strip()
        if pace_choice == "1":
            pace = "relaxed"
            break
        elif pace_choice == "2":
            pace = "moderate"
            break
        elif pace_choice == "3":
            pace = "fast"
            break
        else:
            print("❌ Please enter 1, 2, or 3.")
    
    # Build request
    request = {
        "description": f"Plan a {duration_days}-day trip to {destination}",
        "destination": destination,
        "start_date": start_date,
        "duration_days": duration_days,
        "budget": budget,
        "preferences": {
            "categories": categories,
            "pace": pace
        }
    }
    
    # Confirmation
    print("\n" + "="*80)
    print("📋 TRIP SUMMARY")
    print("="*80)
    print(f"Destination: {destination}")
    print(f"Start Date: {start_date}")
    print(f"Duration: {duration_days} days")
    print(f"Budget: ${budget:,.2f}")
    print(f"Categories: {', '.join(categories)}")
    print(f"Pace: {pace.title()}")
    print("="*80)
    
    confirm = input("\n✅ Proceed with planning? (yes/no): ").strip().lower()
    if confirm not in ['yes', 'y']:
        print("❌ Planning cancelled.")
        return None
    
    return request


def main():
    """Main demo function"""
    # Get user input
    request = get_user_input()
    
    if not request:
        return
    
    print("\n🚀 Starting trip planning...\n")
    
    # Using Gemini LLM only
    print("🤖 AI MODE: Gemini LLM")
    print("   ✅ Dynamic search enabled for ANY destination worldwide!")
    print("   ✅ Real AI-powered recommendations\n")
    
    # Create orchestrator with Gemini LLM
    try:
        orchestrator = VoyageMateOrchestrator()
    except RuntimeError as e:
        print(f"\n❌ ERROR: {e}")
        print("\n📝 Please ensure:")
        print("   1. GEMINI_API_KEY is set in your .env file")
        print("   2. Get your key at: https://makersuite.google.com/app/apikey")
        print("   3. Wait if you hit rate limits (quota resets every minute)")
        return
    
    # Plan trip
    print("\n⏳ Planning in progress...\n")
    result = orchestrator.plan_trip(request)
    
    # Display result
    print("\n" + "="*80)
    print("✨ VOYAGEMATE TRIP PLANNING RESULT ✨")
    print("="*80)
    print(f"Status: {result['status'].upper()}")
    print(f"Session ID: {result.get('session_id')}")
    print(f"Steps completed: {result.get('steps')}")
    
    if result['status'] == 'success':
        final_output = result.get('result', {})
        print(f"\n📄 PDF Generated: {final_output.get('pdf_path')}")
        print(f"📅 Calendar Generated: {final_output.get('ics_path')}")
        print(f"\n{final_output.get('summary')}")
        print("\n✅ Your trip is ready! Check the generated files above.")
    else:
        print("\n⚠️ Trip planning incomplete. Please try again.")
    
    # Ask if user wants to see metrics
    show_metrics = input("\n📊 Show agent performance metrics? (yes/no): ").strip().lower()
    if show_metrics in ['yes', 'y']:
        print("\n" + "="*80)
        print("📊 AGENT PERFORMANCE METRICS")
        print("="*80)
        metrics = orchestrator.get_metrics()
        for agent_name, agent_metrics in metrics.items():
            total_time = agent_metrics.get('total_time', 0)
            calls = agent_metrics.get('calls', 0)
            avg_time = total_time / calls if calls > 0 else 0
            print(f"\n{agent_name}:")
            print(f"  Calls: {calls}")
            print(f"  Total Time: {total_time:.2f}s")
            print(f"  Avg Time: {avg_time:.2f}s")
            print(f"  Errors: {agent_metrics.get('errors', 0)}")
    
    print("\n" + "="*80)
    print("🌟 Thank you for using VoyageMate! Safe travels! 🌟")
    print("="*80)


if __name__ == "__main__":
    main()
