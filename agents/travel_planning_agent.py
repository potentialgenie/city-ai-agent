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
            model="gemini-2.0-flash-exp",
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
        
        print("🚗 Travel Planning Agent initialized")
    
    def _setup_agent(self):
        """Setup the ReAct agent for travel planning"""
        
        # System prompt for travel planning
        self.system_prompt = PromptTemplate(
            input_variables=["tools", "tool_names", "input", "agent_scratchpad"],
            template="""You are an expert travel planning assistant for Bangalore city.

Your task is to create comprehensive travel plans by analyzing:
1. Route planning and traffic conditions
2. Weather at destination
3. Events happening along the route
4. Optimal departure timing

AVAILABLE TOOLS:
{tools}

TOOL NAMES:
{tool_names}

TRAVEL PLANNING WORKFLOW:
1. Get route information (distance, time, traffic)
2. Check weather at destination during travel time
3. Search for events along the route that might affect travel
4. Analyze how events impact traffic and timing
5. Provide optimal departure time and recommendations
6. Create a detailed timeline

OUTPUT FORMAT:
Provide a comprehensive travel plan with:
- Route details and travel time
- Weather conditions
- Events found along the route
- Impact analysis of events on travel
- Recommended departure time
- Timeline with key milestones
- Specific recommendations

Use this format:
Thought: Let me analyze this travel request step by step
Action: tool_name
Action Input: input_data
Observation: tool_result
... (repeat for all needed tools)
Final Answer: Comprehensive travel plan with all details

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
            max_iterations=8,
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
            print(f"🗺️ Planning journey: {request.source} → {request.destination}")
            print(f"⏰ Start time: {request.start_time}")
            print(f"📅 Events: {len(request.events)} events to consider")
            
            # Create input prompt for the agent
            input_prompt = self._create_planning_prompt(request)
            
            # Execute agent
            result = self.agent_executor.invoke({"input": input_prompt})
            
            # Parse the result into structured format
            travel_plan = self._parse_agent_response(result["output"], request)
            
            print(f"✅ Travel plan created successfully")
            return travel_plan
            
        except Exception as e:
            print(f"❌ Error in travel planning: {e}")
            return self._create_fallback_plan(request, str(e))
    
    def _create_planning_prompt(self, request: TravelRequest) -> str:
        """Create the planning prompt for the agent"""
        
        # IMPORTANT: Use the fetch_route_events tool to get events that might affect travel
        # This tool will search the database for events along the route and estimate time impact
        # Format: source|destination|start_date|start_time (e.g., "Koramangala|Whitefield|2025-08-15|09:00")
        
        prompt = f"""
Create a comprehensive travel plan for this journey:

Source: {request.source}
Destination: {request.destination}
Start Time: {request.start_time}

IMPORTANT: You must search for events along this route using the search_route_events tool.
Do not rely on any pre-provided events - fetch them from the database.

Please provide:
1. Route analysis with travel time and traffic conditions
2. Weather forecast at destination during travel time
3. Events found along the route using semantic search (MUST use search_route_events tool)
4. Impact analysis of discovered events on traffic and timing
5. Recommended departure time considering all factors
6. Detailed timeline with key milestones
7. Specific recommendations for this journey

Make sure to use the search_route_events tool to find relevant events along the route.
"""
        return prompt
    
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
            
            # Calculate overall score
            total_score = self._calculate_plan_score(response)
            
            return TravelPlan(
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
            
        except Exception as e:
            print(f"Warning: Error parsing agent response: {e}")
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
    
    def _create_fallback_plan(self, request: TravelRequest, error: str) -> TravelPlan:
        """Create a fallback plan when agent fails"""
        return TravelPlan(
            source=request.source,
            destination=request.destination,
            departure_time="TBD",
            arrival_time="TBD",
            travel_duration="TBD",
            route_summary="Route analysis failed",
            weather_conditions={"error": error},
            events_along_route=[],
            recommendations=["Please try again or contact support"],
            timeline=[],
            total_score=0.0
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
    
    print("🧪 Testing Travel Planning Agent")
    print("=" * 50)
    
    # Get travel plan
    plan = travel_agent.plan_journey(request)
    
    # Print results
    print(f"\n🗺️ Travel Plan:")
    print(f"From: {plan.source}")
    print(f"To: {plan.destination}")
    print(f"Departure: {plan.departure_time}")
    print(f"Arrival: {plan.arrival_time}")
    print(f"Duration: {plan.travel_duration}")
    print(f"Route: {plan.route_summary}")
    print(f"Weather: {plan.weather_conditions}")
    print(f"Events: {len(plan.events_along_route)} found")
    print(f"Score: {plan.total_score:.2f}")
    
    print(f"\n📋 Timeline:")
    for item in plan.timeline:
        print(f"  {item['time']} - {item['activity']}")
    
    print(f"\n💡 Recommendations:")
    for rec in plan.recommendations:
        print(f"  • {rec}")

if __name__ == "__main__":
    test_travel_agent() 