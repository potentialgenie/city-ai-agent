#!/usr/bin/env python3
"""
Isolated Agent-3 Test
=====================

This script tests Agent-3 capabilities by directly implementing the components
without importing the problematic modules that cause Pydantic errors.

Usage:
    python isolated_agent3_test.py
"""

import asyncio
import json
import logging
import sys
import os
import hashlib
import aiohttp
import requests
import feedparser
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from urllib.parse import urlparse
import re
import sqlite3
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import pickle
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class NewsArticle:
    """Data structure for news articles"""
    title: str
    content: str
    url: str
    source: str
    published_at: datetime
    author: Optional[str] = None
    category: Optional[str] = None
    sentiment: Optional[float] = None
    embedding: Optional[List[float]] = None
    content_hash: Optional[str] = None
    social_mentions: int = 0
    credibility_score: float = 0.5
    ai_analysis: Optional[Dict] = None
    fact_check_score: Optional[float] = None

class SimpleAIService:
    """Simplified AI service for testing"""
    
    def __init__(self, config: Dict):
        self.config = config
        
    async def analyze_article_with_gemini(self, article: NewsArticle) -> Dict:
        """Analyze article with AI (simplified version)"""
        try:
            # Simulate AI analysis
            analysis = {
                'category': self._extract_category(article.title, article.content),
                'sentiment': self._extract_sentiment(article.content),
                'credibility_score': 0.7,
                'bangalore_locations': self._extract_bangalore_locations(article.content),
                'future_event': self._detect_future_event(article.content),
                'summary': article.content[:200] + "..." if len(article.content) > 200 else article.content
            }
            return analysis
        except Exception as e:
            logger.error(f"Error in AI analysis: {e}")
            return {}
    
    def _extract_category(self, title: str, content: str) -> str:
        """Extract category from title and content"""
        text = (title + " " + content).lower()
        
        if any(word in text for word in ['traffic', 'road', 'vehicle', 'transport', 'congestion']):
            return 'traffic'
        elif any(word in text for word in ['weather', 'rain', 'temperature', 'climate', 'storm']):
            return 'weather'
        elif any(word in text for word in ['event', 'festival', 'celebration', 'concert', 'party']):
            return 'events'
        elif any(word in text for word in ['bangalore', 'bengaluru', 'koramangala', 'whitefield', 'indiranagar']):
            return 'bangalore_news'
        elif any(word in text for word in ['covid', 'virus', 'health', 'medical', 'hospital']):
            return 'health'
        else:
            return 'general'
    
    def _extract_sentiment(self, content: str) -> float:
        """Extract sentiment score"""
        positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'positive']
        negative_words = ['bad', 'terrible', 'awful', 'horrible', 'negative', 'problem']
        
        text = content.lower()
        positive_count = sum(1 for word in positive_words if word in text)
        negative_count = sum(1 for word in negative_words if word in text)
        
        if positive_count > negative_count:
            return 0.7
        elif negative_count > positive_count:
            return 0.3
        else:
            return 0.5
    
    def _extract_bangalore_locations(self, content: str) -> List[str]:
        """Extract Bangalore-specific locations"""
        bangalore_locations = [
            'koramangala', 'whitefield', 'indiranagar', 'jayanagar', 'basavanagudi',
            'malleshwaram', 'rajajinagar', 'yeshwanthpur', 'hebbal', 'electronic city',
            'marathahalli', 'bellandur', 'sarjapur', 'hsr layout', 'bommanahalli',
            'domlur', 'ulsoor', 'cunningham road', 'mg road', 'brigade road'
        ]
        
        text = content.lower()
        found_locations = [loc for loc in bangalore_locations if loc in text]
        return found_locations
    
    def _detect_future_event(self, content: str) -> bool:
        """Detect if content mentions a future event"""
        future_indicators = [
            'tomorrow', 'next week', 'next month', 'upcoming', 'scheduled',
            'will be', 'going to', 'planning', 'announced', 'event on'
        ]
        
        text = content.lower()
        return any(indicator in text for indicator in future_indicators)

class SimpleDataCollector:
    """Simplified data collector"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.session = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def fetch_google_news(self) -> List[NewsArticle]:
        """Fetch news from Google News RSS"""
        articles = []
        try:
            # Google News RSS feed
            url = "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"
            
            if self.session:
                async with self.session.get(url) as response:
                    if response.status == 200:
                        content = await response.text()
                        feed = feedparser.parse(content)
                        
                        for entry in feed.entries[:10]:  # Limit to 10 articles
                            article = NewsArticle(
                                title=entry.title,
                                content=entry.get('summary', ''),
                                url=entry.link,
                                source='Google News',
                                published_at=datetime.now(),
                                category='general'
                            )
                            articles.append(article)
                            
        except Exception as e:
            logger.error(f"Error fetching Google News: {e}")
        
        return articles
    
    async def fetch_rss_feeds(self) -> List[NewsArticle]:
        """Fetch from RSS feeds"""
        articles = []
        rss_feeds = [
            "https://feeds.bbci.co.uk/news/rss.xml",
            "https://rss.cnn.com/rss/edition.rss",
            "https://feeds.reuters.com/reuters/topNews"
        ]
        
        try:
            for feed_url in rss_feeds:
                if self.session:
                    async with self.session.get(feed_url) as response:
                        if response.status == 200:
                            content = await response.text()
                            feed = feedparser.parse(content)
                            
                            for entry in feed.entries[:5]:  # Limit to 5 articles per feed
                                article = NewsArticle(
                                    title=entry.title,
                                    content=entry.get('summary', ''),
                                    url=entry.link,
                                    source=feed.feed.get('title', 'RSS Feed'),
                                    published_at=datetime.now(),
                                    category='general'
                                )
                                articles.append(article)
                                
        except Exception as e:
            logger.error(f"Error fetching RSS feeds: {e}")
        
        return articles
    
    async def fetch_reddit_posts(self) -> List[NewsArticle]:
        """Fetch posts from Reddit"""
        articles = []
        try:
            # Reddit API endpoint (simplified)
            url = "https://www.reddit.com/r/bangalore/.json"
            headers = {'User-Agent': 'Mozilla/5.0'}
            
            if self.session:
                async with self.session.get(url, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        for post in data.get('data', {}).get('children', [])[:5]:
                            post_data = post.get('data', {})
                            article = NewsArticle(
                                title=post_data.get('title', ''),
                                content=post_data.get('selftext', ''),
                                url=f"https://reddit.com{post_data.get('permalink', '')}",
                                source='Reddit r/bangalore',
                                published_at=datetime.fromtimestamp(post_data.get('created_utc', 0)),
                                category='bangalore_news'
                            )
                            articles.append(article)
                            
        except Exception as e:
            logger.error(f"Error fetching Reddit posts: {e}")
        
        return articles

class SimpleValidator:
    """Simplified validator"""
    
    def __init__(self, config: Dict):
        self.config = config
    
    def calculate_content_hash(self, article: NewsArticle) -> str:
        """Calculate content hash for deduplication"""
        content = f"{article.title}{article.content}{article.url}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def is_valid_article(self, article: NewsArticle) -> bool:
        """Validate article"""
        if not article.title or not article.content:
            return False
        
        if len(article.title) < 10 or len(article.content) < 50:
            return False
        
        if not self._is_valid_url(article.url):
            return False
        
        return True
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False

class SimpleVectorDatabase:
    """Simplified vector database"""
    
    def __init__(self, config: Dict, db_path: str = "simple_news_vector_db"):
        self.config = config
        self.db_path = db_path
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.index = None
        self.articles = []
        
        # Create directories
        Path(self.db_path).mkdir(exist_ok=True)
        
        # Initialize database
        self._init_metadata_db()
        self._load_index()
    
    def _init_metadata_db(self):
        """Initialize metadata database"""
        try:
            conn = sqlite3.connect(f'{self.db_path}/metadata.db')
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    url TEXT NOT NULL,
                    source TEXT NOT NULL,
                    published_at DATETIME NOT NULL,
                    category TEXT,
                    sentiment REAL,
                    content_hash TEXT UNIQUE,
                    credibility_score REAL DEFAULT 0.5,
                    ai_analysis TEXT,
                    embedding_id INTEGER
                )
            ''')
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error initializing metadata database: {e}")
    
    def _load_index(self):
        """Load or create FAISS index"""
        try:
            index_path = f'{self.db_path}/faiss_index.pkl'
            if os.path.exists(index_path):
                with open(index_path, 'rb') as f:
                    self.index = pickle.load(f)
                logger.info(f"Loaded existing FAISS index with {self.index.ntotal} vectors")
            else:
                # Create new index
                dimension = self.embedding_model.get_sentence_embedding_dimension()
                self.index = faiss.IndexFlatIP(dimension)
                logger.info(f"Created new FAISS index with dimension {dimension}")
        except Exception as e:
            logger.error(f"Error loading FAISS index: {e}")
    
    def _save_index(self):
        """Save FAISS index"""
        try:
            index_path = f'{self.db_path}/faiss_index.pkl'
            with open(index_path, 'wb') as f:
                pickle.dump(self.index, f)
        except Exception as e:
            logger.error(f"Error saving FAISS index: {e}")
    
    def generate_embeddings(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """Generate embeddings for articles"""
        if not articles:
            return articles
        
        try:
            # Prepare texts for embedding
            texts = [f"{article.title} {article.content}" for article in articles]
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
            
            # Assign embeddings to articles
            for i, article in enumerate(articles):
                article.embedding = embeddings[i].tolist()
            
            return articles
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            return articles
    
    def store_articles(self, articles: List[NewsArticle]) -> int:
        """Store articles in vector database"""
        if not articles:
            return 0
        
        try:
            # Generate embeddings
            articles_with_embeddings = self.generate_embeddings(articles)
            
            # Store in database
            stored_count = 0
            conn = sqlite3.connect(f'{self.db_path}/metadata.db')
            cursor = conn.cursor()
            
            for article in articles_with_embeddings:
                try:
                    # Check for duplicates
                    cursor.execute('SELECT id FROM articles WHERE content_hash = ?', 
                                 (article.content_hash,))
                    if cursor.fetchone():
                        continue
                    
                    # Insert article
                    cursor.execute('''
                        INSERT INTO articles 
                        (title, content, url, source, published_at, category, 
                         sentiment, content_hash, credibility_score, ai_analysis)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        article.title, article.content, article.url, article.source,
                        article.published_at, article.category, article.sentiment,
                        article.content_hash, article.credibility_score,
                        json.dumps(article.ai_analysis) if article.ai_analysis else None
                    ))
                    
                    # Add to FAISS index
                    if article.embedding:
                        embedding_array = np.array([article.embedding], dtype=np.float32)
                        self.index.add(embedding_array)
                    
                    stored_count += 1
                    
                except Exception as e:
                    logger.error(f"Error storing article {article.title}: {e}")
            
            conn.commit()
            conn.close()
            
            # Save index
            self._save_index()
            
            return stored_count
            
        except Exception as e:
            logger.error(f"Error storing articles: {e}")
            return 0
    
    def search_similar(self, query: str, k: int = 10) -> List[Dict]:
        """Search for similar articles"""
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query])
            
            # Search in FAISS index
            if self.index and self.index.ntotal > 0:
                D, I = self.index.search(query_embedding, min(k, self.index.ntotal))
                
                # Get articles from database
                conn = sqlite3.connect(f'{self.db_path}/metadata.db')
                cursor = conn.cursor()
                
                results = []
                for i, (distance, idx) in enumerate(zip(D[0], I[0])):
                    if idx < 0:  # Invalid index
                        continue
                    
                    cursor.execute('''
                        SELECT title, content, url, source, published_at, category, 
                               sentiment, ai_analysis
                        FROM articles 
                        LIMIT 1 OFFSET ?
                    ''', (idx,))
                    
                    row = cursor.fetchone()
                    if row:
                        results.append({
                            'title': row[0],
                            'content': row[1],
                            'url': row[2],
                            'source': row[3],
                            'published_at': row[4],
                            'category': row[5],
                            'sentiment': row[6],
                            'ai_analysis': json.loads(row[7]) if row[7] else None,
                            'similarity_score': float(distance)
                        })
                
                conn.close()
                return results
            else:
                return []
                
        except Exception as e:
            logger.error(f"Error searching: {e}")
            return []
    
    def get_stats(self) -> Dict:
        """Get database statistics"""
        try:
            conn = sqlite3.connect(f'{self.db_path}/metadata.db')
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM articles')
            total_articles = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(DISTINCT category) FROM articles WHERE category IS NOT NULL')
            categories = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_articles': total_articles,
                'categories': categories,
                'index_size': self.index.ntotal if self.index else 0,
                'db_size_mb': self._get_db_size()
            }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {}
    
    def _get_db_size(self) -> float:
        """Get database size in MB"""
        try:
            db_path = f'{self.db_path}/metadata.db'
            if os.path.exists(db_path):
                return os.path.getsize(db_path) / (1024 * 1024)
            return 0.0
        except:
            return 0.0

class IsolatedAgent3Tester:
    """Test isolated Agent-3 capabilities"""
    
    def __init__(self):
        self.config = {
            'google_api_key': 'test_key',
            'newsapi_key': 'test_key',
            'google_project_id': 'test_project',
            'google_location': 'us-central1',
            'google_credentials_path': None
        }
        
        # Initialize components
        self.ai_service = SimpleAIService(self.config)
        self.validator = SimpleValidator(self.config)
        self.vector_db = SimpleVectorDatabase(self.config)
        self.collector = SimpleDataCollector(self.config)
        
    async def test_data_collection(self):
        """Test data collection"""
        print("\n🔍 Testing Data Collection...")
        
        all_articles = []
        
        async with self.collector:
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
        
        print(f"\n📊 Total articles collected: {len(all_articles)}")
        return all_articles
    
    async def test_ai_analysis(self, articles: List[NewsArticle]):
        """Test AI analysis"""
        print("\n🤖 Testing AI Analysis...")
        
        if not articles:
            print("  ⚠️  No articles to analyze")
            return []
        
        processed_articles = []
        
        for i, article in enumerate(articles[:5]):  # Test first 5 articles
            try:
                print(f"  📝 Analyzing article {i+1}: {article.title[:50]}...")
                
                # Calculate content hash
                article.content_hash = self.validator.calculate_content_hash(article)
                
                # AI analysis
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
                
                processed_articles.append(article)
                
            except Exception as e:
                print(f"    ❌ Error analyzing article: {e}")
                processed_articles.append(article)
        
        return processed_articles
    
    async def test_validation_and_storage(self, articles: List[NewsArticle]):
        """Test validation and storage"""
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
            print(f"  🗂️  Categories: {stats.get('categories', 0)}")
            print(f"  📊 Index size: {stats.get('index_size', 0)}")
            print(f"  💾 Database size: {stats.get('db_size_mb', 0):.2f} MB")
        except Exception as e:
            print(f"  ❌ Error getting stats: {e}")
    
    async def run_full_test(self):
        """Run the complete test suite"""
        print("🚀 Starting Isolated Agent-3 Test Suite")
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
        
        print("\n✅ Isolated Agent-3 test completed!")

async def main():
    """Main test function"""
    tester = IsolatedAgent3Tester()
    await tester.run_full_test()

if __name__ == "__main__":
    asyncio.run(main()) 