#!/usr/bin/env python3
"""
Real News API Implementation
Replaces mock_apis/news_api.py with actual NewsAPI.org calls
"""

import requests
from typing import Dict, Any, List
from datetime import datetime, timedelta
import json

from config import Config

class RealNewsAPI:
    """
    Real News API using NewsAPI.org
    Get your API key from: https://newsapi.org/
    """
    
    def __init__(self):
        self.api_key = Config.NEWS_API_KEY
        self.base_url = Config.NEWS_API_BASE_URL
        
        if self.api_key == "your_news_api_key_here":
            print("⚠️  WARNING: Using placeholder News API key. Get real key from https://newsapi.org/")
    
    def search_news(self, query: str, location: str = "Bangalore") -> Dict[str, Any]:
        """
        Search for news articles related to a query and location
        
        Args:
            query: Search query (e.g., "traffic", "weather", "events")
            location: Location context (default: "Bangalore")
        
        Returns:
            Dictionary with news articles (NO confidence scores - raw data only)
        """
        try:
            # Combine query with location for better results
            search_query = f"{query} {location}"
            
            url = f"{self.base_url}/everything"
            params = {
                "q": search_query,
                "apiKey": self.api_key,
                "language": "en",
                "sortBy": "publishedAt",
                "pageSize": 20,  # Limit results
                "from": (datetime.now() - timedelta(days=7)).isoformat()  # Last 7 days
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 401:
                return self._get_fallback_news(query, location, "Invalid API key")
            elif response.status_code == 429:
                return self._get_fallback_news(query, location, "Rate limit exceeded")
            elif response.status_code != 200:
                return self._get_fallback_news(query, location, f"HTTP {response.status_code}")
            
            data = response.json()
            
            if data["status"] != "ok":
                return self._get_fallback_news(query, location, f"API status: {data['status']}")
            
            # Process articles - return RAW data without confidence scores
            articles = []
            for article in data["articles"][:15]:  # Limit to 15 articles
                
                # Skip articles with missing essential data
                if not article.get("title") or not article.get("description"):
                    continue
                
                processed_article = {
                    "title": article["title"],
                    "description": article["description"],
                    "content": article.get("content", "")[:500],  # Truncate content
                    "url": article["url"],
                    "source": {
                        "name": article["source"]["name"],
                        "id": article["source"].get("id", "")
                    },
                    "author": article.get("author", "Unknown"),
                    "published_at": article["publishedAt"],
                    "url_to_image": article.get("urlToImage", ""),
                    "relevance_score": self._calculate_relevance(article, query, location),
                    "article_id": f"news_{hash(article['url'])}",
                    "timestamp": datetime.now().isoformat()
                    # NOTE: NO confidence_score here - this is RAW data!
                    # Agent-2 will use Gemini to analyze credibility
                }
                
                articles.append(processed_article)
            
            # Sort by relevance and recency
            articles.sort(key=lambda x: (x["relevance_score"], x["published_at"]), reverse=True)
            
            news_data = {
                "query": query,
                "location": location,
                "search_query": search_query,
                "total_results": len(articles),
                "articles": articles,
                "timestamp": datetime.now().isoformat(),
                "source": "NewsAPI.org",
                "api_status": "success"
            }
            
            print(f"📰 Found {len(articles)} news articles for '{query}' in {location}")
            return news_data
            
        except requests.exceptions.Timeout:
            return self._get_fallback_news(query, location, "API timeout")
        except Exception as e:
            return self._get_fallback_news(query, location, str(e))
    
    def get_breaking_news(self, location: str = "Bangalore") -> Dict[str, Any]:
        """
        Get breaking news for a location
        
        Args:
            location: Location for news (default: "Bangalore")
        
        Returns:
            Dictionary with breaking news articles
        """
        try:
            url = f"{self.base_url}/top-headlines"
            params = {
                "q": location,
                "apiKey": self.api_key,
                "language": "en",
                "pageSize": 10,
                "country": "in"  # India
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code != 200:
                return self._get_fallback_breaking_news(location, f"HTTP {response.status_code}")
            
            data = response.json()
            
            if data["status"] != "ok":
                return self._get_fallback_breaking_news(location, f"API status: {data['status']}")
            
            # Process breaking news articles
            articles = []
            for article in data["articles"]:
                if not article.get("title"):
                    continue
                
                processed_article = {
                    "title": article["title"],
                    "description": article.get("description", ""),
                    "content": article.get("content", "")[:300],
                    "url": article["url"],
                    "source": {
                        "name": article["source"]["name"],
                        "id": article["source"].get("id", "")
                    },
                    "author": article.get("author", "Unknown"),
                    "published_at": article["publishedAt"],
                    "url_to_image": article.get("urlToImage", ""),
                    "priority": "high",  # Breaking news has high priority
                    "article_id": f"breaking_{hash(article['url'])}",
                    "timestamp": datetime.now().isoformat()
                }
                
                articles.append(processed_article)
            
            breaking_news_data = {
                "location": location,
                "total_results": len(articles),
                "articles": articles,
                "timestamp": datetime.now().isoformat(),
                "source": "NewsAPI.org Top Headlines",
                "api_status": "success",
                "news_type": "breaking"
            }
            
            print(f"🚨 Found {len(articles)} breaking news articles for {location}")
            return breaking_news_data
            
        except Exception as e:
            return self._get_fallback_breaking_news(location, str(e))
    
    def verify_news_source(self, source_name: str) -> Dict[str, Any]:
        """
        Get information about a news source for credibility assessment
        
        Args:
            source_name: Name of the news source
        
        Returns:
            Dictionary with source information
        """
        try:
            url = f"{self.base_url}/sources"
            params = {
                "apiKey": self.api_key,
                "language": "en",
                "country": "in"
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code != 200:
                return self._get_fallback_source_info(source_name, f"HTTP {response.status_code}")
            
            data = response.json()
            
            if data["status"] != "ok":
                return self._get_fallback_source_info(source_name, f"API status: {data['status']}")
            
            # Find matching source
            matching_source = None
            for source in data["sources"]:
                if source_name.lower() in source["name"].lower() or source["name"].lower() in source_name.lower():
                    matching_source = source
                    break
            
            if matching_source:
                source_info = {
                    "source_name": source_name,
                    "official_name": matching_source["name"],
                    "description": matching_source["description"],
                    "url": matching_source["url"],
                    "category": matching_source["category"],
                    "language": matching_source["language"],
                    "country": matching_source["country"],
                    "verified": True,
                    "timestamp": datetime.now().isoformat(),
                    "source": "NewsAPI.org Sources",
                    "api_status": "success"
                }
            else:
                source_info = {
                    "source_name": source_name,
                    "verified": False,
                    "reason": "Source not found in verified sources list",
                    "timestamp": datetime.now().isoformat(),
                    "source": "NewsAPI.org Sources",
                    "api_status": "not_found"
                }
            
            return source_info
            
        except Exception as e:
            return self._get_fallback_source_info(source_name, str(e))
    
    def _calculate_relevance(self, article: Dict, query: str, location: str) -> float:
        """
        Calculate relevance score for an article based on query and location
        
        Returns:
            Float between 0.0 and 1.0
        """
        score = 0.0
        
        # Check title relevance
        title = article.get("title", "").lower()
        if query.lower() in title:
            score += 0.4
        if location.lower() in title:
            score += 0.3
        
        # Check description relevance
        description = article.get("description", "").lower()
        if query.lower() in description:
            score += 0.2
        if location.lower() in description:
            score += 0.1
        
        # Bonus for recent articles
        published_at = article.get("publishedAt", "")
        if published_at:
            try:
                pub_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                hours_ago = (datetime.now() - pub_date.replace(tzinfo=None)).total_seconds() / 3600
                if hours_ago < 24:  # Last 24 hours
                    score += 0.1
            except:
                pass
        
        return min(score, 1.0)  # Cap at 1.0
    
    def _get_fallback_news(self, query: str, location: str, error_reason: str) -> Dict[str, Any]:
        """Return fallback news data when API fails"""
        print(f"📰 NewsAPI failed for '{query}' in {location}: {error_reason}. Using fallback data.")
        
        # Create some generic fallback articles
        fallback_articles = [
            {
                "title": f"{query.title()} Update in {location}",
                "description": f"Latest information about {query} in {location} area.",
                "content": f"Recent reports indicate ongoing {query} situation in {location}. Local authorities are monitoring the situation.",
                "url": "https://example.com/fallback-article",
                "source": {"name": "Local News", "id": "local"},
                "author": "Staff Reporter",
                "published_at": datetime.now().isoformat(),
                "relevance_score": 0.8,
                "article_id": f"fallback_{query}_{location}",
                "timestamp": datetime.now().isoformat()
            }
        ]
        
        return {
            "query": query,
            "location": location,
            "total_results": len(fallback_articles),
            "articles": fallback_articles,
            "timestamp": datetime.now().isoformat(),
            "source": "Fallback Data",
            "api_status": "failed",
            "error_reason": error_reason
        }
    
    def _get_fallback_breaking_news(self, location: str, error_reason: str) -> Dict[str, Any]:
        """Return fallback breaking news when API fails"""
        print(f"🚨 Breaking news API failed for {location}: {error_reason}. Using fallback data.")
        
        fallback_articles = [
            {
                "title": f"Local Updates from {location}",
                "description": f"General updates and information from {location} area.",
                "content": f"Regular updates from {location}. Stay tuned for more information.",
                "url": "https://example.com/fallback-breaking",
                "source": {"name": "Local News", "id": "local"},
                "author": "News Team",
                "published_at": datetime.now().isoformat(),
                "priority": "medium",
                "article_id": f"fallback_breaking_{location}",
                "timestamp": datetime.now().isoformat()
            }
        ]
        
        return {
            "location": location,
            "total_results": len(fallback_articles),
            "articles": fallback_articles,
            "timestamp": datetime.now().isoformat(),
            "source": "Fallback Data",
            "api_status": "failed",
            "error_reason": error_reason,
            "news_type": "breaking"
        }
    
    def _get_fallback_source_info(self, source_name: str, error_reason: str) -> Dict[str, Any]:
        """Return fallback source information when API fails"""
        print(f"📊 Source verification failed for {source_name}: {error_reason}. Using fallback data.")
        
        return {
            "source_name": source_name,
            "verified": False,
            "reason": f"Could not verify source: {error_reason}",
            "timestamp": datetime.now().isoformat(),
            "source": "Fallback Data",
            "api_status": "failed",
            "error_reason": error_reason
        } 