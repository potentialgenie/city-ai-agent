#!/usr/bin/env python3
"""
Test script for Real Agent-3 Integration
Simulates the actual Agent-3 service collecting data and integrating with User Management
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
from working_agent3_service import NewsArticle, WorkingDataCollector
from config import Config

async def test_real_agent3_integration():
    """Test integration with real Agent-3 data collection"""
    print("🚀 Testing Real Agent-3 Integration")
    print("=" * 50)
    
    # Initialize services
    integration_service = UserIntegrationService()
    config = Config()
    data_collector = WorkingDataCollector(config)
    
    print("📡 Simulating Agent-3 data collection...")
    
    # Test 1: Simulate AllEvents.in data collection
    print("\n🔄 Test 1: Collecting events from AllEvents.in...")
    try:
        allevents_articles = await data_collector.fetch_allevents_events()
        print(f"✅ Collected {len(allevents_articles)} events from AllEvents.in")
        
        # Process and store the events
        if allevents_articles:
            fetched_events = await integration_service.process_articles_from_agent3(allevents_articles)
            print(f"✅ Stored {len(fetched_events)} events from AllEvents.in")
            
            # Display some events
            for i, event in enumerate(fetched_events[:3], 1):
                print(f"\n📅 AllEvents Event {i}:")
                print(f"   Title: {event.title}")
                print(f"   Category: {event.category}")
                print(f"   Source: {event.source}")
                if event.location:
                    print(f"   Location: {event.location.name}")
        else:
            print("⚠️ No events collected from AllEvents.in")
            
    except Exception as e:
        print(f"❌ Error collecting from AllEvents.in: {e}")
    
    # Test 2: Simulate Google News data collection
    print("\n🔄 Test 2: Collecting news from Google News...")
    try:
        google_articles = await data_collector.fetch_google_news()
        print(f"✅ Collected {len(google_articles)} articles from Google News")
        
        # Process and store the articles
        if google_articles:
            fetched_events = await integration_service.process_articles_from_agent3(google_articles)
            print(f"✅ Stored {len(fetched_events)} events from Google News")
            
            # Display some events
            for i, event in enumerate(fetched_events[:3], 1):
                print(f"\n📰 Google News Event {i}:")
                print(f"   Title: {event.title}")
                print(f"   Category: {event.category}")
                print(f"   Source: {event.source}")
                if event.location:
                    print(f"   Location: {event.location.name}")
        else:
            print("⚠️ No articles collected from Google News")
            
    except Exception as e:
        print(f"❌ Error collecting from Google News: {e}")
    
    # Test 3: Simulate RSS feeds data collection
    print("\n🔄 Test 3: Collecting news from RSS feeds...")
    try:
        rss_articles = await data_collector.fetch_rss_feeds()
        print(f"✅ Collected {len(rss_articles)} articles from RSS feeds")
        
        # Process and store the articles
        if rss_articles:
            fetched_events = await integration_service.process_articles_from_agent3(rss_articles)
            print(f"✅ Stored {len(fetched_events)} events from RSS feeds")
            
            # Display some events
            for i, event in enumerate(fetched_events[:3], 1):
                print(f"\n📡 RSS Event {i}:")
                print(f"   Title: {event.title}")
                print(f"   Category: {event.category}")
                print(f"   Source: {event.source}")
                if event.location:
                    print(f"   Location: {event.location.name}")
        else:
            print("⚠️ No articles collected from RSS feeds")
            
    except Exception as e:
        print(f"❌ Error collecting from RSS feeds: {e}")
    
    # Test 4: Get total events from database
    print("\n🗄️ Test 4: Checking total events in database...")
    all_events = integration_service.user_db.get_fetched_events()
    print(f"✅ Total events in database: {len(all_events)}")
    
    # Test 5: Get events by category
    print("\n🏷️ Test 5: Events by category...")
    categories = ["events", "business", "traffic", "weather", "general"]
    for category in categories:
        events = integration_service.user_db.get_fetched_events(category=category)
        print(f"   {category.capitalize()}: {len(events)} events")
    
    # Test 6: Get events by source
    print("\n📊 Test 6: Events by source...")
    sources = {}
    for event in all_events:
        source = event.source
        sources[source] = sources.get(source, 0) + 1
    
    for source, count in sources.items():
        print(f"   {source}: {count} events")
    
    # Test 7: Get events with location data
    print("\n📍 Test 7: Events with location data...")
    events_with_location = [e for e in all_events if e.location]
    print(f"✅ Events with location data: {len(events_with_location)}")
    
    # Test 8: Get events with time data
    print("\n⏰ Test 8: Events with time data...")
    events_with_time = [e for e in all_events if e.start_time]
    print(f"✅ Events with time data: {len(events_with_time)}")
    
    # Test 9: Test API endpoints
    print("\n🌐 Test 9: Testing API endpoints...")
    import requests
    
    try:
        # Get all events
        response = requests.get("http://localhost:8002/events/fetched")
        if response.status_code == 200:
            api_events = response.json()
            print(f"✅ API returned {len(api_events)} total events")
        
        # Get events by category
        for category in ["events", "business", "traffic"]:
            response = requests.get(f"http://localhost:8002/events/fetched?category={category}")
            if response.status_code == 200:
                api_events = response.json()
                print(f"✅ API returned {len(api_events)} {category} events")
                
    except Exception as e:
        print(f"❌ API test failed: {e}")
    
    print("\n🎉 Real Agent-3 Integration Test Completed!")
    print("=" * 50)
    
    return all_events

def test_user_event_conflicts():
    """Test conflict detection with real fetched events"""
    print("\n⚠️ Testing Conflict Detection with Real Events")
    print("=" * 50)
    
    integration_service = UserIntegrationService()
    
    # Create a test user
    user_id = integration_service.user_db.create_user(
        username="testuser_real_conflict",
        email="test_real_conflict@example.com",
        password="password123",
        interests=["music", "business", "traffic"]
    )
    
    print(f"✅ Created test user: {user_id}")
    
    # Create user events that might conflict with fetched events
    from user_models import UserEvent, EventType, Location
    
    # Event 1: Conflicts with Music Festival in Koramangala
    user_event1 = UserEvent(
        event_id="test_event_koramangala",
        title="Team Dinner",
        description="Team dinner at Koramangala",
        event_type=EventType.PERSONAL,
        start_time=datetime.now() + timedelta(days=1, hours=18),  # Tomorrow at 6 PM
        end_time=datetime.now() + timedelta(days=1, hours=20),    # Tomorrow at 8 PM
        destination_location=Location(
            name="Koramangala",
            latitude=12.9352,
            longitude=77.6245,
            address="Koramangala, Bangalore"
        )
    )
    
    # Event 2: Conflicts with Tech Conference in Electronic City
    user_event2 = UserEvent(
        event_id="test_event_electronic_city",
        title="Client Meeting",
        description="Important client meeting",
        event_type=EventType.MEETING,
        start_time=datetime.now() + timedelta(days=2, hours=10),  # Day after tomorrow at 10 AM
        end_time=datetime.now() + timedelta(days=2, hours=12),    # Day after tomorrow at 12 PM
        destination_location=Location(
            name="Electronic City",
            latitude=12.8458,
            longitude=77.6658,
            address="Electronic City, Bangalore"
        )
    )
    
    # Store the user events
    integration_service.user_db.create_user_event(user_id, user_event1)
    integration_service.user_db.create_user_event(user_id, user_event2)
    print("✅ Created user events that might conflict")
    
    # Detect conflicts
    conflicts = integration_service.user_db.detect_conflicts(user_id)
    print(f"✅ Detected {len(conflicts)} conflicts")
    
    for i, conflict in enumerate(conflicts, 1):
        print(f"\n⚠️ Conflict {i}:")
        print(f"   User Event: {conflict.user_event.title}")
        print(f"   Fetched Event: {conflict.fetched_event.title}")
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
    asyncio.run(test_real_agent3_integration())
    test_user_event_conflicts() 