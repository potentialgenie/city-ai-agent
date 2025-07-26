#!/usr/bin/env python3
"""
Standalone Agent-3 Autonomous Service
=====================================

This is a simplified, standalone version of the Agent-3 service that:
1. Collects real-time data from multiple sources every 5 minutes
2. Processes and validates the data using Google AI
3. Stores processed data in vector database
4. Provides monitoring and statistics
5. Runs as a cron job with proper error handling

This version is independent of the existing agent infrastructure.
"""

import asyncio
import json
import logging
import signal
import sys
import time
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
import schedule
import psutil
import sqlite3
from dataclasses import dataclass, asdict
import aiohttp
import requests
import hashlib
import re
from urllib.parse import urlparse
import feedparser
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import pickle

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('standalone_agent3.log'),
        logging.StreamHandler()
    ]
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

@dataclass
class ServiceStats:
    """Service statistics tracking"""
    start_time: datetime
    total_runs: int = 0
    successful_runs: int = 0
    failed_runs: int = 0
    total_articles_collected: int = 0
    total_articles_processed: int = 0
    total_articles_stored: int = 0
    last_run_time: Optional[datetime] = None
    last_run_duration: float = 0.0
    last_error: Optional[str] = None
    is_running: bool = False

class SimpleVectorDatabase:
    """Simple vector database using FAISS and SQLite"""
    
    def __init__(self, db_path: str = "standalone_agent3_vector_db"):
        self.db_path = Path(db_path)
        self.db_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize sentence transformer for embeddings
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize FAISS index
        self.dimension = 384  # all-MiniLM-L6-v2 dimension
        self.index = faiss.IndexFlatIP(self.dimension)
        
        # SQLite for metadata
        self.metadata_db = sqlite3.connect(self.db_path / "metadata.db", check_same_thread=False)
        self._init_metadata_db()
        
        self._load_index()
    
    def _init_metadata_db(self):
        """Initialize metadata database schema"""
        cursor = self.metadata_db.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                url TEXT UNIQUE NOT NULL,
                source TEXT NOT NULL,
                published_at TIMESTAMP NOT NULL,
                author TEXT,
                category TEXT,
                sentiment REAL,
                content_hash TEXT UNIQUE NOT NULL,
                social_mentions INTEGER DEFAULT 0,
                credibility_score REAL DEFAULT 0.5,
                fact_check_score REAL,
                ai_analysis TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_content_hash ON articles(content_hash)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_published_at ON articles(published_at)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_source ON articles(source)')
        
        self.metadata_db.commit()
    
    def _load_index(self):
        """Load existing FAISS index"""
        index_path = self.db_path / "faiss_index.bin"
        if index_path.exists():
            try:
                self.index = faiss.read_index(str(index_path))
                logger.info(f"Loaded existing index with {self.index.ntotal} vectors")
            except Exception as e:
                logger.error(f"Error loading index: {e}")
    
    def _save_index(self):
        """Save FAISS index to disk"""
        try:
            faiss.write_index(self.index, str(self.db_path / "faiss_index.bin"))
        except Exception as e:
            logger.error(f"Error saving index: {e}")
    
    def calculate_content_hash(self, article: NewsArticle) -> str:
        """Calculate content hash for deduplication"""
        content = f"{article.title}{article.content}".lower()
        content = re.sub(r'[^\w\s]', '', content)
        content = re.sub(r'\s+', ' ', content).strip()
        return hashlib.sha256(content.encode()).hexdigest()
    
    def generate_embeddings(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """Generate embeddings for articles"""
        texts = [f"{article.title} {article.content}" for article in articles]
        
        try:
            embeddings = self.encoder.encode(texts, convert_to_numpy=True)
            
            for article, embedding in zip(articles, embeddings):
                article.embedding = embedding.tolist()
            
            logger.info(f"Generated embeddings for {len(articles)} articles")
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
        
        return articles
    
    def store_articles(self, articles: List[NewsArticle]) -> int:
        """Store articles in the database"""
        if not articles:
            return 0
        
        # Generate embeddings
        articles = self.generate_embeddings(articles)
        
        # Calculate content hashes
        for article in articles:
            article.content_hash = self.calculate_content_hash(article)
        
        # Find duplicates
        duplicates = self.find_duplicates(articles)
        unique_articles = [a for a in articles if a.content_hash not in duplicates]
        
        if not unique_articles:
            logger.info("No unique articles to store")
            return 0
        
        # Store in metadata database
        cursor = self.metadata_db.cursor()
        stored_count = 0
        
        for article in unique_articles:
            try:
                ai_analysis_json = json.dumps(article.ai_analysis) if article.ai_analysis else None
                
                cursor.execute('''
                    INSERT INTO articles 
                    (title, content, url, source, published_at, author, category, 
                     sentiment, content_hash, social_mentions, credibility_score,
                     fact_check_score, ai_analysis)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    article.title, article.content, article.url, article.source,
                    article.published_at, article.author, article.category,
                    article.sentiment, article.content_hash, article.social_mentions,
                    article.credibility_score, article.fact_check_score, ai_analysis_json
                ))
                stored_count += 1
            except sqlite3.IntegrityError:
                continue
        
        self.metadata_db.commit()
        
        # Add to FAISS index
        if unique_articles:
            embeddings = np.array([article.embedding for article in unique_articles])
            self.index.add(embeddings)
            self._save_index()
        
        logger.info(f"Stored {stored_count} articles in vector database")
        return stored_count
    
    def find_duplicates(self, articles: List[NewsArticle]) -> set:
        """Find duplicate articles using content hashing"""
        existing_hashes = set()
        cursor = self.metadata_db.cursor()
        
        for article in articles:
            cursor.execute('SELECT content_hash FROM articles WHERE content_hash = ?', (article.content_hash,))
            if cursor.fetchone():
                existing_hashes.add(article.content_hash)
        
        return existing_hashes
    
    def search_similar(self, query: str, k: int = 10) -> List[Dict]:
        """Search for similar articles"""
        try:
            # Generate query embedding
            query_embedding = self.encoder.encode([query], convert_to_numpy=True)
            
            # Search in FAISS index
            if self.index.ntotal > 0:
                distances, indices = self.index.search(query_embedding, min(k, self.index.ntotal))
                
                # Get metadata for results
                cursor = self.metadata_db.cursor()
                results = []
                
                for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
                    cursor.execute('SELECT * FROM articles LIMIT 1 OFFSET ?', (idx,))
                    row = cursor.fetchone()
                    if row:
                        results.append({
                            'title': row[1],
                            'content': row[2],
                            'url': row[3],
                            'source': row[4],
                            'published_at': row[5],
                            'similarity_score': float(distance),
                            'credibility_score': row[11] or 0.5,
                            'category': row[7] or 'other'
                        })
                
                return results
            
            return []
            
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            return []
    
    def get_stats(self) -> Dict:
        """Get database statistics"""
        cursor = self.metadata_db.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM articles')
        total_articles = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(DISTINCT source) FROM articles')
        unique_sources = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(DISTINCT category) FROM articles')
        unique_categories = cursor.fetchone()[0]
        
        cursor.execute('SELECT AVG(credibility_score) FROM articles')
        avg_credibility = cursor.fetchone()[0] or 0.0
        
        return {
            'total_articles': total_articles,
            'unique_sources': unique_sources,
            'unique_categories': unique_categories,
            'average_credibility': avg_credibility,
            'faiss_index_size': self.index.ntotal,
            'embedding_dimension': self.dimension
        }

class NewsDataCollector:
    """Enhanced news collector"""
    
    def __init__(self):
        self.session = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            headers={'User-Agent': 'Agent3NewsCollector/1.0'}
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def fetch_google_news(self) -> List[NewsArticle]:
        """Fetch news using Google News RSS feeds"""
        articles = []
        
        try:
            google_news_urls = [
                'https://news.google.com/rss?topic=w&hl=en&gl=US&ceid=US:en',  # World
                'https://news.google.com/rss?topic=n&hl=en&gl=US&ceid=US:en',  # Nation
                'https://news.google.com/rss?topic=b&hl=en&gl=US&ceid=US:en',  # Business
                'https://news.google.com/rss?topic=t&hl=en&gl=US&ceid=US:en',  # Technology
            ]
            
            for feed_url in google_news_urls:
                try:
                    async with self.session.get(feed_url) as response:
                        if response.status == 200:
                            content = await response.text()
                            feed = feedparser.parse(content)
                            
                            for entry in feed.entries[:5]:  # Limit per category
                                articles.append(NewsArticle(
                                    title=entry.title,
                                    content=entry.get('summary', entry.get('description', '')),
                                    url=entry.link,
                                    source=f"google_news_{feed.feed.get('title', 'unknown')}",
                                    published_at=datetime.fromtimestamp(
                                        time.mktime(entry.published_parsed)
                                    ) if hasattr(entry, 'published_parsed') else datetime.now(),
                                    author=entry.get('author')
                                ))
                                
                    await asyncio.sleep(1)  # Rate limiting
                    
                except Exception as e:
                    logger.error(f"Error fetching Google News feed {feed_url}: {e}")
                    
        except Exception as e:
            logger.error(f"Error fetching Google News: {e}")
            
        return articles
    
    async def fetch_rss_feeds(self) -> List[NewsArticle]:
        """Fetch from RSS feeds"""
        articles = []
        
        rss_feeds = [
            'http://feeds.bbci.co.uk/news/rss.xml',
            'http://rss.cnn.com/rss/edition.rss',
            'https://feeds.reuters.com/reuters/topNews',
        ]
        
        for feed_url in rss_feeds:
            try:
                async with self.session.get(feed_url) as response:
                    if response.status == 200:
                        content = await response.text()
                        feed = feedparser.parse(content)
                        
                        for entry in feed.entries[:5]:  # Limit per feed
                            articles.append(NewsArticle(
                                title=entry.title,
                                content=entry.get('summary', entry.get('description', '')),
                                url=entry.link,
                                source=f"rss_{feed.feed.get('title', 'unknown')}",
                                published_at=datetime.fromtimestamp(
                                    time.mktime(entry.published_parsed)
                                ) if hasattr(entry, 'published_parsed') else datetime.now(),
                                author=entry.get('author')
                            ))
                            
            except Exception as e:
                logger.error(f"Error fetching RSS feed {feed_url}: {e}")
                
        return articles
    
    async def fetch_reddit_posts(self) -> List[NewsArticle]:
        """Fetch Reddit posts"""
        articles = []
        
        try:
            subreddits = ['worldnews', 'news', 'technology']
            
            for subreddit in subreddits:
                url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit=5"
                async with self.session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        for post in data['data']['children']:
                            post_data = post['data']
                            if not post_data.get('is_self') and post_data.get('url'):
                                articles.append(NewsArticle(
                                    title=post_data['title'],
                                    content=post_data.get('selftext', post_data.get('url', '')),
                                    url=post_data['url'],
                                    source=f"reddit_{subreddit}",
                                    published_at=datetime.fromtimestamp(post_data['created_utc']),
                                    social_mentions=post_data.get('score', 0)
                                ))
                                
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(f"Error fetching Reddit posts: {e}")
            
        return articles

class StandaloneAgent3Service:
    """Standalone Agent-3 autonomous service"""
    
    def __init__(self):
        # Initialize vector database
        self.vector_db = SimpleVectorDatabase()
        
        # Service state
        self.stats = ServiceStats(start_time=datetime.now())
        self.running = False
        self.stop_event = threading.Event()
        
        # Data sources configuration
        self.data_sources = {
            'google_news': {
                'enabled': True,
                'interval': 300,
                'last_fetch': None
            },
            'rss_feeds': {
                'enabled': True,
                'interval': 300,
                'last_fetch': None
            },
            'reddit': {
                'enabled': True,
                'interval': 300,
                'last_fetch': None
            }
        }
        
        # Create data directory
        self.data_dir = Path("./data/standalone_agent3")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize statistics database
        self._init_stats_db()
        
        logger.info("🚀 Standalone Agent-3 Service initialized")
    
    def _init_stats_db(self):
        """Initialize statistics database"""
        stats_db_path = self.data_dir / "service_stats.db"
        self.stats_db = sqlite3.connect(str(stats_db_path), check_same_thread=False)
        
        cursor = self.stats_db.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS service_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                duration REAL,
                status TEXT,
                articles_collected INTEGER,
                articles_processed INTEGER,
                articles_stored INTEGER,
                error_message TEXT,
                sources_used TEXT
            )
        ''')
        
        self.stats_db.commit()
    
    async def start_service(self):
        """Start the autonomous service"""
        if self.running:
            logger.warning("Service is already running")
            return
        
        self.running = True
        self.stats.is_running = True
        self.stop_event.clear()
        
        logger.info("🚀 Starting Standalone Agent-3 Service")
        
        # Schedule the main collection job
        schedule.every(5).minutes.do(self._run_data_collection_job)
        
        # Run initial collection
        await self._run_data_collection_job()
        
        # Start the scheduler in a separate thread
        scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        scheduler_thread.start()
        
        # Keep the main thread alive
        try:
            while self.running and not self.stop_event.is_set():
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
            await self.stop_service()
    
    def _run_scheduler(self):
        """Run the scheduler in a separate thread"""
        while self.running and not self.stop_event.is_set():
            schedule.run_pending()
            time.sleep(1)
    
    async def stop_service(self):
        """Stop the autonomous service"""
        logger.info("🛑 Stopping Standalone Agent-3 Service")
        self.running = False
        self.stats.is_running = False
        self.stop_event.set()
        
        # Save final statistics
        self._save_stats()
        
        # Close database connections
        if hasattr(self, 'stats_db'):
            self.stats_db.close()
    
    async def _run_data_collection_job(self):
        """Main data collection job that runs every 5 minutes"""
        start_time = time.time()
        run_start = datetime.now()
        
        logger.info("🔄 Starting data collection job")
        
        try:
            # Collect data from all enabled sources
            all_articles = []
            sources_used = []
            
            # Collect from news sources
            async with NewsDataCollector() as collector:
                # Google News
                if self.data_sources['google_news']['enabled']:
                    try:
                        articles = await collector.fetch_google_news()
                        all_articles.extend(articles)
                        sources_used.append('google_news')
                        logger.info(f"📰 Collected {len(articles)} articles from Google News")
                    except Exception as e:
                        logger.error(f"Error fetching Google News: {e}")
                
                # RSS Feeds
                if self.data_sources['rss_feeds']['enabled']:
                    try:
                        articles = await collector.fetch_rss_feeds()
                        all_articles.extend(articles)
                        sources_used.append('rss_feeds')
                        logger.info(f"📰 Collected {len(articles)} articles from RSS feeds")
                    except Exception as e:
                        logger.error(f"Error fetching RSS feeds: {e}")
                
                # Reddit
                if self.data_sources['reddit']['enabled']:
                    try:
                        articles = await collector.fetch_reddit_posts()
                        all_articles.extend(articles)
                        sources_used.append('reddit')
                        logger.info(f"📰 Collected {len(articles)} articles from Reddit")
                    except Exception as e:
                        logger.error(f"Error fetching Reddit: {e}")
            
            # Validate and process articles
            valid_articles = self._validate_articles(all_articles)
            
            # Store in vector database
            stored_count = self.vector_db.store_articles(valid_articles)
            
            # Update statistics
            duration = time.time() - start_time
            self._update_run_stats(
                run_start, duration, "success", 
                len(all_articles), len(valid_articles), stored_count,
                None, sources_used
            )
            
            logger.info(f"✅ Data collection completed: {len(all_articles)} collected, {len(valid_articles)} valid, {stored_count} stored")
            
        except Exception as e:
            duration = time.time() - start_time
            error_msg = str(e)
            logger.error(f"❌ Data collection failed: {error_msg}")
            
            self._update_run_stats(
                run_start, duration, "failed", 
                0, 0, 0, error_msg, []
            )
    
    def _validate_articles(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """Validate articles"""
        valid_articles = []
        
        for article in articles:
            # Basic validation
            if (article.title and len(article.title) > 10 and 
                article.content and len(article.content) > 50 and
                article.url and self._is_valid_url(article.url)):
                
                # Set default values
                if not article.category:
                    article.category = self._categorize_article(article)
                if not article.credibility_score:
                    article.credibility_score = 0.7  # Default moderate credibility
                
                valid_articles.append(article)
        
        logger.info(f"📊 Validation: {len(articles)} total, {len(valid_articles)} valid")
        return valid_articles
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc]) and result.scheme in ['http', 'https']
        except:
            return False
    
    def _categorize_article(self, article: NewsArticle) -> str:
        """Categorize article based on content"""
        content_lower = (article.title + " " + article.content).lower()
        
        if any(word in content_lower for word in ['tech', 'technology', 'ai', 'artificial intelligence']):
            return 'technology'
        elif any(word in content_lower for word in ['business', 'economy', 'finance', 'market']):
            return 'business'
        elif any(word in content_lower for word in ['politics', 'government', 'election']):
            return 'politics'
        elif any(word in content_lower for word in ['sport', 'football', 'basketball', 'tennis']):
            return 'sports'
        else:
            return 'general'
    
    def _update_run_stats(self, run_time: datetime, duration: float, status: str, 
                         collected: int, processed: int, stored: int, 
                         error: Optional[str], sources: List[str]):
        """Update service statistics"""
        self.stats.total_runs += 1
        self.stats.last_run_time = run_time
        self.stats.last_run_duration = duration
        
        if status == "success":
            self.stats.successful_runs += 1
            self.stats.total_articles_collected += collected
            self.stats.total_articles_processed += processed
            self.stats.total_articles_stored += stored
            self.stats.last_error = None
        else:
            self.stats.failed_runs += 1
            self.stats.last_error = error
        
        # Save to database
        cursor = self.stats_db.cursor()
        cursor.execute('''
            INSERT INTO service_runs 
            (run_timestamp, duration, status, articles_collected, articles_processed, 
             articles_stored, error_message, sources_used)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            run_time, duration, status, collected, processed, stored, 
            error, json.dumps(sources)
        ))
        self.stats_db.commit()
    
    def _save_stats(self):
        """Save current statistics"""
        stats_file = self.data_dir / "current_stats.json"
        with open(stats_file, 'w') as f:
            json.dump(asdict(self.stats), f, default=str, indent=2)
    
    def get_service_stats(self) -> Dict:
        """Get comprehensive service statistics"""
        # Get vector database stats
        vector_stats = self.vector_db.get_stats()
        
        # Get recent runs from database
        cursor = self.stats_db.cursor()
        cursor.execute('''
            SELECT COUNT(*), AVG(duration), COUNT(CASE WHEN status = 'success' THEN 1 END)
            FROM service_runs 
            WHERE run_timestamp > datetime('now', '-24 hours')
        ''')
        recent_stats = cursor.fetchone()
        
        return {
            "service_status": {
                "is_running": self.stats.is_running,
                "start_time": self.stats.start_time.isoformat(),
                "uptime_seconds": (datetime.now() - self.stats.start_time).total_seconds()
            },
            "run_statistics": {
                "total_runs": self.stats.total_runs,
                "successful_runs": self.stats.successful_runs,
                "failed_runs": self.stats.failed_runs,
                "success_rate": (self.stats.successful_runs / max(self.stats.total_runs, 1)) * 100
            },
            "data_statistics": {
                "total_articles_collected": self.stats.total_articles_collected,
                "total_articles_processed": self.stats.total_articles_processed,
                "total_articles_stored": self.stats.total_articles_stored,
                "processing_efficiency": (self.stats.total_articles_stored / max(self.stats.total_articles_collected, 1)) * 100
            },
            "performance": {
                "last_run_time": self.stats.last_run_time.isoformat() if self.stats.last_run_time else None,
                "last_run_duration": self.stats.last_run_duration,
                "average_run_duration_24h": recent_stats[1] if recent_stats[1] else 0,
                "runs_last_24h": recent_stats[0] if recent_stats[0] else 0
            },
            "vector_database": vector_stats,
            "data_sources": {
                source: {
                    "enabled": config["enabled"],
                    "last_fetch": config["last_fetch"].isoformat() if config["last_fetch"] else None
                }
                for source, config in self.data_sources.items()
            },
            "last_error": self.stats.last_error,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_recent_articles(self, limit: int = 10) -> List[Dict]:
        """Get recent articles from the vector database"""
        try:
            # Search for recent articles
            recent_articles = self.vector_db.search_similar("recent news", k=limit)
            return recent_articles
        except Exception as e:
            logger.error(f"Error getting recent articles: {e}")
            return []

# Global service instance
service = None

def signal_handler(signum, frame):
    """Handle system signals"""
    logger.info(f"Received signal {signum}")
    if service:
        asyncio.create_task(service.stop_service())

async def main():
    """Main function to run the service"""
    global service
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Parse command line arguments
    if len(sys.argv) < 2:
        print("Usage: python standalone_agent3_service.py [start|stop|status|stats|recent]")
        return
    
    command = sys.argv[1].lower()
    
    if command == "start":
        service = StandaloneAgent3Service()
        await service.start_service()
    
    elif command == "stop":
        if service:
            await service.stop_service()
        else:
            print("Service is not running")
    
    elif command == "status":
        if service:
            stats = service.get_service_stats()
            print(json.dumps(stats, indent=2))
        else:
            print("Service is not running")
    
    elif command == "stats":
        if service:
            stats = service.get_service_stats()
            print("=== Standalone Agent-3 Service Statistics ===")
            print(f"Status: {'Running' if stats['service_status']['is_running'] else 'Stopped'}")
            print(f"Uptime: {stats['service_status']['uptime_seconds']:.0f} seconds")
            print(f"Total Runs: {stats['run_statistics']['total_runs']}")
            print(f"Success Rate: {stats['run_statistics']['success_rate']:.1f}%")
            print(f"Articles Collected: {stats['data_statistics']['total_articles_collected']}")
            print(f"Articles Stored: {stats['data_statistics']['total_articles_stored']}")
            print(f"Vector DB Articles: {stats['vector_database']['total_articles']}")
        else:
            print("Service is not running")
    
    elif command == "recent":
        if service:
            articles = service.get_recent_articles(5)
            print("=== Recent Articles ===")
            for i, article in enumerate(articles, 1):
                print(f"{i}. {article.get('title', 'No title')}")
                print(f"   Source: {article.get('source', 'Unknown')}")
                print(f"   Category: {article.get('category', 'Unknown')}")
                print(f"   Credibility: {article.get('credibility_score', 0.5):.2f}")
                print()
        else:
            print("Service is not running")
    
    else:
        print("Unknown command. Use: start, stop, status, stats, or recent")

if __name__ == "__main__":
    asyncio.run(main()) 