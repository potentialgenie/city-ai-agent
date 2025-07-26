"""
User Management API for City AI Agent
Provides REST API endpoints for user management, events, and conflict detection
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, date, timedelta
import jwt
import uuid
import json

from user_models import (
    UserDatabase, UserProfile, UserEvent, FetchedEvent, EventConflict,
    Location, EventType, ConflictSeverity
)

# Initialize FastAPI app
app = FastAPI(
    title="City AI Agent - User Management API",
    description="API for managing users, events, and detecting conflicts with city events",
    version="1.0.0"
)

# Security
security = HTTPBearer()
SECRET_KEY = "your-secret-key-here"  # In production, use environment variable
ALGORITHM = "HS256"

# Initialize database
user_db = UserDatabase()

# Pydantic models for API requests/responses
class UserCreateRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    interests: Optional[List[str]] = []

class UserUpdateRequest(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    interests: Optional[List[str]] = None
    home_location: Optional[Dict[str, Any]] = None
    work_location: Optional[Dict[str, Any]] = None

class LocationRequest(BaseModel):
    name: str
    latitude: float
    longitude: float
    address: Optional[str] = None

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

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# Authentication helper
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Extract user ID from JWT token"""
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

def create_jwt_token(user_id: str) -> str:
    """Create JWT token for user"""
    payload = {"user_id": user_id, "exp": datetime.utcnow() + timedelta(days=7)}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

# Helper functions
def dict_to_location(location_dict: Dict[str, Any]) -> Optional[Location]:
    """Convert dictionary to Location object"""
    if not location_dict:
        return None
    return Location(
        name=location_dict.get('name', ''),
        latitude=location_dict.get('latitude', 0.0),
        longitude=location_dict.get('longitude', 0.0),
        address=location_dict.get('address')
    )

# User Management Endpoints

@app.post("/users", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
async def create_user(request: UserCreateRequest):
    """Create a new user account"""
    try:
        # Check if user already exists
        existing_user = user_db.get_user(email=request.email)
        if existing_user:
            raise HTTPException(status_code=400, detail="User with this email already exists")
        
        existing_user = user_db.get_user(username=request.username)
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already taken")
        
        # Create user
        user_id = user_db.create_user(
            username=request.username,
            email=request.email,
            password=request.password,
            interests=request.interests
        )
        
        # Create JWT token
        token = create_jwt_token(user_id)
        
        return {
            "message": "User created successfully",
            "user_id": user_id,
            "token": token
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")

@app.post("/users/login", response_model=Dict[str, Any])
async def login_user(request: LoginRequest):
    """Login user and return JWT token"""
    try:
        user = user_db.get_user(email=request.email)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        # Verify password
        import hashlib
        password_hash = hashlib.sha256(request.password.encode()).hexdigest()
        if user.password_hash != password_hash:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        # Create JWT token
        token = create_jwt_token(user.user_id)
        
        return {
            "message": "Login successful",
            "user_id": user.user_id,
            "token": token
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error during login: {str(e)}")

@app.get("/users/me", response_model=UserResponse)
async def get_current_user_profile(user_id: str = Depends(get_current_user)):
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

@app.put("/users/me", response_model=UserResponse)
async def update_user_profile(
    request: UserUpdateRequest,
    user_id: str = Depends(get_current_user)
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

@app.delete("/users/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_account(user_id: str = Depends(get_current_user)):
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

@app.post("/users/me/events", response_model=UserEventResponse, status_code=status.HTTP_201_CREATED)
async def create_user_event(
    request: UserEventCreateRequest,
    user_id: str = Depends(get_current_user)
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

@app.get("/users/me/events", response_model=List[UserEventResponse])
async def get_user_events(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    user_id: str = Depends(get_current_user)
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

@app.get("/users/me/events/{event_id}", response_model=UserEventResponse)
async def get_user_event(
    event_id: str,
    user_id: str = Depends(get_current_user)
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

@app.put("/users/me/events/{event_id}", response_model=UserEventResponse)
async def update_user_event(
    event_id: str,
    request: UserEventUpdateRequest,
    user_id: str = Depends(get_current_user)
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

@app.delete("/users/me/events/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_event(
    event_id: str,
    user_id: str = Depends(get_current_user)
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

@app.post("/users/me/conflicts", response_model=List[EventConflictResponse])
async def detect_conflicts(
    request: ConflictDetectionRequest,
    user_id: str = Depends(get_current_user)
):
    """Detect conflicts between user events and fetched events"""
    try:
        # Convert date to datetime
        conflict_date = None
        if request.date:
            conflict_date = datetime.combine(request.date, datetime.min.time())
        
        # Detect conflicts
        conflicts = user_db.detect_conflicts(user_id, conflict_date)
        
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

@app.get("/events/fetched", response_model=List[Dict[str, Any]])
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002) 