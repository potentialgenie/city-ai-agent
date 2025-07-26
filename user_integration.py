"""
Integration between User Management System and Agent-3 Service
Converts fetched articles/events to FetchedEvent objects with location data
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import re
import json
import uuid

from user_models import UserDatabase, FetchedEvent, Location, ConflictSeverity
from working_agent3_service import NewsArticle

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class UserIntegrationService:
    """Service to integrate Agent-3 data with user management system"""
    
    def __init__(self, user_db_path: str = "user_management.db"):
        self.user_db = UserDatabase(user_db_path)
        
        # Bangalore location patterns for extraction
        self.bangalore_locations = {
            "koramangala": {"lat": 12.9352, "lng": 77.6245},
            "indiranagar": {"lat": 12.9789, "lng": 77.6412},
            "whitefield": {"lat": 12.9692, "lng": 77.7499},
            "electronic city": {"lat": 12.8458, "lng": 77.6658},
            "marathahalli": {"lat": 12.9486, "lng": 77.7014},
            "hsr layout": {"lat": 12.9141, "lng": 77.6387},
            "bellandur": {"lat": 12.9352, "lng": 77.6788},
            "sarjapur": {"lat": 12.8667, "lng": 77.6833},
            "bannerghatta": {"lat": 12.8000, "lng": 77.5667},
            "hebbal": {"lat": 13.0500, "lng": 77.6000},
            "yeshwantpur": {"lat": 13.0167, "lng": 77.5500},
            "rajajinagar": {"lat": 12.9833, "lng": 77.5500},
            "malleshwaram": {"lat": 13.0000, "lng": 77.5667},
            "basavanagudi": {"lat": 12.9417, "lng": 77.5678},
            "jayanagar": {"lat": 12.9333, "lng": 77.5833},
            "jp nagar": {"lat": 12.9167, "lng": 77.5833},
            "banashankari": {"lat": 12.9333, "lng": 77.5667},
            "vijayanagar": {"lat": 12.9667, "lng": 77.5500},
            "chamrajpet": {"lat": 12.9667, "lng": 77.5667},
            "sadashivanagar": {"lat": 13.0167, "lng": 77.5833},
            "cunningham road": {"lat": 13.0167, "lng": 77.6000},
            "richmond town": {"lat": 12.9667, "lng": 77.6000},
            "lavelle road": {"lat": 12.9667, "lng": 77.6167},
            "mg road": {"lat": 12.9667, "lng": 77.6167},
            "brigade road": {"lat": 12.9667, "lng": 77.6167},
            "commercial street": {"lat": 12.9833, "lng": 77.6167},
            "fraser town": {"lat": 12.9833, "lng": 77.6333},
            "cooke town": {"lat": 12.9833, "lng": 77.6333},
            "domlur": {"lat": 12.9667, "lng": 77.6333},
            "old airport road": {"lat": 12.9667, "lng": 77.6500},
            "hal airport": {"lat": 12.9500, "lng": 77.6667},
            "yelahanka": {"lat": 13.1000, "lng": 77.6000},
            "peenya": {"lat": 13.0167, "lng": 77.5167},
            "peenya industrial area": {"lat": 13.0167, "lng": 77.5167},
            "rajajinagar industrial area": {"lat": 12.9833, "lng": 77.5500},
            "bangalore": {"lat": 12.9716, "lng": 77.5946},  # City center
        }
    
    def extract_location_from_text(self, text: str) -> Optional[Location]:
        """Extract location information from text"""
        if not text:
            return None
        
        text_lower = text.lower()
        
        # Look for known Bangalore locations
        for location_name, coords in self.bangalore_locations.items():
            if location_name in text_lower:
                return Location(
                    name=location_name.title(),
                    latitude=coords["lat"],
                    longitude=coords["lng"],
                    address=f"{location_name.title()}, Bangalore, Karnataka, India"
                )
        
        # Look for address patterns
        address_patterns = [
            r'(\d+)\s+([A-Za-z\s]+),\s*([A-Za-z\s]+),\s*Bangalore',
            r'([A-Za-z\s]+),\s*([A-Za-z\s]+),\s*Bangalore',
            r'([A-Za-z\s]+),\s*Bangalore'
        ]
        
        for pattern in address_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                address = match.group(0)
                # Use approximate coordinates for Bangalore
                return Location(
                    name="Bangalore",
                    latitude=12.9716,
                    longitude=77.5946,
                    address=address
                )
        
        return None
    
    def extract_datetime_from_text(self, text: str) -> Optional[datetime]:
        """Extract datetime information from text"""
        if not text:
            return None
        
        # Common date/time patterns
        patterns = [
            # "July 26, 2025 at 2:30 PM"
            r'(\w+)\s+(\d+),\s*(\d{4})\s+at\s+(\d+):(\d+)\s*(AM|PM)',
            # "26 July 2025 14:30"
            r'(\d+)\s+(\w+)\s+(\d{4})\s+(\d+):(\d+)',
            # "2025-07-26 14:30"
            r'(\d{4})-(\d{1,2})-(\d{1,2})\s+(\d{1,2}):(\d{1,2})',
            # "Today at 2:30 PM"
            r'today\s+at\s+(\d+):(\d+)\s*(AM|PM)',
            # "Tomorrow at 2:30 PM"
            r'tomorrow\s+at\s+(\d+):(\d+)\s*(AM|PM)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    if "today" in pattern.lower():
                        # Today
                        hour = int(match.group(1))
                        minute = int(match.group(2))
                        ampm = match.group(3).upper()
                        if ampm == "PM" and hour != 12:
                            hour += 12
                        elif ampm == "AM" and hour == 12:
                            hour = 0
                        return datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0)
                    
                    elif "tomorrow" in pattern.lower():
                        # Tomorrow
                        hour = int(match.group(1))
                        minute = int(match.group(2))
                        ampm = match.group(3).upper()
                        if ampm == "PM" and hour != 12:
                            hour += 12
                        elif ampm == "AM" and hour == 12:
                            hour = 0
                        tomorrow = datetime.now() + timedelta(days=1)
                        return tomorrow.replace(hour=hour, minute=minute, second=0, microsecond=0)
                    
                    else:
                        # Standard date formats
                        if len(match.groups()) == 6:  # "July 26, 2025 at 2:30 PM"
                            month_name = match.group(1)
                            day = int(match.group(2))
                            year = int(match.group(3))
                            hour = int(match.group(4))
                            minute = int(match.group(5))
                            ampm = match.group(6).upper()
                            
                            if ampm == "PM" and hour != 12:
                                hour += 12
                            elif ampm == "AM" and hour == 12:
                                hour = 0
                            
                            month_map = {
                                "january": 1, "february": 2, "march": 3, "april": 4,
                                "may": 5, "june": 6, "july": 7, "august": 8,
                                "september": 9, "october": 10, "november": 11, "december": 12
                            }
                            month = month_map.get(month_name.lower(), 1)
                            
                            return datetime(year, month, day, hour, minute)
                        
                        elif len(match.groups()) == 5:  # "26 July 2025 14:30"
                            day = int(match.group(1))
                            month_name = match.group(2)
                            year = int(match.group(3))
                            hour = int(match.group(4))
                            minute = int(match.group(5))
                            
                            month_map = {
                                "january": 1, "february": 2, "march": 3, "april": 4,
                                "may": 5, "june": 6, "july": 7, "august": 8,
                                "september": 9, "october": 10, "november": 11, "december": 12
                            }
                            month = month_map.get(month_name.lower(), 1)
                            
                            return datetime(year, month, day, hour, minute)
                        
                        elif len(match.groups()) == 5:  # "2025-07-26 14:30"
                            year = int(match.group(1))
                            month = int(match.group(2))
                            day = int(match.group(3))
                            hour = int(match.group(4))
                            minute = int(match.group(5))
                            
                            return datetime(year, month, day, hour, minute)
                
                except (ValueError, IndexError):
                    continue
        
        return None
    
    def convert_article_to_fetched_event(self, article: NewsArticle) -> Optional[FetchedEvent]:
        """Convert NewsArticle to FetchedEvent with location and time data"""
        try:
            # Extract location from title and content
            location = None
            if article.ai_analysis and 'bangalore_locations' in article.ai_analysis:
                # Use AI-detected locations
                locations = article.ai_analysis['bangalore_locations']
                if locations:
                    location_name = locations[0].lower()
                    if location_name in self.bangalore_locations:
                        coords = self.bangalore_locations[location_name]
                        location = Location(
                            name=location_name.title(),
                            latitude=coords["lat"],
                            longitude=coords["lng"],
                            address=f"{location_name.title()}, Bangalore, Karnataka, India"
                        )
            
            if not location:
                # Fallback: extract from text
                location = self.extract_location_from_text(article.title + " " + article.content)
            
            # Extract time information
            start_time = None
            end_time = None
            
            # Check if it's a future event
            if article.ai_analysis and article.ai_analysis.get('future_event', False):
                # Try to extract time from content
                start_time = self.extract_datetime_from_text(article.title + " " + article.content)
                if start_time:
                    # Assume 2-hour duration for events
                    end_time = start_time + timedelta(hours=2)
            
            # Determine category
            category = article.category or "general"
            if article.ai_analysis and 'category' in article.ai_analysis:
                category = article.ai_analysis['category']
            
            # Create FetchedEvent
            fetched_event = FetchedEvent(
                event_id=article.content_hash or str(uuid.uuid4()),
                title=article.title,
                description=article.content[:500] + "..." if len(article.content) > 500 else article.content,
                source=article.source,
                start_time=start_time,
                end_time=end_time,
                location=location,
                category=category,
                url=article.url,
                fetched_at=article.published_at or datetime.now()
            )
            
            return fetched_event
            
        except Exception as e:
            logger.error(f"Error converting article to fetched event: {e}")
            return None
    
    async def process_articles_from_agent3(self, articles: List[NewsArticle]) -> List[FetchedEvent]:
        """Process articles from Agent-3 and convert to FetchedEvents"""
        fetched_events = []
        
        for article in articles:
            try:
                fetched_event = self.convert_article_to_fetched_event(article)
                if fetched_event:
                    # Store in user database
                    success = self.user_db.store_fetched_event(fetched_event)
                    if success:
                        fetched_events.append(fetched_event)
                        logger.info(f"Stored fetched event: {fetched_event.title}")
                    else:
                        logger.warning(f"Failed to store fetched event: {fetched_event.title}")
                else:
                    logger.warning(f"Could not convert article to fetched event: {article.title}")
            
            except Exception as e:
                logger.error(f"Error processing article {article.title}: {e}")
                continue
        
        logger.info(f"Successfully processed {len(fetched_events)} articles as fetched events")
        return fetched_events
    
    def get_events_for_user_interests(self, user_id: str) -> List[FetchedEvent]:
        """Get fetched events matching user's interests"""
        try:
            user = self.user_db.get_user(user_id=user_id)
            if not user:
                return []
            
            # Get events from last 7 days
            end_date = datetime.now()
            start_date = end_date - timedelta(days=7)
            
            all_events = self.user_db.get_fetched_events(start_date=start_date, end_date=end_date)
            
            # Filter by user interests
            matching_events = []
            for event in all_events:
                # Check if event category matches user interests
                if any(interest.lower() in event.category.lower() for interest in user.interests):
                    matching_events.append(event)
                # Check if event location is near user's home/work
                elif user.home_location and event.location:
                    distance = self.user_db._calculate_distance(
                        user.home_location.latitude, user.home_location.longitude,
                        event.location.latitude, event.location.longitude
                    )
                    if distance < 10:  # Within 10 km
                        matching_events.append(event)
                elif user.work_location and event.location:
                    distance = self.user_db._calculate_distance(
                        user.work_location.latitude, user.work_location.longitude,
                        event.location.latitude, event.location.longitude
                    )
                    if distance < 10:  # Within 10 km
                        matching_events.append(event)
            
            return matching_events
            
        except Exception as e:
            logger.error(f"Error getting events for user interests: {e}")
            return []
    
    def get_user_conflicts_summary(self, user_id: str, date: datetime = None) -> Dict[str, Any]:
        """Get summary of conflicts for a user"""
        try:
            conflicts = self.user_db.detect_conflicts(user_id, date)
            
            summary = {
                "total_conflicts": len(conflicts),
                "high_severity": len([c for c in conflicts if c.severity == ConflictSeverity.HIGH]),
                "medium_severity": len([c for c in conflicts if c.severity == ConflictSeverity.MEDIUM]),
                "low_severity": len([c for c in conflicts if c.severity == ConflictSeverity.LOW]),
                "time_overlaps": len([c for c in conflicts if c.conflict_type == "time_overlap"]),
                "location_conflicts": len([c for c in conflicts if c.conflict_type == "location_conflict"]),
                "route_conflicts": len([c for c in conflicts if c.conflict_type == "route_conflict"]),
                "conflicts": [c.to_dict() for c in conflicts]
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error getting user conflicts summary: {e}")
            return {"error": str(e)}

# Integration with Agent-3 service
async def integrate_with_agent3_service():
    """Integrate user management with Agent-3 service"""
    integration_service = UserIntegrationService()
    
    # This function would be called from the Agent-3 service
    # after articles are processed and stored
    
    logger.info("User integration service initialized")
    return integration_service

# Example usage
if __name__ == "__main__":
    async def test_integration():
        integration_service = UserIntegrationService()
        
        # Test with sample article
        sample_article = NewsArticle(
            title="Music Festival in Koramangala on July 28",
            content="A grand music festival will be held in Koramangala on July 28, 2025 at 6:00 PM. The event will feature local bands and international artists.",
            url="https://example.com/music-festival",
            source="AllEvents.in",
            published_at=datetime.now(),
            category="events",
            ai_analysis={
                'bangalore_locations': ['Koramangala'],
                'future_event': True,
                'category': 'events'
            }
        )
        
        # Convert to fetched event
        fetched_event = integration_service.convert_article_to_fetched_event(sample_article)
        if fetched_event:
            print(f"Created fetched event: {fetched_event.title}")
            print(f"Location: {fetched_event.location.name if fetched_event.location else 'None'}")
            print(f"Start time: {fetched_event.start_time}")
            print(f"Category: {fetched_event.category}")
        
        # Test conflict detection
        # (This would require a user with events in the database)
    
    asyncio.run(test_integration()) 