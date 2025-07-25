import random
from datetime import datetime
from typing import Dict, Any, List

class MockGoogleMapsAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.bangalore_locations = [
            {"name": "Koramangala", "lat": 12.9279, "lng": 77.6271},
            {"name": "Indiranagar", "lat": 12.9784, "lng": 77.6408},
            {"name": "Whitefield", "lat": 12.9698, "lng": 77.7500},
            {"name": "Electronic City", "lat": 12.8456, "lng": 77.6603},
            {"name": "Jayanagar", "lat": 12.9237, "lng": 77.5838},
            {"name": "Banashankari", "lat": 12.9081, "lng": 77.5713},
            {"name": "HSR Layout", "lat": 12.9081, "lng": 77.6476},
            {"name": "Marathahalli", "lat": 12.9591, "lng": 77.6974}
        ]
        
        self.traffic_conditions = ["light", "moderate", "heavy", "jam"]
    
    def geocode(self, address: str) -> Dict[str, Any]:
        """Mock geocoding - convert address to coordinates"""
        # Return a random Bangalore location for demonstration
        location = random.choice(self.bangalore_locations)
        return {
            "address": address,
            "coordinates": {"lat": location["lat"], "lng": location["lng"]},
            "formatted_address": f"{location['name']}, Bengaluru, Karnataka, India",
            "place_id": f"mock_place_id_{random.randint(1000, 9999)}",
            "timestamp": datetime.now().isoformat()
        }
    
    def reverse_geocode(self, lat: float, lng: float) -> Dict[str, Any]:
        """Mock reverse geocoding - convert coordinates to address"""
        # Find closest location or return a mock one
        closest_location = min(
            self.bangalore_locations,
            key=lambda x: abs(x["lat"] - lat) + abs(x["lng"] - lng)
        )
        
        return {
            "coordinates": {"lat": lat, "lng": lng},
            "address": f"{closest_location['name']}, Bengaluru, Karnataka, India",
            "locality": closest_location["name"],
            "city": "Bengaluru",
            "state": "Karnataka",
            "country": "India",
            "timestamp": datetime.now().isoformat()
        }
    
    def get_traffic_conditions(self, location: str = None) -> Dict[str, Any]:
        """Mock traffic conditions for Bangalore"""
        traffic_data = []
        
        for area in self.bangalore_locations[:5]:  # Top 5 areas
            traffic_data.append({
                "area": area["name"],
                "coordinates": {"lat": area["lat"], "lng": area["lng"]},
                "traffic_level": random.choice(self.traffic_conditions),
                "average_speed": random.randint(10, 60),  # km/h
                "congestion_level": random.randint(1, 10),
                "estimated_delay": random.randint(0, 45)  # minutes
            })
        
        return {
            "city": "Bengaluru",
            "traffic_data": traffic_data,
            "timestamp": datetime.now().isoformat(),
            "overall_condition": random.choice(self.traffic_conditions)
        }
    
    def find_nearby_places(self, lat: float, lng: float, place_type: str, radius: int = 5000) -> Dict[str, Any]:
        """Mock nearby places search"""
        place_types = {
            "hospital": ["Apollo Hospital", "Manipal Hospital", "Fortis Hospital"],
            "school": ["Delhi Public School", "Brigade School", "Inventure Academy"],
            "restaurant": ["MTR", "Vidyarthi Bhavan", "Corner House"],
            "mall": ["Forum Mall", "Phoenix MarketCity", "UB City Mall"],
            "metro_station": ["Majestic", "Cubbon Park", "MG Road", "Indiranagar"]
        }
        
        places = []
        base_places = place_types.get(place_type, ["Generic Place 1", "Generic Place 2", "Generic Place 3"])
        
        for i, place_name in enumerate(base_places[:3]):
            # Generate coordinates within radius
            lat_offset = random.uniform(-0.01, 0.01)
            lng_offset = random.uniform(-0.01, 0.01)
            
            places.append({
                "name": place_name,
                "coordinates": {"lat": lat + lat_offset, "lng": lng + lng_offset},
                "rating": round(random.uniform(3.5, 4.8), 1),
                "distance": random.randint(100, radius),
                "place_type": place_type,
                "is_open": random.choice([True, False])
            })
        
        return {
            "search_location": {"lat": lat, "lng": lng},
            "place_type": place_type,
            "radius": radius,
            "places": places,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_directions(self, origin: str, destination: str, mode: str = "driving") -> Dict[str, Any]:
        """Mock directions between two points"""
        # Mock route data
        duration = random.randint(15, 90)  # minutes
        distance = random.randint(5, 50)   # km
        
        return {
            "origin": origin,
            "destination": destination,
            "mode": mode,
            "duration": f"{duration} mins",
            "distance": f"{distance} km",
            "traffic_conditions": random.choice(self.traffic_conditions),
            "route_summary": f"Via {random.choice(['Outer Ring Road', 'Inner Ring Road', 'Hosur Road', 'Bannerghatta Road'])}",
            "estimated_fare": random.randint(100, 500) if mode == "taxi" else None,
            "timestamp": datetime.now().isoformat()
        } 