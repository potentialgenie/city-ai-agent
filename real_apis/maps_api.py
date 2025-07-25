#!/usr/bin/env python3
"""
Real Google Maps API Implementation
Replaces mock_apis/maps_api.py with actual Google Maps API calls
"""

import requests
from typing import Dict, Any, List, Optional
from datetime import datetime
import json

from config import Config

class RealGoogleMapsAPI:
    """
    Real Google Maps API implementation
    Get your API key from: https://console.cloud.google.com/
    Enable these APIs: Places API, Geocoding API, Directions API, Distance Matrix API
    """
    
    def __init__(self):
        self.api_key = Config.GOOGLE_MAPS_API_KEY
        self.base_url = Config.GOOGLE_MAPS_BASE_URL
        
        if self.api_key == "your_google_maps_api_key_here":
            print("⚠️  WARNING: Using placeholder Google Maps API key. Get real key from Google Cloud Console")
    
    def geocode_location(self, location: str) -> Dict[str, Any]:
        """
        Convert location name to coordinates using Google Geocoding API
        
        Args:
            location: Location name (e.g., "Koramangala, Bangalore")
        
        Returns:
            Dictionary with geocoding results
        """
        try:
            # Add Bangalore, India context if not present
            if "bangalore" not in location.lower() and "india" not in location.lower():
                query_location = f"{location}, Bangalore, India"
            else:
                query_location = location
            
            url = f"{self.base_url}/geocode/json"
            params = {
                "address": query_location,
                "key": self.api_key,
                "region": "in"  # India region bias
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code != 200:
                return self._get_fallback_geocode(location, f"HTTP {response.status_code}")
            
            data = response.json()
            
            if data["status"] == "REQUEST_DENIED":
                return self._get_fallback_geocode(location, "Invalid API key or API not enabled")
            elif data["status"] == "ZERO_RESULTS":
                return self._get_fallback_geocode(location, "Location not found")
            elif data["status"] != "OK":
                return self._get_fallback_geocode(location, f"API status: {data['status']}")
            
            if not data["results"]:
                return self._get_fallback_geocode(location, "No results found")
            
            result = data["results"][0]
            
            geocode_data = {
                "location": location,
                "query_location": query_location,
                "formatted_address": result["formatted_address"],
                "coordinates": {
                    "lat": result["geometry"]["location"]["lat"],
                    "lng": result["geometry"]["location"]["lng"]
                },
                "place_id": result["place_id"],
                "types": result["types"],
                "address_components": self._parse_address_components(result["address_components"]),
                "viewport": result["geometry"]["viewport"],
                "timestamp": datetime.now().isoformat(),
                "source": "Google Maps Geocoding API",
                "api_status": "success"
            }
            
            print(f"📍 Geocoded {location}: {geocode_data['formatted_address']}")
            return geocode_data
            
        except requests.exceptions.Timeout:
            return self._get_fallback_geocode(location, "API timeout")
        except Exception as e:
            return self._get_fallback_geocode(location, str(e))
    
    def get_nearby_places(self, location: str, place_type: str = "restaurant", radius: int = 5000) -> Dict[str, Any]:
        """
        Find nearby places using Google Places API
        
        Args:
            location: Location name or coordinates
            place_type: Type of place (restaurant, hospital, gas_station, etc.)
            radius: Search radius in meters (max 50000)
        
        Returns:
            Dictionary with nearby places
        """
        try:
            # First geocode the location if it's not coordinates
            if isinstance(location, str) and not location.startswith("lat:"):
                geocode_result = self.geocode_location(location)
                lat = geocode_result["coordinates"]["lat"]
                lng = geocode_result["coordinates"]["lng"]
            else:
                # Parse coordinates from "lat:12.9716,lng:77.5946" format
                coords = location.replace("lat:", "").replace("lng:", "").split(",")
                lat, lng = float(coords[0]), float(coords[1])
            
            url = f"{self.base_url}/place/nearbysearch/json"
            params = {
                "location": f"{lat},{lng}",
                "radius": min(radius, 50000),  # Google Maps limit
                "type": place_type,
                "key": self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code != 200:
                return self._get_fallback_places(location, place_type, f"HTTP {response.status_code}")
            
            data = response.json()
            
            if data["status"] == "REQUEST_DENIED":
                return self._get_fallback_places(location, place_type, "Invalid API key or API not enabled")
            elif data["status"] != "OK":
                return self._get_fallback_places(location, place_type, f"API status: {data['status']}")
            
            places = []
            for place in data["results"][:20]:  # Limit to top 20 results
                place_info = {
                    "name": place["name"],
                    "place_id": place["place_id"],
                    "coordinates": {
                        "lat": place["geometry"]["location"]["lat"],
                        "lng": place["geometry"]["location"]["lng"]
                    },
                    "vicinity": place.get("vicinity", ""),
                    "rating": place.get("rating", 0),
                    "price_level": place.get("price_level", 0),
                    "types": place.get("types", []),
                    "opening_hours": {
                        "open_now": place.get("opening_hours", {}).get("open_now", None)
                    },
                    "photos": len(place.get("photos", [])) > 0,
                    "distance_km": self._calculate_distance(lat, lng, 
                                                          place["geometry"]["location"]["lat"],
                                                          place["geometry"]["location"]["lng"])
                }
                places.append(place_info)
            
            # Sort by rating and distance
            places.sort(key=lambda x: (x["rating"], -x["distance_km"]), reverse=True)
            
            places_data = {
                "location": location,
                "search_center": {"lat": lat, "lng": lng},
                "place_type": place_type,
                "radius_km": radius / 1000,
                "total_results": len(places),
                "places": places,
                "timestamp": datetime.now().isoformat(),
                "source": "Google Places API",
                "api_status": "success"
            }
            
            print(f"🔍 Found {len(places)} {place_type}s near {location}")
            return places_data
            
        except Exception as e:
            return self._get_fallback_places(location, place_type, str(e))
    
    def get_directions(self, origin: str, destination: str) -> Dict[str, Any]:
        """
        Get directions between two locations using Google Directions API
        
        Args:
            origin: Starting location
            destination: Ending location
        
        Returns:
            Dictionary with route information
        """
        try:
            # Add Bangalore context if needed
            if "bangalore" not in origin.lower():
                origin = f"{origin}, Bangalore, India"
            if "bangalore" not in destination.lower():
                destination = f"{destination}, Bangalore, India"
            
            url = f"{self.base_url}/directions/json"
            params = {
                "origin": origin,
                "destination": destination,
                "key": self.api_key,
                "region": "in",
                "alternatives": "true",  # Get alternative routes
                "traffic_model": "best_guess",
                "departure_time": "now"
            }
            
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code != 200:
                return self._get_fallback_directions(origin, destination, f"HTTP {response.status_code}")
            
            data = response.json()
            
            if data["status"] == "REQUEST_DENIED":
                return self._get_fallback_directions(origin, destination, "Invalid API key")
            elif data["status"] == "ZERO_RESULTS":
                return self._get_fallback_directions(origin, destination, "No route found")
            elif data["status"] != "OK":
                return self._get_fallback_directions(origin, destination, f"API status: {data['status']}")
            
            routes = []
            for route in data["routes"]:
                leg = route["legs"][0]  # Assuming single leg journey
                
                route_info = {
                    "summary": route["summary"],
                    "distance": {
                        "text": leg["distance"]["text"],
                        "value_km": leg["distance"]["value"] / 1000
                    },
                    "duration": {
                        "text": leg["duration"]["text"],
                        "value_minutes": leg["duration"]["value"] / 60
                    },
                    "duration_in_traffic": {
                        "text": leg.get("duration_in_traffic", {}).get("text", leg["duration"]["text"]),
                        "value_minutes": leg.get("duration_in_traffic", {}).get("value", leg["duration"]["value"]) / 60
                    },
                    "start_address": leg["start_address"],
                    "end_address": leg["end_address"],
                    "steps": len(leg["steps"]),
                    "traffic_condition": self._assess_traffic_condition(
                        leg["duration"]["value"],
                        leg.get("duration_in_traffic", {}).get("value", leg["duration"]["value"])
                    )
                }
                routes.append(route_info)
            
            directions_data = {
                "origin": origin,
                "destination": destination,
                "total_routes": len(routes),
                "routes": routes,
                "recommended_route": routes[0] if routes else None,
                "timestamp": datetime.now().isoformat(),
                "source": "Google Directions API",
                "api_status": "success"
            }
            
            if routes:
                print(f"🚗 Route found: {origin} → {destination} ({routes[0]['distance']['text']}, {routes[0]['duration']['text']})")
            
            return directions_data
            
        except Exception as e:
            return self._get_fallback_directions(origin, destination, str(e))
    
    def _parse_address_components(self, components: List[Dict]) -> Dict[str, str]:
        """Parse Google address components into structured format"""
        parsed = {}
        
        for component in components:
            types = component["types"]
            
            if "sublocality" in types:
                parsed["area"] = component["long_name"]
            elif "locality" in types:
                parsed["city"] = component["long_name"]
            elif "administrative_area_level_1" in types:
                parsed["state"] = component["long_name"]
            elif "country" in types:
                parsed["country"] = component["long_name"]
            elif "postal_code" in types:
                parsed["postal_code"] = component["long_name"]
        
        return parsed
    
    def _calculate_distance(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Calculate distance between two points using Haversine formula"""
        import math
        
        R = 6371  # Earth's radius in kilometers
        
        dlat = math.radians(lat2 - lat1)
        dlng = math.radians(lng2 - lng1)
        
        a = math.sin(dlat/2) * math.sin(dlat/2) + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2) * math.sin(dlng/2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return round(R * c, 2)
    
    def _assess_traffic_condition(self, normal_duration: int, traffic_duration: int) -> str:
        """Assess traffic condition based on duration difference"""
        if traffic_duration <= normal_duration * 1.1:
            return "light"
        elif traffic_duration <= normal_duration * 1.3:
            return "moderate"
        elif traffic_duration <= normal_duration * 1.6:
            return "heavy"
        else:
            return "severe"
    
    def _get_fallback_geocode(self, location: str, error_reason: str) -> Dict[str, Any]:
        """Return fallback geocoding data when API fails"""
        print(f"🗺️  Google Maps Geocoding API failed for {location}: {error_reason}. Using fallback data.")
        
        # Use Bangalore coordinates as fallback
        return {
            "location": location,
            "formatted_address": f"{location}, Bangalore, Karnataka, India",
            "coordinates": {"lat": 12.9716, "lng": 77.5946},
            "place_id": "fallback_place_id",
            "types": ["locality"],
            "address_components": {"city": "Bangalore", "state": "Karnataka", "country": "India"},
            "timestamp": datetime.now().isoformat(),
            "source": "Fallback Data",
            "api_status": "failed",
            "error_reason": error_reason
        }
    
    def _get_fallback_places(self, location: str, place_type: str, error_reason: str) -> Dict[str, Any]:
        """Return fallback places data when API fails"""
        print(f"🔍 Google Places API failed for {location} ({place_type}): {error_reason}. Using fallback data.")
        
        # Mock some popular places in Bangalore
        fallback_places = [
            {"name": f"Popular {place_type.title()} 1", "rating": 4.2, "vicinity": "Near " + location},
            {"name": f"Popular {place_type.title()} 2", "rating": 4.0, "vicinity": "Near " + location},
            {"name": f"Popular {place_type.title()} 3", "rating": 3.8, "vicinity": "Near " + location}
        ]
        
        return {
            "location": location,
            "place_type": place_type,
            "total_results": 3,
            "places": fallback_places,
            "timestamp": datetime.now().isoformat(),
            "source": "Fallback Data",
            "api_status": "failed",
            "error_reason": error_reason
        }
    
    def _get_fallback_directions(self, origin: str, destination: str, error_reason: str) -> Dict[str, Any]:
        """Return fallback directions data when API fails"""
        print(f"🚗 Google Directions API failed: {origin} → {destination}: {error_reason}. Using fallback data.")
        
        fallback_route = {
            "summary": f"Route from {origin} to {destination}",
            "distance": {"text": "10 km", "value_km": 10},
            "duration": {"text": "25 mins", "value_minutes": 25},
            "duration_in_traffic": {"text": "35 mins", "value_minutes": 35},
            "start_address": origin,
            "end_address": destination,
            "steps": 8,
            "traffic_condition": "moderate"
        }
        
        return {
            "origin": origin,
            "destination": destination,
            "total_routes": 1,
            "routes": [fallback_route],
            "recommended_route": fallback_route,
            "timestamp": datetime.now().isoformat(),
            "source": "Fallback Data",
            "api_status": "failed",
            "error_reason": error_reason
        }