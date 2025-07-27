"""
User Management System for City AI Agent
Handles user profiles, events, and conflict detection with fetched events
"""

from datetime import datetime, time
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, asdict
import sqlite3
import json
import hashlib
import uuid
from enum import Enum

class EventType(Enum):
    """Types of events"""
    WORK = "work"
    PERSONAL = "personal"
    MEETING = "meeting"
    TRAVEL = "travel"
    LEISURE = "leisure"
    OTHER = "other"

class ConflictSeverity(Enum):
    """Severity levels for event conflicts"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class Location:
    """Location as string (for Firebase Auth compatibility)"""
    name: str
    address: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class UserEvent:
    """User's personal event"""
    event_id: str
    title: str
    description: str
    event_type: EventType
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    source_location: Optional[Location] = None
    destination_location: Optional[Location] = None
    is_recurring: bool = False
    recurrence_pattern: Optional[str] = None  # "daily", "weekly", "monthly"
    created_at: datetime = None
    updated_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['event_type'] = self.event_type.value
        data['source_location'] = self.source_location.to_dict() if self.source_location else None
        data['destination_location'] = self.destination_location.to_dict() if self.destination_location else None
        return data

@dataclass
class FetchedEvent:
    """Event fetched from external sources"""
    event_id: str
    title: str
    description: str
    source: str  # "allevents", "google_news", etc.
    category: str
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    location: Optional[Location] = None
    url: Optional[str] = None
    fetched_at: datetime = None
    
    def __post_init__(self):
        if self.fetched_at is None:
            self.fetched_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['location'] = self.location.to_dict() if self.location else None
        return data

@dataclass
class EventConflict:
    """Conflict between user event and fetched event"""
    conflict_id: str
    user_event: UserEvent
    fetched_event: FetchedEvent
    conflict_type: str  # "time_overlap", "location_conflict", "route_conflict"
    severity: ConflictSeverity
    description: str
    suggested_resolution: Optional[str] = None
    detected_at: datetime = None
    
    def __post_init__(self):
        if self.detected_at is None:
            self.detected_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['user_event'] = self.user_event.to_dict()
        data['fetched_event'] = self.fetched_event.to_dict()
        data['severity'] = self.severity.value
        return data

@dataclass
class UserProfile:
    """User profile with preferences and events (No authentication)"""
    user_id: str
    username: str
    email: str
    interests: List[str]  # ["music", "bangalore_news", "health", "traffic", "business"]
    home_location: Optional[Location] = None
    work_location: Optional[Location] = None
    events: List[UserEvent] = None
    created_at: datetime = None
    updated_at: datetime = None
    
    def __post_init__(self):
        if self.events is None:
            self.events = []
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['home_location'] = self.home_location.to_dict() if self.home_location else None
        data['work_location'] = self.work_location.to_dict() if self.work_location else None
        data['events'] = [event.to_dict() for event in self.events]
        return data

class UserDatabase:
    """Database manager for user data"""
    
    def __init__(self, db_path: str = "user_management.db"):
        self.db_path = db_path
        self.init_database()
    
    def _get_connection(self):
        """Get database connection"""
        import sqlite3
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize database tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    interests TEXT,  -- JSON array
                    home_location TEXT,  -- JSON object
                    work_location TEXT,  -- JSON object
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            
            # User events table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_events (
                    event_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    event_type TEXT NOT NULL,
                    start_time TEXT,
                    end_time TEXT,
                    source_location TEXT,  -- JSON object
                    destination_location TEXT,  -- JSON object
                    is_recurring BOOLEAN DEFAULT FALSE,
                    recurrence_pattern TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
                )
            """)
            
            # Fetched events table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS fetched_events (
                    event_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT,
                    source TEXT NOT NULL,
                    start_time TEXT,
                    end_time TEXT,
                    location TEXT,  -- JSON object
                    category TEXT NOT NULL,
                    url TEXT,
                    fetched_at TEXT NOT NULL
                )
            """)
            
            # Event conflicts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS event_conflicts (
                    conflict_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    user_event_id TEXT NOT NULL,
                    fetched_event_id TEXT NOT NULL,
                    conflict_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    description TEXT NOT NULL,
                    suggested_resolution TEXT,
                    detected_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
                    FOREIGN KEY (user_event_id) REFERENCES user_events (event_id) ON DELETE CASCADE,
                    FOREIGN KEY (fetched_event_id) REFERENCES fetched_events (event_id) ON DELETE CASCADE
                )
            """)
            
            conn.commit()
    
    def create_user(self, username: str, email: str, interests: List[str] = None, user_id: str = None) -> str:
        """Create a new user without authentication"""
        # Use provided user_id (Firebase UID) or generate new UUID
        if user_id is None:
            user_id = str(uuid.uuid4())
        
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (user_id, username, email, interests, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                user_id, username, email, 
                json.dumps(interests or []), 
                datetime.now().isoformat(), 
                datetime.now().isoformat()
            ))
            conn.commit()
        
        return user_id
    
    def get_user(self, user_id: str = None, email: str = None, username: str = None) -> Optional[UserProfile]:
        """Get user by ID, email, or username"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            if user_id:
                cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            elif email:
                cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            elif username:
                cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            else:
                return None
            
            row = cursor.fetchone()
            if not row:
                return None
            
            # Get user events
            cursor.execute("SELECT * FROM user_events WHERE user_id = ?", (row[0],))
            event_rows = cursor.fetchall()
            events = []
            for event_row in event_rows:
                events.append(self._row_to_user_event(event_row))
            
            return UserProfile(
                user_id=row[0],
                username=row[1],
                email=row[2],
                interests=json.loads(row[3]) if row[3] else [],
                home_location=self._json_to_location(row[4]) if row[4] else None,
                work_location=self._json_to_location(row[5]) if row[5] else None,
                events=events,
                created_at=datetime.fromisoformat(row[6]),
                updated_at=datetime.fromisoformat(row[7])
            )
    
    def get_all_users(self) -> List[UserProfile]:
        """Get all users from the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users")
            rows = cursor.fetchall()
            
            users = []
            for row in rows:
                # Get user events
                cursor.execute("SELECT * FROM user_events WHERE user_id = ?", (row[0],))
                event_rows = cursor.fetchall()
                events = []
                for event_row in event_rows:
                    events.append(self._row_to_user_event(event_row))
                
                user = UserProfile(
                    user_id=row[0],
                    username=row[1],
                    email=row[2],
                    interests=json.loads(row[3]) if row[3] else [],
                    home_location=self._json_to_location(row[4]) if row[4] else None,
                    work_location=self._json_to_location(row[5]) if row[5] else None,
                    events=events,
                    created_at=datetime.fromisoformat(row[6]),
                    updated_at=datetime.fromisoformat(row[7])
                )
                users.append(user)
            
            return users
    
    def update_user(self, user_id: str, **kwargs) -> bool:
        """Update user profile"""
        allowed_fields = ['username', 'email', 'interests', 'home_location', 'work_location']
        update_fields = []
        values = []
        
        for field, value in kwargs.items():
            if field in allowed_fields:
                update_fields.append(f"{field} = ?")
                if field in ['interests']:
                    values.append(json.dumps(value))
                elif field in ['home_location', 'work_location']:
                    values.append(json.dumps(value.to_dict()) if value else None)
                else:
                    values.append(value)
        
        if not update_fields:
            return False
        
        update_fields.append("updated_at = ?")
        values.append(datetime.now().isoformat())
        values.append(user_id)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                UPDATE users SET {', '.join(update_fields)} WHERE user_id = ?
            """, values)
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_user(self, user_id: str) -> bool:
        """Delete user and all associated data"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def create_user_event(self, user_id: str, event: UserEvent) -> bool:
        """Create a new user event"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO user_events (
                    event_id, user_id, title, description, event_type, start_time, end_time,
                    source_location, destination_location, is_recurring, recurrence_pattern,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                event.event_id, user_id, event.title, event.description, event.event_type.value,
                event.start_time.isoformat() if event.start_time else None,
                event.end_time.isoformat() if event.end_time else None,
                json.dumps(event.source_location.to_dict()) if event.source_location else None,
                json.dumps(event.destination_location.to_dict()) if event.destination_location else None,
                event.is_recurring, event.recurrence_pattern,
                event.created_at.isoformat(), event.updated_at.isoformat()
            ))
            conn.commit()
            return True
    
    def get_user_events(self, user_id: str, start_date: datetime = None, end_date: datetime = None) -> List[UserEvent]:
        """Get user events within date range"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            query = "SELECT * FROM user_events WHERE user_id = ?"
            params = [user_id]
            
            if start_date and end_date:
                query += " AND ((start_time >= ? AND start_time <= ?) OR (end_time >= ? AND end_time <= ?))"
                params.extend([start_date.isoformat(), end_date.isoformat(), start_date.isoformat(), end_date.isoformat()])
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [self._row_to_user_event(row) for row in rows]
    
    def update_user_event(self, event_id: str, **kwargs) -> bool:
        """Update user event"""
        allowed_fields = ['title', 'description', 'event_type', 'start_time', 'end_time', 
                         'source_location', 'destination_location', 'is_recurring', 'recurrence_pattern']
        update_fields = []
        values = []
        
        for field, value in kwargs.items():
            if field in allowed_fields:
                update_fields.append(f"{field} = ?")
                if field in ['start_time', 'end_time']:
                    values.append(value.isoformat() if value else None)
                elif field in ['source_location', 'destination_location']:
                    values.append(json.dumps(value.to_dict()) if value else None)
                elif field == 'event_type':
                    values.append(value.value if hasattr(value, 'value') else value)
                else:
                    values.append(value)
        
        if not update_fields:
            return False
        
        update_fields.append("updated_at = ?")
        values.append(datetime.now().isoformat())
        values.append(event_id)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                UPDATE user_events SET {', '.join(update_fields)} WHERE event_id = ?
            """, values)
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_user_event(self, event_id: str) -> bool:
        """Delete user event"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM user_events WHERE event_id = ?", (event_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def store_fetched_event(self, event: FetchedEvent) -> bool:
        """Store fetched event from external sources"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO fetched_events (
                    event_id, title, description, source, start_time, end_time,
                    location, category, url, fetched_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                event.event_id, event.title, event.description, event.source,
                event.start_time.isoformat() if event.start_time else None,
                event.end_time.isoformat() if event.end_time else None,
                json.dumps(event.location.to_dict()) if event.location else None,
                event.category, event.url, event.fetched_at.isoformat()
            ))
            conn.commit()
            return True
    
    def get_fetched_events(self, category: str = None, start_date: datetime = None, end_date: datetime = None) -> List[FetchedEvent]:
        """Get fetched events with filters"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            query = "SELECT * FROM fetched_events WHERE 1=1"
            params = []
            
            if category:
                query += " AND category = ?"
                params.append(category)
            
            if start_date and end_date:
                query += " AND ((start_time >= ? AND start_time <= ?) OR (end_time >= ? AND end_time <= ?))"
                params.extend([start_date.isoformat(), end_date.isoformat(), start_date.isoformat(), end_date.isoformat()])
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [self._row_to_fetched_event(row) for row in rows]
    
    def detect_conflicts(self, user_id: str, date: datetime = None) -> List[EventConflict]:
        """Detect conflicts between user events and fetched events"""
        if date is None:
            date = datetime.now()
        
        start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        user_events = self.get_user_events(user_id, start_date, end_date)
        fetched_events = self.get_fetched_events(start_date=start_date, end_date=end_date)
        
        conflicts = []
        
        for user_event in user_events:
            for fetched_event in fetched_events:
                conflict = self._analyze_conflict(user_event, fetched_event)
                if conflict:
                    conflicts.append(conflict)
        
        return conflicts
    
    def _analyze_conflict(self, user_event: UserEvent, fetched_event: FetchedEvent) -> Optional[EventConflict]:
        """Analyze potential conflict between two events"""
        conflict_id = str(uuid.uuid4())
        conflict_type = None
        severity = ConflictSeverity.LOW
        description = ""
        suggested_resolution = None
        
        # Time overlap conflict
        if (user_event.start_time and user_event.end_time and 
            fetched_event.start_time and fetched_event.end_time):
            
            if (user_event.start_time < fetched_event.end_time and 
                user_event.end_time > fetched_event.start_time):
                
                conflict_type = "time_overlap"
                overlap_duration = min(user_event.end_time, fetched_event.end_time) - max(user_event.start_time, fetched_event.start_time)
                
                if overlap_duration.total_seconds() > 3600:  # More than 1 hour
                    severity = ConflictSeverity.HIGH
                elif overlap_duration.total_seconds() > 1800:  # More than 30 minutes
                    severity = ConflictSeverity.MEDIUM
                
                description = f"Time overlap of {overlap_duration.total_seconds() / 60:.0f} minutes between '{user_event.title}' and '{fetched_event.title}'"
                suggested_resolution = "Consider rescheduling one of the events or checking if they can be combined"
        
        # Location conflict
        elif (user_event.destination_location and fetched_event.location):
            distance = self._calculate_distance(
                user_event.destination_location.latitude, user_event.destination_location.longitude,
                fetched_event.location.latitude, fetched_event.location.longitude
            )
            
            if distance < 5:  # Within 5 km
                conflict_type = "location_conflict"
                if distance < 1:  # Within 1 km
                    severity = ConflictSeverity.HIGH
                elif distance < 3:  # Within 3 km
                    severity = ConflictSeverity.MEDIUM
                
                description = f"Location conflict: '{user_event.title}' and '{fetched_event.title}' are {distance:.1f} km apart"
                suggested_resolution = "Check if both events can be attended or if one needs to be rescheduled"
        
        # Route conflict (if user is traveling)
        elif (user_event.event_type == EventType.TRAVEL and 
              user_event.source_location and user_event.destination_location and 
              fetched_event.location):
            
            # Check if fetched event is on the route
            route_conflict = self._check_route_conflict(
                user_event.source_location, user_event.destination_location, fetched_event.location
            )
            
            if route_conflict:
                conflict_type = "route_conflict"
                severity = ConflictSeverity.MEDIUM
                description = f"Route conflict: '{fetched_event.title}' may affect travel to '{user_event.title}'"
                suggested_resolution = "Consider alternative routes or timing to avoid traffic/events"
        
        if conflict_type:
            return EventConflict(
                conflict_id=conflict_id,
                user_event=user_event,
                fetched_event=fetched_event,
                conflict_type=conflict_type,
                severity=severity,
                description=description,
                suggested_resolution=suggested_resolution
            )
        
        return None
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two coordinates in kilometers"""
        import math
        
        R = 6371  # Earth's radius in kilometers
        
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c
    
    def _check_route_conflict(self, source: Location, destination: Location, event_location: Location) -> bool:
        """Check if event location is on the route between source and destination"""
        # Simple check: if event is roughly between source and destination
        # This is a simplified version - in production, you'd use a routing API
        
        # Calculate if event is within a reasonable distance of the route
        route_distance = self._calculate_distance(
            source.latitude, source.longitude, destination.latitude, destination.longitude
        )
        
        source_to_event = self._calculate_distance(
            source.latitude, source.longitude, event_location.latitude, event_location.longitude
        )
        
        event_to_dest = self._calculate_distance(
            event_location.latitude, event_location.longitude, destination.latitude, destination.longitude
        )
        
        # If event is roughly on the route (triangle inequality)
        return abs(source_to_event + event_to_dest - route_distance) < 2  # Within 2 km of route
    
    def _row_to_user_event(self, row) -> UserEvent:
        """Convert database row to UserEvent object"""
        return UserEvent(
            event_id=row[0],
            title=row[2],
            description=row[3],
            event_type=EventType(row[4]),
            start_time=datetime.fromisoformat(row[5]) if row[5] else None,
            end_time=datetime.fromisoformat(row[6]) if row[6] else None,
            source_location=self._json_to_location(row[7]) if row[7] else None,
            destination_location=self._json_to_location(row[8]) if row[8] else None,
            is_recurring=bool(row[9]),
            recurrence_pattern=row[10],
            created_at=datetime.fromisoformat(row[11]),
            updated_at=datetime.fromisoformat(row[12])
        )
    
    def _row_to_fetched_event(self, row) -> FetchedEvent:
        """Convert database row to FetchedEvent object"""
        return FetchedEvent(
            event_id=row[0],
            title=row[1],
            description=row[2],
            source=row[3],
            start_time=datetime.fromisoformat(row[4]) if row[4] else None,
            end_time=datetime.fromisoformat(row[5]) if row[5] else None,
            location=self._json_to_location(row[6]) if row[6] else None,
            category=row[7],
            url=row[8],
            fetched_at=datetime.fromisoformat(row[9])
        )
    
    def _json_to_location(self, json_str: str) -> Optional[Location]:
        """Convert JSON string to Location object"""
        if not json_str or not json_str.strip():
            return None
        
        try:
            data = json.loads(json_str)
            return Location(
                name=data.get('name', ''),
                address=data.get('address', '')
            )
        except:
            return None 