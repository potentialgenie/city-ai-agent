from typing import Dict, Any, List
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
import json

from mock_apis.weather_api import MockWeatherAPI
from mock_apis.maps_api import MockGoogleMapsAPI
from mock_apis.x_api import MockXAPI
from mock_apis.news_api import MockNewsAPI
from vector_db.vector_store import CityVectorStore
from config import Config

# Initialize API instances
weather_api = MockWeatherAPI(Config.WEATHER_API_KEY)
maps_api = MockGoogleMapsAPI(Config.GOOGLE_MAPS_API_KEY)
x_api = MockXAPI("mock_x_api_key")
news_api = MockNewsAPI(Config.NEWS_API_KEY)
vector_store = CityVectorStore()

# Tool Input Schemas - Single input for compatibility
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
            alerts_data = weather_api.get_weather_alerts(location)
            return json.dumps(alerts_data, indent=2)
        except Exception as e:
            return f"Error getting weather alerts: {str(e)}"

# Maps Tools
class LocationTool(BaseTool):
    name = "get_location_info"
    description = "Get location information, coordinates, and address details. Input should be the location name."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            location = input.strip() or "Bangalore"
            location_data = maps_api.geocode(location)
            return json.dumps(location_data, indent=2)
        except Exception as e:
            return f"Error getting location info: {str(e)}"

class TrafficTool(BaseTool):
    name = "get_traffic_conditions"
    description = "Get real-time traffic conditions for Bangalore areas. Input should be the area/location name."
    args_schema = SingleInput
    
    def _run(self, input: str) -> str:
        try:
            location = input.strip() or "Bangalore"
            traffic_data = maps_api.get_traffic_conditions(location)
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
            
            # Get coordinates for the location first
            location_info = maps_api.geocode(location)
            coords = location_info['coordinates']
            
            # Find nearby places
            places_data = maps_api.find_nearby_places(
                coords['lat'], coords['lng'], place_type
            )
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
            
            fact_check_result = news_api.fact_check(claim, "Bangalore")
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
    LocationTool(),
    TrafficTool(),
    NearbyPlacesTool(),
    XSearchTool(),
    TrendingTopicsTool(),
    CivicIssesTool(),
    VectorSearchTool(),
    VectorStatsTool()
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