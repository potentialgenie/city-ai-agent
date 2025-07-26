#!/usr/bin/env python3
"""
Query Router for Hybrid Agent Architecture
Uses LLM to analyze user queries and extract structured information
"""

from typing import Dict, Any, Optional
import json
from datetime import datetime
from langchain_google_genai import ChatGoogleGenerativeAI
from config import Config
from real_apis.maps_api import RealGoogleMapsAPI
from real_apis.weather_api import RealWeatherAPI

class QueryRouter:
    """
    Intelligent query router that analyzes user input to determine:
    - Query type (conversational vs data-needed)
    - Location extraction and spell correction
    - Tool requirements
    """
    
    def __init__(self):
        """Initialize the router with Gemini LLM and real APIs"""
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-lite",
            google_api_key=Config.GOOGLE_API_KEY,
            temperature=0.1,  # Low temperature for consistent analysis
            max_tokens=500
        )
        
        # Initialize real APIs
        self.maps_api = RealGoogleMapsAPI()
        self.weather_api = RealWeatherAPI()
        
        # Known Bangalore locations for spell correction
        self.bangalore_locations = [
            "Koramangala", "Indiranagar", "Whitefield", "Electronic City",
            "Jayanagar", "Banashankari", "HSR Layout", "Marathahalli",
            "Hebbal", "Silk Board", "BTM Layout", "JP Nagar", "Rajajinagar",
            "Malleswaram", "Frazer Town", "Ulsoor", "Cunningham Road",
            "MG Road", "Brigade Road", "Commercial Street", "Chickpet",
            "Majestic", "City Railway Station", "Kempegowda International Airport",
            "Bangalore", "Bengaluru", "Electronic City Phase 1", "Electronic City Phase 2",
            "Sarjapur Road", "Outer Ring Road", "Airport Road", "Hosur Road"
        ]
    
    def analyze_query(self, user_query: str) -> Dict[str, Any]:
        """
        Analyze user query and extract structured information
        
        Args:
            user_query: Raw user input
            
        Returns:
            Dictionary with analysis results
        """
        try:
            # Create analysis prompt
            analysis_prompt = self._create_analysis_prompt(user_query)
            
            # Get LLM analysis
            result = self.llm.invoke(analysis_prompt)
            response_text = result.content if hasattr(result, 'content') else str(result)
            
            # Parse the response
            analysis = self._parse_analysis_response(response_text, user_query)
            
            # If location is detected, get coordinates using Maps API
            # if analysis.get("location"):
            #     coordinates = self._get_coordinates_for_location(analysis["location"])
            #     analysis["coordinates"] = coordinates
            
            # Add metadata
            analysis.update({
                "original_query": user_query,
                "analysis_timestamp": datetime.now().isoformat(),
                "router_version": "1.0"
            })
            
            return analysis
            
        except Exception as e:
            # Fallback analysis if LLM fails
            return self._create_fallback_analysis(user_query, str(e))
    
    def _create_analysis_prompt(self, user_query: str) -> str:
        """Create the LLM prompt for query analysis"""
        
        locations_list = ", ".join(self.bangalore_locations[:15])  # First 15 for brevity
        
        prompt = f"""
You are a query analyzer for a Bangalore City AI Agent. Analyze this user query and provide structured information.

USER QUERY: "{user_query}"

IMPORTANT RULE: For any user query that mentions a location, the system will automatically fetch the coordinates for that location using the Maps API before making any downstream API calls (weather, places, etc.). This ensures accurate data retrieval using precise coordinates rather than location names.

Analyze and respond with EXACT JSON format:

{{
    "query_type": "conversational|data_needed",
    "location": "list of locations in the query ",
    "corrected_query": "spell_corrected_version",
    "needs_tools": "likely|unlikely",
    "query_intent": "weather|traffic|restaurants|events|general|greeting",
    "confidence": 0.85
}}

ANALYSIS RULES:

1. **Query Type**:
   - "conversational": Greetings, thanks, how are you, general chat
   - "data_needed": Requires real-time data (weather, traffic, places, news)

2. **Location**: Extract Bangalore area mentioned. Known locations include:
   {locations_list}, and more...
   
   If misspelled, correct it (e.g., "koramanagla" → "Koramangala")
   If no location mentioned, use null
   
   NOTE: When a location is detected, the system will automatically:
   - Fetch coordinates using Google Maps Geocoding API
   - Use those coordinates for weather, places, and other API calls
   - This ensures more accurate results than using location names

3. **Corrected Query**: Fix spelling, grammar, make it clearer

4. **Needs Tools**: 
   - "likely": Needs real-time data (weather, traffic, places)
   - "unlikely": Can answer from knowledge/conversation

5. **Query Intent**: Primary purpose of the query

6. **Confidence**: 0.0 to 1.0 how certain you are

EXAMPLES:

Query: "How are you doing?"
Response: {{"query_type": "conversational", "location": null, "corrected_query": "How are you doing?", "needs_tools": "unlikely", "query_intent": "greeting", "confidence": 0.95}}

Query: "whats the weather in koramanagla today?"
Response: {{"query_type": "data_needed", "location": "Koramangala", "corrected_query": "What's the weather in Koramangala today?", "needs_tools": "likely", "query_intent": "weather", "confidence": 0.90}}

Query: "find good restaurants near indiranagar"
Response: {{"query_type": "data_needed", "location": "Indiranagar", "corrected_query": "Find good restaurants near Indiranagar", "needs_tools": "likely", "query_intent": "restaurants", "confidence": 0.88}}

Now analyze the user query and respond with JSON only:
"""
        
        return prompt
    
    def _parse_analysis_response(self, response_text: str, original_query: str) -> Dict[str, Any]:
        """Parse LLM response into structured analysis"""
        
        try:
            # Try to extract JSON from response
            import re
            print(f"hii2 .. \n {response_text}")
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            
            if json_match:
                json_str = json_match.group()
                analysis = json.loads(json_str)
                
                # Validate and clean analysis
                analysis = self._validate_analysis(analysis, original_query)
                return analysis
            else:
                # If no JSON found, create fallback
                return self._create_simple_analysis(original_query)
                
        except json.JSONDecodeError:
            # If JSON parsing fails, create fallback
            return self._create_simple_analysis(original_query)
    
    def _validate_analysis(self, analysis: Dict[str, Any], original_query: str) -> Dict[str, Any]:
        """Validate and clean the analysis results"""
        
        # Ensure required fields exist
        defaults = {
            "query_type": "data_needed",
            "location": None,
            "corrected_query": original_query,
            "needs_tools": "likely",
            "query_intent": "general",
            "confidence": 0.5
        }
        
        for field, default_value in defaults.items():
            if field not in analysis:
                analysis[field] = default_value
        
        # Validate query_type
        if analysis["query_type"] not in ["conversational", "data_needed"]:
            analysis["query_type"] = "data_needed"
        
        # # Validate location against known locations
        if analysis["location"]:
            corrected_location = self._correct_location_spelling(analysis["location"])
            analysis["location"] = corrected_location
        
        # Validate needs_tools
        if analysis["needs_tools"] not in ["likely", "unlikely"]:
            analysis["needs_tools"] = "likely"
        
        # Validate confidence
        try:
            confidence = float(analysis["confidence"])
            analysis["confidence"] = max(0.0, min(1.0, confidence))
        except (ValueError, TypeError):
            analysis["confidence"] = 0.5
        
        return analysis
    
    def _correct_location_spelling(self, location: str) -> Optional[str]:
        """Use LLM to correct location spelling for Bangalore areas"""
        
        if not location:
            return None
        
        # Quick exact match first (optimization)
        for known_location in self.bangalore_locations:
            if location.lower() == known_location.lower():
                return known_location
        
        # Let LLM handle spelling correction
        try:
            correction_prompt = f"""
You are a location spell-checker for Bangalore city areas.

TASK: Correct the spelling of this location name if it's misspelled, or return it unchanged if correct.

INPUT LOCATION: "{location}"

RULES:
1. If the input matches a known location exactly, return it as-is
2. If it's a common misspelling of a known location, return the correct spelling
3. If it's not a Bangalore location or unknown, return the original input
4. Only return the corrected location name, nothing else

EXAMPLES:
Input: "koramanagla" → Output: "Koramangala"
Input: "indiranagr" → Output: "Indiranagar"  
Input: "whitefld" → Output: "Whitefield"
Input: "Mumbai" → Output: "Mumbai" (not Bangalore)
Input: "HSR" → Output: "HSR Layout"

INPUT: "{location}"
OUTPUT:"""

            result = self.llm.invoke(correction_prompt)
            corrected = result.content.strip() if hasattr(result, 'content') else str(result).strip()
            
            # Clean the response (remove quotes, extra text)
            corrected = corrected.replace('"', '').replace("'", "").strip()
            
            # If LLM returned something reasonable, use it
            if corrected and len(corrected) < 50:  # Sanity check
                return corrected
            else:
                return location.title()
                
        except Exception as e:
            print(f"Warning: LLM location correction failed for '{location}': {e}")
            return location.title()
    
    def _create_simple_analysis(self, query: str) -> Dict[str, Any]:
        """Create simple rule-based analysis as fallback"""
        
        query_lower = query.lower()
        
        # Simple conversational detection
        conversational_keywords = ["hi", "hello", "how are you", "thanks", "thank you", "bye", "goodbye"]
        is_conversational = any(keyword in query_lower for keyword in conversational_keywords)
        
        # Simple location extraction
        location = None
        for loc in self.bangalore_locations:
            if loc.lower() in query_lower:
                location = loc
                break
        
        # Simple intent detection
        intent = "general"
        if any(word in query_lower for word in ["weather", "temperature", "rain", "sunny"]):
            intent = "weather"
        elif any(word in query_lower for word in ["traffic", "jam", "congestion", "route"]):
            intent = "traffic"
        elif any(word in query_lower for word in ["restaurant", "food", "eat", "cafe"]):
            intent = "restaurants"
        elif is_conversational:
            intent = "greeting"
        
        return {
            "query_type": "conversational" if is_conversational else "data_needed",
            "location": location,
            "corrected_query": query,
            "needs_tools": "unlikely" if is_conversational else "likely",
            "query_intent": intent,
            "confidence": 0.6
        }
    
    def _create_fallback_analysis(self, query: str, error: str) -> Dict[str, Any]:
        """Create fallback analysis when LLM fails"""
        
        fallback = self._create_simple_analysis(query)
        fallback.update({
            "analysis_error": error,
            "analysis_method": "fallback_rules",
            "confidence": 0.3
        })
        
        return fallback

    def get_weather_by_coordinates(self, coordinates: Dict[str, float]) -> Optional[Dict[str, Any]]:
        """
        Get weather using coordinates via the real Weather API
        
        Args:
            coordinates: Dictionary with lat and lng
            
        Returns:
            Weather data dictionary or None if failed
        """
        try:
            if coordinates and "lat" in coordinates and "lng" in coordinates:
                weather_data = self.weather_api.get_current_weather_by_coordinates(
                    coordinates["lat"], 
                    coordinates["lng"]
                )
                return weather_data
            else:
                print("⚠️  Invalid coordinates provided for weather lookup")
                return None
        except Exception as e:
            print(f"⚠️  Error getting weather by coordinates: {str(e)}")
            return None
    
    def process_weather_query(self, analysis: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Process a weather query using coordinates
        
        Args:
            analysis: Query analysis with location and coordinates
            
        Returns:
            Weather data or None if failed
        """
        if analysis.get("query_intent") == "weather" and analysis.get("coordinates"):
            return self.get_weather_by_coordinates(analysis["coordinates"])
        return None

# Example usage and testing
def test_query_router():
    """Test the query router with sample queries"""
    
    router = QueryRouter()
    
    test_queries = [
        "How are you doing today?",
        "What's the weather in Koramangala?", 
        "Find restaurants near indiranagar",
        "How's the trafic in koramanagla?",
        "Thanks for your help!",
        "What's happening in Electronic City?",
        "Hello there"
    ]
    
    print("🧪 Testing Query Router")
    print("=" * 50)
    
    for query in test_queries:
        print(f"\nQuery: '{query}'")
        analysis = router.analyze_query(query)
        print(f"Type: {analysis['query_type']}")
        print(f"Location: {analysis['location']}")
        print(f"Coordinates: {analysis.get('coordinates', 'None')}")
        print(f"Corrected: '{analysis['corrected_query']}'")
        print(f"Tools needed: {analysis['needs_tools']}")
        print(f"Intent: {analysis['query_intent']}")
        print(f"Confidence: {analysis['confidence']}")
        
        # Demonstrate weather query processing
        if analysis.get('query_intent') == 'weather' and analysis.get('coordinates'):
            weather_data = router.process_weather_query(analysis)
            if weather_data:
                print(f"🌤️  Weather: {weather_data.get('temperature', 'N/A')}°C, {weather_data.get('description', 'N/A')}")
            else:
                print("❌ Weather data not available")

if __name__ == "__main__":
    test_query_router() 