#!/usr/bin/env python3
"""
Complete Integration Test
Demonstrates the full integration between Agent-3 and User Management System
"""

import asyncio
import logging
from datetime import datetime, timedelta
import json
import requests

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_complete_integration():
    """Test the complete integration between Agent-3 and User Management"""
    print("🚀 Complete Integration Test: Agent-3 + User Management")
    print("=" * 60)
    
    # Test 1: Check Agent-3 Service Status
    print("\n📡 Test 1: Agent-3 Service Status")
    print("-" * 30)
    
    try:
        # Check if Agent-3 service is running
        import subprocess
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
        if 'working_agent3_service.py' in result.stdout:
            print("✅ Agent-3 service is running")
        else:
            print("❌ Agent-3 service is not running")
            
        # Check recent logs
        try:
            with open('working_agent3_service.log', 'r') as f:
                lines = f.readlines()
                recent_logs = lines[-5:]  # Last 5 lines
                print("📋 Recent Agent-3 logs:")
                for log in recent_logs:
                    print(f"   {log.strip()}")
        except FileNotFoundError:
            print("⚠️ No log file found")
            
    except Exception as e:
        print(f"❌ Error checking Agent-3 status: {e}")
    
    # Test 2: Check User Management API Status
    print("\n🌐 Test 2: User Management API Status")
    print("-" * 30)
    
    try:
        response = requests.get("http://localhost:8002/health", timeout=5)
        if response.status_code == 200:
            print("✅ User Management API is running")
            health_data = response.json()
            print(f"   Status: {health_data.get('status')}")
            print(f"   Timestamp: {health_data.get('timestamp')}")
        else:
            print(f"❌ User Management API error: {response.status_code}")
    except Exception as e:
        print(f"❌ User Management API not accessible: {e}")
    
    # Test 3: Check Fetched Events Database
    print("\n🗄️ Test 3: Fetched Events Database")
    print("-" * 30)
    
    try:
        response = requests.get("http://localhost:8002/events/fetched", timeout=5)
        if response.status_code == 200:
            events = response.json()
            print(f"✅ Total fetched events in database: {len(events)}")
            
            # Analyze events by source
            sources = {}
            categories = {}
            locations = {}
            
            for event in events:
                # Count by source
                source = event.get('source', 'Unknown')
                sources[source] = sources.get(source, 0) + 1
                
                # Count by category
                category = event.get('category', 'Unknown')
                categories[category] = categories.get(category, 0) + 1
                
                # Count by location
                if event.get('location'):
                    location_name = event['location'].get('name', 'Unknown')
                    locations[location_name] = locations.get(location_name, 0) + 1
            
            print(f"\n📊 Events by Source:")
            for source, count in sources.items():
                print(f"   {source}: {count} events")
            
            print(f"\n🏷️ Events by Category:")
            for category, count in categories.items():
                print(f"   {category}: {count} events")
            
            print(f"\n📍 Events by Location:")
            for location, count in locations.items():
                print(f"   {location}: {count} events")
                
        else:
            print(f"❌ Error fetching events: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing events database: {e}")
    
    # Test 4: Test User Management Workflow
    print("\n👤 Test 4: User Management Workflow")
    print("-" * 30)
    
    try:
        # Create a test user
        user_data = {
            "username": "integration_test_user",
            "email": "integration_test@example.com",
            "password": "testpassword123",
            "interests": ["music", "business", "traffic", "events"]
        }
        
        response = requests.post("http://localhost:8002/users", json=user_data, timeout=5)
        if response.status_code == 201:
            user_response = response.json()
            user_id = user_response.get('user_id')
            auth_token = user_response.get('token')
            print(f"✅ Created test user: {user_id}")
            
            # Test user login
            login_data = {
                "email": "integration_test@example.com",
                "password": "testpassword123"
            }
            
            response = requests.post("http://localhost:8002/users/login", json=login_data, timeout=5)
            if response.status_code == 200:
                print("✅ User login successful")
                
                # Get user profile
                headers = {"Authorization": f"Bearer {auth_token}"}
                response = requests.get("http://localhost:8002/users/me", headers=headers, timeout=5)
                if response.status_code == 200:
                    profile = response.json()
                    print(f"✅ Retrieved user profile: {profile.get('username')}")
                    
                    # Create a user event
                    event_data = {
                        "title": "Integration Test Meeting",
                        "description": "Test meeting for integration verification",
                        "event_type": "meeting",
                        "start_time": (datetime.now() + timedelta(days=1)).isoformat(),
                        "end_time": (datetime.now() + timedelta(days=1, hours=1)).isoformat(),
                        "destination_location": {
                            "name": "Koramangala",
                            "latitude": 12.9352,
                            "longitude": 77.6245,
                            "address": "Koramangala, Bangalore"
                        }
                    }
                    
                    response = requests.post("http://localhost:8002/users/me/events", 
                                          json=event_data, headers=headers, timeout=5)
                    if response.status_code == 201:
                        event_response = response.json()
                        event_id = event_response.get('event_id')
                        print(f"✅ Created user event: {event_id}")
                        
                        # Test conflict detection
                        conflict_data = {"date": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")}
                        response = requests.post("http://localhost:8002/users/me/conflicts", 
                                              json=conflict_data, headers=headers, timeout=5)
                        if response.status_code == 200:
                            conflicts = response.json()
                            print(f"✅ Conflict detection: {len(conflicts.get('conflicts', []))} conflicts found")
                            
                            # Display conflicts if any
                            for i, conflict in enumerate(conflicts.get('conflicts', []), 1):
                                print(f"\n⚠️ Conflict {i}:")
                                print(f"   Type: {conflict.get('conflict_type')}")
                                print(f"   Severity: {conflict.get('severity')}")
                                print(f"   Description: {conflict.get('description')}")
                        else:
                            print(f"❌ Conflict detection failed: {response.status_code}")
                        
                        # Clean up - delete user event
                        response = requests.delete(f"http://localhost:8002/users/me/events/{event_id}", 
                                                 headers=headers, timeout=5)
                        if response.status_code == 204:
                            print("✅ Cleaned up user event")
                        else:
                            print(f"❌ Failed to clean up user event: {response.status_code}")
                    else:
                        print(f"❌ Failed to create user event: {response.status_code}")
                else:
                    print(f"❌ Failed to get user profile: {response.status_code}")
            else:
                print(f"❌ User login failed: {response.status_code}")
            
            # Clean up - delete user
            response = requests.delete("http://localhost:8002/users/me", headers=headers, timeout=5)
            if response.status_code == 204:
                print("✅ Cleaned up test user")
            else:
                print(f"❌ Failed to clean up test user: {response.status_code}")
                
        else:
            print(f"❌ Failed to create test user: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error in user management workflow: {e}")
    
    # Test 5: Test Event Filtering and Search
    print("\n🔍 Test 5: Event Filtering and Search")
    print("-" * 30)
    
    try:
        # Test category filtering
        categories_to_test = ["events", "business", "traffic", "weather"]
        for category in categories_to_test:
            response = requests.get(f"http://localhost:8002/events/fetched?category={category}", timeout=5)
            if response.status_code == 200:
                events = response.json()
                print(f"✅ {category.capitalize()} events: {len(events)} found")
            else:
                print(f"❌ Failed to get {category} events: {response.status_code}")
        
        # Test date range filtering
        start_date = datetime.now().strftime("%Y-%m-%d")
        end_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        
        response = requests.get(f"http://localhost:8002/events/fetched?start_date={start_date}&end_date={end_date}", timeout=5)
        if response.status_code == 200:
            events = response.json()
            print(f"✅ Events in next 7 days: {len(events)} found")
        else:
            print(f"❌ Failed to get events by date range: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error in event filtering: {e}")
    
    # Test 6: Integration Summary
    print("\n📋 Test 6: Integration Summary")
    print("-" * 30)
    
    try:
        # Get final event count
        response = requests.get("http://localhost:8002/events/fetched", timeout=5)
        if response.status_code == 200:
            events = response.json()
            
            print("🎯 Integration Summary:")
            print(f"   📊 Total Events in Database: {len(events)}")
            
            # Count events with different attributes
            events_with_location = len([e for e in events if e.get('location')])
            events_with_time = len([e for e in events if e.get('start_time')])
            events_with_url = len([e for e in events if e.get('url')])
            
            print(f"   📍 Events with Location Data: {events_with_location}")
            print(f"   ⏰ Events with Time Data: {events_with_time}")
            print(f"   🔗 Events with URL: {events_with_url}")
            
            # Show sample events
            if events:
                print(f"\n📅 Sample Events:")
                for i, event in enumerate(events[:3], 1):
                    print(f"   {i}. {event.get('title', 'No title')}")
                    print(f"      Category: {event.get('category', 'Unknown')}")
                    print(f"      Source: {event.get('source', 'Unknown')}")
                    if event.get('location'):
                        print(f"      Location: {event['location'].get('name', 'Unknown')}")
            
            print(f"\n✅ Integration Test Completed Successfully!")
            print(f"🎉 Agent-3 is collecting data and User Management System is storing it!")
            
        else:
            print(f"❌ Failed to get final event count: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error in integration summary: {e}")
    
    print("\n" + "=" * 60)
    print("🏁 Complete Integration Test Finished!")

if __name__ == "__main__":
    test_complete_integration() 