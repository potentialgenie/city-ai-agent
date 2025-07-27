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
4. Use Tools for finding reasonable events in the fetched_events database.
4. Optimal departure timing

AVAILABLE TOOLS:
{tools}

TOOL NAMES:
{tool_names}

CRITICAL: You MUST follow this EXACT format for every response:

Question: {input}
Thought: I need to think about what information is required
Action: tool_name
Action Input: input_for_tool
Observation: result_from_tool
... (repeat Thought/Action/Action Input/Observation as needed)
Thought: I now have enough information to answer
Final Answer: comprehensive_response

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
- If no events are found, explicitly state "No significant events found" and provide normal travel recommendations
- Always provide departure time recommendations based on traffic analysis
- NEVER generate mock data or fake responses
- ALWAYS use the actual tools to get real data

OUTPUT FORMAT:
Final Answer: Comprehensive travel plan with:
- Route: [distance, duration, traffic condition]
- Weather: [conditions at destination]
- Events: [list of events found along route OR "No significant events found"]
- Time Recommendation: [start early/start after based on traffic and events]
- Additional Recommendations: [specific advice for this journey]

Begin!

Question: {input}
Thought: {agent_scratchpad}"""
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
            # Extract data directly from tool outputs in the response
            route_data = self._extract_route_data_from_response(response)
            weather_data = self._extract_weather_data_from_response(response)
            events_data = self._extract_events_data_from_response(response)
            traffic_data = self._extract_traffic_data_from_response(response)
            
            # Build travel plan from extracted data
            departure_time = self._calculate_departure_time(request.start_time, traffic_data)
            arrival_time = self._calculate_arrival_time(departure_time, route_data)
            travel_duration = route_data.get('duration', {}).get('text', 'TBD') if route_data else 'TBD'
            route_summary = route_data.get('route_summary', 'Route details available') if route_data else 'Route details available'
            
            # Build weather conditions
            weather_conditions = {}
            if weather_data:
                if 'daily_forecasts' in weather_data and weather_data['daily_forecasts']:
                    today_forecast = weather_data['daily_forecasts'][0]
                    weather_conditions = {
                        'temperature': f"{today_forecast.get('temperature', {}).get('min', 'N/A')}°C - {today_forecast.get('temperature', {}).get('max', 'N/A')}°C",
                        'condition': today_forecast.get('weather', 'Unknown'),
                        'description': today_forecast.get('description', 'Unknown'),
                        'humidity': f"{today_forecast.get('humidity', 'N/A')}%",
                        'wind_speed': f"{today_forecast.get('wind_speed', 'N/A')} m/s"
                    }
            
            # Build events list
            events_along_route = []
            if events_data and events_data.get('grouped_events'):
                for impact_level, events in events_data['grouped_events'].items():
                    for event in events:
                        events_along_route.append({
                            'event': event.get('event', 'Unknown event'),
                            'impact': impact_level,
                            'time_impact': event.get('time_impact', 'Unknown'),
                            'location': event.get('location', 'Unknown')
                        })
            
            # Build recommendations
            recommendations = []
            if traffic_data:
                traffic_condition = traffic_data.get('traffic_condition', 'normal')
                if traffic_condition in ['heavy', 'moderate']:
                    recommendations.append("🚗 Start early due to traffic conditions")
                else:
                    recommendations.append("✅ Normal traffic conditions expected")
            
            if weather_data:
                recommendations.append("🌤️ Check weather conditions before departure")
            
            if not events_along_route:
                recommendations.append("📱 No significant events detected along your route")
            
            recommendations.extend([
                "⏰ Plan for standard travel time",
                "🚗 Consider alternative routes if needed",
                "📱 Monitor real-time traffic updates during travel"
            ])
            
            # Build timeline
            timeline = []
            if departure_time != "TBD" and arrival_time != "TBD":
                timeline = [
                    {"time": departure_time, "action": f"Depart from {request.source}"},
                    {"time": arrival_time, "action": f"Arrive at {request.destination}"}
                ]
            
            # Calculate score based on data completeness
            total_score = self._calculate_plan_score_from_data(route_data, weather_data, events_data, traffic_data)
            
            travel_plan = TravelPlan(
                source=request.source,
                destination=request.destination,
                departure_time=departure_time,
                arrival_time=arrival_time,
                travel_duration=travel_duration,
                route_summary=route_summary,
                weather_conditions=weather_conditions,
                events_along_route=events_along_route,
                recommendations=recommendations,
                timeline=timeline,
                total_score=total_score
            )
            
            return travel_plan
            
        except Exception as e:
            print(f"Error parsing agent response: {e}")
            return self._create_fallback_plan(request, f"Response parsing error: {str(e)}")
    
    def _extract_route_data_from_response(self, response: str) -> Dict[str, Any]:
        """Extract route data from agent response"""
        try:
            # Look for route planning tool output
            import json
            route_pattern = r'get_route_planning.*?(\{.*?\})'
            match = re.search(route_pattern, response, re.DOTALL)
            if match:
                route_json = match.group(1)
                return json.loads(route_json)
        except Exception as e:
            print(f"Error extracting route data: {e}")
        return {}
    
    def _extract_weather_data_from_response(self, response: str) -> Dict[str, Any]:
        """Extract weather data from agent response"""
        try:
            # Look for weather forecast tool output
            import json
            weather_pattern = r'get_weather_forecast.*?(\{.*?\})'
            match = re.search(weather_pattern, response, re.DOTALL)
            if match:
                weather_json = match.group(1)
                return json.loads(weather_json)
        except Exception as e:
            print(f"Error extracting weather data: {e}")
        return {}
    
    def _extract_events_data_from_response(self, response: str) -> Dict[str, Any]:
        """Extract events data from agent response"""
        try:
            # Look for route events tool output
            import json
            events_pattern = r'fetch_route_events.*?(\{.*?\})'
            match = re.search(events_pattern, response, re.DOTALL)
            if match:
                events_json = match.group(1)
                return json.loads(events_json)
        except Exception as e:
            print(f"Error extracting events data: {e}")
        return {}
    
    def _extract_traffic_data_from_response(self, response: str) -> Dict[str, Any]:
        """Extract traffic data from agent response"""
        try:
            # Look for traffic analysis tool output
            import json
            traffic_pattern = r'analyze_traffic_conditions.*?(\{.*?\})'
            match = re.search(traffic_pattern, response, re.DOTALL)
            if match:
                traffic_json = match.group(1)
                return json.loads(traffic_json)
        except Exception as e:
            print(f"Error extracting traffic data: {e}")
        return {}
    
    def _calculate_departure_time(self, start_time: str, traffic_data: Dict[str, Any]) -> str:
        """Calculate recommended departure time based on traffic"""
        try:
            from datetime import datetime, timedelta
            # Parse start time
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            
            # Get route duration from traffic data
            duration_minutes = traffic_data.get('traffic_duration_minutes', 30)
            
            # Calculate departure time (arrive 10 minutes early)
            arrival_time = start_dt - timedelta(minutes=10)
            departure_time = arrival_time - timedelta(minutes=duration_minutes)
            
            return departure_time.strftime("%H:%M")
        except Exception as e:
            print(f"Error calculating departure time: {e}")
            return "TBD"
    
    def _calculate_arrival_time(self, departure_time: str, route_data: Dict[str, Any]) -> str:
        """Calculate arrival time based on departure and route duration"""
        try:
            if departure_time == "TBD":
                return "TBD"
            
            from datetime import datetime, timedelta
            # Parse departure time (assuming today's date)
            today = datetime.now().date()
            departure_dt = datetime.combine(today, datetime.strptime(departure_time, "%H:%M").time())
            
            # Get duration from route data
            duration_minutes = route_data.get('duration', {}).get('value_minutes', 30)
            
            # Calculate arrival time
            arrival_dt = departure_dt + timedelta(minutes=duration_minutes)
            
            return arrival_dt.strftime("%H:%M")
        except Exception as e:
            print(f"Error calculating arrival time: {e}")
            return "TBD"
    
    def _calculate_plan_score_from_data(self, route_data: Dict[str, Any], weather_data: Dict[str, Any], 
                                       events_data: Dict[str, Any], traffic_data: Dict[str, Any]) -> float:
        """Calculate plan score based on data completeness"""
        score = 0.0
        
        if route_data:
            score += 0.3
        if weather_data:
            score += 0.2
        if events_data:
            score += 0.2
        if traffic_data:
            score += 0.3
            
        return min(score, 1.0)
    
    def _create_fallback_plan(self, request: TravelRequest, error_message: str = "") -> TravelPlan:
        """Create a fallback travel plan when the agent fails or no events are found"""
        try:
            # Get basic route information using Google Maps API
            from real_apis.maps_api import RealGoogleMapsAPI
            maps_api = RealGoogleMapsAPI()
            
            route_data = maps_api.get_directions(request.source, request.destination)
            
            # Extract basic route info
            if route_data.get("api_status") == "success" and route_data.get("routes"):
                route = route_data["routes"][0]
                distance = route.get("distance", {}).get("text", "Unknown")
                duration = route.get("duration", {}).get("text", "Unknown")
                route_summary = f"Route via {route.get('summary', 'main roads')}"
            else:
                distance = "Unknown"
                duration = "Unknown"
                route_summary = f"Route from {request.source} to {request.destination}"
            
            # Get weather information
            from real_apis.weather_api import RealWeatherAPI
            weather_api = RealWeatherAPI()
            
            weather_data = weather_api.get_current_weather(request.destination)
            weather_conditions = {
                "temperature": weather_data.get("temperature", "Unknown"),
                "condition": weather_data.get("condition", "Unknown"),
                "humidity": weather_data.get("humidity", "Unknown")
            }
            
            # Calculate estimated times
            start_time = datetime.fromisoformat(request.start_time.replace('Z', '+00:00'))
            
            # Estimate travel duration (default 45 minutes if not available)
            if duration != "Unknown":
                # Parse duration like "45 mins" or "1 hour 30 mins"
                duration_parts = duration.split()
                if "hour" in duration:
                    hours = int(duration_parts[0])
                    minutes = int(duration_parts[2]) if len(duration_parts) > 2 else 0
                else:
                    hours = 0
                    minutes = int(duration_parts[0])
                travel_minutes = hours * 60 + minutes
            else:
                travel_minutes = 45  # Default estimate
            
            departure_time = start_time.strftime("%H:%M")
            arrival_time = (start_time + timedelta(minutes=travel_minutes)).strftime("%H:%M")
            travel_duration = f"{travel_minutes} minutes"
            
            # Create appropriate recommendations based on whether events were found
            if "no events" in error_message.lower() or "no significant events" in error_message.lower():
                recommendations = [
                    "✅ No significant events detected along your route",
                    "🚗 Normal traffic conditions expected",
                    f"⏰ Estimated travel time: {travel_duration}",
                    "🌤️ Check weather conditions before departure",
                    "📱 Monitor real-time traffic updates during travel"
                ]
            else:
                recommendations = [
                    "⚠️ Unable to fetch complete event information",
                    f"⏰ Estimated travel time: {travel_duration}",
                    "🌤️ Check weather conditions before departure",
                    "📱 Monitor real-time traffic updates during travel",
                    "🔍 Consider checking local event calendars manually"
                ]
            
            # Create timeline
            timeline = [
                {"time": departure_time, "activity": f"Depart from {request.source}"},
                {"time": arrival_time, "activity": f"Arrive at {request.destination}"}
            ]
            
            # Calculate score based on available information
            score = 0.6  # Base score for fallback plan
            if distance != "Unknown":
                score += 0.2
            if weather_conditions.get("temperature") != "Unknown":
                score += 0.2
            
            return TravelPlan(
                source=request.source,
                destination=request.destination,
                departure_time=departure_time,
                arrival_time=arrival_time,
                travel_duration=travel_duration,
                route_summary=route_summary,
                weather_conditions=weather_conditions,
                events_along_route=[],  # Empty list for no events
                recommendations=recommendations,
                timeline=timeline,
                total_score=min(score, 1.0)
            )
            
        except Exception as e:
            # Ultimate fallback if everything fails
            return TravelPlan(
                source=request.source,
                destination=request.destination,
                departure_time="TBD",
                arrival_time="TBD",
                travel_duration="TBD",
                route_summary=f"Route from {request.source} to {request.destination}",
                weather_conditions={"error": "Weather data unavailable"},
                events_along_route=[],
                recommendations=[
                    "⚠️ Unable to generate complete travel plan",
                    "🔍 Please check route manually",
                    "📱 Monitor traffic conditions",
                    "🌤️ Check weather forecast"
                ],
                timeline=[],
                total_score=0.3
            )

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