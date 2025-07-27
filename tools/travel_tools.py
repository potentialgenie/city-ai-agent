#!/usr/bin/env python3
"""
Travel Planning Tools
Tools for route planning, weather, events, and traffic analysis
"""

import json
import re
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from pydantic import BaseModel, Field
from langchain.tools import BaseTool

from real_apis.weather_api import RealWeatherAPI
from real_apis.maps_api import RealGoogleMapsAPI
from vector_db.vector_store import CityVectorStore
from tools.route_event_fetcher import RouteEventFetcherTool
from config import Config

# Initialize APIs
weather_api = RealWeatherAPI()
maps_api = RealGoogleMapsAPI()
vector_store = CityVectorStore()

class SingleInput(BaseModel):
    input: str = Field(description="Input parameter for the tool")

class RoutePlanningTool(BaseTool):
    name = "get_route_planning"
    description = "Get detailed route planning between two locations. Input should be 'origin to destination' format (e.g., 'Koramangala to Whitefield')."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            # Parse input
            if ' to ' in input:
                origin, destination = input.split(' to ', 1)
                origin = origin.strip()
                destination = destination.strip()
            else:
                return "Error: Input should be 'origin to destination' format"
            
            # Get route from Google Maps API
            route_data = maps_api.get_directions(origin, destination)
            
            if route_data.get("api_status") == "success" and route_data.get("routes"):
                route = route_data["routes"][0]
                
                route_info = {
                    "origin": origin,
                    "destination": destination,
                    "distance": route.get("distance", {}),
                    "duration": route.get("duration", {}),
                    "duration_in_traffic": route.get("duration_in_traffic", {}),
                    "route_summary": route.get("summary", ""),
                    "traffic_condition": route.get("traffic_condition", "unknown"),
                    "waypoints": route.get("waypoints", []),
                    "timestamp": route_data.get("timestamp")
                }
                
                return json.dumps(route_info, indent=2)
            else:
                return f"Error getting route: {route_data.get('error', 'Unknown error')}"
                
        except Exception as e:
            return f"Error in route planning: {str(e)}"

class WeatherTool(BaseTool):
    name = "get_weather_forecast"
    description = "Get weather forecast for a location. Input should be the location name and optionally date (e.g., 'Whitefield' or 'Whitefield 2025-08-15')."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            # Parse input for location and date
            parts = input.strip().split()
            location = parts[0] if parts else "Bangalore"
            date = parts[1] if len(parts) > 1 else None
            
            # Get weather data
            if date:
                # Try to get forecast for specific date
                weather_data = weather_api.get_weather_forecast(location, date)
            else:
                # Get current weather
                weather_data = weather_api.get_current_weather(location)
            
            return json.dumps(weather_data, indent=2)
            
        except Exception as e:
            return f"Error getting weather: {str(e)}"

class EventSearchTool(BaseTool):
    name = "search_route_events"
    description = "Search for events along a route using vector similarity. Input should be 'source|destination|date|query' format (e.g., 'Koramangala|Whitefield|2025-08-15|tech conference'). If no query is provided, will search for general events and activities."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            # Parse input
            parts = input.split('|')
            if len(parts) < 3:
                return "Error: Input should be 'source|destination|date|optional_query'"
            
            source = parts[0].strip()
            destination = parts[1].strip()
            date = parts[2].strip()
            query = parts[3].strip() if len(parts) > 3 else "events activities conferences festivals"
            
            # Get route waypoints for geographic filtering
            route_data = maps_api.get_directions(source, destination)
            waypoints = []
            if route_data.get("routes"):
                waypoints = route_data["routes"][0].get("waypoints", [])
            
            # Multiple search strategies for comprehensive event discovery
            search_queries = [
                query,  # Original query
                "events activities",  # General events
                "conferences meetings",  # Business events
                "festivals celebrations",  # Cultural events
                "sports games matches",  # Sports events
                "concerts music shows",  # Entertainment events
                "food restaurants dining"  # Food-related events
            ]
            
            all_events = []
            
            # Search with multiple queries
            for search_query in search_queries:
                search_results = vector_store.search_similar(search_query, k=10)
                print(search_results)
                
                # Filter events by date and location proximity
                for document, score in search_results:
                    event_data = document.get("content", "")
                    
                    # Check if event is relevant to the date
                    if self._is_event_relevant(event_data, date):
                        # Check if event is along the route
                        if self._is_event_along_route(event_data, waypoints):
                            # Avoid duplicates
                            event_id = self._generate_event_id(event_data)
                            if not any(e.get("event_id") == event_id for e in all_events):
                                all_events.append({
                                    "event_id": event_id,
                                    "content": event_data,
                                    "similarity_score": float(score),
                                    "search_query": search_query,
                                    "location": self._extract_location(event_data),
                                    "timestamp": self._extract_timestamp(event_data),
                                    "event_type": self._classify_event_type(event_data),
                                    "impact_level": self._assess_impact_level(event_data, source, destination)
                                })
            
            # Sort by relevance and impact
            all_events.sort(key=lambda x: (x["similarity_score"], x["impact_level"]), reverse=True)
            
            # Remove duplicates and limit results
            unique_events = []
            seen_locations = set()
            for event in all_events:
                location = event["location"]
                if location not in seen_locations and len(unique_events) < 15:
                    unique_events.append(event)
                    seen_locations.add(location)
            
            # Check if we found any events
            if not unique_events:
                # Provide a meaningful response when no events are found
                events_summary = {
                    "source": source,
                    "destination": destination,
                    "date": date,
                    "original_query": query,
                    "search_strategies_used": len(search_queries),
                    "total_events_found": 0,
                    "events": [],
                    "search_timestamp": datetime.now().isoformat(),
                    "search_metadata": {
                        "route_distance_km": route_data.get("routes", [{}])[0].get("distance", {}).get("value_km", 0) if route_data.get("routes") else 0,
                        "search_radius_km": 5,
                        "vector_search_queries": search_queries,
                        "status": "no_events_found",
                        "message": "No significant events found along the route for the specified date. This indicates normal travel conditions."
                    },
                    "recommendations": [
                        "✅ No significant events detected along your route",
                        "🚗 Normal traffic conditions expected",
                        "🌤️ Check weather conditions before departure",
                        "📱 Monitor real-time traffic updates during travel"
                    ]
                }
            else:
                events_summary = {
                    "source": source,
                    "destination": destination,
                    "date": date,
                    "original_query": query,
                    "search_strategies_used": len(search_queries),
                    "total_events_found": len(unique_events),
                    "events": unique_events,
                    "search_timestamp": datetime.now().isoformat(),
                    "search_metadata": {
                        "route_distance_km": route_data.get("routes", [{}])[0].get("distance", {}).get("value_km", 0) if route_data.get("routes") else 0,
                        "search_radius_km": 5,
                        "vector_search_queries": search_queries,
                        "status": "events_found"
                    }
                }
            
            return json.dumps(events_summary, indent=2)
            
        except Exception as e:
            return f"Error searching events: {str(e)}"
    
    def _generate_event_id(self, event_data: str) -> str:
        """Generate a unique ID for an event"""
        import hashlib
        return hashlib.md5(event_data.encode()).hexdigest()[:8]
    
    def _classify_event_type(self, event_data: str) -> str:
        """Classify the type of event"""
        event_data_lower = event_data.lower()
        
        if any(word in event_data_lower for word in ['conference', 'meeting', 'seminar', 'workshop']):
            return "business"
        elif any(word in event_data_lower for word in ['festival', 'celebration', 'party']):
            return "cultural"
        elif any(word in event_data_lower for word in ['concert', 'music', 'show', 'performance']):
            return "entertainment"
        elif any(word in event_data_lower for word in ['sports', 'game', 'match', 'tournament']):
            return "sports"
        elif any(word in event_data_lower for word in ['food', 'restaurant', 'dining', 'cuisine']):
            return "food"
        else:
            return "general"
    
    def _assess_impact_level(self, event_data: str, source: str, destination: str) -> int:
        """Assess the impact level of an event on travel (1-5, 5 being highest impact)"""
        event_data_lower = event_data.lower()
        
        # High impact events
        if any(word in event_data_lower for word in ['major', 'large', 'big', 'huge', 'massive']):
            return 5
        elif any(word in event_data_lower for word in ['conference', 'festival', 'concert']):
            return 4
        elif any(word in event_data_lower for word in ['meeting', 'seminar', 'workshop']):
            return 3
        elif any(word in event_data_lower for word in ['small', 'local', 'community']):
            return 2
        else:
            return 1
    
    def _is_event_relevant(self, event_data: str, target_date: str) -> bool:
        """Check if event is relevant to the target date"""
        try:
            # Extract date from event data
            date_patterns = [
                r'(\d{4}-\d{2}-\d{2})',
                r'(\d{1,2}/\d{1,2}/\d{4})',
                r'(\d{1,2}-\d{1,2}-\d{4})'
            ]
            
            for pattern in date_patterns:
                match = re.search(pattern, event_data)
                if match:
                    event_date = match.group(1)
                    # Simple date comparison
                    return target_date in event_date or event_date in target_date
            
            # If no date found, assume relevant
            return True
            
        except:
            return True
    
    def _is_event_along_route(self, event_data: str, waypoints: List[Dict]) -> bool:
        """Check if event is along the route (simplified check)"""
        # For now, assume all events are along the route
        # In a real implementation, you'd check geographic proximity
        return True
    
    def _extract_location(self, event_data: str) -> str:
        """Extract location from event data"""
        # Look for location patterns
        location_patterns = [
            r'in\s+([A-Za-z\s]+)',
            r'at\s+([A-Za-z\s]+)',
            r'([A-Za-z\s]+),\s+Bangalore'
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, event_data)
            if match:
                return match.group(1).strip()
        
        return "Unknown location"
    
    def _extract_timestamp(self, event_data: str) -> str:
        """Extract timestamp from event data"""
        # Look for time patterns
        time_patterns = [
            r'(\d{1,2}:\d{2})',
            r'(\d{1,2}\s*(?:AM|PM))'
        ]
        
        for pattern in time_patterns:
            match = re.search(pattern, event_data)
            if match:
                return match.group(1)
        
        return "TBD"

class TrafficAnalysisTool(BaseTool):
    name = "analyze_traffic_conditions"
    description = "Analyze traffic conditions for a route. Input should be 'origin to destination' format with optional time (e.g., 'Koramangala to Whitefield' or 'Koramangala to Whitefield 14:00')."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            # Parse input
            parts = input.split(' to ')
            if len(parts) < 2:
                return "Error: Input should be 'origin to destination' format"
            
            origin = parts[0].strip()
            destination_part = parts[1].strip()
            
            # Check if time is included
            time_match = re.search(r'(\d{1,2}:\d{2})$', destination_part)
            time = time_match.group(1) if time_match else None
            destination = destination_part.replace(time, '').strip() if time else destination_part
            
            # Get route with traffic
            route_data = maps_api.get_directions(origin, destination)
            
            if route_data.get("api_status") == "success" and route_data.get("routes"):
                route = route_data["routes"][0]
                
                # Analyze traffic conditions
                normal_duration = route.get("duration", {}).get("value_minutes", 0)
                traffic_duration = route.get("duration_in_traffic", {}).get("value_minutes", normal_duration)
                
                traffic_analysis = {
                    "origin": origin,
                    "destination": destination,
                    "analysis_time": time or "current",
                    "normal_duration_minutes": normal_duration,
                    "traffic_duration_minutes": traffic_duration,
                    "traffic_delay_minutes": max(0, traffic_duration - normal_duration),
                    "traffic_condition": route.get("traffic_condition", "unknown"),
                    "traffic_severity": self._calculate_traffic_severity(normal_duration, traffic_duration),
                    "recommendations": self._generate_traffic_recommendations(normal_duration, traffic_duration, time),
                    "route_summary": route.get("summary", ""),
                    "timestamp": route_data.get("timestamp")
                }
                
                return json.dumps(traffic_analysis, indent=2)
            else:
                return f"Error analyzing traffic: {route_data.get('error', 'Unknown error')}"
                
        except Exception as e:
            return f"Error in traffic analysis: {str(e)}"
    
    def _calculate_traffic_severity(self, normal_duration: int, traffic_duration: int) -> str:
        """Calculate traffic severity level"""
        if normal_duration == 0:
            return "unknown"
        
        delay_percentage = (traffic_duration - normal_duration) / normal_duration * 100
        
        if delay_percentage < 10:
            return "light"
        elif delay_percentage < 30:
            return "moderate"
        elif delay_percentage < 50:
            return "heavy"
        else:
            return "severe"
    
    def _generate_traffic_recommendations(self, normal_duration: int, traffic_duration: int, time: str) -> List[str]:
        """Generate traffic recommendations"""
        recommendations = []
        
        delay_minutes = max(0, traffic_duration - normal_duration)
        
        if delay_minutes > 15:
            recommendations.append(f"Leave {delay_minutes} minutes early to account for traffic")
        
        if time and "14:00" in time or "15:00" in time or "16:00" in time:
            recommendations.append("This is peak hour traffic - consider alternative routes")
        
        if delay_minutes > 30:
            recommendations.append("Consider public transport or carpooling")
        
        if not recommendations:
            recommendations.append("Traffic conditions are normal")
        
        return recommendations

class LocationInfoTool(BaseTool):
    name = "get_location_details"
    description = "Get detailed information about a location including coordinates, address, and nearby amenities. Input should be the location name."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            location = input.strip()
            
            # Get location details from Google Maps
            location_data = maps_api.geocode_location(location)
            
            if location_data.get("api_status") == "success":
                return json.dumps(location_data, indent=2)
            else:
                return f"Error getting location details: {location_data.get('error', 'Unknown error')}"
                
        except Exception as e:
            return f"Error getting location details: {str(e)}"

class NearbyPlacesTool(BaseTool):
    name = "find_nearby_amenities"
    description = "Find nearby amenities like parking, restaurants, metro stations near a location. Input should be 'place_type location' (e.g., 'parking Whitefield')."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            # Parse input
            parts = input.strip().split(' ', 1)
            place_type = parts[0] if parts else "restaurant"
            location = parts[1] if len(parts) > 1 else "Bangalore"
            
            # Find nearby places
            places_data = maps_api.get_nearby_places(location, place_type)
            
            return json.dumps(places_data, indent=2)
            
        except Exception as e:
            return f"Error finding nearby places: {str(e)}"

# Tool collection for travel planning agent
TRAVEL_TOOLS = [
    RoutePlanningTool(),
    WeatherTool(),
    RouteEventFetcherTool(),  # New tool for fetching route events
    TrafficAnalysisTool(),
    LocationInfoTool(),
    NearbyPlacesTool()
]

if __name__ == "__main__":
    test_travel_tools() 