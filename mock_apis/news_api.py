import random
from datetime import datetime, timedelta
from typing import Dict, Any, List

class MockNewsAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.news_sources = [
            {"name": "Times of India", "reliability": "high", "domain": "timesofindia.com"},
            {"name": "The Hindu", "reliability": "high", "domain": "thehindu.com"},
            {"name": "Indian Express", "reliability": "high", "domain": "indianexpress.com"},
            {"name": "Deccan Herald", "reliability": "high", "domain": "deccanherald.com"},
            {"name": "News18", "reliability": "medium", "domain": "news18.com"},
            {"name": "NDTV", "reliability": "high", "domain": "ndtv.com"},
            {"name": "Local News Blog", "reliability": "low", "domain": "localnews.com"}
        ]
        
        self.news_categories = [
            "traffic", "weather", "infrastructure", "civic_issues", "politics",
            "technology", "business", "events", "crime", "environment"
        ]
    
    def search_news(self, query: str, location: str = "Bangalore", days_back: int = 7) -> Dict[str, Any]:
        """Mock news search for fact verification"""
        articles = []
        num_articles = random.randint(3, 10)
        
        for i in range(num_articles):
            source = random.choice(self.news_sources)
            category = random.choice(self.news_categories)
            
            # Try to match query with realistic news content
            title, content = self._generate_news_content(query, location, category)
            
            articles.append({
                "id": f"news_article_{random.randint(10000, 99999)}",
                "title": title,
                "content": content,
                "source": source,
                "category": category,
                "published_at": (datetime.now() - timedelta(days=random.randint(0, days_back))).isoformat(),
                "url": f"https://{source['domain']}/article/{random.randint(100000, 999999)}",
                "location": location,
                "credibility_score": self._calculate_credibility_score(source["reliability"]),
                "fact_check_status": random.choice(["verified", "unverified", "disputed", "false"]),
                "related_keywords": self._extract_keywords(query),
                "sentiment": random.choice(["positive", "negative", "neutral"])
            })
        
        return {
            "query": query,
            "location": location,
            "articles": articles,
            "total_results": num_articles,
            "search_timestamp": datetime.now().isoformat()
        }
    
    def fact_check(self, claim: str, location: str = "Bangalore") -> Dict[str, Any]:
        """Mock fact-checking service"""
        # Simulate fact-checking process
        verification_sources = random.sample(self.news_sources, random.randint(2, 4))
        
        fact_check_result = {
            "claim": claim,
            "location": location,
            "verification_status": random.choice(["true", "false", "partially_true", "unverified"]),
            "confidence_score": round(random.uniform(0.3, 0.95), 2),
            "sources_checked": len(verification_sources),
            "verification_sources": [
                {
                    "source": source["name"],
                    "reliability": source["reliability"],
                    "supports_claim": random.choice([True, False]),
                    "relevance_score": round(random.uniform(0.5, 1.0), 2)
                }
                for source in verification_sources
            ],
            "fact_check_summary": self._generate_fact_check_summary(claim),
            "timestamp": datetime.now().isoformat()
        }
        
        return fact_check_result
    
    def get_breaking_news(self, location: str = "Bangalore") -> Dict[str, Any]:
        """Mock breaking news for the location"""
        breaking_news = []
        num_breaking = random.randint(0, 3)  # Sometimes no breaking news
        
        for i in range(num_breaking):
            source = random.choice([s for s in self.news_sources if s["reliability"] in ["high", "medium"]])
            category = random.choice(["traffic", "weather", "civic_issues", "infrastructure"])
            
            breaking_news.append({
                "id": f"breaking_{random.randint(1000, 9999)}",
                "headline": self._generate_breaking_news_headline(category, location),
                "summary": f"Breaking news related to {category} in {location}",
                "source": source,
                "published_at": (datetime.now() - timedelta(minutes=random.randint(5, 180))).isoformat(),
                "severity": random.choice(["low", "medium", "high", "critical"]),
                "category": category,
                "affected_areas": random.sample([
                    "Koramangala", "Indiranagar", "Whitefield", "Electronic City",
                    "Jayanagar", "Banashankari", "HSR Layout", "Marathahalli"
                ], random.randint(1, 3))
            })
        
        return {
            "location": location,
            "breaking_news": breaking_news,
            "count": len(breaking_news),
            "timestamp": datetime.now().isoformat()
        }
    
    def verify_social_media_post(self, post_content: str, post_metadata: Dict) -> Dict[str, Any]:
        """Mock verification of social media posts against news sources"""
        # Extract key claims from the post
        verification_result = {
            "post_content": post_content,
            "post_metadata": post_metadata,
            "verification_status": random.choice(["verified", "disputed", "false", "unverified"]),
            "matching_news_articles": random.randint(0, 5),
            "credible_sources_count": random.randint(0, 3),
            "contradictory_sources_count": random.randint(0, 2),
            "overall_credibility": round(random.uniform(0.2, 0.9), 2),
            "verification_details": {
                "location_verified": random.choice([True, False]),
                "time_verified": random.choice([True, False]),
                "content_verified": random.choice([True, False]),
                "source_credible": random.choice([True, False])
            },
            "recommended_action": random.choice([
                "accept", "verify_further", "flag_misinformation", "request_official_confirmation"
            ]),
            "timestamp": datetime.now().isoformat()
        }
        
        return verification_result
    
    def _generate_news_content(self, query: str, location: str, category: str) -> tuple:
        """Generate realistic news title and content"""
        templates = {
            "traffic": [
                (f"Major traffic disruption in {location} due to ongoing construction",
                 f"Commuters in {location} faced significant delays today as construction work on major roads continues. Authorities advise using alternate routes."),
                (f"{location} traffic police implement new signal system",
                 f"In an effort to reduce congestion, {location} traffic police have installed new intelligent traffic signals at key intersections.")
            ],
            "weather": [
                (f"Heavy rains lash {location}, waterlogging reported in several areas",
                 f"Monsoon rains have caused waterlogging in low-lying areas of {location}. Civic authorities are working to clear drainage systems."),
                (f"{location} experiences unusual weather patterns this season",
                 f"Meteorological department reports unusual weather conditions in {location} with unexpected temperature variations.")
            ],
            "civic_issues": [
                (f"Residents of {location} protest poor waste management",
                 f"Citizens have organized protests demanding better waste management services in their localities across {location}."),
                (f"Water supply disruption affects several areas in {location}",
                 f"Technical issues at the water treatment plant have led to supply disruptions in multiple areas of {location}.")
            ],
            "infrastructure": [
                (f"New metro line extension approved for {location}",
                 f"Government has approved the extension of metro services to connect more areas in {location}, improving public transportation."),
                (f"Road infrastructure upgrade begins in {location}",
                 f"Major road infrastructure improvements have commenced in {location} to address growing traffic concerns.")
            ]
        }
        
        if category in templates:
            return random.choice(templates[category])
        else:
            return (
                f"General news about {query} in {location}",
                f"This is a general news article about {query} happening in {location}. More details are being investigated."
            )
    
    def _generate_fact_check_summary(self, claim: str) -> str:
        """Generate a fact-check summary"""
        summaries = [
            f"After checking multiple sources, the claim appears to be accurate with minor details requiring verification.",
            f"The claim has been partially verified, but some aspects need additional confirmation from official sources.",
            f"Multiple credible sources contradict this claim, suggesting it may be false or misleading.",
            f"Insufficient reliable sources available to fully verify this claim at this time."
        ]
        return random.choice(summaries)
    
    def _generate_breaking_news_headline(self, category: str, location: str) -> str:
        """Generate breaking news headlines"""
        headlines = {
            "traffic": [
                f"BREAKING: Major accident blocks key highway in {location}",
                f"ALERT: Traffic diversions in effect across {location} due to emergency repairs"
            ],
            "weather": [
                f"WEATHER ALERT: Heavy rainfall warning issued for {location}",
                f"BREAKING: Unexpected weather conditions disrupt normal life in {location}"
            ],
            "civic_issues": [
                f"URGENT: Water supply disruption affects large areas of {location}",
                f"BREAKING: Power outage reported in multiple {location} neighborhoods"
            ],
            "infrastructure": [
                f"BREAKING: Metro services suspended temporarily in {location}",
                f"URGENT: Bridge closure affects major routes in {location}"
            ]
        }
        
        return random.choice(headlines.get(category, [f"BREAKING: Developing situation in {location}"]))
    
    def _calculate_credibility_score(self, reliability: str) -> float:
        """Calculate credibility score based on source reliability"""
        scores = {
            "high": round(random.uniform(0.8, 0.95), 2),
            "medium": round(random.uniform(0.6, 0.8), 2),
            "low": round(random.uniform(0.3, 0.6), 2)
        }
        return scores.get(reliability, 0.5)
    
    def _extract_keywords(self, query: str) -> List[str]:
        """Extract keywords from query for relevance matching"""
        # Simple keyword extraction
        keywords = query.lower().split()
        bangalore_keywords = ["bangalore", "bengaluru", "traffic", "weather", "metro", "civic"]
        return keywords + random.sample(bangalore_keywords, random.randint(1, 3)) 