import random
from datetime import datetime, timedelta
from typing import Dict, Any

class MockWeatherAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        
    def get_current_weather(self, location: str) -> Dict[str, Any]:
        """Mock current weather data for Bangalore"""
        return {
            "location": location,
            "temperature": random.randint(20, 35),
            "humidity": random.randint(40, 90),
            "condition": random.choice(["sunny", "cloudy", "rainy", "partly_cloudy"]),
            "wind_speed": random.randint(5, 25),
            "air_quality_index": random.randint(50, 200),
            "timestamp": datetime.now().isoformat(),
            "coordinates": {"lat": 12.9716, "lng": 77.5946}
        }
    
    def get_weather_forecast(self, location: str, days: int = 5) -> Dict[str, Any]:
        """Mock weather forecast data"""
        forecast = []
        for i in range(days):
            date = datetime.now() + timedelta(days=i)
            forecast.append({
                "date": date.strftime("%Y-%m-%d"),
                "temperature_high": random.randint(25, 35),
                "temperature_low": random.randint(18, 25),
                "condition": random.choice(["sunny", "cloudy", "rainy", "partly_cloudy"]),
                "precipitation_chance": random.randint(0, 100),
                "humidity": random.randint(40, 90)
            })
        
        return {
            "location": location,
            "forecast": forecast,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_weather_alerts(self, location: str) -> Dict[str, Any]:
        """Mock weather alerts"""
        alerts = []
        if random.random() < 0.3:  # 30% chance of alerts
            alerts.append({
                "type": random.choice(["heavy_rain", "heat_wave", "air_quality"]),
                "severity": random.choice(["low", "medium", "high"]),
                "description": "Mock weather alert for demonstration",
                "start_time": datetime.now().isoformat(),
                "end_time": (datetime.now() + timedelta(hours=6)).isoformat()
            })
        
        return {
            "location": location,
            "alerts": alerts,
            "timestamp": datetime.now().isoformat()
        } 