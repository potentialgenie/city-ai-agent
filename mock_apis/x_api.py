import random
from datetime import datetime, timedelta
from typing import Dict, Any, List

class MockXAPI:
    """
    SIMPLE Mock X API with basic Bangalore tweets
    Agent-2 handles all intelligent analysis (location, sentiment, fact-checking)
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        
        # Simple Bangalore-related tweets (real events and common issues)
        self.sample_tweets = [
            "Traffic is really bad near Silk Board junction today. Took me 2 hours to reach office.",
            "Namma Metro Purple line is delayed by 15 minutes. Commuters are waiting at Cubbon Park station.",
            "Heavy rain in Koramangala area. Roads are flooded and vehicles are moving slowly.",
            "New cafe opened in Indiranagar! Amazing coffee and great ambiance. Must visit place.",
            "Power cut in Whitefield since morning. When will BESCOM fix this issue?",
            "Tech conference happening at Electronic City this weekend. Expecting 5000+ attendees.",
            "Water supply problem in Jayanagar 4th block. Residents are facing difficulties.",
            "Festival celebration at Lalbagh today. Beautiful flower show and cultural programs.",
            "Potholes on Outer Ring Road causing problems for daily commuters. Needs immediate attention.",
            "Metro construction work near Hebbal causing traffic diversions. Plan your routes accordingly.",
            "Amazing weather today in Bangalore! Perfect for outdoor activities and sightseeing.",
            "Street food festival happening at Brigade Road this weekend. Don't miss the local delicacies.",
            "IT companies in Whitefield organizing job fair next week. Great opportunity for freshers.",
            "Bangalore airport is really crowded today. Flight delays due to fog in Delhi.",
            "Marathon event in Bangalore tomorrow morning. Several roads will be closed for traffic.",
            "Local cricket match happening at Chinnaswamy stadium. Tickets are selling fast.",
            "Dengue cases increasing in HSR Layout area. Please take necessary precautions.",
            "New shopping mall opened in Marathahalli. Grand opening offers and entertainment shows.",
            "Bus service disrupted on Mysore Road due to bandh. Commuters facing inconvenience.",
            "Diwali celebration preparations in full swing across Bangalore. Markets are very busy."
        ]
        
        # Simple user profiles
        self.sample_users = [
            {"username": "bangalore_citizen1", "followers": 245},
            {"username": "techie_blr", "followers": 892},
            {"username": "daily_commuter", "followers": 156},
            {"username": "food_lover_bg", "followers": 734},
            {"username": "blr_student", "followers": 89},
            {"username": "local_resident", "followers": 342},
            {"username": "office_goer", "followers": 567},
            {"username": "bangalore_explorer", "followers": 1203}
        ]
    
    def search_tweets(self, query: str, count: int = 10, location: str = "Bangalore") -> Dict[str, Any]:
        """
        SIMPLE Mock tweet search - returns basic JSON structure
        Agent-2 will handle location extraction, sentiment analysis, and fact-checking
        """
        tweets = []
        
        for i in range(count):
            # Pick random tweets from our simple dataset
            tweet_text = random.choice(self.sample_tweets)
            user = random.choice(self.sample_users)
            
            # Create simple tweet structure
            tweets.append({
                "id": f"tweet_{random.randint(100000, 999999)}",
                "text": tweet_text,
                "username": user["username"],
                "likes": random.randint(0, 100),
                "retweets": random.randint(0, 50),
                "replies": random.randint(0, 25),
                "followers": user["followers"],
                "created_at": (datetime.now() - timedelta(hours=random.randint(1, 48))).isoformat()
            })
        
        return {
            "query": query,
            "location": location,
            "tweets": tweets,
            "total_results": count,
            "timestamp": datetime.now().isoformat(),
            "source": "Simple Mock Data"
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