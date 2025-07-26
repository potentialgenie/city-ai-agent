#!/usr/bin/env python3
"""
Test script for User Management API
"""

import requests
import json
import time
from datetime import datetime, timedelta

# API base URL
BASE_URL = "http://localhost:8002"

def test_health():
    """Test health endpoint"""
    print("🔍 Testing Health Endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_create_user():
    """Test user creation"""
    print("\n👤 Testing User Creation...")
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123",
        "interests": ["music", "bangalore_news", "traffic"]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users", json=user_data)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 201:
            return response.json().get("token")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_login():
    """Test user login"""
    print("\n🔐 Testing User Login...")
    login_data = {
        "email": "test@example.com",
        "password": "password123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/login", json=login_data)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            return response.json().get("token")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_get_profile(token):
    """Test getting user profile"""
    print("\n📋 Testing Get User Profile...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/users/me", headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_update_profile(token):
    """Test updating user profile"""
    print("\n✏️ Testing Update User Profile...")
    headers = {"Authorization": f"Bearer {token}"}
    update_data = {
        "interests": ["music", "bangalore_news", "traffic", "business"],
        "home_location": {
            "name": "Koramangala",
            "latitude": 12.9352,
            "longitude": 77.6245,
            "address": "Koramangala, Bangalore"
        },
        "work_location": {
            "name": "Electronic City",
            "latitude": 12.8458,
            "longitude": 77.6658,
            "address": "Electronic City, Bangalore"
        }
    }
    
    try:
        response = requests.put(f"{BASE_URL}/users/me", json=update_data, headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_create_event(token):
    """Test creating user event"""
    print("\n📅 Testing Create User Event...")
    headers = {"Authorization": f"Bearer {token}"}
    event_data = {
        "title": "Team Meeting",
        "description": "Weekly team standup meeting",
        "event_type": "meeting",
        "start_time": (datetime.now() + timedelta(hours=1)).isoformat(),
        "end_time": (datetime.now() + timedelta(hours=2)).isoformat(),
        "source_location": {
            "name": "Home",
            "latitude": 12.9352,
            "longitude": 77.6245,
            "address": "Koramangala, Bangalore"
        },
        "destination_location": {
            "name": "Office",
            "latitude": 12.8458,
            "longitude": 77.6658,
            "address": "Electronic City, Bangalore"
        },
        "is_recurring": True,
        "recurrence_pattern": "weekly"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/me/events", json=event_data, headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 201:
            return response.json().get("event_id")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_get_events(token):
    """Test getting user events"""
    print("\n📋 Testing Get User Events...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/users/me/events", headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_get_fetched_events():
    """Test getting fetched events"""
    print("\n📰 Testing Get Fetched Events...")
    
    try:
        response = requests.get(f"{BASE_URL}/events/fetched")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_detect_conflicts(token):
    """Test conflict detection"""
    print("\n⚠️ Testing Conflict Detection...")
    headers = {"Authorization": f"Bearer {token}"}
    conflict_data = {
        "date": datetime.now().date().isoformat()
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/me/conflicts", json=conflict_data, headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Starting User Management API Tests...")
    print("=" * 50)
    
    # Test health endpoint
    if not test_health():
        print("❌ Health check failed. Make sure the server is running on port 8002")
        return
    
    # Test user creation
    token = test_create_user()
    if not token:
        print("❌ User creation failed")
        return
    
    # Test login
    login_token = test_login()
    if not login_token:
        print("❌ Login failed")
        return
    
    # Use the login token for subsequent requests
    token = login_token
    
    # Test get profile
    test_get_profile(token)
    
    # Test update profile
    test_update_profile(token)
    
    # Test create event
    event_id = test_create_event(token)
    if not event_id:
        print("❌ Event creation failed")
        return
    
    # Test get events
    test_get_events(token)
    
    # Test get fetched events
    test_get_fetched_events()
    
    # Test conflict detection
    test_detect_conflicts(token)
    
    print("\n✅ All tests completed!")

if __name__ == "__main__":
    main() 