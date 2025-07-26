#!/usr/bin/env python3
"""
Enhanced Conflict Detection System
Handles system-wide conflict detection for all users
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

from user_models import UserDatabase, UserProfile, UserEvent, FetchedEvent, EventConflict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SystemConflictType(Enum):
    """Types of system-wide conflicts"""
    MULTI_USER_TIME_CONFLICT = "multi_user_time_conflict"
    LOCATION_CAPACITY_CONFLICT = "location_capacity_conflict"
    TRAFFIC_IMPACT_CONFLICT = "traffic_impact_conflict"
    RESOURCE_CONFLICT = "resource_conflict"

@dataclass
class SystemConflict:
    """System-wide conflict affecting multiple users"""
    conflict_id: str
    conflict_type: SystemConflictType
    affected_users: List[str]  # List of user IDs
    affected_events: List[Dict[str, Any]]  # List of event details
    city_events: List[Dict[str, Any]]  # List of city events involved
    severity: str
    description: str
    impact_analysis: Dict[str, Any]
    suggested_resolutions: List[str]
    detected_at: datetime = None
    
    def __post_init__(self):
        if self.detected_at is None:
            self.detected_at = datetime.now()

class EnhancedConflictDetector:
    """Enhanced conflict detection for system-wide analysis"""
    
    def __init__(self, user_db: UserDatabase):
        self.user_db = user_db
    
    async def detect_system_conflicts(self, date: datetime = None) -> List[SystemConflict]:
        """Detect system-wide conflicts affecting multiple users"""
        if date is None:
            date = datetime.now()
        
        logger.info(f"Starting system-wide conflict detection for {date.date()}")
        
        # Get all users and their events for the date
        all_users = self._get_all_users()
        user_events = self._get_user_events_for_date(all_users, date)
        city_events = self._get_city_events_for_date(date)
        
        conflicts = []
        
        # 1. Multi-user time conflicts
        time_conflicts = self._detect_multi_user_time_conflicts(user_events, city_events)
        conflicts.extend(time_conflicts)
        
        # 2. Location capacity conflicts
        location_conflicts = self._detect_location_capacity_conflicts(user_events, city_events)
        conflicts.extend(location_conflicts)
        
        # 3. Traffic impact conflicts
        traffic_conflicts = self._detect_traffic_impact_conflicts(user_events, city_events)
        conflicts.extend(traffic_conflicts)
        
        # 4. Resource conflicts
        resource_conflicts = self._detect_resource_conflicts(user_events, city_events)
        conflicts.extend(resource_conflicts)
        
        logger.info(f"Detected {len(conflicts)} system-wide conflicts")
        return conflicts
    
    def _get_all_users(self) -> List[UserProfile]:
        """Get all users from the database"""
        # This would need to be implemented in UserDatabase
        # For now, we'll simulate getting all users
        return []
    
    def _get_user_events_for_date(self, users: List[UserProfile], date: datetime) -> Dict[str, List[UserEvent]]:
        """Get all user events for a specific date"""
        user_events = {}
        start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        for user in users:
            events = self.user_db.get_user_events(user.user_id, start_date, end_date)
            if events:
                user_events[user.user_id] = events
        
        return user_events
    
    def _get_city_events_for_date(self, date: datetime) -> List[FetchedEvent]:
        """Get all city events for a specific date"""
        start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        return self.user_db.get_fetched_events(start_date=start_date, end_date=end_date)
    
    def _detect_multi_user_time_conflicts(self, user_events: Dict[str, List[UserEvent]], 
                                        city_events: List[FetchedEvent]) -> List[SystemConflict]:
        """Detect conflicts where multiple users have events conflicting with city events"""
        conflicts = []
        
        for city_event in city_events:
            if not city_event.start_time or not city_event.end_time:
                continue
            
            affected_users = []
            affected_events = []
            
            for user_id, events in user_events.items():
                for user_event in events:
                    if (user_event.start_time and user_event.end_time and
                        self._events_overlap(user_event, city_event)):
                        affected_users.append(user_id)
                        affected_events.append({
                            'user_id': user_id,
                            'event_id': user_event.event_id,
                            'title': user_event.title,
                            'start_time': user_event.start_time,
                            'end_time': user_event.end_time
                        })
            
            if len(affected_users) > 1:  # Multiple users affected
                conflict = SystemConflict(
                    conflict_id=f"time_conflict_{city_event.event_id}",
                    conflict_type=SystemConflictType.MULTI_USER_TIME_CONFLICT,
                    affected_users=affected_users,
                    affected_events=affected_events,
                    city_events=[city_event.to_dict()],
                    severity=self._calculate_time_conflict_severity(len(affected_users)),
                    description=f"Time conflict: {len(affected_users)} users have events overlapping with '{city_event.title}'",
                    impact_analysis={
                        'affected_user_count': len(affected_users),
                        'overlap_duration': self._calculate_overlap_duration(user_events, city_event),
                        'city_event_impact': 'high' if len(affected_users) > 5 else 'medium'
                    },
                    suggested_resolutions=[
                        "Consider rescheduling user events to avoid conflicts",
                        "Check if city event can be attended by multiple users together",
                        "Provide alternative timing suggestions to affected users"
                    ]
                )
                conflicts.append(conflict)
        
        return conflicts
    
    def _detect_location_capacity_conflicts(self, user_events: Dict[str, List[UserEvent]], 
                                          city_events: List[FetchedEvent]) -> List[SystemConflict]:
        """Detect conflicts where multiple users are going to the same location as city events"""
        conflicts = []
        
        # Group city events by location
        location_events = {}
        for city_event in city_events:
            if city_event.location:
                location_key = f"{city_event.location.latitude:.3f},{city_event.location.longitude:.3f}"
                if location_key not in location_events:
                    location_events[location_key] = []
                location_events[location_key].append(city_event)
        
        # Check each location for conflicts
        for location_key, city_events_at_location in location_events.items():
            affected_users = []
            affected_events = []
            
            for user_id, events in user_events.items():
                for user_event in events:
                    if (user_event.destination_location and
                        self._locations_nearby(user_event.destination_location, city_events_at_location[0].location)):
                        affected_users.append(user_id)
                        affected_events.append({
                            'user_id': user_id,
                            'event_id': user_event.event_id,
                            'title': user_event.title,
                            'location': user_event.destination_location.name
                        })
            
            if len(affected_users) > 1:
                conflict = SystemConflict(
                    conflict_id=f"location_conflict_{location_key}",
                    conflict_type=SystemConflictType.LOCATION_CAPACITY_CONFLICT,
                    affected_users=affected_users,
                    affected_events=affected_events,
                    city_events=[event.to_dict() for event in city_events_at_location],
                    severity=self._calculate_location_conflict_severity(len(affected_users)),
                    description=f"Location conflict: {len(affected_users)} users heading to same area as city events",
                    impact_analysis={
                        'affected_user_count': len(affected_users),
                        'location_name': city_events_at_location[0].location.name,
                        'capacity_impact': 'high' if len(affected_users) > 10 else 'medium'
                    },
                    suggested_resolutions=[
                        "Check venue capacity for city events",
                        "Suggest alternative locations for user events",
                        "Coordinate timing to avoid overcrowding"
                    ]
                )
                conflicts.append(conflict)
        
        return conflicts
    
    def _detect_traffic_impact_conflicts(self, user_events: Dict[str, List[UserEvent]], 
                                       city_events: List[FetchedEvent]) -> List[SystemConflict]:
        """Detect conflicts where city events will impact traffic for multiple users"""
        conflicts = []
        
        # Find major city events (high impact)
        major_events = [event for event in city_events 
                       if event.category in ['events', 'traffic'] and event.location]
        
        for city_event in major_events:
            affected_users = []
            affected_events = []
            
            for user_id, events in user_events.items():
                for user_event in events:
                    if (user_event.event_type.value == 'travel' and
                        user_event.source_location and user_event.destination_location and
                        self._event_affects_route(city_event, user_event)):
                        affected_users.append(user_id)
                        affected_events.append({
                            'user_id': user_id,
                            'event_id': user_event.event_id,
                            'title': user_event.title,
                            'route': f"{user_event.source_location.name} → {user_event.destination_location.name}"
                        })
            
            if len(affected_users) > 1:
                conflict = SystemConflict(
                    conflict_id=f"traffic_conflict_{city_event.event_id}",
                    conflict_type=SystemConflictType.TRAFFIC_IMPACT_CONFLICT,
                    affected_users=affected_users,
                    affected_events=affected_events,
                    city_events=[city_event.to_dict()],
                    severity=self._calculate_traffic_conflict_severity(len(affected_users)),
                    description=f"Traffic impact: {len(affected_users)} users' travel routes affected by '{city_event.title}'",
                    impact_analysis={
                        'affected_user_count': len(affected_users),
                        'traffic_impact_level': 'high' if len(affected_users) > 5 else 'medium',
                        'event_location': city_event.location.name
                    },
                    suggested_resolutions=[
                        "Suggest alternative routes to affected users",
                        "Recommend earlier departure times",
                        "Consider public transportation options"
                    ]
                )
                conflicts.append(conflict)
        
        return conflicts
    
    def _detect_resource_conflicts(self, user_events: Dict[str, List[UserEvent]], 
                                 city_events: List[FetchedEvent]) -> List[SystemConflict]:
        """Detect conflicts where city events compete for resources with user events"""
        conflicts = []
        
        # Analyze resource competition (parking, restaurants, etc.)
        resource_events = [event for event in city_events 
                          if event.category in ['events', 'business']]
        
        for city_event in resource_events:
            affected_users = []
            affected_events = []
            
            for user_id, events in user_events.items():
                for user_event in events:
                    if (user_event.destination_location and
                        self._events_compete_for_resources(city_event, user_event)):
                        affected_users.append(user_id)
                        affected_events.append({
                            'user_id': user_id,
                            'event_id': user_event.event_id,
                            'title': user_event.title,
                            'resource_type': self._identify_resource_type(city_event, user_event)
                        })
            
            if len(affected_users) > 1:
                conflict = SystemConflict(
                    conflict_id=f"resource_conflict_{city_event.event_id}",
                    conflict_type=SystemConflictType.RESOURCE_CONFLICT,
                    affected_users=affected_users,
                    affected_events=affected_events,
                    city_events=[city_event.to_dict()],
                    severity=self._calculate_resource_conflict_severity(len(affected_users)),
                    description=f"Resource conflict: {len(affected_users)} users competing for resources with '{city_event.title}'",
                    impact_analysis={
                        'affected_user_count': len(affected_users),
                        'resource_type': self._identify_resource_type(city_event, user_events[affected_users[0]][0]),
                        'competition_level': 'high' if len(affected_users) > 3 else 'medium'
                    },
                    suggested_resolutions=[
                        "Suggest alternative venues or timing",
                        "Recommend advance bookings",
                        "Coordinate resource sharing between users"
                    ]
                )
                conflicts.append(conflict)
        
        return conflicts
    
    # Helper methods
    def _events_overlap(self, user_event: UserEvent, city_event: FetchedEvent) -> bool:
        """Check if two events overlap in time"""
        return (user_event.start_time < city_event.end_time and 
                user_event.end_time > city_event.start_time)
    
    def _locations_nearby(self, user_location, city_location, max_distance: float = 5.0) -> bool:
        """Check if two locations are nearby"""
        distance = self.user_db._calculate_distance(
            user_location.latitude, user_location.longitude,
            city_location.latitude, city_location.longitude
        )
        return distance < max_distance
    
    def _event_affects_route(self, city_event: FetchedEvent, user_event: UserEvent) -> bool:
        """Check if city event affects user's travel route"""
        return self.user_db._check_route_conflict(
            user_event.source_location, user_event.destination_location, city_event.location
        )
    
    def _events_compete_for_resources(self, city_event: FetchedEvent, user_event: UserEvent) -> bool:
        """Check if events compete for the same resources"""
        # Simple check: same location and similar timing
        if not (city_event.location and user_event.destination_location):
            return False
        
        distance = self.user_db._calculate_distance(
            user_event.destination_location.latitude, user_event.destination_location.longitude,
            city_event.location.latitude, city_event.location.longitude
        )
        
        time_overlap = False
        if (city_event.start_time and city_event.end_time and
            user_event.start_time and user_event.end_time):
            time_overlap = self._events_overlap(user_event, city_event)
        
        return distance < 2.0 and time_overlap
    
    def _identify_resource_type(self, city_event: FetchedEvent, user_event: UserEvent) -> str:
        """Identify the type of resource being competed for"""
        if city_event.category == 'events':
            return 'venue_capacity'
        elif city_event.category == 'business':
            return 'business_services'
        else:
            return 'general_resources'
    
    def _calculate_time_conflict_severity(self, affected_users: int) -> str:
        """Calculate severity based on number of affected users"""
        if affected_users > 10:
            return 'critical'
        elif affected_users > 5:
            return 'high'
        elif affected_users > 2:
            return 'medium'
        else:
            return 'low'
    
    def _calculate_location_conflict_severity(self, affected_users: int) -> str:
        """Calculate location conflict severity"""
        if affected_users > 15:
            return 'critical'
        elif affected_users > 8:
            return 'high'
        elif affected_users > 3:
            return 'medium'
        else:
            return 'low'
    
    def _calculate_traffic_conflict_severity(self, affected_users: int) -> str:
        """Calculate traffic conflict severity"""
        if affected_users > 8:
            return 'critical'
        elif affected_users > 4:
            return 'high'
        elif affected_users > 2:
            return 'medium'
        else:
            return 'low'
    
    def _calculate_resource_conflict_severity(self, affected_users: int) -> str:
        """Calculate resource conflict severity"""
        if affected_users > 6:
            return 'critical'
        elif affected_users > 3:
            return 'high'
        elif affected_users > 1:
            return 'medium'
        else:
            return 'low'
    
    def _calculate_overlap_duration(self, user_events: Dict[str, List[UserEvent]], 
                                  city_event: FetchedEvent) -> float:
        """Calculate total overlap duration in minutes"""
        total_overlap = 0
        for events in user_events.values():
            for user_event in events:
                if self._events_overlap(user_event, city_event):
                    overlap = min(user_event.end_time, city_event.end_time) - max(user_event.start_time, city_event.start_time)
                    total_overlap += overlap.total_seconds() / 60
        return total_overlap

# Usage example
async def main():
    """Example usage of enhanced conflict detection"""
    user_db = UserDatabase()
    detector = EnhancedConflictDetector(user_db)
    
    # Detect system-wide conflicts for tomorrow
    tomorrow = datetime.now() + timedelta(days=1)
    conflicts = await detector.detect_system_conflicts(tomorrow)
    
    print(f"Detected {len(conflicts)} system-wide conflicts:")
    for conflict in conflicts:
        print(f"\nConflict: {conflict.conflict_type.value}")
        print(f"Affected Users: {len(conflict.affected_users)}")
        print(f"Severity: {conflict.severity}")
        print(f"Description: {conflict.description}")
        print(f"Suggested Resolutions: {conflict.suggested_resolutions}")

if __name__ == "__main__":
    asyncio.run(main()) 