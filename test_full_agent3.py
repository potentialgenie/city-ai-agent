#!/usr/bin/env python3
"""
Test Full Agent-3 Service
=========================

This script tests the full Agent-3 service capabilities including:
- Bangalore location extraction
- Future event detection
- AI-powered analysis
- Vector database storage
- Real-time data collection

Usage:
    python test_full_agent3.py
"""

import asyncio
import json
import logging
import sys
import os
from datetime import datetime
from typing import Dict, List, Optional

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Direct import to avoid __init__.py issues
try:
    # Import Agent-3 components directly
    from agents.agent3 import (
        NewsArticle,
        GoogleAIService,
        NewsDataCollector, 
        GoogleEnhancedValidator,
        GoogleEnhancedVectorDatabase
    )
    from config import Config
    print("✅ Successfully imported Agent-3 components")
except Exception as e:
    print(f"❌ Error importing Agent-3 components: {e}")
    sys.exit(1)

class FullAgent3Tester:
    """Test the full Agent-3 capabilities"""
    
    def __init__(self):
        self.config = {
            'google_api_key': Config.GOOGLE_API_KEY,
            'newsapi_key': Config.NEWS_API_KEY,
            'google_project_id': Config.GCP_PROJECT_ID,
            'google_location': 'us-central1',
            'google_credentials_path': Config.GCP_CREDENTIALS_PATH
        }
        
        # Initialize components
        self.ai_service = GoogleAIService(self.config)
        self.validator = GoogleEnhancedValidator(self.config)
        self.vector_db = GoogleEnhancedVectorDatabase(self.config)
        self.collector = NewsDataCollector(self.config)
        
    async def test_data_collection(self):
        """Test data collection from various sources"""
        print("\n🔍 Testing Data Collection...")
        
        all_articles = []
        
        # Test Google News
        try:
            print("  📰 Testing Google News...")
            articles = await self.collector.fetch_google_news()
            all_articles.extend(articles)
            print(f"    ✅ Collected {len(articles)} articles from Google News")
        except Exception as e:
            print(f"    ❌ Error with Google News: {e}")
        
        # Test RSS Feeds
        try:
            print("  📡 Testing RSS Feeds...")
            articles = await self.collector.fetch_rss_feeds()
            all_articles.extend(articles)
            print(f"    ✅ Collected {len(articles)} articles from RSS feeds")
        except Exception as e:
            print(f"    ❌ Error with RSS feeds: {e}")
        
        # Test Reddit
        try:
            print("  🤖 Testing Reddit...")
            articles = await self.collector.fetch_reddit_posts()
            all_articles.extend(articles)
            print(f"    ✅ Collected {len(articles)} articles from Reddit")
        except Exception as e:
            print(f"    ❌ Error with Reddit: {e}")
        
        # Test News API (if available)
        if Config.NEWS_API_KEY and Config.NEWS_API_KEY != "your_news_api_key_here":
            try:
                print("  📊 Testing News API...")
                articles = await self.collector.fetch_newsapi_articles()
                all_articles.extend(articles)
                print(f"    ✅ Collected {len(articles)} articles from News API")
            except Exception as e:
                print(f"    ❌ Error with News API: {e}")
        else:
            print("  ⚠️  News API not configured")
        
        print(f"\n📊 Total articles collected: {len(all_articles)}")
        return all_articles
    
    async def test_ai_analysis(self, articles: List[NewsArticle]):
        """Test AI analysis with Gemini"""
        print("\n🤖 Testing AI Analysis...")
        
        if not articles:
            print("  ⚠️  No articles to analyze")
            return []
        
        processed_articles = []
        
        for i, article in enumerate(articles[:3]):  # Test first 3 articles
            try:
                print(f"  📝 Analyzing article {i+1}: {article.title[:50]}...")
                
                # AI analysis with Gemini
                ai_analysis = await self.ai_service.analyze_article_with_gemini(article)
                article.ai_analysis = ai_analysis
                
                if ai_analysis:
                    print(f"    ✅ AI Analysis completed")
                    print(f"    📍 Category: {ai_analysis.get('category', 'Unknown')}")
                    print(f"    🎭 Sentiment: {ai_analysis.get('sentiment', 'Unknown')}")
                    print(f"    🏛️  Credibility: {ai_analysis.get('credibility_score', 'Unknown')}")
                    
                    # Check for Bangalore locations
                    if 'bangalore_locations' in ai_analysis and ai_analysis['bangalore_locations']:
                        print(f"    🏙️  Bangalore Locations: {ai_analysis['bangalore_locations']}")
                    
                    # Check for future events
                    if ai_analysis.get('future_event', False):
                        print(f"    📅 Future Event: Yes")
                else:
                    print(f"    ⚠️  No AI analysis available")
                
                processed_articles.append(article)
                
            except Exception as e:
                print(f"    ❌ Error analyzing article: {e}")
                # Add fallback processing
                article.category = self._extract_category_fallback(article.title, article.content)
                processed_articles.append(article)
        
        return processed_articles
    
    def _extract_category_fallback(self, title: str, content: str) -> str:
        """Fallback category extraction"""
        text = (title + " " + content).lower()
        
        if any(word in text for word in ['traffic', 'road', 'vehicle', 'transport']):
            return 'traffic'
        elif any(word in text for word in ['weather', 'rain', 'temperature', 'climate']):
            return 'weather'
        elif any(word in text for word in ['event', 'festival', 'celebration', 'concert']):
            return 'events'
        elif any(word in text for word in ['bangalore', 'bengaluru', 'koramangala', 'whitefield', 'indiranagar']):
            return 'bangalore_news'
        else:
            return 'general'
    
    async def test_validation_and_storage(self, articles: List[NewsArticle]):
        """Test validation and vector database storage"""
        print("\n💾 Testing Validation and Storage...")
        
        if not articles:
            print("  ⚠️  No articles to validate")
            return 0
        
        # Validate articles
        valid_articles = [article for article in articles if self.validator.is_valid_article(article)]
        print(f"  ✅ Validated {len(valid_articles)} out of {len(articles)} articles")
        
        # Store in vector database
        try:
            stored_count = self.vector_db.store_articles(valid_articles)
            print(f"  💾 Stored {stored_count} articles in vector database")
            return stored_count
        except Exception as e:
            print(f"  ❌ Error storing articles: {e}")
            return 0
    
    def test_search_capabilities(self):
        """Test search capabilities"""
        print("\n🔍 Testing Search Capabilities...")
        
        # Test recent articles
        try:
            recent = self.vector_db.search_similar("recent news", k=5)
            print(f"  📰 Recent articles: {len(recent)} found")
            for i, article in enumerate(recent[:3]):
                print(f"    {i+1}. {article.get('title', 'No title')[:60]}...")
        except Exception as e:
            print(f"  ❌ Error searching recent articles: {e}")
        
        # Test Bangalore search
        try:
            bangalore = self.vector_db.search_similar("Bangalore Bengaluru", k=5)
            print(f"  🏙️  Bangalore articles: {len(bangalore)} found")
            for i, article in enumerate(bangalore[:3]):
                print(f"    {i+1}. {article.get('title', 'No title')[:60]}...")
        except Exception as e:
            print(f"  ❌ Error searching Bangalore articles: {e}")
        
        # Test future events search
        try:
            future = self.vector_db.search_similar("future event upcoming", k=5)
            print(f"  📅 Future events: {len(future)} found")
            for i, article in enumerate(future[:3]):
                print(f"    {i+1}. {article.get('title', 'No title')[:60]}...")
        except Exception as e:
            print(f"  ❌ Error searching future events: {e}")
    
    def test_vector_db_stats(self):
        """Test vector database statistics"""
        print("\n📊 Testing Vector Database Statistics...")
        
        try:
            stats = self.vector_db.get_stats()
            print(f"  📈 Total articles: {stats.get('total_articles', 0)}")
            print(f"  🗂️  Index size: {stats.get('index_size', 0)}")
            print(f"  💾 Database size: {stats.get('db_size_mb', 0):.2f} MB")
        except Exception as e:
            print(f"  ❌ Error getting stats: {e}")
    
    async def run_full_test(self):
        """Run the complete test suite"""
        print("🚀 Starting Full Agent-3 Test Suite")
        print("=" * 50)
        
        # Test 1: Data Collection
        articles = await self.test_data_collection()
        
        # Test 2: AI Analysis
        processed_articles = await self.test_ai_analysis(articles)
        
        # Test 3: Validation and Storage
        stored_count = await self.test_validation_and_storage(processed_articles)
        
        # Test 4: Search Capabilities
        self.test_search_capabilities()
        
        # Test 5: Statistics
        self.test_vector_db_stats()
        
        # Summary
        print("\n" + "=" * 50)
        print("📋 Test Summary")
        print("=" * 50)
        print(f"📰 Articles collected: {len(articles)}")
        print(f"🤖 Articles processed with AI: {len(processed_articles)}")
        print(f"💾 Articles stored: {stored_count}")
        
        # Count Bangalore articles
        bangalore_count = sum(1 for article in processed_articles 
                            if 'bangalore' in article.content.lower() or 
                               'bengaluru' in article.content.lower())
        print(f"🏙️  Bangalore-related articles: {bangalore_count}")
        
        # Count future events
        future_events_count = sum(1 for article in processed_articles 
                                if article.ai_analysis and 
                                   article.ai_analysis.get('future_event', False))
        print(f"📅 Future events detected: {future_events_count}")
        
        print("\n✅ Full Agent-3 test completed!")

async def main():
    """Main test function"""
    tester = FullAgent3Tester()
    await tester.run_full_test()

if __name__ == "__main__":
    asyncio.run(main()) 