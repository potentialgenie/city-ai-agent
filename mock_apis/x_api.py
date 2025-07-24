import random
from datetime import datetime, timedelta
from typing import Dict, Any, List

class MockXAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.bangalore_hashtags = [
            "#Bengaluru", "#Bangalore", "#Nammabengaluru", "#BangaloreTraffic", 
            "#BangaloreWeather", "#TechCity", "#GardenCity", "#NammaMetro",
            "#BangaloreEvents", "#KarnatakaRain"
        ]
        
        self.sample_topics = [
            "traffic", "weather", "events", "infrastructure", "civic_issues",
            "metro", "airport", "tech_events", "cultural_events", "protests"
        ]
        
        self.sample_users = [
            {"username": "BangaloreTrafficPolice", "verified": True, "followers": 50000},
            {"username": "BMTCOfficial", "verified": True, "followers": 75000},
            {"username": "NammaMetroOfficial", "verified": True, "followers": 100000},
            {"username": "BangaloreCitizen", "verified": False, "followers": 5000},
            {"username": "TechBangalore", "verified": False, "followers": 25000}
        ]
    
    def search_tweets(self, query: str, count: int = 10, location: str = "Bangalore") -> Dict[str, Any]:
        """Mock tweet search with Bangalore-related content"""
        tweets = []
        
        for i in range(count):
            user = random.choice(self.sample_users)
            tweet_content = self._generate_mock_tweet_content(query)
            
            tweets.append({
                "id": f"mock_tweet_{random.randint(100000, 999999)}",
                "text": tweet_content,
                "user": {
                    "username": user["username"],
                    "verified": user["verified"],
                    "followers_count": user["followers"]
                },
                "created_at": (datetime.now() - timedelta(hours=random.randint(0, 48))).isoformat(),
                "retweet_count": random.randint(0, 100),
                "like_count": random.randint(0, 500),
                "reply_count": random.randint(0, 50),
                "location": "Bengaluru, Karnataka",
                "coordinates": {
                    "lat": 12.9716 + random.uniform(-0.1, 0.1),
                    "lng": 77.5946 + random.uniform(-0.1, 0.1)
                },
                "hashtags": random.sample(self.bangalore_hashtags, random.randint(1, 3)),
                "sentiment": random.choice(["positive", "negative", "neutral"]),
                "topic": random.choice(self.sample_topics)
            })
        
        return {
            "query": query,
            "location": location,
            "tweets": tweets,
            "total_count": count,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_trending_topics(self, location: str = "Bangalore") -> Dict[str, Any]:
        """Mock trending topics for Bangalore"""
        trending = []
        
        topics = [
            {"name": "#BangaloreTraffic", "tweet_volume": random.randint(1000, 5000)},
            {"name": "#NammaMetro", "tweet_volume": random.randint(500, 2000)},
            {"name": "#BangaloreWeather", "tweet_volume": random.randint(800, 3000)},
            {"name": "#TechBangalore", "tweet_volume": random.randint(600, 2500)},
            {"name": "#Bengaluru", "tweet_volume": random.randint(1500, 4000)}
        ]
        
        # Add some random current events
        for i in range(3):
            trending.append({
                "name": f"Mock Trending Topic {i+1}",
                "tweet_volume": random.randint(200, 1500),
                "category": random.choice(["civic", "weather", "traffic", "events", "tech"])
            })
        
        return {
            "location": location,
            "trending_topics": topics + trending,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_real_time_updates(self, keywords: List[str] = None) -> Dict[str, Any]:
        """Mock real-time updates stream"""
        if not keywords:
            keywords = ["Bangalore", "traffic", "weather", "metro"]
        
        updates = []
        for keyword in keywords[:5]:  # Limit to 5 keywords
            for i in range(random.randint(1, 3)):
                user = random.choice(self.sample_users)
                updates.append({
                    "id": f"realtime_{random.randint(10000, 99999)}",
                    "keyword": keyword,
                    "text": self._generate_mock_tweet_content(keyword),
                    "user": user["username"],
                    "timestamp": datetime.now().isoformat(),
                    "location": "Bengaluru",
                    "urgency": random.choice(["low", "medium", "high"]),
                    "category": random.choice(self.sample_topics)
                })
        
        return {
            "keywords": keywords,
            "updates": updates,
            "stream_timestamp": datetime.now().isoformat()
        }
    
    def _generate_mock_tweet_content(self, query: str) -> str:
        """Generate realistic tweet content based on query"""
        templates = {
            "traffic": [
                f"Heavy traffic jam on {random.choice(['Outer Ring Road', 'Electronic City', 'Whitefield'])} due to {random.choice(['accident', 'construction', 'heavy rain'])} #{query}",
                f"Avoid {random.choice(['Silk Board', 'Hebbal', 'KR Puram'])} junction - major congestion reported #{query}",
                f"Metro is the best option today! Road traffic is terrible near {random.choice(['Koramangala', 'Indiranagar', 'Marathahalli'])} #{query}"
            ],
            "weather": [
                f"Sudden downpour in {random.choice(['Koramangala', 'Jayanagar', 'HSR Layout'])}! Carry umbrellas #{query}",
                f"Beautiful sunny morning in Bangalore! Perfect weather for outdoor activities #{query}",
                f"Air quality is concerning today in {random.choice(['Whitefield', 'Electronic City', 'Hebbal'])} #{query}"
            ],
            "metro": [
                f"Namma Metro services running smoothly on {random.choice(['Purple Line', 'Green Line'])} #{query}",
                f"Metro delay reported between {random.choice(['Majestic', 'Cubbon Park', 'MG Road'])} stations #{query}",
                f"New metro extension opening soon! Great news for {random.choice(['Whitefield', 'Electronic City'])} commuters #{query}"
            ],
            "events": [
                f"Amazing cultural event happening at {random.choice(['Palace Grounds', 'Cubbon Park', 'Lalbagh'])} this weekend! #{query}",
                f"Tech conference in {random.choice(['Whitefield', 'Electronic City', 'Koramangala'])} - networking opportunity #{query}",
                f"Food festival at {random.choice(['Brigade Road', 'Commercial Street', 'Forum Mall'])} - must visit! #{query}"
            ]
        }
        
        # Try to match query with template categories
        for category, template_list in templates.items():
            if category.lower() in query.lower():
                return random.choice(template_list)
        
        # Default generic templates
        generic_templates = [
            f"Just experienced something interesting in Bangalore related to {query}! #Bengaluru",
            f"Living in Bangalore has its perks and challenges. Today's observation about {query} #NammaBengaluru",
            f"Another day in the Garden City! {query} continues to be a topic of discussion #Bangalore"
        ]
        
        return random.choice(generic_templates)
    
    def get_civic_issues(self) -> Dict[str, Any]:
        """Mock civic issues reported on social media"""
        issues = []
        
        issue_types = [
            "pothole", "street_light", "water_supply", "garbage_collection",
            "road_maintenance", "traffic_signal", "park_maintenance", "drainage"
        ]
        
        for i in range(random.randint(3, 8)):
            location = random.choice([
                "Koramangala", "Indiranagar", "Whitefield", "Electronic City",
                "Jayanagar", "Banashankari", "HSR Layout", "Marathahalli"
            ])
            
            issues.append({
                "id": f"civic_issue_{random.randint(1000, 9999)}",
                "type": random.choice(issue_types),
                "location": location,
                "description": f"Civic issue reported in {location} - needs attention",
                "severity": random.choice(["low", "medium", "high", "critical"]),
                "reported_by": random.choice(self.sample_users)["username"],
                "timestamp": (datetime.now() - timedelta(hours=random.randint(1, 72))).isoformat(),
                "status": random.choice(["reported", "acknowledged", "in_progress", "resolved"]),
                "coordinates": {
                    "lat": 12.9716 + random.uniform(-0.1, 0.1),
                    "lng": 77.5946 + random.uniform(-0.1, 0.1)
                }
            })
        
        return {
            "civic_issues": issues,
            "timestamp": datetime.now().isoformat(),
            "total_count": len(issues)
        } 