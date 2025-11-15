"""
Memory Bank
Long-term memory storage for user preferences and history
"""

import logging
import json
import os
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class MemoryBank:
    """Long-term memory storage for user preferences and trip history"""
    
    def __init__(self, storage_path: str = "memory/memory_bank.json"):
        """
        Initialize memory bank
        
        Args:
            storage_path: Path to memory storage file
        """
        self.storage_path = storage_path
        self.memory: Dict[str, Dict[str, Any]] = {}
        self._load_memory()
        logger.info(f"Memory Bank initialized: {storage_path}")
        
    def _load_memory(self):
        """Load memory from disk"""
        try:
            if os.path.exists(self.storage_path):
                with open(self.storage_path, "r") as f:
                    self.memory = json.load(f)
                logger.info(f"Loaded memory for {len(self.memory)} users")
            else:
                logger.info("No existing memory file, starting fresh")
        except Exception as e:
            logger.error(f"Failed to load memory: {e}")
            self.memory = {}
            
    def _save_memory(self):
        """Save memory to disk"""
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            with open(self.storage_path, "w") as f:
                json.dump(self.memory, f, indent=2, default=str)
            logger.debug("Memory saved to disk")
        except Exception as e:
            logger.error(f"Failed to save memory: {e}")
            
    def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """
        Get user profile
        
        Args:
            user_id: User identifier
            
        Returns:
            User profile
        """
        if user_id not in self.memory:
            self.memory[user_id] = {
                "user_id": user_id,
                "created_at": datetime.now().isoformat(),
                "preferences": {},
                "trip_history": [],
                "favorites": []
            }
            self._save_memory()
            
        return self.memory[user_id].copy()
        
    def update_preferences(
        self,
        user_id: str,
        preferences: Dict[str, Any]
    ) -> bool:
        """
        Update user preferences
        
        Args:
            user_id: User identifier
            preferences: Preference updates
            
        Returns:
            True if successful
        """
        profile = self.get_user_profile(user_id)
        profile["preferences"].update(preferences)
        profile["updated_at"] = datetime.now().isoformat()
        
        self.memory[user_id] = profile
        self._save_memory()
        
        logger.info(f"Updated preferences for user: {user_id}")
        return True
        
    def add_trip(
        self,
        user_id: str,
        trip_data: Dict[str, Any]
    ) -> bool:
        """
        Add trip to history
        
        Args:
            user_id: User identifier
            trip_data: Trip details
            
        Returns:
            True if successful
        """
        profile = self.get_user_profile(user_id)
        
        trip_record = {
            "timestamp": datetime.now().isoformat(),
            "destination": trip_data.get("destination"),
            "duration_days": trip_data.get("duration_days"),
            "budget": trip_data.get("budget"),
            "itinerary_version": trip_data.get("version"),
            "satisfaction": trip_data.get("satisfaction")
        }
        
        profile["trip_history"].append(trip_record)
        profile["updated_at"] = datetime.now().isoformat()
        
        self.memory[user_id] = profile
        self._save_memory()
        
        logger.info(f"Added trip to history for user: {user_id}")
        return True
        
    def add_favorite(
        self,
        user_id: str,
        item_type: str,
        item_data: Dict[str, Any]
    ) -> bool:
        """
        Add favorite item (attraction, destination, etc.)
        
        Args:
            user_id: User identifier
            item_type: Type of favorite (attraction, destination, activity)
            item_data: Item details
            
        Returns:
            True if successful
        """
        profile = self.get_user_profile(user_id)
        
        favorite = {
            "type": item_type,
            "data": item_data,
            "added_at": datetime.now().isoformat()
        }
        
        profile["favorites"].append(favorite)
        profile["updated_at"] = datetime.now().isoformat()
        
        self.memory[user_id] = profile
        self._save_memory()
        
        logger.info(f"Added favorite for user: {user_id}")
        return True
        
    def get_trip_history(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get user trip history
        
        Args:
            user_id: User identifier
            limit: Maximum number of trips to return
            
        Returns:
            List of trips
        """
        profile = self.get_user_profile(user_id)
        trips = profile.get("trip_history", [])
        return trips[-limit:] if limit else trips
        
    def get_favorites(
        self,
        user_id: str,
        item_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get user favorites
        
        Args:
            user_id: User identifier
            item_type: Optional filter by type
            
        Returns:
            List of favorites
        """
        profile = self.get_user_profile(user_id)
        favorites = profile.get("favorites", [])
        
        if item_type:
            favorites = [f for f in favorites if f["type"] == item_type]
            
        return favorites
        
    def get_recommendations_context(self, user_id: str) -> str:
        """
        Get context for personalized recommendations
        
        Args:
            user_id: User identifier
            
        Returns:
            Context string for LLM
        """
        profile = self.get_user_profile(user_id)
        
        preferences = profile.get("preferences", {})
        trip_history = self.get_trip_history(user_id, limit=5)
        favorites = self.get_favorites(user_id)
        
        context = f"""User Profile Context:

**Preferences:**
{json.dumps(preferences, indent=2)}

**Recent Trips ({len(trip_history)}):**
{json.dumps(trip_history, indent=2, default=str)}

**Favorites ({len(favorites)}):**
{json.dumps([f.get('data', {}).get('name', 'Unknown') for f in favorites[:5]], indent=2)}

Use this context to personalize recommendations."""
        
        return context
        
    def compact_memory(self, user_id: str, max_trips: int = 20) -> bool:
        """
        Compact user memory by removing old entries
        
        Args:
            user_id: User identifier
            max_trips: Maximum trips to keep
            
        Returns:
            True if successful
        """
        if user_id not in self.memory:
            return False
            
        profile = self.memory[user_id]
        
        # Keep only recent trips
        if len(profile.get("trip_history", [])) > max_trips:
            profile["trip_history"] = profile["trip_history"][-max_trips:]
            
        # Keep only recent favorites (max 50)
        if len(profile.get("favorites", [])) > 50:
            profile["favorites"] = profile["favorites"][-50:]
            
        profile["compacted_at"] = datetime.now().isoformat()
        self.memory[user_id] = profile
        self._save_memory()
        
        logger.info(f"Compacted memory for user: {user_id}")
        return True
