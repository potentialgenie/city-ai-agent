#!/usr/bin/env python3
"""
Real OpenWeatherMap API Implementation
Replaces mock_apis/weather_api.py with actual API calls
"""

import requests
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

from config import Config

class RealWeatherAPI:
    """
    Real Weather API using OpenWeatherMap
    Get your API key from: https://openweathermap.org/api
    """
    
    def __init__(self):
        self.api_key = Config.OPENWEATHER_API_KEY
        self.base_url = Config.OPENWEATHER_BASE_URL
        
        if self.api_key == "your_openweather_api_key_here":
            print("⚠️  WARNING: Using placeholder OpenWeatherMap API key. Get real key from https://openweathermap.org/api")
    
    def get_current_weather(self, location: str = "Bangalore") -> Dict[str, Any]:
        """
        Get current weather for a location
        
        Args:
            location: Location name (e.g., "Bangalore", "Koramangala, Bangalore")
        
        Returns:
            Dictionary with current weather data
        """
        try:
            # If it's a specific area in Bangalore, search for Bangalore
            if "," in location or location in ["Koramangala", "Indiranagar", "Whitefield", "Electronic City"]:
                query_location = f"{location}, Bangalore, India"
            else:
                query_location = f"{location}, India"
            
            url = f"{self.base_url}/weather"
            params = {
                "q": query_location,
                "appid": self.api_key,
                "units": "metric"  # Celsius
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 401:
                return self._get_fallback_weather(location, "Invalid API key")
            elif response.status_code == 404:
                return self._get_fallback_weather(location, "Location not found")
            elif response.status_code != 200:
                return self._get_fallback_weather(location, f"API error: {response.status_code}")
            
            data = response.json()
            
            # Transform API response to our format - with proper error handling
            weather_data = {
                "location": location,
                "query_location": query_location,
                "temperature": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "humidity": data["main"]["humidity"],
                "pressure": data["main"]["pressure"],
                "visibility": data.get("visibility", 10000) / 1000,  # Convert to km, default 10km
                "wind_speed": data.get("wind", {}).get("speed", 0),  # Handle missing wind data
                "wind_direction": data.get("wind", {}).get("deg", 0),  # Handle missing wind direction
                "weather": data["weather"][0]["main"] if data.get("weather") else "Unknown",
                "description": data["weather"][0]["description"] if data.get("weather") else "No description",
                "icon": data["weather"][0]["icon"] if data.get("weather") else "01d",
                "clouds": data.get("clouds", {}).get("all", 0),  # Handle missing clouds data
                "sunrise": self._safe_timestamp_format(data.get("sys", {}).get("sunrise")),
                "sunset": self._safe_timestamp_format(data.get("sys", {}).get("sunset")),
                "timestamp": datetime.now().isoformat(),
                "source": "OpenWeatherMap",
                "api_status": "success",
                "coordinates": {
                    "lat": data.get("coord", {}).get("lat", 12.9716),  # Default to Bangalore
                    "lng": data.get("coord", {}).get("lon", 77.5946)   # Default to Bangalore
                }
            }
            
            # Add weather alerts if any
            weather_data["alerts"] = self._check_weather_alerts(weather_data)
            
            print(f"🌤️  Real weather data retrieved for {location}: {weather_data['temperature']}°C, {weather_data['description']}")
            return weather_data
            
        except requests.exceptions.Timeout:
            return self._get_fallback_weather(location, "API timeout")
        except requests.exceptions.RequestException as e:
            return self._get_fallback_weather(location, f"Network error: {str(e)}")
        except Exception as e:
            return self._get_fallback_weather(location, f"Unexpected error: {str(e)}")
    
    def get_weather_forecast(self, location: str = "Bangalore", days: int = 5) -> Dict[str, Any]:
        """
        Get weather forecast for multiple days
        
        Args:
            location: Location name
            days: Number of days (max 5 for free tier)
        
        Returns:
            Dictionary with forecast data
        """
        try:
            if "," in location or location in ["Koramangala", "Indiranagar", "Whitefield", "Electronic City"]:
                query_location = f"{location}, Bangalore, India"
            else:
                query_location = f"{location}, India"
            
            url = f"{self.base_url}/forecast"
            params = {
                "q": query_location,
                "appid": self.api_key,
                "units": "metric",
                "cnt": min(days * 8, 40)  # 8 forecasts per day (3-hour intervals), max 40
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code != 200:
                return self._get_fallback_forecast(location, f"API error: {response.status_code}")
            
            data = response.json()
            
            # Group forecasts by day
            daily_forecasts = []
            current_date = None
            daily_data = {}
            
            for forecast in data.get("list", []):
                # Safely handle timestamp
                if not forecast.get("dt"):
                    continue
                
                try:
                    forecast_time = datetime.fromtimestamp(forecast["dt"])
                    forecast_date = forecast_time.date()
                except (ValueError, OSError):
                    continue  # Skip invalid timestamps
                
                if current_date != forecast_date:
                    if current_date is not None:
                        daily_forecasts.append(daily_data)
                    
                    current_date = forecast_date
                    temp = forecast.get("main", {}).get("temp", 25)  # Default temp
                    daily_data = {
                        "date": forecast_date.isoformat(),
                        "day_name": forecast_time.strftime("%A"),
                        "temperature": {
                            "min": temp,
                            "max": temp
                        },
                        "weather": forecast.get("weather", [{}])[0].get("main", "Unknown"),
                        "description": forecast.get("weather", [{}])[0].get("description", "No description"),
                        "humidity": forecast.get("main", {}).get("humidity", 60),
                        "wind_speed": forecast.get("wind", {}).get("speed", 0),
                        "hourly_forecasts": []
                    }
                
                # Update min/max temperatures safely
                temp = forecast.get("main", {}).get("temp", 25)
                if daily_data and "temperature" in daily_data:
                    daily_data["temperature"]["min"] = min(daily_data["temperature"]["min"], temp)
                    daily_data["temperature"]["max"] = max(daily_data["temperature"]["max"], temp)
                
                # Add hourly forecast safely
                if daily_data:
                    daily_data["hourly_forecasts"].append({
                        "time": forecast_time.strftime("%H:%M"),
                        "temperature": temp,
                        "weather": forecast.get("weather", [{}])[0].get("main", "Unknown"),
                        "description": forecast.get("weather", [{}])[0].get("description", "No description")
                    })
                
                if len(daily_forecasts) >= days:
                    break
            
            # Add last day
            if daily_data and len(daily_forecasts) < days:
                daily_forecasts.append(daily_data)
            
            forecast_data = {
                "location": location,
                "query_location": query_location,
                "forecast_days": len(daily_forecasts),
                "daily_forecasts": daily_forecasts[:days],
                "timestamp": datetime.now().isoformat(),
                "source": "OpenWeatherMap",
                "api_status": "success"
            }
            
            print(f"🗓️  Weather forecast retrieved for {location}: {len(daily_forecasts)} days")
            return forecast_data
            
        except Exception as e:
            return self._get_fallback_forecast(location, str(e))
    
    def get_current_weather_by_coordinates(self, lat: float, lng: float) -> Dict[str, Any]:
        """
        Get current weather for coordinates using OpenWeatherMap API
        
        Args:
            lat: Latitude
            lng: Longitude
        
        Returns:
            Dictionary with current weather data
        """
        try:
            url = f"{self.base_url}/weather"
            params = {
                "lat": lat,
                "lon": lng,
                "appid": self.api_key,
                "units": "metric"  # Celsius
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 401:
                return self._get_fallback_weather_by_coordinates(lat, lng, "Invalid API key")
            elif response.status_code == 404:
                return self._get_fallback_weather_by_coordinates(lat, lng, "Location not found")
            elif response.status_code != 200:
                return self._get_fallback_weather_by_coordinates(lat, lng, f"API error: {response.status_code}")
            
            data = response.json()
            
            # Transform API response to our format
            weather_data = {
                "location": f"Coordinates ({lat}, {lng})",
                "coordinates": {"lat": lat, "lng": lng},
                "temperature": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "humidity": data["main"]["humidity"],
                "pressure": data["main"]["pressure"],
                "visibility": data.get("visibility", 10000) / 1000,  # Convert to km, default 10km
                "wind_speed": data.get("wind", {}).get("speed", 0),
                "wind_direction": data.get("wind", {}).get("deg", 0),
                "weather": data["weather"][0]["main"] if data.get("weather") else "Unknown",
                "description": data["weather"][0]["description"] if data.get("weather") else "No description",
                "icon": data["weather"][0]["icon"] if data.get("weather") else "01d",
                "clouds": data.get("clouds", {}).get("all", 0),
                "sunrise": self._safe_timestamp_format(data.get("sys", {}).get("sunrise")),
                "sunset": self._safe_timestamp_format(data.get("sys", {}).get("sunset")),
                "timestamp": datetime.now().isoformat(),
                "source": "OpenWeatherMap (coordinates)",
                "api_status": "success"
            }
            
            # Add weather alerts if any
            weather_data["alerts"] = self._check_weather_alerts(weather_data)
            
            print(f"🌤️  Real weather data retrieved for coordinates ({lat}, {lng}): {weather_data['temperature']}°C, {weather_data['description']}")
            return weather_data
            
        except requests.exceptions.Timeout:
            return self._get_fallback_weather_by_coordinates(lat, lng, "API timeout")
        except requests.exceptions.RequestException as e:
            return self._get_fallback_weather_by_coordinates(lat, lng, f"Network error: {str(e)}")
        except Exception as e:
            return self._get_fallback_weather_by_coordinates(lat, lng, f"Unexpected error: {str(e)}")

    def _safe_timestamp_format(self, timestamp: Optional[int]) -> str:
        """
        Safely format timestamp to HH:MM format
        
        Args:
            timestamp: Unix timestamp (optional)
        
        Returns:
            Formatted time string or default
        """
        if timestamp is None:
            return "06:00"  # Default time if missing
        
        try:
            return datetime.fromtimestamp(timestamp).strftime("%H:%M")
        except (ValueError, OSError):
            return "06:00"  # Default fallback
    
    def _check_weather_alerts(self, weather_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate weather alerts based on conditions"""
        alerts = []
        
        # Temperature alerts
        if weather_data["temperature"] > 40:
            alerts.append({
                "type": "heat_wave",
                "severity": "high",
                "message": f"Extreme heat warning: {weather_data['temperature']}°C. Stay hydrated and avoid outdoor activities."
            })
        elif weather_data["temperature"] > 35:
            alerts.append({
                "type": "high_temperature",
                "severity": "medium",
                "message": f"High temperature alert: {weather_data['temperature']}°C. Take precautions against heat."
            })
        
        # Rain alerts
        if "rain" in weather_data["description"].lower():
            alerts.append({
                "type": "rain",
                "severity": "medium",
                "message": f"Rain expected: {weather_data['description']}. Carry umbrella and drive carefully."
            })
        
        # Wind alerts
        if weather_data["wind_speed"] > 10:  # m/s
            alerts.append({
                "type": "strong_wind",
                "severity": "medium",
                "message": f"Strong winds: {weather_data['wind_speed']} m/s. Secure loose objects."
            })
        
        return alerts
    
    def _get_fallback_weather(self, location: str, error_reason: str) -> Dict[str, Any]:
        """Return fallback weather data when API fails"""
        print(f"🌐 OpenWeatherMap API failed for {location}: {error_reason}. Using fallback data.")
        
        return {
            "error":"unable To fetch location"
        }

    def _get_fallback_forecast(self, location: str, error_reason: str) -> Dict[str, Any]:
        """Return fallback forecast data when API fails"""
        print(f"🌐 OpenWeatherMap forecast API failed for {location}: {error_reason}. Using fallback data.")
        
        # Generate basic 5-day forecast
        daily_forecasts = []
        for i in range(5):
            date = datetime.now() + timedelta(days=i)
            daily_forecasts.append({
                "date": date.date().isoformat(),
                "day_name": date.strftime("%A"),
                "temperature": {"min": 22, "max": 30},
                "weather": "Partly Cloudy",
                "description": "partly cloudy skies",
                "humidity": 65,
                "wind_speed": 3
            })
        
        return {
            "location": location,
            "forecast_days": 5,
            "daily_forecasts": daily_forecasts,
            "timestamp": datetime.now().isoformat(),
            "source": "Fallback Data",
            "api_status": "failed",
            "error_reason": error_reason
        } 

    def _get_fallback_weather_by_coordinates(self, lat: float, lng: float, error_reason: str) -> Dict[str, Any]:
        """
        Fallback weather data when API fails
        
        Args:
            lat: Latitude
            lng: Longitude
            error_reason: Reason for the fallback
        
        Returns:
            Dictionary with fallback weather data
        """
        return {
            "error":"unable To fetch location"
        } 