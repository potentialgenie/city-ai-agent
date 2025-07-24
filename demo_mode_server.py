#!/usr/bin/env python3
"""
Demo Mode FastAPI Server - No API Rate Limits
Uses mock responses instead of Gemini API for unlimited testing
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import uvicorn
import random
from datetime import datetime
import json

# Mock responses for demo mode
MOCK_RESPONSES = {
    "weather": [
        "The weather in {location} is sunny with a temperature of 28°C, humidity at 45%, and light winds at 15 km/h. Perfect day to explore the city!",
        "Currently in {location}, it's partly cloudy with 26°C temperature. Humidity is 50% with gentle winds at 12 km/h. Great weather for outdoor activities!",
        "The weather in {location} shows overcast skies with 24°C temperature, 60% humidity, and moderate winds at 18 km/h. Good day for indoor activities or light outdoor work."
    ],
    "traffic": [
        "Traffic in {location} is currently light with average speeds of 35 km/h. Main roads are clear with minimal congestion. Estimated travel time is normal.",
        "Traffic conditions in {location} show moderate congestion with average speeds of 25 km/h. Some delays expected on major routes. Consider alternate routes.",
        "Heavy traffic reported in {location} with average speeds of 15 km/h. Significant delays on main roads. Public transport recommended."
    ],
    "places": [
        "Here are some {place_type} near {location}: 1) Manipal Hospital (2.3km away) - Multi-specialty healthcare, 2) Apollo Clinic (1.8km) - General healthcare, 3) Fortis Hospital (3.1km) - Advanced medical care. All are highly rated and accessible.",
        "Found several {place_type} in {location}: 1) Local Restaurant A (0.5km) - Authentic South Indian cuisine, 2) Cafe Corner (1.2km) - Coffee and snacks, 3) Food Plaza (2.0km) - Multi-cuisine dining. All have good reviews.",
        "Popular {place_type} near {location}: 1) City Mall (1.5km) - Shopping and entertainment, 2) Tech Park (2.8km) - Business district, 3) Metro Station (0.8km) - Public transport hub. Well-connected locations."
    ],
    "general": [
        "Based on current data for Bangalore, here's what I found: The city is experiencing typical metropolitan activity with good connectivity across major areas. Weather is favorable for most activities.",
        "Bangalore is currently showing normal urban patterns with active traffic in business districts and residential areas. Public services are operating smoothly throughout the city.",
        "Current city status shows Bangalore functioning well with standard traffic patterns, good weather conditions, and active commercial areas. All major services are operational."
    ]
}

app = FastAPI(
    title="Bangalore City AI Agent - Demo Mode",
    description="Demo API with mock responses (No rate limits)",
    version="1.0.0-demo"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    question: str
    context: Optional[Dict[str, Any]] = None

class QueryResponse(BaseModel):
    status: str
    response: str
    query: str
    agent: str
    timestamp: str
    tools_used: Optional[List[str]] = None
    error: Optional[str] = None

def generate_mock_response(question: str) -> str:
    """Generate appropriate mock response based on question content"""
    question_lower = question.lower()
    
    # Extract location if mentioned
    bangalore_areas = ["koramangala", "whitefield", "electronic city", "indiranagar", 
                      "jayanagar", "malleswaram", "banashankari", "hsr layout", "btm layout"]
    location = "Bangalore"
    for area in bangalore_areas:
        if area in question_lower:
            location = area.title()
            break
    
    # Determine response type based on question content
    if any(word in question_lower for word in ["weather", "temperature", "rain", "sunny", "cloudy"]):
        response_template = random.choice(MOCK_RESPONSES["weather"])
        tools_used = ["weather_api", "location_info"]
    elif any(word in question_lower for word in ["traffic", "road", "congestion", "drive", "route"]):
        response_template = random.choice(MOCK_RESPONSES["traffic"])
        tools_used = ["traffic_api", "maps_api"]
    elif any(word in question_lower for word in ["hospital", "restaurant", "mall", "find", "near"]):
        # Extract place type
        place_type = "places"
        if "hospital" in question_lower:
            place_type = "hospitals"
        elif "restaurant" in question_lower:
            place_type = "restaurants"
        elif "mall" in question_lower:
            place_type = "shopping centers"
        
        response_template = random.choice(MOCK_RESPONSES["places"])
        response_template = response_template.replace("{place_type}", place_type)
        tools_used = ["maps_api", "places_api"]
    else:
        response_template = random.choice(MOCK_RESPONSES["general"])
        tools_used = ["general_search", "city_database"]
    
    return response_template.format(location=location), tools_used

@app.get("/")
async def root():
    return {
        "message": "Bangalore City AI Agent - Demo Mode",
        "status": "operational",
        "mode": "demo",
        "note": "Using mock responses to avoid API rate limits",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/v1/query", response_model=QueryResponse)
async def query_agent_endpoint(request: QueryRequest):
    """Demo query endpoint with mock responses"""
    try:
        response_text, tools_used = generate_mock_response(request.question)
        
        return QueryResponse(
            status="success",
            response=response_text,
            query=request.question,
            agent="Agent-1 (Demo Mode)",
            timestamp=datetime.now().isoformat(),
            tools_used=tools_used,
            error=None
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/weather/{location}")
async def get_weather_demo(location: str):
    """Demo weather endpoint"""
    response_text, _ = generate_mock_response(f"weather in {location}")
    return {
        "location": location,
        "response": response_text,
        "mode": "demo",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/traffic/{area}")
async def get_traffic_demo(area: str):
    """Demo traffic endpoint"""
    response_text, _ = generate_mock_response(f"traffic in {area}")
    return {
        "area": area,
        "response": response_text,
        "mode": "demo",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/service/status")
async def get_service_status_demo():
    """Demo service status"""
    return {
        "service_status": "running",
        "mode": "demo",
        "fetch_interval": 300,
        "last_fetch_time": datetime.now().isoformat(),
        "fetch_cycle_count": random.randint(10, 50),
        "vector_store_stats": {
            "total_records": random.randint(100, 500),
            "index_size": random.randint(100, 500),
            "dimension": 1000,
            "is_trained": True,
            "storage_path": "./data/vector_db",
            "data_path": "./data/processed"
        },
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v1/places/{place_type}/{location}")
async def find_places_demo(place_type: str, location: str):
    """Demo places endpoint"""
    response_text, _ = generate_mock_response(f"find {place_type} near {location}")
    return {
        "place_type": place_type,
        "location": location,
        "response": response_text,
        "mode": "demo",
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    print("🎭 Starting Bangalore City AI Agent - DEMO MODE")
    print("📝 Using mock responses to avoid API rate limits")
    print("🌐 Frontend will work normally with demo data")
    print("🚀 Ready for unlimited testing!")
    
    uvicorn.run(
        "demo_mode_server:app",
        host="0.0.0.0",
        port=8001,  # Different port to avoid conflicts
        reload=True,
        log_level="info"
    ) 