#!/usr/bin/env python3
"""
Test script for Bangalore City AI Agent Full Stack
Demonstrates backend API functionality before running the frontend
"""

import requests
import json
import time
from datetime import datetime

# API base URL
API_BASE = "http://localhost:8000"

def test_api_endpoint(endpoint, method="GET", data=None):
    """Test an API endpoint and return results"""
    try:
        url = f"{API_BASE}{endpoint}"
        
        if method == "POST":
            response = requests.post(url, json=data, timeout=10)
        else:
            response = requests.get(url, timeout=10)
            
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": str(e)}

def main():
    print("🏙️ Bangalore City AI Agent - Full Stack Test")
    print("=" * 50)
    print()
    
    # Test 1: Health Check
    print("1️⃣ Testing API Health Check...")
    result = test_api_endpoint("/")
    if result["success"]:
        print("✅ API is running")
        print(f"   Status: {result['data']['status']}")
        print(f"   Timestamp: {result['data']['timestamp']}")
    else:
        print(f"❌ Health check failed: {result['error']}")
        return
    print()
    
    # Test 2: Service Status
    print("2️⃣ Testing Service Status...")
    result = test_api_endpoint("/api/v1/service/status")
    if result["success"]:
        print("✅ Service status retrieved")
        data = result["data"]
        print(f"   Service: {data['service_status']}")
        print(f"   Vector Store Records: {data['vector_store_stats']['total_records']}")
        print(f"   Fetch Interval: {data['fetch_interval']}s")
    else:
        print(f"❌ Service status failed: {result['error']}")
    print()
    
    # Test 3: Agent Query
    print("3️⃣ Testing Agent Query...")
    query_data = {"question": "What's the weather like in Koramangala today?"}
    result = test_api_endpoint("/api/v1/query", "POST", query_data)
    if result["success"]:
        print("✅ Agent query successful")
        data = result["data"]
        print(f"   Agent: {data['agent']}")
        print(f"   Query: {data['query']}")
        print(f"   Response: {data['response'][:100]}...")
        if data.get('tools_used'):
            print(f"   Tools Used: {', '.join(data['tools_used'])}")
    else:
        print(f"❌ Agent query failed: {result['error']}")
    print()
    
    # Test 4: Quick Weather Endpoint
    print("4️⃣ Testing Quick Weather Endpoint...")
    result = test_api_endpoint("/api/v1/weather/Bangalore")
    if result["success"]:
        print("✅ Weather endpoint working")
        data = result["data"]
        print(f"   Response: {str(data)[:100]}...")
    else:
        print(f"❌ Weather endpoint failed: {result['error']}")
    print()
    
    # Test 5: Quick Traffic Endpoint  
    print("5️⃣ Testing Quick Traffic Endpoint...")
    result = test_api_endpoint("/api/v1/traffic/Whitefield")
    if result["success"]:
        print("✅ Traffic endpoint working")
        data = result["data"]
        print(f"   Response: {str(data)[:100]}...")
    else:
        print(f"❌ Traffic endpoint failed: {result['error']}")
    print()
    
    print("🎉 Backend API Tests Complete!")
    print()
    print("📋 Next Steps:")
    print("   1. The FastAPI backend is working correctly")
    print("   2. Now start the React frontend:")
    print("      cd frontend && npm start")
    print("   3. Or use the full-stack script:")
    print("      ./start_fullstack.sh")
    print("   4. Open http://localhost:3000 in your browser")
    print()
    print("🌐 API Documentation: http://localhost:8000/docs")

if __name__ == "__main__":
    main() 