#!/usr/bin/env python3
"""
FastAPI Backend for Bangalore City AI Agent System
Exposes Agent-1, Agent-2, and Agent-3 functionality through REST API endpoints
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Dict, Any, Optional, List
import uvicorn
import logging
from datetime import datetime, date, timedelta
import asyncio
import json
import threading
import time
import uuid

# Import our agents and services
from agents.agent1 import query_agent
from agents.travel_planning_agent import travel_agent, TravelRequest
from user_models import (
    UserDatabase, UserProfile, UserEvent, FetchedEvent, EventConflict,
    Location, EventType, ConflictSeverity
)

# Import working_agent3_service components
try:
    from working_agent3_service import WorkingAutonomousAgent3Service
    AGENT3_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Agent-3 not available: {e}")
    AGENT3_AVAILABLE = False

# Import real-time conflict detector components
try:
    from real_time_conflict_detector import RealTimeConflictDetector
    from user_models import UserDatabase
    CONFLICT_DETECTOR_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Conflict detector not available: {e}")
    CONFLICT_DETECTOR_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="Bangalore City AI Agent API",
    description="REST API for Bangalore City AI Agent System with real-time data processing",
    version="1.0.0"
)

# Configure CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global service instances
agent3_service = None
conflict_detector = None
conflict_detector_task = None
data_service = None

# Thread locks for service management
agent3_service_lock = threading.Lock()
conflict_detector_lock = threading.Lock()

# Initialize database
user_db = UserDatabase()

# Request/Response Models
class QueryRequest(BaseModel):
    question: str
    context: Optional[Dict[str, Any]] = None

class QueryResponse(BaseModel):
    response: str
    status: str
    error: Optional[str] = None

class TravelNotificationRequest(BaseModel):
    user_id: str
    source: str
    destination: str
    travel_date: str  # YYYY-MM-DD
    travel_time: str  # HH:MM

class TravelNotificationResponse(BaseModel):
    notification_id: str
    user_id: str
    source: str
    destination: str
    travel_date: str
    travel_time: str
    summary: str
    created_at: str
    status: str
    error: Optional[str] = None

class UserCreateRequest(BaseModel):
    user_id: Optional[str] = None  # Firebase UID
    username: str
    email: EmailStr
    interests: Optional[List[str]] = []

class UserUpdateRequest(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    interests: Optional[List[str]] = None
    home_location: Optional[Dict[str, Any]] = None
    work_location: Optional[Dict[str, Any]] = None

class LocationRequest(BaseModel):
    name: str
    address: str  # Simplified location storage

class UserEventCreateRequest(BaseModel):
    title: str
    description: str
    event_type: str
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    source_location: Optional[LocationRequest] = None
    destination_location: Optional[LocationRequest] = None
    is_recurring: bool = False
    recurrence_pattern: Optional[str] = None

class UserEventUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    event_type: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    source_location: Optional[LocationRequest] = None
    destination_location: Optional[LocationRequest] = None
    is_recurring: Optional[bool] = None
    recurrence_pattern: Optional[str] = None

class UserResponse(BaseModel):
    user_id: str
    username: str
    email: str
    interests: List[str]
    home_location: Optional[Dict[str, Any]] = None
    work_location: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

class UserEventResponse(BaseModel):
    event_id: str
    title: str
    description: str
    event_type: str
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    source_location: Optional[Dict[str, Any]] = None
    destination_location: Optional[Dict[str, Any]] = None
    is_recurring: bool
    recurrence_pattern: Optional[str] = None
    created_at: datetime
    updated_at: datetime

class EventConflictResponse(BaseModel):
    conflict_id: str
    user_event: UserEventResponse
    fetched_event: Dict[str, Any]
    conflict_type: str
    severity: str
    description: str
    suggested_resolution: Optional[str] = None
    detected_at: datetime

class ConflictDetectionRequest(BaseModel):
    date: Optional[date] = None

# Agent-3 Response Models
class Agent3StatusResponse(BaseModel):
    service_status: str
    is_running: bool
    total_runs: int
    successful_runs: int
    failed_runs: int
    total_articles_collected: int
    total_articles_processed: int
    total_articles_stored: int
    bangalore_articles: int
    future_events: int
    last_run_time: Optional[str]
    last_run_duration: float
    last_error: Optional[str]
    uptime_seconds: float
    vector_db_stats: Dict[str, Any]
    timestamp: str

class Agent3StartRequest(BaseModel):
    auto_start: bool = True

class Agent3StopRequest(BaseModel):
    force: bool = False

class Agent3SearchRequest(BaseModel):
    query: str = ""
    search_type: str = "all"  # all, bangalore, events, positive, negative, neutral
    limit: int = 10

class Agent3SearchResponse(BaseModel):
    status: str
    query: str
    search_type: str
    results: List[Dict[str, Any]]
    total_found: int
    timestamp: str

class Agent3ManualFetchResponse(BaseModel):
    status: str
    collected: int
    processed: int
    stored: int
    bangalore_articles: int
    future_events: int
    execution_time: float
    timestamp: str
    note: Optional[str] = None

# Conflict Detector Response Models
class ConflictDetectorStatusResponse(BaseModel):
    service_status: str
    is_running: bool
    check_interval_minutes: int
    last_run_time: Optional[str]
    total_conflicts_detected: int
    total_notifications_sent: int
    notification_enabled: bool
    email_enabled: bool
    sms_enabled: bool
    push_enabled: bool
    in_app_enabled: bool
    uptime_seconds: float
    timestamp: str

class ConflictDetectorStartRequest(BaseModel):
    check_interval_minutes: int = 10
    auto_start: bool = True

class ConflictDetectorStopRequest(BaseModel):
    force: bool = False

class ConflictDetectorManualRunResponse(BaseModel):
    status: str
    conflicts_detected: int
    new_conflicts: int
    notifications_sent: int
    execution_time: float
    timestamp: str

# Data Processing Response Models
class DataProcessingResponse(BaseModel):
    status: str
    decision: str
    credibility_score: float
    agent: str
    timestamp: str
    error: Optional[str] = None

class VectorSearchResponse(BaseModel):
    status: str
    input_query: str
    total_similar_docs: int
    locations_found: List[str]
    location_summaries: Dict[str, str]
    agent: str
    timestamp: str
    error: Optional[str] = None

class Agent2TestResponse(BaseModel):
    status: str
    total_fetched: int
    processed_count: int
    new_summaries: int
    duplicates_found: int
    fact_check_results: List[Dict[str, Any]]
    location_docs_updated: List[str]
    agent: str
    timestamp: str
    execution_time_seconds: float

class ServiceStatusResponse(BaseModel):
    service_status: str
    fetch_interval: int
    last_fetch_time: Optional[str]
    fetch_cycle_count: int
    vector_store_stats: Dict[str, Any]
    timestamp: str

# Travel Planning Response Models
class TravelPlanRequest(BaseModel):
    user_id: str
    source: str
    destination: str
    start_time: str  # YYYY-MM-DD HH:MM:SS
    include_user_events: bool = True
    include_conflict_events: bool = True
    custom_events: Optional[List[str]] = []

class TravelPlanResponse(BaseModel):
    plan_id: str
    user_id: str
    source: str
    destination: str
    departure_time: str
    arrival_time: str
    travel_duration: str
    route_summary: str
    weather_conditions: Dict[str, Any]
    events_along_route: List[Dict[str, Any]]
    user_events_considered: List[Dict[str, Any]]
    conflict_events_detected: List[Dict[str, Any]]
    recommendations: List[str]
    timeline: List[Dict[str, str]]
    total_score: float
    created_at: str
    status: str
    error: Optional[str] = None

# Health check endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Bangalore City AI Agent API",
        "status": "operational",
        "timestamp": datetime.now().isoformat(),
        "endpoints": {
            "query": "/api/v1/query",
            "process_data": "/api/v1/process-data",
            "vector_search": "/api/v1/vector-search",
            "service_status": "/api/v1/service/status",
            "travel_planning": "/api/v1/travel/plan",
            "travel_plan": "/api/v1/travel/plan/{plan_id}",
            "user_travel_plans": "/api/v1/travel/plans/user/{user_id}",
            "user_events": "/api/v1/travel/user-events/{user_id}",
            "weather": "/api/v1/weather/{location}",
            "traffic": "/api/v1/traffic/{area}",
            "places": "/api/v1/places/{place_type}/{location}"
        }
    }

# Helper functions
def dict_to_location(location_dict: Dict[str, Any]) -> Optional[Location]:
    """Convert dictionary to Location object (simplified)"""
    if not location_dict:
        return None
    return Location(
        name=location_dict.get('name', ''),
        address=location_dict.get('address', '')
    )

# User Management Endpoints

@app.post("/api/v1/users", response_model=Dict[str, Any], status_code=201)
async def create_user(request: UserCreateRequest):
    """Create a new user account"""
    try:
        # Check if user already exists by email
        existing_user = user_db.get_user(email=request.email)
        if existing_user:
            raise HTTPException(status_code=400, detail="User with this email already exists")
        
        # Check if user already exists by user_id (if provided)
        if request.user_id:
            existing_user = user_db.get_user(user_id=request.user_id)
            if existing_user:
                raise HTTPException(status_code=400, detail="User with this ID already exists")
        
        # Check if username is taken
        existing_user = user_db.get_user(username=request.username)
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already taken")
        
        # Create user with provided user_id (Firebase UID) or generate new one
        user_id = user_db.create_user(
            username=request.username,
            email=request.email,
            interests=request.interests,
            user_id=request.user_id  # Pass Firebase UID if provided
        )
        
        return {
            "message": "User created successfully",
            "user_id": user_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")

@app.get("/api/v1/users/{user_id}", response_model=UserResponse)
async def get_user_profile(user_id: str):
    """Get current user's profile"""
    try:
        user = user_db.get_user(user_id=user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return UserResponse(
            user_id=user.user_id,
            username=user.username,
            email=user.email,
            interests=user.interests,
            home_location=user.home_location.to_dict() if user.home_location else None,
            work_location=user.work_location.to_dict() if user.work_location else None,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching user profile: {str(e)}")

@app.put("/api/v1/users/{user_id}", response_model=UserResponse)
async def update_user_profile(
    user_id: str,
    request: UserUpdateRequest
):
    """Update current user's profile"""
    try:
        user = user_db.get_user(user_id=user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Prepare update data
        update_data = {}
        if request.username is not None:
            update_data['username'] = request.username
        if request.email is not None:
            update_data['email'] = request.email
        if request.interests is not None:
            update_data['interests'] = request.interests
        if request.home_location is not None:
            update_data['home_location'] = dict_to_location(request.home_location)
        if request.work_location is not None:
            update_data['work_location'] = dict_to_location(request.work_location)
        
        # Update user
        success = user_db.update_user(user_id, **update_data)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update user profile")
        
        # Get updated user
        updated_user = user_db.get_user(user_id=user_id)
        
        return UserResponse(
            user_id=updated_user.user_id,
            username=updated_user.username,
            email=updated_user.email,
            interests=updated_user.interests,
            home_location=updated_user.home_location.to_dict() if updated_user.home_location else None,
            work_location=updated_user.work_location.to_dict() if updated_user.work_location else None,
            created_at=updated_user.created_at,
            updated_at=updated_user.updated_at
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating user profile: {str(e)}")

@app.delete("/api/v1/users/{user_id}", status_code=204)
async def delete_user_account(user_id: str):
    """Delete current user's account"""
    try:
        success = user_db.delete_user(user_id)
        if not success:
            raise HTTPException(status_code=404, detail="User not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting user account: {str(e)}")

# User Events Endpoints

@app.post("/api/v1/users/{user_id}/events", response_model=UserEventResponse, status_code=201)
async def create_user_event(
    user_id: str,
    request: UserEventCreateRequest
):
    """Create a new user event"""
    try:
        # Validate event type
        try:
            event_type = EventType(request.event_type)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid event type. Must be one of: {[e.value for e in EventType]}")
        
        # Create event
        event = UserEvent(
            event_id=str(uuid.uuid4()),
            title=request.title,
            description=request.description,
            event_type=event_type,
            start_time=request.start_time,
            end_time=request.end_time,
            source_location=dict_to_location(request.source_location.dict() if request.source_location else None),
            destination_location=dict_to_location(request.destination_location.dict() if request.destination_location else None),
            is_recurring=request.is_recurring,
            recurrence_pattern=request.recurrence_pattern
        )
        
        # Store event
        success = user_db.create_user_event(user_id, event)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to create event")
        
        return UserEventResponse(
            event_id=event.event_id,
            title=event.title,
            description=event.description,
            event_type=event.event_type.value,
            start_time=event.start_time,
            end_time=event.end_time,
            source_location=event.source_location.to_dict() if event.source_location else None,
            destination_location=event.destination_location.to_dict() if event.destination_location else None,
            is_recurring=event.is_recurring,
            recurrence_pattern=event.recurrence_pattern,
            created_at=event.created_at,
            updated_at=event.updated_at
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating event: {str(e)}")

@app.get("/api/v1/users/{user_id}/events", response_model=List[UserEventResponse])
async def get_user_events(
    user_id: str,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
):
    """Get user's events within date range"""
    try:
        start_dt = datetime.combine(start_date, datetime.min.time()) if start_date else None
        end_dt = datetime.combine(end_date, datetime.max.time()) if end_date else None
        
        events = user_db.get_user_events(user_id, start_dt, end_dt)
        
        return [
            UserEventResponse(
                event_id=event.event_id,
                title=event.title,
                description=event.description,
                event_type=event.event_type.value,
                start_time=event.start_time,
                end_time=event.end_time,
                source_location=event.source_location.to_dict() if event.source_location else None,
                destination_location=event.destination_location.to_dict() if event.destination_location else None,
                is_recurring=event.is_recurring,
                recurrence_pattern=event.recurrence_pattern,
                created_at=event.created_at,
                updated_at=event.updated_at
            )
            for event in events
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching events: {str(e)}")

@app.get("/api/v1/users/{user_id}/events/{event_id}", response_model=UserEventResponse)
async def get_user_event(
    user_id: str,
    event_id: str
):
    """Get specific user event"""
    try:
        user = user_db.get_user(user_id=user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        event = next((e for e in user.events if e.event_id == event_id), None)
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        return UserEventResponse(
            event_id=event.event_id,
            title=event.title,
            description=event.description,
            event_type=event.event_type.value,
            start_time=event.start_time,
            end_time=event.end_time,
            source_location=event.source_location.to_dict() if event.source_location else None,
            destination_location=event.destination_location.to_dict() if event.destination_location else None,
            is_recurring=event.is_recurring,
            recurrence_pattern=event.recurrence_pattern,
            created_at=event.created_at,
            updated_at=event.updated_at
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching event: {str(e)}")

@app.put("/api/v1/users/{user_id}/events/{event_id}", response_model=UserEventResponse)
async def update_user_event(
    user_id: str,
    event_id: str,
    request: UserEventUpdateRequest
):
    """Update user event"""
    try:
        # Prepare update data
        update_data = {}
        if request.title is not None:
            update_data['title'] = request.title
        if request.description is not None:
            update_data['description'] = request.description
        if request.event_type is not None:
            try:
                event_type = EventType(request.event_type)
                update_data['event_type'] = event_type
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid event type. Must be one of: {[e.value for e in EventType]}")
        if request.start_time is not None:
            update_data['start_time'] = request.start_time
        if request.end_time is not None:
            update_data['end_time'] = request.end_time
        if request.source_location is not None:
            update_data['source_location'] = dict_to_location(request.source_location.dict())
        if request.destination_location is not None:
            update_data['destination_location'] = dict_to_location(request.destination_location.dict())
        if request.is_recurring is not None:
            update_data['is_recurring'] = request.is_recurring
        if request.recurrence_pattern is not None:
            update_data['recurrence_pattern'] = request.recurrence_pattern
        
        # Update event
        success = user_db.update_user_event(event_id, **update_data)
        if not success:
            raise HTTPException(status_code=404, detail="Event not found")
        
        # Get updated event
        user = user_db.get_user(user_id=user_id)
        event = next((e for e in user.events if e.event_id == event_id), None)
        
        return UserEventResponse(
            event_id=event.event_id,
            title=event.title,
            description=event.description,
            event_type=event.event_type.value,
            start_time=event.start_time,
            end_time=event.end_time,
            source_location=event.source_location.to_dict() if event.source_location else None,
            destination_location=event.destination_location.to_dict() if event.destination_location else None,
            is_recurring=event.is_recurring,
            recurrence_pattern=event.recurrence_pattern,
            created_at=event.created_at,
            updated_at=event.updated_at
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating event: {str(e)}")

@app.delete("/api/v1/users/{user_id}/events/{event_id}", status_code=204)
async def delete_user_event(
    user_id: str,
    event_id: str
):
    """Delete user event"""
    try:
        success = user_db.delete_user_event(event_id)
        if not success:
            raise HTTPException(status_code=404, detail="Event not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting event: {str(e)}")

# Conflict Detection Endpoints

@app.post("/api/v1/users/{user_id}/conflicts", response_model=List[EventConflictResponse])
async def detect_conflicts(
    user_id: str,
    request: ConflictDetectionRequest
):
    """Detect conflicts between user events and fetched events"""
    try:
        # Convert date to datetime
        conflict_date = None
        if request.date:
            conflict_date = datetime.combine(request.date, datetime.min.time())
        
        # Detect conflicts
        conflicts = user_db.detect__conflicts(user_id, conflict_date)
        
        return [
            EventConflictResponse(
                conflict_id=conflict.conflict_id,
                user_event=UserEventResponse(
                    event_id=conflict.user_event.event_id,
                    title=conflict.user_event.title,
                    description=conflict.user_event.description,
                    event_type=conflict.user_event.event_type.value,
                    start_time=conflict.user_event.start_time,
                    end_time=conflict.user_event.end_time,
                    source_location=conflict.user_event.source_location.to_dict() if conflict.user_event.source_location else None,
                    destination_location=conflict.user_event.destination_location.to_dict() if conflict.user_event.destination_location else None,
                    is_recurring=conflict.user_event.is_recurring,
                    recurrence_pattern=conflict.user_event.recurrence_pattern,
                    created_at=conflict.user_event.created_at,
                    updated_at=conflict.user_event.updated_at
                ),
                fetched_event=conflict.fetched_event.to_dict(),
                conflict_type=conflict.conflict_type,
                severity=conflict.severity.value,
                description=conflict.description,
                suggested_resolution=conflict.suggested_resolution,
                detected_at=conflict.detected_at
            )
            for conflict in conflicts
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error detecting conflicts: {str(e)}")

@app.get("/api/v1/events/fetched", response_model=List[Dict[str, Any]])
async def get_fetched_events(
    category: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
):
    """Get fetched events from external sources"""
    try:
        start_dt = datetime.combine(start_date, datetime.min.time()) if start_date else None
        end_dt = datetime.combine(end_date, datetime.max.time()) if end_date else None
        
        events = user_db.get_fetched_events(category, start_dt, end_dt)
        
        return [event.to_dict() for event in events]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching events: {str(e)}")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/query", response_model=QueryResponse)
async def query_city_agent(request: QueryRequest):
    """Query the city agent"""
    try:
        logger.info(f"Query: {request.question}")
        
        # Use the enhanced agent
        response = query_agent.enhanced_agent.query(request.question)
        
        return QueryResponse(
            response=response,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Error in query: {e}")
        return QueryResponse(
            response="",
            status="error",
            error=str(e)
        )

@app.post("/travel/notification", response_model=TravelNotificationResponse)
async def create_travel_notification(request: TravelNotificationRequest):
    """Create a travel notification using travel planning agent"""
    try:
        logger.info(f"Creating travel notification for user {request.user_id}")
        logger.info(f"Route: {request.source} → {request.destination}")
        logger.info(f"Date/Time: {request.travel_date} at {request.travel_time}")
        
        # Create travel request
        travel_request = TravelRequest(
            source=request.source,
            destination=request.destination,
            travel_date=request.travel_date,
            travel_time=request.travel_time
        )
        
        # Use travel planning agent to create plan
        travel_plan = travel_agent.plan_journey(travel_request)
        
        # Generate notification ID
        notification_id = f"travel_{request.user_id}_{int(time.time())}"
        
        return TravelNotificationResponse(
            notification_id=notification_id,
            user_id=request.user_id,
            source=request.source,
            destination=request.destination,
            travel_date=request.travel_date,
            travel_time=request.travel_time,
            summary=travel_plan.get("summary", "Travel plan created successfully"),
            created_at=datetime.now().isoformat(),
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Error creating travel notification: {e}")
        return TravelNotificationResponse(
            notification_id="",
            user_id=request.user_id,
            source=request.source,
            destination=request.destination,
            travel_date=request.travel_date,
            travel_time=request.travel_time,
            summary="",
            created_at=datetime.now().isoformat(),
            status="error",
            error=str(e)
        )

@app.post("/travel/process-conflicts", response_model=Dict[str, Any])
async def process_conflicting_events():
    """Process all conflicting user events and create notifications"""
    try:
        logger.info("Processing conflicting user events...")
        
        # Initialize conflict detector if available
        if CONFLICT_DETECTOR_AVAILABLE:
            detector = get_conflict_detector()
            if detector:
                # Run manual conflict detection
                await detector._run_detection_cycle()
                
                return {
                    "status": "success",
                    "message": "Conflict detection completed",
                    "notifications_created": len(detector.notification_history),
                    "notifications": [
                        {
                            "user_id": n.user_id,
                            "conflict_type": n.conflict_type,
                            "severity": n.severity,
                            "message": n.message
                        } for n in detector.notification_history[-10:]  # Last 10 notifications
                    ]
                }
        
        return {
            "status": "error",
            "message": "Conflict detector not available",
            "notifications_created": 0,
            "notifications": []
        }
        
    except Exception as e:
        logger.error(f"Error processing conflicting events: {e}")
        return {
            "status": "error",
            "message": str(e),
            "notifications_created": 0,
            "notifications": []
        }

@app.get("/travel/notifications/{user_id}", response_model=List[TravelNotificationResponse])
async def get_user_travel_notifications(user_id: str, limit: int = 10):
    """Get travel notifications for a user"""
    try:
        logger.info(f"Getting travel notifications for user: {user_id}")
        
        # For now, return empty list since we don't have persistent storage
        # In a real implementation, this would query a database
        return []
        
    except Exception as e:
        logger.error(f"Error getting travel notifications: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/travel/notification/{notification_id}", response_model=TravelNotificationResponse)
async def get_travel_notification(notification_id: str):
    """Get a specific travel notification by ID"""
    try:
        # For now, return a mock response since we don't have persistent storage
        # In a real implementation, this would query a database
        raise HTTPException(status_code=404, detail="Travel notification not found - storage not implemented")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting travel notification: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/travel/notification/{notification_id}")
async def delete_travel_notification(notification_id: str):
    """Delete a travel notification"""
    try:
        logger.info(f"Deleting travel notification: {notification_id}")
        
        # For now, return success since we don't have persistent storage
        # In a real implementation, this would delete from a database
        return {
            "message": "Travel notification deleted successfully",
            "notification_id": notification_id,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error deleting travel notification: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Travel Planning Endpoints
@app.post("/api/v1/travel/plan")
async def create_travel_plan(user_id: str):
    """Simple travel planning - get user events and call travel agent for each event"""
    try:
        # Get user events for this user
        user_db = UserDatabase()
        user_events = user_db.get_user_events(user_id)

        travel_plans = []

        # For each user event, call plan_journey
        for event in user_events:
            # Get source and destination from the event
            source = event.source_location.address if event.source_location else "Unknown"
            destination = event.destination_location.address if event.destination_location else "Unknown"

            # Create travel request for this event
            from agents.travel_planning_agent import TravelRequest
            travel_request = TravelRequest(
                source=source,
                destination=destination,
                start_time=event.start_time.isoformat() if event.start_time else "2025-08-15 14:00:00",
                events=[f"{event.title} at {destination}"]
            )

            # Call travel agent plan_journey function for this event
            from agents.travel_planning_agent import travel_agent
            travel_plan = travel_agent.plan_journey(travel_request)

            # Use the travel plan as returned by the agent
            travel_plans.append({
                "event_title": event.title,
                "source": source,
                "destination": destination,
                "start_time": event.start_time.isoformat() if event.start_time else "2025-08-15 14:00:00",
                "travel_plan": travel_plan
            })

        # Create overall summary using LLM
        overall_summary = _create_overall_summary(travel_plans, user_id)

        return {
            "status": "success",
            "user_id": user_id,
            "total_events": len(user_events),
            "overall_summary": overall_summary,
            "travel_plans": travel_plans
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

def _create_overall_summary(travel_plans: list, user_id: str) -> str:
    """Create an overall summary using LLM for all travel plans"""
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        from config import Config
        
        # Initialize LLM
        llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=Config.GOOGLE_API_KEY,
            temperature=0.7,
            max_tokens=300
        )
        
        # Create summary of all travel plans
        plans_summary = []
        for i, plan in enumerate(travel_plans, 1):
            travel_plan = plan['travel_plan']
            duration = travel_plan.travel_duration
            weather = travel_plan.weather_conditions
            events_count = len(travel_plan.events_along_route)
            
            # Simple summary for each plan
            plan_summary = f"Event {i} ({plan['event_title']}): {duration} travel time"
            if weather and 'condition' in weather:
                plan_summary += f", {weather['condition']} weather"
            if events_count > 0:
                plan_summary += f", {events_count} events detected"
            else:
                plan_summary += ", no events"
            
            plans_summary.append(plan_summary)
        
        all_plans_text = "\n".join(plans_summary)
        
        # Create prompt for LLM
        prompt = f"""
You are a morning travel assistant greeting the user. Create a friendly morning message about how their day is going to look.

Travel Plans:
{all_plans_text}

Create a morning greeting (2-3 sentences) that:

1. Starts with "Good morning!" 
2. Tells them if their day is going as planned or if there are concerns
3. If everything is normal: "Your day is going as planned, no major travel concerns. You can proceed with your schedule."
4. If there are events/traffic issues: "There are some travel concerns today. Check the detailed alerts below for specific information."
5. Keep it positive and reassuring
6. Make it sound like a morning message they'd receive every day

Focus on the overall day outlook, not specific event details.
"""
        
        # Get LLM response
        response = llm.invoke(prompt)
        return response.content.strip()
        
    except Exception as e:
        # Fallback summary
        total_events = len(travel_plans)
        return f"Good morning! You have {total_events} events planned today. Your day is going as planned, no major travel concerns. You can proceed with your schedule."


@app.post("/api/v1/service/start")
async def start_service(background_tasks: BackgroundTasks):
    """Start the data service"""
    try:
        # Initialize data service if not already done
        global data_service
        if data_service is None:
            try:
                from service import data_service
            except ImportError:
                raise HTTPException(status_code=503, detail="Data service not available")
        
        data_service.start_service()
        return {
            "message": "Data service started successfully",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/service/stop")
async def stop_service():
    """Stop the data service"""
    try:
        if data_service:
            data_service.stop_service()
            return {
                "message": "Data service stopped successfully",
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "message": "Data service not running",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        logger.error(f"Error stopping data service: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/service/manual-fetch")
async def manual_fetch():
    """Trigger manual data fetch"""
    try:
        if data_service:
            result = data_service.manual_fetch()
            return {
                "message": "Manual fetch completed",
                "stats": result,
                "timestamp": datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=503, detail="Data service not available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/service/status", response_model=ServiceStatusResponse)
async def get_service_status():
    """Get data service status"""
    try:
        if data_service:
            stats = data_service.get_service_stats()
            
            response = ServiceStatusResponse(
                service_status=stats.get("service_status", "unknown"),
                fetch_interval=stats.get("fetch_interval", 0),
                last_fetch_time=stats.get("last_fetch_time"),
                fetch_cycle_count=stats.get("fetch_cycle_count", 0),
                vector_store_stats=stats.get("vector_store_stats", {}),
                timestamp=datetime.now().isoformat()
            )
            
            return response
        else:
            raise HTTPException(status_code=503, detail="Data service not available")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting service status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Data Processing Endpoints
@app.post("/api/v1/process-data", response_model=DataProcessingResponse)
async def process_data(request: Dict[str, Any]):
    """Process data through Agent-2"""
    try:
        if not AGENT2_AVAILABLE:
            raise HTTPException(status_code=503, detail="Agent-2 not available")
        
        result = data_processing_agent.process_data(request)
        
        response = DataProcessingResponse(
            status=result["status"],
            decision=result.get("decision", "unknown"),
            credibility_score=result.get("credibility_score", 0.0),
            agent=result["agent"],
            timestamp=datetime.now().isoformat(),
            error=result.get("error")
        )
        
        logger.info(f"Data processed: {result.get('decision', 'unknown')}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/vector-search", response_model=VectorSearchResponse)
async def vector_search(request: Dict[str, Any]):
    """Perform vector search using Agent-2"""
    try:
        if not AGENT2_AVAILABLE:
            raise HTTPException(status_code=503, detail="Agent-2 not available")
        
        result = data_processing_agent.vectorize_and_summarize_by_location(
            input_text=request.get("input_text", ""),
            top_k=request.get("top_k", 5),
            similarity_threshold=request.get("similarity_threshold", 0.7)
        )
        
        response = VectorSearchResponse(
            status=result["status"],
            input_query=result["input_query"],
            total_similar_docs=result.get("total_similar_docs", 0),
            locations_found=result.get("locations_found", []),
            location_summaries=result.get("location_summaries", {}),
            agent=result["agent"],
            timestamp=datetime.now().isoformat(),
            error=result.get("error")
        )
        
        logger.info(f"Vector search completed: {len(result.get('locations_found', []))} locations found")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in vector search: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Agent-3 Service Management Functions
def get_agent3_service():
    """Get or create Agent-3 service instance with thread safety"""
    global agent3_service
    
    with agent3_service_lock:
        if agent3_service is None and AGENT3_AVAILABLE:
            try:
                agent3_service = WorkingAutonomousAgent3Service()
                logger.info("Agent-3 service instance created")
            except Exception as e:
                logger.error(f"Error creating Agent-3 service: {e}")
                return None
        return agent3_service

async def start_agent3_service_async():
    """Start Agent-3 service asynchronously in background"""
    service = get_agent3_service()
    if not service:
        logger.error("Agent-3 service not available")
        return False
    
    try:
        # Start service without timeout since it runs in background
        await service.start_service()
        logger.info("Agent-3 service started successfully in background")
        return True
    except Exception as e:
        logger.error(f"Error starting Agent-3 service in background: {e}")
        return False

async def stop_agent3_service_async():
    """Stop Agent-3 service asynchronously with timeout protection"""
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not available")
    
    try:
        # Stop service with timeout protection
        await asyncio.wait_for(service.stop_service(), timeout=30.0)
        return True
    except asyncio.TimeoutError:
        logger.error("Timeout stopping Agent-3 service")
        raise HTTPException(status_code=408, detail="Timeout stopping Agent-3 service")
    except Exception as e:
        logger.error(f"Error stopping Agent-3 service: {e}")
        raise HTTPException(status_code=500, detail=f"Error stopping Agent-3 service: {str(e)}")

# Conflict Detector helper functions
def get_conflict_detector():
    """Get the global conflict detector instance"""
    global conflict_detector
    return conflict_detector

async def start_conflict_detector_async(check_interval_minutes: int = 10):
    """Start conflict detector service asynchronously"""
    global conflict_detector, conflict_detector_task
    
    if not CONFLICT_DETECTOR_AVAILABLE:
        logger.error("Conflict detector not available")
        return False
    
    with conflict_detector_lock:
        if conflict_detector is None:
            try:
                # Initialize user database and conflict detector
                user_db = UserDatabase()
                conflict_detector = RealTimeConflictDetector(user_db)
                conflict_detector.config['check_interval_minutes'] = check_interval_minutes
                
                # Start the conflict detector in a background task
                conflict_detector_task = asyncio.create_task(
                    conflict_detector.start_real_time_detection()
                )
                
                logger.info("Conflict detector started successfully")
                return True
            except Exception as e:
                logger.error(f"Error starting conflict detector: {e}")
                return False
        return True

async def stop_conflict_detector_async():
    """Stop conflict detector service asynchronously"""
    global conflict_detector, conflict_detector_task
    
    with conflict_detector_lock:
        if conflict_detector_task and not conflict_detector_task.done():
            try:
                conflict_detector_task.cancel()
                await conflict_detector_task
                conflict_detector = None
                conflict_detector_task = None
                logger.info("Conflict detector stopped successfully")
                return True
            except asyncio.CancelledError:
                logger.info("Conflict detector task cancelled")
                return True
            except Exception as e:
                logger.error(f"Error stopping conflict detector: {e}")
                return False
        return True

# Agent-3 Endpoints
@app.get("/api/v1/agent3/status", response_model=Agent3StatusResponse)
async def get_agent3_status():
    """Get Agent-3 service status"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        stats = service.get_service_stats()
        
        response = Agent3StatusResponse(
            service_status=stats.get("service_status", "unknown"),
            is_running=stats.get("service_status") == "running",
            total_runs=stats.get("total_runs", 0),
            successful_runs=stats.get("successful_runs", 0),
            failed_runs=stats.get("failed_runs", 0),
            total_articles_collected=stats.get("total_articles_collected", 0),
            total_articles_processed=stats.get("total_articles_processed", 0),
            total_articles_stored=stats.get("total_articles_stored", 0),
            bangalore_articles=stats.get("bangalore_articles", 0),
            future_events=stats.get("future_events", 0),
            last_run_time=stats.get("last_run_time"),
            last_run_duration=stats.get("last_run_duration", 0.0),
            last_error=stats.get("last_error"),
            uptime_seconds=stats.get("uptime_seconds", 0.0),
            vector_db_stats=stats.get("vector_db_stats", {}),
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error getting Agent-3 status: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting Agent-3 status: {str(e)}")

@app.post("/api/v1/agent3/start")
async def start_agent3_service(request: Agent3StartRequest, background_tasks: BackgroundTasks):
    """Start Agent-3 service and conflict detector as background tasks"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    try:
        # Add Agent-3 service start to background tasks
        background_tasks.add_task(start_agent3_service_async)
        
        # Add conflict detector start to background tasks if available
        conflict_detector_started = False
        if CONFLICT_DETECTOR_AVAILABLE:
            background_tasks.add_task(start_conflict_detector_async)
            conflict_detector_started = True
            logger.info("Conflict detector start added to background tasks")
        
        return {
            "message": "Agent-3 service starting in background",
            "conflict_detector_started": conflict_detector_started,
            "auto_start": request.auto_start,
            "timestamp": datetime.now().isoformat(),
            "note": "Check status endpoint to monitor startup progress"
        }
        
    except Exception as e:
        logger.error(f"Error scheduling Agent-3 service start: {e}")
        raise HTTPException(status_code=500, detail=f"Error scheduling Agent-3 service start: {str(e)}")

@app.post("/api/v1/agent3/stop")
async def stop_agent3_service(request: Agent3StopRequest):
    """Stop Agent-3 service and conflict detector synchronously"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    try:
        # Stop Agent-3 service synchronously
        await stop_agent3_service_async()
        
        # Stop conflict detector if available
        conflict_detector_stopped = False
        if CONFLICT_DETECTOR_AVAILABLE:
            try:
                await stop_conflict_detector_async()
                conflict_detector_stopped = True
                logger.info("Conflict detector stopped successfully with Agent-3")
            except Exception as e:
                logger.warning(f"Failed to stop conflict detector: {e}")
        
        return {
            "message": "Agent-3 service stopped successfully",
            "conflict_detector_stopped": conflict_detector_stopped,
            "force": request.force,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error stopping Agent-3 service: {e}")
        raise HTTPException(status_code=500, detail=f"Error stopping Agent-3 service: {str(e)}")

@app.post("/api/v1/agent3/search", response_model=Agent3SearchResponse)
async def search_agent3_articles(request: Agent3SearchRequest):
    """Search articles in Agent-3 vector database"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Perform search based on type
        if request.search_type == "bangalore":
            results = service.search_bangalore_articles(limit=request.limit)
        elif request.search_type == "events":
            results = service.search_future_events(limit=request.limit)
        elif request.search_type in ["positive", "negative", "neutral"]:
            results = service.search_by_sentiment(request.search_type, limit=request.limit)
        else:
            results = service.get_recent_articles(limit=request.limit)
        
        response = Agent3SearchResponse(
            status="success",
            query=request.query,
            search_type=request.search_type,
            results=results,
            total_found=len(results),
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error searching Agent-3 articles: {e}")
        raise HTTPException(status_code=500, detail=f"Error searching articles: {str(e)}")

@app.post("/api/v1/agent3/search/sentiment", response_model=Agent3SearchResponse)
async def search_agent3_articles_by_sentiment(request: Agent3SearchRequest):
    """Search articles in Agent-3 vector database by sentiment"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Validate sentiment type
        valid_sentiments = ["positive", "negative", "neutral"]
        if request.search_type not in valid_sentiments:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid sentiment type. Must be one of: {', '.join(valid_sentiments)}"
            )
        
        # Perform sentiment-based search
        results = service.search_by_sentiment(request.search_type, limit=request.limit)
        
        response = Agent3SearchResponse(
            status="success",
            query=request.query,
            search_type=f"sentiment_{request.search_type}",
            results=results,
            total_found=len(results),
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching Agent-3 articles by sentiment: {e}")
        raise HTTPException(status_code=500, detail=f"Error searching articles by sentiment: {str(e)}")

# Direct SQLite Database Query Endpoints
@app.get("/api/v1/agent3/articles/sentiment/{sentiment_type}")
async def get_articles_by_sentiment(sentiment_type: str, limit: int = 10):
    """Direct SQLite query for articles by sentiment"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Validate sentiment type
        valid_sentiments = ["positive", "negative", "neutral"]
        if sentiment_type.lower() not in valid_sentiments:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid sentiment type. Must be one of: {', '.join(valid_sentiments)}"
            )
        
        # Direct database query
        results = service.query_articles_by_sentiment(sentiment_type.lower(), limit)
        
        return {
            "status": "success",
            "sentiment_type": sentiment_type,
            "limit": limit,
            "total_found": len(results),
            "articles": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error querying articles by sentiment: {e}")
        raise HTTPException(status_code=500, detail=f"Error querying articles: {str(e)}")

@app.get("/api/v1/agent3/articles/category/{category}")
async def get_articles_by_category(category: str, limit: int = 10):
    """Direct SQLite query for articles by category"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Direct database query
        results = service.query_articles_by_category(category, limit)
        
        return {
            "status": "success",
            "category": category,
            "limit": limit,
            "total_found": len(results),
            "articles": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error querying articles by category: {e}")
        raise HTTPException(status_code=500, detail=f"Error querying articles: {str(e)}")

@app.get("/api/v1/agent3/articles/all")
async def get_all_articles(limit: int = 10, offset: int = 0):
    """Direct SQLite query for all articles with pagination"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Direct database query
        results = service.get_all_articles_direct(limit, offset)
        
        return {
            "status": "success",
            "limit": limit,
            "offset": offset,
            "total_found": len(results),
            "articles": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error querying all articles: {e}")
        raise HTTPException(status_code=500, detail=f"Error querying articles: {str(e)}")

@app.get("/api/v1/agent3/articles/mood/{mood_type}")
async def get_articles_by_mood(mood_type: str, limit: int = 10):
    """Get articles by mood type"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    # Validate mood type
    valid_moods = [
        "joyful", "excited", "grateful", "optimistic", "proud", "relieved", "inspired", "peaceful",
        "frustrated", "angry", "sad", "worried", "disappointed", "confused", "anxious", "exhausted",
        "curious", "surprised", "indifferent", "focused", "calm"
    ]
    
    if mood_type.lower() not in valid_moods:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid mood type. Must be one of: {', '.join(valid_moods)}"
        )
    
    try:
        # Direct database query
        results = service.query_articles_by_mood(mood_type.lower(), limit)
        
        return {
            "status": "success",
            "mood_type": mood_type.lower(),
            "limit": limit,
            "total_found": len(results),
            "articles": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error querying articles by mood: {e}")
        raise HTTPException(status_code=500, detail=f"Error querying articles: {str(e)}")

@app.post("/api/v1/agent3/manual-fetch", response_model=Agent3ManualFetchResponse)
async def manual_fetch_agent3_data(background_tasks: BackgroundTasks):
    """Trigger manual data fetch for Agent-3 as background task"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Add manual fetch to background tasks
        background_tasks.add_task(service._run_data_collection_job)
        
        return Agent3ManualFetchResponse(
            status="scheduled",
            collected=0,
            processed=0,
            stored=0,
            bangalore_articles=0,
            future_events=0,
            execution_time=0.0,
            timestamp=datetime.now().isoformat(),
            note="Manual fetch scheduled in background. Check status endpoint for progress."
        )
        
    except Exception as e:
        logger.error(f"Error scheduling manual fetch: {e}")
        raise HTTPException(status_code=500, detail=f"Error scheduling manual fetch: {str(e)}")

@app.get("/api/v1/agent3/articles/location/{location_name}")
async def get_articles_by_location(location_name: str, limit: int = 10):
    """Get articles by location name"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Direct database query
        results = service.query_articles_by_location(location_name.lower(), limit)
        
        return {
            "status": "success",
            "location_name": location_name.lower(),
            "limit": limit,
            "total_found": len(results),
            "articles": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error querying articles by location: {e}")
        raise HTTPException(status_code=500, detail=f"Error querying articles: {str(e)}")

@app.get("/api/v1/agent3/articles/bangalore")
async def get_bangalore_articles(limit: int = 10):
    """Get Bangalore-related articles"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Direct database query for Bangalore-related articles
        results = service.query_articles_by_bangalore(limit)
        
        return {
            "status": "success",
            "location_type": "bangalore_related",
            "limit": limit,
            "total_found": len(results),
            "articles": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error querying Bangalore articles: {e}")
        raise HTTPException(status_code=500, detail=f"Error querying articles: {str(e)}")

# Conflict Detector Endpoints
@app.get("/api/v1/conflict-detector/status", response_model=ConflictDetectorStatusResponse)
async def get_conflict_detector_status():
    """Get conflict detector service status"""
    if not CONFLICT_DETECTOR_AVAILABLE:
        raise HTTPException(status_code=503, detail="Conflict detector service not available")
    
    detector = get_conflict_detector()
    if not detector:
        raise HTTPException(status_code=500, detail="Conflict detector service not initialized")
    
    try:
        # Get basic status information
        is_running = conflict_detector_task is not None and not conflict_detector_task.done()
        
        response = ConflictDetectorStatusResponse(
            service_status="running" if is_running else "stopped",
            is_running=is_running,
            check_interval_minutes=detector.config.get('check_interval_minutes', 10),
            last_run_time=detector.last_run.isoformat() if detector.last_run else None,
            total_conflicts_detected=len(detector.notification_history),
            total_notifications_sent=len([n for n in detector.notification_history if n.sent_at]),
            notification_enabled=detector.config.get('notification_enabled', True),
            email_enabled=detector.config.get('email_enabled', True),
            sms_enabled=detector.config.get('sms_enabled', False),
            push_enabled=detector.config.get('push_enabled', False),
            in_app_enabled=detector.config.get('in_app_enabled', True),
            uptime_seconds=time.time() - detector.last_run.timestamp() if detector.last_run else 0.0,
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error getting conflict detector status: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting conflict detector status: {str(e)}")

@app.post("/api/v1/conflict-detector/start")
async def start_conflict_detector_service(request: ConflictDetectorStartRequest):
    """Start conflict detector service"""
    if not CONFLICT_DETECTOR_AVAILABLE:
        raise HTTPException(status_code=503, detail="Conflict detector service not available")
    
    try:
        await start_conflict_detector_async(request.check_interval_minutes)
        
        return {
            "message": "Conflict detector service started successfully",
            "check_interval_minutes": request.check_interval_minutes,
            "auto_start": request.auto_start,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error starting conflict detector service: {e}")
        raise HTTPException(status_code=500, detail=f"Error starting conflict detector service: {str(e)}")

@app.post("/api/v1/conflict-detector/stop")
async def stop_conflict_detector_service(request: ConflictDetectorStopRequest):
    """Stop conflict detector service"""
    if not CONFLICT_DETECTOR_AVAILABLE:
        raise HTTPException(status_code=503, detail="Conflict detector service not available")
    
    try:
        await stop_conflict_detector_async()
        
        return {
            "message": "Conflict detector service stopped successfully",
            "force": request.force,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error stopping conflict detector service: {e}")
        raise HTTPException(status_code=500, detail=f"Error stopping conflict detector service: {str(e)}")

@app.post("/api/v1/conflict-detector/manual-run", response_model=ConflictDetectorManualRunResponse)
async def manual_run_conflict_detection():
    """Manually run conflict detection cycle"""
    if not CONFLICT_DETECTOR_AVAILABLE:
        raise HTTPException(status_code=503, detail="Conflict detector service not available")
    
    detector = get_conflict_detector()
    if not detector:
        raise HTTPException(status_code=500, detail="Conflict detector service not initialized")
    
    try:
        start_time = time.time()
        
        # Run detection cycle with timeout protection
        await asyncio.wait_for(detector._run_detection_cycle(), timeout=300.0)  # 5 minute timeout
        
        execution_time = time.time() - start_time
        
        # Get results from the last run
        conflicts_detected = len(detector.notification_history)
        new_conflicts = len([n for n in detector.notification_history 
                           if n.sent_at and (datetime.now() - n.sent_at).total_seconds() < execution_time])
        notifications_sent = new_conflicts
        
        response = ConflictDetectorManualRunResponse(
            status="success",
            conflicts_detected=conflicts_detected,
            new_conflicts=new_conflicts,
            notifications_sent=notifications_sent,
            execution_time=execution_time,
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except asyncio.TimeoutError:
        logger.error("Timeout during manual conflict detection")
        raise HTTPException(status_code=408, detail="Manual conflict detection timed out")
    except Exception as e:
        logger.error(f"Error in manual conflict detection: {e}")
        raise HTTPException(status_code=500, detail=f"Error in manual conflict detection: {str(e)}")

# Conversation Management
@app.delete("/api/v1/conversation/reset")
async def reset_conversation():
    """Reset Agent-1 conversation memory"""
    try:
        query_agent.reset_conversation()
        return {
            "message": "Conversation reset successfully",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/conversation/history")
async def get_conversation_history():
    """Get Agent-1 conversation history"""
    try:
        history = query_agent.get_conversation_history()
        return {
            "history": history,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global agent3_service, conflict_detector
    
    if AGENT3_AVAILABLE:
        try:
            logger.info("Initializing Agent-3 service...")
            agent3_service = WorkingAutonomousAgent3Service()
            logger.info("Agent-3 service initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing Agent-3 service: {e}")
    
    if CONFLICT_DETECTOR_AVAILABLE:
        try:
            logger.info("Initializing conflict detector service...")
            user_db = UserDatabase()
            conflict_detector = RealTimeConflictDetector(user_db)
            logger.info("Conflict detector service initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing conflict detector service: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup services on shutdown"""
    global agent3_service, conflict_detector, conflict_detector_task
    
    if agent3_service and agent3_service.running:
        try:
            logger.info("Stopping Agent-3 service...")
            await agent3_service.stop_service()
            logger.info("Agent-3 service stopped successfully")
        except Exception as e:
            logger.error(f"Error stopping Agent-3 service: {e}")
    
    if conflict_detector_task and not conflict_detector_task.done():
        try:
            logger.info("Stopping conflict detector service...")
            conflict_detector_task.cancel()
            await conflict_detector_task
            logger.info("Conflict detector service stopped successfully")
        except Exception as e:
            logger.error(f"Error stopping conflict detector service: {e}")

# WebSocket endpoint for real-time updates (optional)
from fastapi import WebSocket, WebSocketDisconnect

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                self.disconnect(connection)

manager = ConnectionManager()

@app.websocket("/ws/updates")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and send periodic updates
            await asyncio.sleep(30)
            await websocket.send_text(json.dumps({
                "type": "heartbeat",
                "timestamp": datetime.now().isoformat()
            }))
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    print("🚀 Starting Bangalore City AI Agent API Server...")
    print("📊 API Documentation: http://localhost:8000/docs")
    print("🏙️ Agent endpoints ready for frontend integration")
    
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 