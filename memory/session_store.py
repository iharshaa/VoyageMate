"""
Session Store
Manages active session state
"""

import logging
import uuid
import time
from typing import Dict, Any, Optional
import json

logger = logging.getLogger(__name__)


class SessionStore:
    """Manages session state for multi-agent conversations"""
    
    def __init__(self):
        """Initialize session store"""
        self.sessions: Dict[str, Dict[str, Any]] = {}
        logger.info("Session Store initialized")
        
    def create_session(self, user_id: Optional[str] = None) -> str:
        """
        Create new session
        
        Args:
            user_id: Optional user identifier
            
        Returns:
            Session ID
        """
        session_id = str(uuid.uuid4())
        
        self.sessions[session_id] = {
            "session_id": session_id,
            "user_id": user_id,
            "created_at": time.time(),
            "updated_at": time.time(),
            "messages": [],
            "agent_data": {},
            "status": "active"
        }
        
        logger.info(f"Created session: {session_id}")
        return session_id
        
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session by ID
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session data or None
        """
        session = self.sessions.get(session_id)
        if session:
            return session.copy()
        return None
        
    def update_session(self, session_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update session data
        
        Args:
            session_id: Session identifier
            updates: Data to update
            
        Returns:
            True if successful
        """
        if session_id not in self.sessions:
            logger.warning(f"Session not found: {session_id}")
            return False
            
        self.sessions[session_id].update(updates)
        self.sessions[session_id]["updated_at"] = time.time()
        
        logger.debug(f"Updated session: {session_id}")
        return True
        
    def add_message(self, session_id: str, message: Dict[str, Any]) -> bool:
        """
        Add message to session
        
        Args:
            session_id: Session identifier
            message: Message data
            
        Returns:
            True if successful
        """
        if session_id not in self.sessions:
            return False
            
        message["timestamp"] = time.time()
        self.sessions[session_id]["messages"].append(message)
        self.sessions[session_id]["updated_at"] = time.time()
        
        return True
        
    def set_agent_data(self, session_id: str, agent_name: str, data: Any) -> bool:
        """
        Store agent-specific data
        
        Args:
            session_id: Session identifier
            agent_name: Agent name
            data: Data to store
            
        Returns:
            True if successful
        """
        if session_id not in self.sessions:
            return False
            
        if "agent_data" not in self.sessions[session_id]:
            self.sessions[session_id]["agent_data"] = {}
            
        self.sessions[session_id]["agent_data"][agent_name] = data
        self.sessions[session_id]["updated_at"] = time.time()
        
        return True
        
    def get_agent_data(self, session_id: str, agent_name: str) -> Optional[Any]:
        """Get agent-specific data"""
        if session_id not in self.sessions:
            return None
            
        return self.sessions[session_id].get("agent_data", {}).get(agent_name)
        
    def close_session(self, session_id: str) -> bool:
        """
        Close session
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if successful
        """
        if session_id not in self.sessions:
            return False
            
        self.sessions[session_id]["status"] = "closed"
        self.sessions[session_id]["closed_at"] = time.time()
        
        logger.info(f"Closed session: {session_id}")
        return True
        
    def delete_session(self, session_id: str) -> bool:
        """
        Delete session
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if successful
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Deleted session: {session_id}")
            return True
        return False
        
    def list_sessions(self, user_id: Optional[str] = None) -> list:
        """
        List all sessions, optionally filtered by user
        
        Args:
            user_id: Optional user filter
            
        Returns:
            List of session IDs
        """
        if user_id:
            return [
                sid for sid, sess in self.sessions.items()
                if sess.get("user_id") == user_id
            ]
        return list(self.sessions.keys())
        
    def get_session_summary(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session summary without full message history
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session summary
        """
        if session_id not in self.sessions:
            return None
            
        session = self.sessions[session_id]
        return {
            "session_id": session["session_id"],
            "user_id": session.get("user_id"),
            "created_at": session["created_at"],
            "updated_at": session["updated_at"],
            "status": session["status"],
            "message_count": len(session.get("messages", [])),
            "agents_used": list(session.get("agent_data", {}).keys())
        }
        
    def export_session(self, session_id: str) -> Optional[str]:
        """
        Export session to JSON
        
        Args:
            session_id: Session identifier
            
        Returns:
            JSON string or None
        """
        if session_id not in self.sessions:
            return None
            
        return json.dumps(self.sessions[session_id], indent=2, default=str)
