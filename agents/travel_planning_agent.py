#!/usr/bin/env python3
"""
Travel Planning Agent
Comprehensive journey planning with route analysis, weather, and event integration
"""

import json
import re
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from pydantic import BaseModel, Field

from langchain.agents import create_react_agent, AgentExecutor
from langchain.memory import ConversationBufferMemory
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage
from langchain.prompts import PromptTemplate

from tools.travel_tools import TRAVEL_TOOLS
from config import Config

class TravelRequest(BaseModel):
    source: str = Field(description="Starting location")
    destination: str = Field(description="Destination location")
    start_time: str = Field(description="Travel start time (YYYY-MM-DD HH:MM:SS)")
    events: Optional[List[str]] = Field(default=[], description="Optional list of specific events to consider (will be supplemented with database search)")

class TravelPlan(BaseModel):
    source: str
    destination: str
    departure_time: str
    arrival_time: str
    travel_duration: str
    route_summary: str
    weather_conditions: Dict[str, Any]
    events_along_route: List[Dict[str, Any]]
    recommendations: List[str]
    timeline: List[Dict[str, str]]
    total_score: float

class TravelPlanningAgent:
    """
    Comprehensive travel planning agent that analyzes:
    - Route planning and traffic
    - Weather conditions
    - Events along the route
    - Optimal timing recommendations
    """
    
    def __init__(self):
        """Initialize the travel planning agent"""
        
        # Initialize LLM
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=Config.GOOGLE_API_KEY,
            temperature=0.1,  # Low temperature for consistent planning
            max_tokens=2000
        )
        
        # Initialize memory for conversation continuity
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # Initialize ReAct agent
        self._setup_agent()
        

    
    def _setup_agent(self):
        """Setup the ReAct agent for travel planning"""
        
        # System prompt for travel planning
        self.system_prompt = PromptTemplate(
            input_variables=["tools", "tool_names", "input", "agent_scratchpad"],
            template="""You are an expert travel planning assistant for Bangalore city.

Your task is to create comprehensive travel plans by analyzing:
1. You are given a source and destination, and a start time.
2. Try to use weather forecast to get the weather at the destination, and at the source.
3. Events happening along the routes, fetch locations between source and destination.
4. Use Tools for findind reasonable events in the fetched_events database.
4. Optimal departure timing

AVAILABLE TOOLS:
{tools}

TOOL NAMES:
{tool_names}

CRITICAL WORKFLOW - FOLLOW EXACTLY:
1. Use get_route_planning ONCE to get route information
2. Use get_weather_forecast ONCE to get weather at destination and source
3. Use search_route_events ONCE to find events along the route
4. Use analyze_traffic_conditions ONCE to check traffic
5. Provide Final Answer with comprehensive plan

IMPORTANT RULES:
- Use each tool EXACTLY ONCE
- Do NOT repeat the same tool
- After using all tools, provide Final Answer
- Format: List[locations] for search_route_events

OUTPUT FORMAT:
Final Answer: Comprehensive travel plan with:
- Route: [distance, duration, traffic condition]
- Weather: [conditions at destination]
- Events: [list of events found along route]
- Time Recommendation: [start early/start after based on traffic and events]

Current request: {input}
{agent_scratchpad}"""
        )
        
        # Create ReAct agent
        self.agent = create_react_agent(
            llm=self.llm,
            tools=TRAVEL_TOOLS,
            prompt=self.system_prompt
        )
        
        # Create agent executor
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=TRAVEL_TOOLS,
            memory=self.memory,
            verbose=True,
            max_iterations=4,  # Reduced to prevent loops
            handle_parsing_errors=True
        )
    
    def plan_journey(self, request: TravelRequest) -> TravelPlan:
        """
        Create a comprehensive travel plan
        
        Args:
            request: TravelRequest with source, destination, start_time, events
            
        Returns:
            TravelPlan with complete journey analysis
        """
        try:
            # Create input prompt for the agent
            input_prompt = self._create_planning_prompt(request)
            
            # Execute agent
            result = self.agent_executor.invoke({"input": input_prompt})
            
            # Parse the result into structured format
            travel_plan = self._parse_agent_response(result["output"], request)
            
            return travel_plan
            
        except Exception as e:
            return self._create_fallback_plan(request, str(e))
    
    def plan_journey_with_conflict_events(self, request: TravelRequest, conflict_events: List[Dict[str, Any]]) -> TravelPlan:
        """
        Create a comprehensive travel plan using events from Real-Time Conflict Detector
        
        Args:
            request: TravelRequest with source, destination, start_time
            conflict_events: List of events from Real-Time Conflict Detector
            
        Returns:
            TravelPlan with complete journey analysis
        """
        try:
            # Create input prompt with conflict events
            input_prompt = self._create_planning_prompt_with_conflict_events(request, conflict_events)
            
            # Execute agent
            result = self.agent_executor.invoke({"input": input_prompt})
            
            # Parse the result into structured format
            travel_plan = self._parse_agent_response(result["output"], request)
            
            # Enhance with conflict events
            travel_plan.events_along_route = self._merge_conflict_events(travel_plan.events_along_route, conflict_events)
            
            return travel_plan
            
        except Exception as e:
            return self._create_fallback_plan(request, str(e))
    
    def _create_planning_prompt(self, request: TravelRequest) -> str:
        """Create the planning prompt for the agent"""
        
        # Get intermediate locations between source and destination
        intermediate_locations = self._get_intermediate_locations(request.source, request.destination)
        
        prompt = f"""
Create a comprehensive travel plan for this journey:

Source: {request.source}
Destination: {request.destination}
Start Time: {request.start_time}

CRITICAL INSTRUCTIONS:
1. Use get_route_planning ONCE to get route information
2. Use get_weather_forecast ONCE to get weather at destination and source
3. Use search_route_events ONCE with format: {intermediate_locations}
4. Use analyze_traffic_conditions ONCE to check traffic
5. Provide Final Answer with route, weather, events, and time recommendation only

DO NOT repeat any tool. Use each tool exactly once, then provide Final Answer.
ONLY include time recommendation (start early/start after) based on traffic and events analysis.

The search_route_events tool will fetch events from the database that might affect your travel.
"""
        
        return prompt
    
    def _get_intermediate_locations(self, source: str, destination: str) -> List[str]:
        """Get list of locations between source and destination using Google Maps API"""
        try:
            # Use Google Maps API to get route waypoints
            from real_apis.maps_api import RealGoogleMapsAPI
            maps_api = RealGoogleMapsAPI()
            
            # Get route data from Google Maps
            route_data = maps_api.get_directions(source, destination)
            
            if route_data.get("api_status") == "success" and route_data.get("routes"):
                route = route_data["routes"][0]
                waypoints = route.get("waypoints", [])
                
                # Extract location names from waypoints
                locations = [source]
                for waypoint in waypoints:
                    if isinstance(waypoint, dict) and "location" in waypoint:
                        location_name = waypoint["location"].get("name", "")
                        if location_name:
                            locations.append(location_name)
                locations.append(destination)
                
                return locations
            else:
                # Fallback to predefined routes if API fails
                return self._get_fallback_locations(source, destination)
                
        except Exception as e:
            # Fallback to predefined routes if API fails
            return self._get_fallback_locations(source, destination)
    
    def _get_fallback_locations(self, source: str, destination: str) -> List[str]:
        """Fallback method using predefined Bangalore routes"""
        # Common Bangalore locations and their intermediate points
        bangalore_routes = {
            ("Koramangala", "Whitefield"): ["HSR Layout", "Bellandur", "Marathahalli"],
            ("Koramangala", "Electronic City"): ["HSR Layout", "Bommanahalli", "Electronic City Phase 1"],
            ("Koramangala", "Airport"): ["HSR Layout", "Bellandur", "Marathahalli", "Hebbal", "Yelahanka"],
            ("Whitefield", "Electronic City"): ["Marathahalli", "Bommanahalli", "Electronic City Phase 1"],
            ("Whitefield", "Airport"): ["Marathahalli", "Hebbal", "Yelahanka"],
            ("Electronic City", "Airport"): ["Bommanahalli", "HSR Layout", "Bellandur", "Marathahalli", "Hebbal", "Yelahanka"],
            ("Indiranagar", "Koramangala"): ["Domlur", "HSR Layout"],
            ("Indiranagar", "Whitefield"): ["Domlur", "HSR Layout", "Bellandur", "Marathahalli"],
            ("Indiranagar", "Electronic City"): ["Domlur", "HSR Layout", "Bommanahalli"],
            ("Indiranagar", "Airport"): ["Domlur", "HSR Layout", "Bellandur", "Marathahalli", "Hebbal", "Yelahanka"]
        }
        
        # Normalize location names
        source_norm = source.split(',')[0].strip()
        dest_norm = destination.split(',')[0].strip()
        
        # Check for exact route match
        route_key = (source_norm, dest_norm)
        if route_key in bangalore_routes:
            return bangalore_routes[route_key]
        
        # Check reverse route
        reverse_route_key = (dest_norm, source_norm)
        if reverse_route_key in bangalore_routes:
            return list(reversed(bangalore_routes[reverse_route_key]))
        
        # Default: return source and destination
        return [source_norm, dest_norm]
    
    def _create_planning_prompt_with_conflict_events(self, request: TravelRequest, conflict_events: List[Dict[str, Any]]) -> str:
        """Create the planning prompt with events from Real-Time Conflict Detector"""
        
        # Format conflict events for the prompt
        events_text = ""
        if conflict_events:
            events_text = "\n\nCONFLICT EVENTS ALONG ROUTE (from Real-Time Conflict Detector):\n"
            for i, event in enumerate(conflict_events[:10], 1):  # Limit to top 10 events
                event_title = event.get("title", "Unknown Event")
                event_location = event.get("location", "Unknown Location")
                event_impact = event.get("impact_level", "medium")
                event_type = event.get("event_type", "general")
                conflict_severity = event.get("conflict_severity", "medium")
                
                events_text += f"{i}. {event_title} at {event_location} ({event_type}, impact: {event_impact}, severity: {conflict_severity})\n"
        
        prompt = f"""
Create a comprehensive travel plan for this journey:

Source: {request.source}
Destination: {request.destination}
Start Time: {request.start_time}

{events_text}

IMPORTANT: Use the provided conflict events from Real-Time Conflict Detector to analyze travel impact.
These events have already been identified as conflicts with user schedules, so they are highly relevant.

Please provide:
1. Route analysis with travel time and traffic conditions
2. Weather forecast at destination during travel time
3. Analysis of conflict events and their impact on travel
4. Impact analysis of discovered events on traffic and timing
5. Recommended departure time considering all factors
6. Detailed timeline with key milestones
7. Specific recommendations for this journey

Focus on how the conflict events will affect travel time and suggest optimal departure times.
"""
        return prompt
    
    def _merge_conflict_events(self, existing_events: List[Dict[str, Any]], conflict_events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Merge conflict events with existing events, avoiding duplicates"""
        merged_events = existing_events.copy()
        
        # Add conflict events, avoiding duplicates
        for conflict_event in conflict_events:
            # Check if event already exists
            is_duplicate = False
            for existing_event in merged_events:
                if (conflict_event.get("title") == existing_event.get("title") and
                    conflict_event.get("location") == existing_event.get("location")):
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                # Convert conflict event to travel event format
                travel_event = {
                    "title": conflict_event.get("title", "Unknown Event"),
                    "location": conflict_event.get("location", "Unknown Location"),
                    "event_type": conflict_event.get("event_type", "general"),
                    "impact_level": conflict_event.get("impact_level", "medium"),
                    "source": "Real-Time Conflict Detector",
                    "conflict_severity": conflict_event.get("conflict_severity", "medium"),
                    "estimated_delay": self._estimate_event_delay(conflict_event),
                    "description": conflict_event.get("description", ""),
                    "start_time": conflict_event.get("start_time", ""),
                    "end_time": conflict_event.get("end_time", "")
                }
                merged_events.append(travel_event)
        
        return merged_events
    
    def _estimate_event_delay(self, event: Dict[str, Any]) -> str:
        """Estimate travel delay based on event"""
        impact_level = event.get("impact_level", 2)
        event_type = event.get("event_type", "general")
        conflict_severity = event.get("conflict_severity", "medium")
        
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
        
        # Adjust based on impact level and conflict severity
        severity_multiplier = {
            "low": 0.5,
            "medium": 1.0,
            "high": 1.5,
            "critical": 2.0
        }
        
        multiplier = severity_multiplier.get(conflict_severity, 1.0)
        adjusted_delay = base_delay * impact_level * multiplier
        
        if adjusted_delay >= 60:
            return f"{int(adjusted_delay//60)}h {int(adjusted_delay%60)}m"
        else:
            return f"{int(adjusted_delay)}m"
    
    def _parse_agent_response(self, response: str, request: TravelRequest) -> TravelPlan:
        """Parse agent response into structured TravelPlan"""
        
        try:
            # Extract key information from response
            departure_time = self._extract_departure_time(response)
            arrival_time = self._extract_arrival_time(response)
            travel_duration = self._extract_travel_duration(response)
            route_summary = self._extract_route_summary(response)
            weather = self._extract_weather_info(response)
            events = self._extract_events_info(response)
            recommendations = self._extract_recommendations(response)
            timeline = self._extract_timeline(response)
            total_score = self._calculate_plan_score(response)
            
            travel_plan = TravelPlan(
                source=request.source,
                destination=request.destination,
                departure_time=departure_time,
                arrival_time=arrival_time,
                travel_duration=travel_duration,
                route_summary=route_summary,
                weather_conditions=weather,
                events_along_route=events,
                recommendations=recommendations,
                timeline=timeline,
                total_score=total_score
            )
            
            return travel_plan
            
        except Exception as e:
            return self._create_fallback_plan(request, "Response parsing error")
    
    def _extract_departure_time(self, response: str) -> str:
        """Extract recommended departure time"""
        match = re.search(r'depart(?:ure)?\s*(?:time)?[:\s]*(\d{1,2}:\d{2})', response, re.IGNORECASE)
        return match.group(1) if match else "TBD"
    
    def _extract_arrival_time(self, response: str) -> str:
        """Extract estimated arrival time"""
        match = re.search(r'arriv(?:al)?\s*(?:time)?[:\s]*(\d{1,2}:\d{2})', response, re.IGNORECASE)
        return match.group(1) if match else "TBD"
    
    def _extract_travel_duration(self, response: str) -> str:
        """Extract travel duration"""
        match = re.search(r'(\d+\s*(?:hours?|hrs?|mins?|minutes?))', response, re.IGNORECASE)
        return match.group(1) if match else "TBD"
    
    def _extract_route_summary(self, response: str) -> str:
        """Extract route summary"""
        # Look for route information
        lines = response.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in ['route', 'via', 'highway', 'road']):
                return line.strip()
        return "Route details available"
    
    def _extract_weather_info(self, response: str) -> Dict[str, Any]:
        """Extract weather information"""
        weather_info = {}
        
        # Extract temperature
        temp_match = re.search(r'(\d+)°C', response)
        if temp_match:
            weather_info['temperature'] = f"{temp_match.group(1)}°C"
        
        # Extract weather condition
        conditions = ['sunny', 'cloudy', 'rainy', 'partly cloudy', 'clear']
        for condition in conditions:
            if condition in response.lower():
                weather_info['condition'] = condition.title()
                break
        
        return weather_info
    
    def _extract_events_info(self, response: str) -> List[Dict[str, Any]]:
        """Extract events information"""
        events = []
        
        # Look for event patterns in response
        event_patterns = [
            r'(\w+\s+event[^.]*)',
            r'(\w+\s+conference[^.]*)',
            r'(\w+\s+festival[^.]*)',
            r'(\w+\s+concert[^.]*)'
        ]
        
        for pattern in event_patterns:
            matches = re.findall(pattern, response, re.IGNORECASE)
            for match in matches:
                events.append({
                    "title": match.strip(),
                    "impact": "medium",
                    "location": "Along route"
                })
        
        return events
    
    def _extract_recommendations(self, response: str) -> List[str]:
        """Extract recommendations"""
        recommendations = []
        
        # Look for recommendation patterns
        lines = response.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in ['recommend', 'suggest', 'advise', 'consider']):
                recommendations.append(line.strip())
        
        return recommendations[:5]  # Limit to top 5
    
    def _extract_timeline(self, response: str) -> List[Dict[str, str]]:
        """Extract timeline information"""
        timeline = []
        
        # Look for time patterns
        time_pattern = r'(\d{1,2}:\d{2})\s*[-–]\s*(.+)'
        matches = re.findall(time_pattern, response)
        
        for time, activity in matches:
            timeline.append({
                "time": time,
                "activity": activity.strip()
            })
        
        return timeline
    
    def _calculate_plan_score(self, response: str) -> float:
        """Calculate overall plan quality score"""
        score = 0.5  # Base score
        
        # Add points for completeness
        if 'departure' in response.lower():
            score += 0.1
        if 'arrival' in response.lower():
            score += 0.1
        if 'weather' in response.lower():
            score += 0.1
        if 'event' in response.lower():
            score += 0.1
        if 'recommend' in response.lower():
            score += 0.1
        
        return min(score, 1.0)
    

# Initialize the agent
travel_agent = TravelPlanningAgent()

def test_travel_agent():
    """Test the travel planning agent"""
    
    # Test request
    request = TravelRequest(
        source="Koramangala, Bangalore",
        destination="Whitefield, Bangalore",
        start_time="2025-08-15 14:00:00",
        events=["Tech conference at 16:00", "Dinner reservation at 19:00"]
    )
    
    # Get travel plan
    plan = travel_agent.plan_journey(request)
    
    return plan

if __name__ == "__main__":
    test_travel_agent() 