"""
Dynamic Web Search Tool for VoyageMate
Supports both Google Search API and LLM-based web research
Compatible with Google ADK (Agent Development Kit)
"""

import os
import logging
from typing import List, Dict, Any, Optional
import json

logger = logging.getLogger(__name__)


class DynamicSearchTool:
    """
    Dynamic web search tool for real-time attraction discovery
    Uses Google Search API when available, falls back to LLM context
    """
    
    def __init__(self):
        """Initialize dynamic search tool"""
        self.google_api_key = os.getenv("GOOGLE_SEARCH_API_KEY")
        self.search_engine_id = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
        self.use_web_search = bool(self.google_api_key and self.search_engine_id)
        
        if self.use_web_search:
            logger.info("Using Google Custom Search API for dynamic data")
        else:
            logger.info("Using LLM-based research (no Search API configured)")
    
    def search(
        self,
        destination: str,
        categories: Optional[List[str]] = None,
        min_rating: float = 4.0,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Main search method (compatible with ResearchAgent)
        Returns search context wrapped in list for compatibility
        
        Args:
            destination: City or region to search
            categories: Preferred categories
            min_rating: Minimum rating threshold
            limit: Maximum number of results
            
        Returns:
            List containing search context dictionary
        """
        search_context = self.search_attractions(
            destination=destination,
            categories=categories,
            min_rating=min_rating,
            max_results=limit
        )
        # Return as list for compatibility with old MCPSearchTool interface
        return [search_context]
    
    def search_attractions(
        self,
        destination: str,
        categories: Optional[List[str]] = None,
        min_rating: float = 4.0,
        max_results: int = 15
    ) -> Dict[str, Any]:
        """
        Search for attractions dynamically from the web
        
        Args:
            destination: City or region to search
            categories: Preferred categories (Museum, Landmark, Culture, etc.)
            min_rating: Minimum rating threshold
            max_results: Maximum number of results
            
        Returns:
            Search context for LLM to process
        """
        # Build comprehensive search query
        category_str = ", ".join(categories) if categories else "attractions, landmarks, museums, restaurants"
        
        search_queries = [
            f"top rated {category_str} in {destination}",
            f"best things to do in {destination}",
            f"must visit places in {destination}",
            f"{destination} travel guide attractions"
        ]
        
        # Create search context for LLM
        search_context = {
            "destination": destination,
            "categories": categories or ["Museum", "Landmark", "Culture", "Food", "Nature", "Shopping"],
            "min_rating": min_rating,
            "max_results": max_results,
            "search_queries": search_queries,
            "instructions": self._build_search_instructions(destination, categories, min_rating)
        }
        
        # If Google Search API is available, use it
        if self.use_web_search:
            search_context["web_results"] = self._google_search(search_queries[0])
        
        return search_context
    
    def _build_search_instructions(
        self,
        destination: str,
        categories: Optional[List[str]],
        min_rating: float
    ) -> str:
        """Build detailed instructions for LLM"""
        category_str = ", ".join(categories) if categories else "all types of attractions"
        
        return f"""Search the web for comprehensive information about attractions specifically in {destination.upper()}.

CRITICAL REQUIREMENTS:
1. ALL attractions MUST be physically located in {destination}, NOT in any other city
2. Find {category_str} that actually exist in {destination}
3. Only include attractions with ratings {min_rating}+ out of 5.0
4. Get real, current information (not fictional or from other cities)
5. Include: name, category, rating, detailed description, specific location in {destination}
6. Prioritize popular, well-reviewed attractions that are actually in {destination}
7. Include practical information: opening hours, ticket prices if available
8. Focus on authentic experiences and highly-rated venues in {destination}

VERIFICATION:
- Double-check each attraction is in {destination}, not Paris, London, Tokyo, or elsewhere
- If unsure about {destination}, use your knowledge of that specific city's characteristics
- Include "{destination}" in location details for each attraction

OUTPUT FORMAT: Return a list of attractions with complete details, all located in {destination}."""
    
    def _google_search(self, query: str, num_results: int = 10) -> List[Dict[str, Any]]:
        """
        Perform Google Custom Search API query
        
        Args:
            query: Search query
            num_results: Number of results to fetch
            
        Returns:
            List of search results
        """
        try:
            import requests
            
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                "key": self.google_api_key,
                "cx": self.search_engine_id,
                "q": query,
                "num": min(num_results, 10)  # API limit is 10 per request
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            for item in data.get("items", []):
                results.append({
                    "title": item.get("title"),
                    "snippet": item.get("snippet"),
                    "link": item.get("link")
                })
            
            logger.info(f"Retrieved {len(results)} search results for: {query}")
            return results
            
        except Exception as e:
            logger.warning(f"Google Search API failed: {e}, falling back to LLM research")
            return []
    
    def search_travel_times(
        self,
        destination: str,
        locations: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Get travel time context for locations (compatible with LogisticsAgent)
        
        Args:
            destination: Destination city
            locations: List of attraction names/locations
            
        Returns:
            List containing travel time research context
        """
        search_queries = [
            f"travel time between attractions in {destination}",
            f"{destination} public transportation times",
            f"walking distances in {destination}",
            f"getting around {destination} travel durations"
        ]
        
        context = {
            "destination": destination,
            "locations": locations,
            "search_queries": search_queries,
            "instructions": f"""Search for current travel times and transportation options in {destination}.

REQUIRED INFORMATION:
1. Travel times between major attractions: {', '.join(locations[:5])}
2. Best transportation modes (metro, bus, taxi, walking)
3. Average travel durations in minutes
4. Peak vs off-peak timing
5. Transportation costs
6. Walking vs public transit vs taxi comparisons

Provide realistic, practical travel time estimates based on actual routes."""
        }
        
        return [context]
    
    def calculate_travel_times(
        self,
        destination: str,
        attractions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Calculate travel times (compatible with old TravelTimeTool interface)
        Returns basic structure that LogisticsAgent can work with
        
        Args:
            destination: Destination city
            attractions: List of attraction dictionaries
            
        Returns:
            Dictionary of route: info pairs
        """
        # Extract location names
        locations = [a.get('name', f'Location {i+1}') for i, a in enumerate(attractions)]
        
        # Create pairs of consecutive locations
        travel_times = {}
        for i in range(len(locations) - 1):
            route = f"{locations[i]} → {locations[i+1]}"
            travel_times[route] = {
                "duration": "15-30 min",  # Placeholder
                "mode": "public transit",
                "note": "Use dynamic search for accurate times"
            }
        
        return travel_times
    
    def search_pricing(
        self,
        destination: str,
        duration_days: int,
        budget_type: str = "moderate"
    ) -> List[Dict[str, Any]]:
        """
        Search for pricing information (compatible with BudgetAgent)
        
        Args:
            destination: Destination city
            duration_days: Trip duration
            budget_type: Budget category (budget, moderate, luxury)
            
        Returns:
            List containing pricing research context
        """
        search_queries = [
            f"average hotel cost {destination} per night",
            f"{destination} food prices restaurant costs",
            f"{destination} transportation costs metro taxi",
            f"tourist attraction fees {destination}",
            f"daily budget {destination} {budget_type}"
        ]
        
        context = {
            "destination": destination,
            "duration_days": duration_days,
            "budget_type": budget_type,
            "search_queries": search_queries,
            "instructions": f"""Search for current travel costs in {destination} for a {duration_days}-day trip.

REQUIRED COST BREAKDOWN:
1. Accommodation per night ({budget_type} category hotels/Airbnb)
2. Meals per day:
   - Breakfast: typical cost
   - Lunch: typical cost  
   - Dinner: typical cost
3. Local transportation:
   - Metro/bus day pass
   - Taxi average fare
   - Rideshare typical costs
4. Attraction entrance fees (major sites)
5. Shopping and souvenirs budget
6. Miscellaneous expenses (tips, etc.)

Provide realistic, CURRENT prices in USD. Use 2024-2025 pricing."""
        }
        
        return [context]
    
    def calculate_trip_cost(
        self,
        destination: str,
        duration_days: int,
        num_attractions: int = 5
    ) -> Dict[str, float]:
        """
        Calculate trip cost (compatible with old MockPricingTool interface)
        Returns baseline estimates
        
        Args:
            destination: Destination city
            duration_days: Trip duration  
            num_attractions: Number of attractions
            
        Returns:
            Cost breakdown dictionary
        """
        # Baseline estimates (will be enhanced by LLM with dynamic search)
        daily_accommodation = 120.0
        daily_food = 60.0
        daily_transport = 20.0
        attraction_cost = 25.0
        
        costs = {
            "accommodation": daily_accommodation * duration_days,
            "food": daily_food * duration_days,
            "transportation": daily_transport * duration_days,
            "attractions": attraction_cost * num_attractions,
            "miscellaneous": 50.0 * duration_days
        }
        
        costs["total"] = sum(costs.values())
        
        return costs
    
    def search_local_info(
        self,
        destination: str,
        info_type: str = "general"
    ) -> Dict[str, Any]:
        """
        Search for local information
        
        Args:
            destination: Destination city
            info_type: Type of info (weather, culture, safety, transportation)
            
        Returns:
            Local information context
        """
        instructions_map = {
            "weather": f"Current weather patterns and best time to visit {destination}",
            "culture": f"Cultural customs, etiquette, and local traditions in {destination}",
            "safety": f"Safety tips, areas to avoid, and emergency contacts for {destination}",
            "transportation": f"Public transportation system, costs, and navigation tips in {destination}",
            "general": f"Essential travel information for {destination}: weather, culture, safety, and transportation"
        }
        
        return {
            "destination": destination,
            "info_type": info_type,
            "instructions": instructions_map.get(info_type, instructions_map["general"])
        }


# Legacy compatibility - keep MCPSearchTool as alias
class MCPSearchTool(DynamicSearchTool):
    """Backward compatibility wrapper"""
    
    def search(
        self,
        destination: str,
        categories: Optional[List[str]] = None,
        min_rating: float = 4.0,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Legacy search method - returns context instead of static data"""
        context = self.search_attractions(destination, categories, min_rating, limit)
        # Return as list with single context object for compatibility
        return [context]
