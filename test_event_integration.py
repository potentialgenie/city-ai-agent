#!/usr/bin/env python3
"""
Test script for Event Integration Service
Tests the integration between Agent-3 and User Management System
"""

import asyncio
import logging
from datetime import datetime, timedelta
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import our modules
from user_integration import UserIntegrationService
from working_agent3_service import NewsArticle

async def test_event_integration():
    """Test the event integration service"""
    print("🚀 Testing Event Integration Service")
    print("=" * 50)
    
    # Initialize the integration service
    integration_service = UserIntegrationService()
    
    # Create sample articles from Agent-3 (simulating fetched data)
    sample_articles = [
        NewsArticle(
            title="Music Festival in Koramangala on July 28",
            content="A grand music festival will be held in Koramangala on July 28, 2025 at 6:00 PM. The event will feature local bands and international artists. Location: Koramangala Social, Bangalore.",
            url="https://allevents.in/bangalore/music-festival",
            source="AllEvents.in",
            published_at=datetime.now(),
            category="events",
            ai_analysis={
                'bangalore_locations': ['Koramangala'],
                'future_event': True,
                'category': 'events'
            }
        ),
        NewsArticle(
            title="Tech Conference in Electronic City",
            content="Annual tech conference at Electronic City on July 29, 2025 from 9:00 AM to 5:00 PM. Featuring keynote speakers and networking sessions.",
            url="https://example.com/tech-conference",
            source="Google News",
            published_at=datetime.now(),
            category="business",
            ai_analysis={
                'bangalore_locations': ['Electronic City'],
                'future_event': True,
                'category': 'business'
            }
        ),
        NewsArticle(
            title="Traffic Alert: Road Construction in Whitefield",
            content="Major road construction work in Whitefield area from July 27 to August 5, 2025. Expect delays and plan alternate routes.",
            url="https://example.com/traffic-alert",
            source="Traffic News",
            published_at=datetime.now(),
            category="traffic",
            ai_analysis={
                'bangalore_locations': ['Whitefield'],
                'future_event': False,
                'category': 'traffic'
            }
        ),
        NewsArticle(
            title="Food Festival in Indiranagar",
            content="Weekend food festival in Indiranagar on July 30-31, 2025. Taste cuisines from around the world. Location: 100 Feet Road, Indiranagar.",
            url="https://example.com/food-festival",
            source="AllEvents.in",
            published_at=datetime.now(),
            category="events",
            ai_analysis={
                'bangalore_locations': ['Indiranagar'],
                'future_event': True,
                'category': 'events'
            }
        ),
        NewsArticle(
            title="Startup Meetup in HSR Layout",
            content="Monthly startup meetup in HSR Layout on August 2, 2025 at 7:00 PM. Networking and pitch sessions for entrepreneurs.",
            url="https://example.com/startup-meetup",
            source="Meetup.com",
            published_at=datetime.now(),
            category="business",
            ai_analysis={
                'bangalore_locations': ['HSR Layout'],
                'future_event': True,
                'category': 'business'
            }
        )
    ]
    
    print(f"📰 Created {len(sample_articles)} sample articles from Agent-3")
    
    # Test 1: Process articles and convert to fetched events
    print("\n🔄 Test 1: Processing articles to fetched events...")
    fetched_events = await integration_service.process_articles_from_agent3(sample_articles)
    
    print(f"✅ Successfully processed {len(fetched_events)} articles as fetched events")
    
    # Display the fetched events
    for i, event in enumerate(fetched_events, 1):
        print(f"\n📅 Event {i}:")
        print(f"   Title: {event.title}")
        print(f"   Category: {event.category}")
        print(f"   Source: {event.source}")
        if event.location:
            print(f"   Location: {event.location.name} ({event.location.latitude}, {event.location.longitude})")
        if event.start_time:
            print(f"   Start Time: {event.start_time}")
        if event.end_time:
            print(f"   End Time: {event.end_time}")
    
    # Test 2: Get fetched events from database
    print("\n🗄️ Test 2: Retrieving fetched events from database...")
    all_fetched_events = integration_service.user_db.get_fetched_events()
    print(f"✅ Retrieved {len(all_fetched_events)} events from database")
    
    # Test 3: Get events by category
    print("\n🏷️ Test 3: Filtering events by category...")
    events_category = integration_service.user_db.get_fetched_events(category="events")
    business_category = integration_service.user_db.get_fetched_events(category="business")
    traffic_category = integration_service.user_db.get_fetched_events(category="traffic")
    
    print(f"   Events category: {len(events_category)} events")
    print(f"   Business category: {len(business_category)} events")
    print(f"   Traffic category: {len(traffic_category)} events")
    
    # Test 4: Get events by date range
    print("\n📅 Test 4: Filtering events by date range...")
    start_date = datetime.now()
    end_date = start_date + timedelta(days=10)
    date_filtered_events = integration_service.user_db.get_fetched_events(
        start_date=start_date, 
        end_date=end_date
    )
    print(f"✅ Found {len(date_filtered_events)} events in the next 10 days")
    
    # Test 5: Test location extraction
    print("\n📍 Test 5: Testing location extraction...")
    test_texts = [
        "Event happening in Koramangala",
        "Meeting at Electronic City",
        "Party in Indiranagar",
        "Conference in Whitefield",
        "Workshop in HSR Layout"
    ]
    
    for text in test_texts:
        location = integration_service.extract_location_from_text(text)
        if location:
            print(f"   '{text}' -> {location.name} ({location.latitude}, {location.longitude})")
        else:
            print(f"   '{text}' -> No location found")
    
    # Test 6: Test datetime extraction
    print("\n⏰ Test 6: Testing datetime extraction...")
    test_datetime_texts = [
        "Event on July 28, 2025 at 6:00 PM",
        "Meeting tomorrow at 2:30 PM",
        "Conference on 2025-07-29 14:30",
        "Workshop today at 10:00 AM"
    ]
    
    for text in test_datetime_texts:
        extracted_time = integration_service.extract_datetime_from_text(text)
        if extracted_time:
            print(f"   '{text}' -> {extracted_time}")
        else:
            print(f"   '{text}' -> No time found")
    
    # Test 7: Test API endpoints for fetched events
    print("\n🌐 Test 7: Testing API endpoints...")
    
    import requests
    
    # Test getting all fetched events via API
    try:
        response = requests.get("http://localhost:8002/events/fetched")
        if response.status_code == 200:
            api_events = response.json()
            print(f"✅ API returned {len(api_events)} fetched events")
        else:
            print(f"❌ API error: {response.status_code}")
    except Exception as e:
        print(f"❌ API test failed: {e}")
    
    # Test getting events by category via API
    try:
        response = requests.get("http://localhost:8002/events/fetched?category=events")
        if response.status_code == 200:
            api_events = response.json()
            print(f"✅ API returned {len(api_events)} events in 'events' category")
        else:
            print(f"❌ API error: {response.status_code}")
    except Exception as e:
        print(f"❌ API test failed: {e}")
    
    print("\n🎉 Event Integration Service Test Completed!")
    print("=" * 50)
    
    return fetched_events

def test_conflict_detection():
    """Test conflict detection with sample user events"""
    print("\n⚠️ Testing Conflict Detection")
    print("=" * 30)
    
    integration_service = UserIntegrationService()
    
    # Create a test user
    user_id = integration_service.user_db.create_user(
        username="testuser_conflict",
        email="test_conflict@example.com",
        password="password123",
        interests=["music", "business", "traffic"]
    )
    
    print(f"✅ Created test user: {user_id}")
    
    # Create a user event that might conflict
    from user_models import UserEvent, EventType, Location
    
    user_event = UserEvent(
        event_id="test_event_123",
        title="Team Meeting",
        description="Weekly team meeting",
        event_type=EventType.MEETING,
        start_time=datetime.now() + timedelta(days=1, hours=10),  # Tomorrow at 10 AM
        end_time=datetime.now() + timedelta(days=1, hours=11),    # Tomorrow at 11 AM
        destination_location=Location(
            name="Koramangala",
            latitude=12.9352,
            longitude=77.6245,
            address="Koramangala, Bangalore"
        )
    )
    
    # Store the user event
    success = integration_service.user_db.create_user_event(user_id, user_event)
    print(f"✅ Created user event: {success}")
    
    # Detect conflicts
    conflicts = integration_service.user_db.detect_conflicts(user_id)
    print(f"✅ Detected {len(conflicts)} conflicts")
    
    for i, conflict in enumerate(conflicts, 1):
        print(f"\n⚠️ Conflict {i}:")
        print(f"   Type: {conflict.conflict_type}")
        print(f"   Severity: {conflict.severity.value}")
        print(f"   Description: {conflict.description}")
        if conflict.suggested_resolution:
            print(f"   Resolution: {conflict.suggested_resolution}")
    
    # Clean up
    integration_service.user_db.delete_user(user_id)
    print(f"✅ Cleaned up test user")
    
    return conflicts

if __name__ == "__main__":
    # Run the tests
    asyncio.run(test_event_integration())
    test_conflict_detection() 