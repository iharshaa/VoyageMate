"""
FastAPI Server
REST API for VoyageMate travel planning
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import logging
from orchestrator.run_demo import VoyageMateOrchestrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="VoyageMate API",
    description="Multi-Agent Travel Planning System",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator
orchestrator = None


# Pydantic models
class Preferences(BaseModel):
    """User preferences"""
    categories: Optional[List[str]] = []
    pace: Optional[str] = "moderate"
    dietary: Optional[List[str]] = []


class TripRequest(BaseModel):
    """Trip planning request"""
    destination: str
    start_date: str
    duration_days: int = 3
    budget: float = 1500
    preferences: Optional[Preferences] = Preferences()
    user_id: Optional[str] = "api_user"
    description: Optional[str] = ""


class TripResponse(BaseModel):
    """Trip planning response"""
    status: str
    session_id: str
    steps: int
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


@app.on_event("startup")
async def startup_event():
    """Initialize orchestrator on startup"""
    global orchestrator
    logger.info("Starting VoyageMate API server...")
    
    # Use mock LLM by default (set use_mock_llm=False for Gemini)
    use_mock = os.getenv("USE_MOCK_LLM", "true").lower() == "true"
    orchestrator = VoyageMateOrchestrator(use_mock_llm=use_mock)
    
    logger.info("VoyageMate API server ready")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "VoyageMate API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": [
            "/docs",
            "/plan-trip",
            "/health",
            "/metrics"
        ]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "orchestrator": "initialized" if orchestrator else "not initialized"
    }


@app.post("/plan-trip", response_model=TripResponse)
async def plan_trip(request: TripRequest):
    """
    Plan a trip using multi-agent system
    
    Args:
        request: Trip planning request
        
    Returns:
        Planning result with itinerary and files
    """
    if not orchestrator:
        raise HTTPException(status_code=500, detail="Orchestrator not initialized")
        
    try:
        logger.info(f"Planning trip to {request.destination} for {request.user_id}")
        
        # Convert request to dict
        request_dict = {
            "destination": request.destination,
            "start_date": request.start_date,
            "duration_days": request.duration_days,
            "budget": request.budget,
            "preferences": request.preferences.dict() if request.preferences else {},
            "description": request.description or f"Trip to {request.destination}"
        }
        
        # Plan trip
        result = orchestrator.plan_trip(request_dict, user_id=request.user_id)
        
        return TripResponse(
            status=result["status"],
            session_id=result.get("session_id", ""),
            steps=result.get("steps", 0),
            result=result.get("result")
        )
        
    except Exception as e:
        logger.error(f"Trip planning failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/metrics")
async def get_metrics():
    """Get agent execution metrics"""
    if not orchestrator:
        raise HTTPException(status_code=500, detail="Orchestrator not initialized")
        
    try:
        metrics = orchestrator.get_metrics()
        return {
            "status": "success",
            "metrics": metrics
        }
    except Exception as e:
        logger.error(f"Failed to get metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/session/{session_id}")
async def get_session(session_id: str):
    """Get session details"""
    if not orchestrator:
        raise HTTPException(status_code=500, detail="Orchestrator not initialized")
        
    try:
        session = orchestrator.session_store.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
            
        # Return summary without full message history
        return orchestrator.session_store.get_session_summary(session_id)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
