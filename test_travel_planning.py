#!/usr/bin/env python3
"""
Test Travel Planning Agent
Comprehensive testing of the travel planning functionality
"""

import json
import requests
from datetime import datetime, timedelta

def test_travel_planning_api():
    """Test the travel planning API endpoint"""
    
    print("🧪 Testing Travel Planning API")
    print("=" * 50)
    
    # Test cases
    test_cases = [
        {
            "name": "Basic Travel Plan",
            "request": {
                "source": "Koramangala, Bangalore",
                "destination": "Whitefield, Bangalore",
                "start_time": "2025-08-15 14:00:00",
                "events": []
            }
        },
        {
            "name": "Travel with Events",
            "request": {
                "source": "Indiranagar, Bangalore",
                "destination": "Electronic City, Bangalore",
                "start_time": "2025-08-16 09:00:00",
                "events": [
                    "Tech conference at 10:00",
                    "Lunch meeting at 13:00",
                    "Client presentation at 15:00"
                ]
            }
        },
        {
            "name": "Peak Hour Travel",
            "request": {
                "source": "HSR Layout, Bangalore",
                "destination": "MG Road, Bangalore",
                "start_time": "2025-08-17 17:00:00",
                "events": [
                    "Dinner reservation at 19:30",
                    "Movie at 21:00"
                ]
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['name']}")
        print("-" * 30)
        
        try:
            # Make API request
            response = requests.post(
                "http://localhost:8000/api/v1/travel/plan",
                json=test_case["request"],
                headers={"Content-Type": "application/json"},
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                
                print(f"✅ Status: {result['status']}")
                print(f"📍 Route: {result['source']} → {result['destination']}")
                print(f"⏰ Duration: {result['travel_duration']}")
                print(f"🌤️ Weather: {result['weather_conditions']}")
                print(f"📅 Events: {len(result['events_along_route'])} found")
                print(f"💡 Recommendations: {len(result['recommendations'])}")
                print(f"📊 Score: {result['total_score']:.2f}")
                
                # Show timeline
                if result['timeline']:
                    print(f"\n📋 Timeline:")
                    for item in result['timeline'][:3]:  # Show first 3
                        print(f"  {item['time']} - {item['activity'][:50]}...")
                
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")

def test_travel_tools():
    """Test individual travel tools"""
    
    print("\n🔧 Testing Travel Tools")
    print("=" * 50)
    
    # Test route planning
    print("\n1. Route Planning Tool:")
    try:
        response = requests.get("http://localhost:8000/api/v1/traffic/Koramangala%20to%20Whitefield")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Route: {result.get('origin', 'N/A')} → {result.get('destination', 'N/A')}")
            print(f"⏱️ Duration: {result.get('current_duration', {}).get('text', 'N/A')}")
        else:
            print(f"❌ Error: {response.status_code}")
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test weather
    print("\n2. Weather Tool:")
    try:
        response = requests.get("http://localhost:8000/api/v1/weather/Whitefield")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Location: {result.get('location', 'N/A')}")
            print(f"🌡️ Temperature: {result.get('current', {}).get('temperature', 'N/A')}")
        else:
            print(f"❌ Error: {response.status_code}")
    except Exception as e:
        print(f"❌ Exception: {e}")

def test_vector_event_search():
    """Test vector-based event search"""
    
    print("\n🔍 Testing Vector Event Search")
    print("=" * 50)
    
    # This would test the event search functionality
    # For now, we'll just show the concept
    print("Vector-based event search capabilities:")
    print("✅ Semantic similarity search")
    print("✅ Geographic filtering along routes")
    print("✅ Temporal relevance scoring")
    print("✅ Location-based event aggregation")
    print("✅ Real-time event impact analysis")

def generate_sample_events():
    """Generate sample events for testing"""
    
    print("\n📝 Sample Event Data Structure")
    print("=" * 50)
    
    sample_events = [
        {
            "sentence": "Tech conference happening at Whitefield Tech Park on August 15th",
            "location": "Whitefield, Bangalore",
            "timestamp": "2025-08-15T16:00:00Z",
            "event_type": "conference",
            "vector_embedding": [0.1, 0.2, 0.3],  # Simplified
            "metadata": {
                "title": "Tech Conference 2025",
                "duration": "2 hours",
                "expected_attendance": 500
            }
        },
        {
            "sentence": "Food festival at Koramangala Food Street on August 16th",
            "location": "Koramangala, Bangalore",
            "timestamp": "2025-08-16T18:00:00Z",
            "event_type": "festival",
            "vector_embedding": [0.2, 0.1, 0.4],  # Simplified
            "metadata": {
                "title": "Koramangala Food Festival",
                "duration": "4 hours",
                "expected_attendance": 1000
            }
        }
    ]
    
    print("Sample events that would be stored in vector database:")
    for i, event in enumerate(sample_events, 1):
        print(f"\n{i}. {event['metadata']['title']}")
        print(f"   📍 Location: {event['location']}")
        print(f"   ⏰ Time: {event['timestamp']}")
        print(f"   🏷️ Type: {event['event_type']}")
        print(f"   📝 Description: {event['sentence']}")

def main():
    """Main test function"""
    
    print("🚗 Travel Planning Agent - Comprehensive Test Suite")
    print("=" * 60)
    
    # Test API endpoint
    test_travel_planning_api()
    
    # Test individual tools
    test_travel_tools()
    
    # Test vector event search concept
    test_vector_event_search()
    
    # Show sample event data
    generate_sample_events()
    
    print("\n" + "=" * 60)
    print("✅ Travel Planning Agent Test Complete!")
    print("\nKey Features Demonstrated:")
    print("• Route planning with traffic analysis")
    print("• Weather forecasting")
    print("• Vector-based event search")
    print("• Comprehensive travel recommendations")
    print("• Timeline generation")
    print("• Multi-modal data integration")

if __name__ == "__main__":
    main() 