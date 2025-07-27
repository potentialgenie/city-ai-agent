#!/usr/bin/env python3
"""
Route Event Fetcher Tool
Fetches events from database for routes A to B and estimates travel impact
"""

import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, Any, List
from langchain.tools import BaseTool
from pydantic import BaseModel, Field

from vector_db.vector_store import CityVectorStore
from config import Config

# Global vector store
_route_vector_store = None

def _get_vector_store():
    """Get or initialize vector store"""
    global _route_vector_store
    
    if _route_vector_store is None:
        _route_vector_store = CityVectorStore()
    
    return _route_vector_store

class SingleInput(BaseModel):
    input: str = Field(description="Input parameter for the tool")

class RouteEventFetcherTool(BaseTool):
    name = "fetch_route_events"
    description = "Fetch events from database for route A to B. Input: 'source|destination|start_date|start_time'. Returns events with time impact estimates."
    args_schema = SingleInput
    
    def __init__(self):
        super().__init__()
        print("🗺️ Route Event Fetcher Tool initialized")
    
    def _run(self, input: str) -> str:
        try:
            # Get vector store
            vector_store = _get_vector_store()
            print(input)
            
            # Parse input
            parts = input.split('|')
            if len(parts) < 4:
                return "Error: Input should be 'source|destination|start_date|start_time'"
            
            source = parts[0].strip()
            destination = parts[1].strip()
            start_date = parts[2].strip()
            start_time = parts[3].strip()
            
            # Fetch events from database
            events = self._fetch_events_from_db(vector_store, source, destination, start_date)
            
            # Group events by impact and location
            grouped_events = self._group_events_by_impact(events, source, destination, start_date, start_time)
            
            # Calculate total impact
            total_impact = self._calculate_total_impact(grouped_events)
            
            # Check if we found any events
            if not events:
                result = {
                    "route": f"{source} → {destination}",
                    "travel_date": start_date,
                    "travel_time": start_time,
                    "events_found": 0,
                    "total_time_impact": "0m",
                    "grouped_events": {
                        "high_impact": [],
                        "medium_impact": [],
                        "low_impact": []
                    },
                    "status": "no_events_found",
                    "message": "No significant events found along the route for the specified date and time.",
                    "recommendations": [
                        "✅ No significant events detected along your route",
                        "🚗 Normal traffic conditions expected",
                        "⏰ Standard travel time estimates apply",
                        "🌤️ Check weather conditions before departure",
                        "📱 Monitor real-time traffic updates during travel"
                    ]
                }
            else:
                result = {
                    "route": f"{source} → {destination}",
                    "travel_date": start_date,
                    "travel_time": start_time,
                    "events_found": len(events),
                    "total_time_impact": total_impact,
                    "grouped_events": grouped_events,
                    "status": "events_found",
                    "recommendations": self._generate_recommendations(grouped_events, total_impact)
                }
            
            return json.dumps(result, indent=2)
            
        except Exception as e:
            return f"Error fetching route events: {str(e)}"
    
    def _fetch_events_from_db(self, vector_store: CityVectorStore, source: str, destination: str, start_date: str) -> List[Dict]:
        """Fetch events from database that might affect the route"""
        try:
            # Search queries for different event types
            search_queries = [
                f"events {source}",
                f"events {destination}",
                "traffic construction",
                "road closure",
                "festival celebration",
                "conference meeting",
                "marathon race",
                "concert show"
                "future events"
            ]
            
            all_events = []
            
            for query in search_queries:
                results = vector_store.search_similar(query, k=5)
                
                for document, score in results:
                    event_data = document.get("content", "")
                    if self._is_event_relevant(event_data, source, destination, start_date):
                        event = {
                            "content": event_data,
                            "similarity_score": float(score),
                            "search_query": query,
                            "location": self._extract_location(event_data),
                            "event_type": self._classify_event_type(event_data),
                            "impact_level": self._assess_impact(event_data)
                        }
                        all_events.append(event)
            
            # Remove duplicates
            unique_events = []
            seen_content = set()
            for event in all_events:
                content_hash = hash(event["content"])
                if content_hash not in seen_content:
                    unique_events.append(event)
                    seen_content.add(content_hash)
            
            return unique_events
            
        except Exception as e:
            print(f"Error fetching events: {e}")
            return []
    
    def _is_event_relevant(self, event_content: str, source: str, destination: str, start_date: str) -> bool:
        """Check if event is relevant to the route and date"""
        content_lower = event_content.lower()
        
        # Check if mentions route locations
        source_area = source.split(',')[0].strip().lower()
        dest_area = destination.split(',')[0].strip().lower()
        
        route_areas = [
            source_area, dest_area,

        ]
        
        for area in route_areas:
            if area in content_lower:
                return True
        
        # Check if it's a high impact event
        high_impact_words = ["traffic", "construction", "roadblock", "closure", "marathon", "festival"]
        for word in high_impact_words:
            if word in content_lower:
                return True
        
        return False
    
    def _extract_location(self, content: str) -> str:
        """Extract location from event content"""
        content_lower = content.lower()
        
        bangalore_areas = [
            "koramangala", "whitefield", "indiranagar", "electronic city",
            "hsr layout", "mg road", "jayanagar", "banashankari"
        ]
        
        for area in bangalore_areas:
            if area in content_lower:
                return area.title()
        
        return "Bangalore"
    
    def _classify_event_type(self, content: str) -> str:
        """Classify the type of event"""
        content_lower = content.lower()
        
        if any(word in content_lower for word in ["traffic", "construction", "roadblock"]):
            return "infrastructure"
        elif any(word in content_lower for word in ["festival", "celebration", "party"]):
            return "cultural"
        elif any(word in content_lower for word in ["conference", "meeting", "seminar"]):
            return "business"
        elif any(word in content_lower for word in ["marathon", "race", "sports"]):
            return "sports"
        elif any(word in content_lower for word in ["concert", "show", "music"]):
            return "entertainment"
        else:
            return "general"
    
    def _assess_impact(self, content: str) -> int:
        """Assess impact level (1-5, 5 being highest)"""
        content_lower = content.lower()
        
        if any(word in content_lower for word in ["major", "heavy", "severe", "roadblock", "closure"]):
            return 5
        elif any(word in content_lower for word in ["construction", "marathon", "festival"]):
            return 4
        elif any(word in content_lower for word in ["traffic", "congestion", "delay"]):
            return 3
        elif any(word in content_lower for word in ["event", "meeting", "conference"]):
            return 2
        else:
            return 1
    
    def _group_events_by_impact(self, events: List[Dict], source: str, destination: str, start_date: str, start_time: str) -> Dict:
        """Group events by impact level and estimate time effects"""
        grouped = {
            "high_impact": [],
            "medium_impact": [],
            "low_impact": []
        }
        
        for event in events:
            impact = event["impact_level"]
            
            # Estimate time impact based on event type and level
            time_impact = self._estimate_time_impact(event, start_date, start_time)
            event["estimated_delay"] = time_impact
            
            if impact >= 4:
                grouped["high_impact"].append(event)
            elif impact >= 2:
                grouped["medium_impact"].append(event)
            else:
                grouped["low_impact"].append(event)
        
        return grouped
    
    def _estimate_time_impact(self, event: Dict, start_date: str, start_time: str) -> str:
        """Estimate how much time the event will add to travel"""
        event_type = event["event_type"]
        impact_level = event["impact_level"]
        
        # Base delays in minutes
        base_delays = {
            "infrastructure": 30,
            "sports": 45,
            "cultural": 20,
            "business": 15,
            "entertainment": 25,
            "general": 10
        }
        
        base_delay = base_delays.get(event_type, 15)
        
        # Adjust based on impact level
        adjusted_delay = base_delay * impact_level
        
        if adjusted_delay >= 60:
            return f"{adjusted_delay//60}h {adjusted_delay%60}m"
        else:
            return f"{adjusted_delay}m"
    
    def _calculate_total_impact(self, grouped_events: Dict) -> str:
        """Calculate total time impact"""
        total_minutes = 0
        
        for category in grouped_events.values():
            for event in category:
                delay_str = event["estimated_delay"]
                if "h" in delay_str:
                    hours, minutes = delay_str.split("h")
                    total_minutes += int(hours) * 60 + int(minutes.strip().replace("m", ""))
                else:
                    total_minutes += int(delay_str.replace("m", ""))
        
        if total_minutes >= 60:
            return f"{total_minutes//60}h {total_minutes%60}m"
        else:
            return f"{total_minutes}m"
    
    def _generate_recommendations(self, grouped_events: Dict, total_impact: str) -> List[str]:
        """Generate travel recommendations based on events"""
        recommendations = []
        
        if grouped_events["high_impact"]:
            recommendations.append("⚠️ High impact events detected - consider alternative routes or timing")
        
        if grouped_events["medium_impact"]:
            recommendations.append("📅 Medium impact events - plan for extra travel time")
        
        if total_impact != "0m":
            recommendations.append(f"⏰ Total estimated delay: {total_impact}")
        
        if not any(grouped_events.values()):
            recommendations.append("✅ No significant events detected - normal travel conditions expected")
        
        return recommendations

def test_route_event_fetcher():
    """Test the route event fetcher tool"""
    
    print("🧪 Testing Route Event Fetcher Tool")
    print("=" * 50)
    
    tool = RouteEventFetcherTool()
    
    test_input = "Koramangala|Whitefield|2025-08-15|09:00"
    print(f"Testing with input: {test_input}")
    
    result = tool._run(test_input)
    print(f"Result: {result[:500]}...")

if __name__ == "__main__":
    test_route_event_fetcher() 