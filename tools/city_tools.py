import json
from typing import Dict, Any, List
from datetime import datetime
from pydantic import BaseModel, Field
from langchain.tools import BaseTool

from real_apis.weather_api import RealWeatherAPI
from real_apis.maps_api import RealGoogleMapsAPI
from mock_apis.x_api import MockXAPI
from vector_db.vector_store import CityVectorStore
from real_apis.news_api import RealNewsAPI
from config import Config

# Initialize APIs
weather_api = RealWeatherAPI()
maps_api = RealGoogleMapsAPI()
x_api = MockXAPI("mock_x_api_key")
vector_store = CityVectorStore()
news_api = RealNewsAPI()

class SingleInput(BaseModel):
    input: str = Field(description="Input parameter for the tool")

# Weather Tools
class WeatherTool(BaseTool):
    name = "get_weather"
    description = "Get current weather information for a specific location in Bangalore. Input should be the location name."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            location = input.strip() or "Bangalore"
            weather_data = weather_api.get_current_weather(location)
            return json.dumps(weather_data, indent=2)
        except Exception as e:
            return f"Error getting weather data: {str(e)}"

class WeatherAlertsTool(BaseTool):
    name = "get_weather_alerts"
    description = "Get weather alerts and warnings for a specific location. Input should be the location name."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            location = input.strip() or "Bangalore"
            # Real weather API includes alerts in current weather data
            weather_data = weather_api.get_current_weather(location)
            alerts_data = {
                "location": location,
                "alerts": weather_data.get("alerts", []),
                "timestamp": weather_data.get("timestamp")
            }
            return json.dumps(alerts_data, indent=2)
        except Exception as e:
            return f"Error getting weather alerts: {str(e)}"

class WeatherByCoordinatesTool(BaseTool):
    name = "get_weather_by_coordinates"
    description = "Get current weather information using coordinates. Input should be comma-separated coordinates (e.g., '12.9716,77.5946')."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            coords_input = input.strip()
            if not coords_input:
                return "Please provide coordinates in format 'lat,lng' (e.g., '12.9716,77.5946')"
            
            # Parse comma-separated coordinates
            try:
                lat_str, lng_str = coords_input.split(',', 1)
                lat = float(lat_str.strip())
                lng = float(lng_str.strip())
            except ValueError:
                return "Invalid coordinates format. Please use 'lat,lng' format (e.g., '12.9716,77.5946')"
            
            # Get weather using coordinates
            weather_data = weather_api.get_current_weather_by_coordinates(lat, lng)
            return json.dumps(weather_data, indent=2)
        except Exception as e:
            return f"Error getting weather by coordinates: {str(e)}"

# Maps Tools
class LocationTool(BaseTool):
    name = "get_location_info"
    description = "Get location information, coordinates, and address details. Input should be the location name."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            location = input.strip() or "Bangalore"
            location_data = maps_api.geocode_location(location)
            return json.dumps(location_data, indent=2)
        except Exception as e:
            return f"Error getting location info: {str(e)}"

class TrafficTool(BaseTool):
    name = "get_traffic_conditions"
    description = "Get real-time traffic conditions between locations in Bangalore. Input should be 'origin to destination' format (e.g., 'Koramangala to Whitefield'). For single location queries, use 'Bangalore to location' format."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            # Parse input in format "origin to destination"
            if ' to ' in input:
                origin, destination = input.strip().split(' to ', 1)
                origin = origin.strip()
                destination = destination.strip()
            else:
                # Fallback: treat as single location from Bangalore
                origin = "Bangalore"
                destination = input.strip()
            
            # Use directions API to get traffic info from origin to destination
            directions_data = maps_api.get_directions(origin, destination)
            
            # Extract traffic info from directions
            if directions_data.get("api_status") == "success" and directions_data.get("routes"):
                route = directions_data["routes"][0]
                traffic_data = {
                    "origin": origin,
                    "destination": destination,
                    "traffic_condition": route.get("traffic_condition", "unknown"),
                    "current_duration": route.get("duration_in_traffic", {}),
                    "normal_duration": route.get("duration", {}),
                    "route_summary": route.get("summary", ""),
                    "timestamp": directions_data.get("timestamp")
                }
            else:
                traffic_data = {
                    "origin": origin,
                    "destination": destination,
                    "traffic_condition": "unknown",
                    "error": "Could not get traffic data",
                    "timestamp": directions_data.get("timestamp")
                }
            
            return json.dumps(traffic_data, indent=2)
        except Exception as e:
            return f"Error getting traffic data: {str(e)}"

class NearbyPlacesTool(BaseTool):
    name = "find_nearby_places"
    description = "Find nearby places like hospitals, restaurants, metro stations etc. Input should be 'place_type location' (e.g., 'hospital Koramangala')."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            # Parse input: "place_type location"
            parts = input.strip().split(' ', 1)
            place_type = parts[0] if parts else "restaurant"
            location = parts[1] if len(parts) > 1 else "Bangalore"
            
            # Find nearby places using real Google Places API
            places_data = maps_api.get_nearby_places(location, place_type)
            return json.dumps(places_data, indent=2)
        except Exception as e:
            return f"Error finding nearby places: {str(e)}"

# Social Media Tools
class XSearchTool(BaseTool):
    name = "search_social_media"
    description = "Search social media posts and real-time updates about Bangalore. Input should be the search query."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            query = input.strip() or "Bangalore"
            posts_data = x_api.search_tweets(query, 10)
            return json.dumps(posts_data, indent=2)
        except Exception as e:
            return f"Error searching social media: {str(e)}"

class TrendingTopicsTool(BaseTool):
    name = "get_trending_topics"
    description = "Get trending topics and discussions about Bangalore. Input can be empty or 'trending'."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            trending_data = x_api.get_trending_topics()
            return json.dumps(trending_data, indent=2)
        except Exception as e:
            return f"Error getting trending topics: {str(e)}"

class CivicIssesTool(BaseTool):
    name = "get_civic_issues"
    description = "Get reported civic issues and complaints from social media. Input can be empty or 'civic'."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            civic_data = x_api.get_civic_issues()
            return json.dumps(civic_data, indent=2)
        except Exception as e:
            return f"Error getting civic issues: {str(e)}"

# Vector Database Tools
class VectorSearchTool(BaseTool):
    name = "search_knowledge_base"
    description = "Search the city's knowledge base for relevant historical data and patterns. Input should be the search query."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            query = input.strip()
            if not query:
                return "Please provide a search query."
            
            results = vector_store.search_similar(query, 5)
            if not results:
                return "No relevant information found in the knowledge base."
            
            # Format results for readability
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'content': result['content'],
                    'similarity_score': result['similarity_score'],
                    'timestamp': result['timestamp'],
                    'data': result['original_data']
                })
            
            return json.dumps(formatted_results, indent=2)
        except Exception as e:
            return f"Error searching knowledge base: {str(e)}"

class VectorStatsTool(BaseTool):
    name = "get_knowledge_base_stats"
    description = "Get statistics about the city's knowledge base. Input can be empty or 'stats'."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            stats = vector_store.get_stats()
            return json.dumps(stats, indent=2)
        except Exception as e:
            return f"Error getting knowledge base stats: {str(e)}"

# News and Fact-Checking Tools (for Agent-2)
class NewsSearchTool(BaseTool):
    name = "search_news"
    description = "Search news articles for fact-checking and verification. Input should be the search query."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            query = input.strip() or "Bangalore"
            news_data = news_api.search_news(query, "Bangalore")
            return json.dumps(news_data, indent=2)
        except Exception as e:
            return f"Error searching news: {str(e)}"

class FactCheckTool(BaseTool):
    name = "fact_check_claim"
    description = "Fact-check a claim or statement against news sources. Input should be the claim to verify."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            claim = input.strip()
            if not claim:
                return "Please provide a claim to fact-check."
            
            # Search news for related articles to fact-check against
            news_data = news_api.search_news(claim, "Bangalore")
            
            # Create fact-check result from news search
            fact_check_result = {
                "claim": claim,
                "location": "Bangalore",
                "related_articles": len(news_data.get("articles", [])),
                "articles": news_data.get("articles", [])[:5],  # Top 5 articles
                "search_status": news_data.get("api_status", "unknown"),
                "timestamp": news_data.get("timestamp"),
                "note": "Use related articles to verify the claim. Real fact-checking requires manual analysis of these sources."
            }
            
            return json.dumps(fact_check_result, indent=2)
        except Exception as e:
            return f"Error fact-checking claim: {str(e)}"

class BreakingNewsTool(BaseTool):
    name = "get_breaking_news"
    description = "Get breaking news and urgent updates about Bangalore. Input can be empty or 'breaking'."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            breaking_news = news_api.get_breaking_news("Bangalore")
            return json.dumps(breaking_news, indent=2)
        except Exception as e:
            return f"Error getting breaking news: {str(e)}"

class SocialMediaVerificationTool(BaseTool):
    name = "verify_social_media_post"
    description = "Verify social media posts against credible news sources. Input should be the post content to verify."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            post_content = input.strip()
            if not post_content:
                return "Please provide post content to verify."
            
            verification_result = news_api.verify_social_media_post(post_content, {})
            return json.dumps(verification_result, indent=2)
        except Exception as e:
            return f"Error verifying social media post: {str(e)}"

# Tool Collections for different agents
AGENT_1_TOOLS = [
    WeatherTool(),
    WeatherAlertsTool(),
    WeatherByCoordinatesTool(),
    LocationTool(),
    TrafficTool(),
    NearbyPlacesTool(),
    XSearchTool(),
    TrendingTopicsTool(),
    CivicIssesTool(),
    VectorSearchTool(),
    VectorStatsTool(),
    NewsSearchTool()
]

AGENT_2_TOOLS = [
    NewsSearchTool(),
    FactCheckTool(),
    BreakingNewsTool(),
    SocialMediaVerificationTool(),
    LocationTool(),
    XSearchTool(),
    VectorSearchTool()
] 