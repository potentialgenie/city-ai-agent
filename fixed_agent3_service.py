#!/usr/bin/env python3
"""
Fixed Autonomous Agent-3 Service
================================

This service runs Agent-3 as a background service that:
1. Collects real-time data from multiple sources every 5 minutes
2. Processes and validates the data using Google AI
3. Stores processed data in vector database with Bangalore location support
4. Provides monitoring and statistics
5. Runs as a cron job with proper error handling

This version bypasses Pydantic dependency issues by directly importing Agent-3 components.

Usage:
    python fixed_agent3_service.py start    # Start the service
    python fixed_agent3_service.py stop     # Stop the service
    python fixed_agent3_service.py status   # Check service status
    python fixed_agent3_service.py stats    # Show statistics
    python fixed_agent3_service.py test     # Test the service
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
from typing import Dict, List, Optional, Any
import schedule
import psutil
import sqlite3
from dataclasses import dataclass, asdict
import aiohttp
import requests

# Direct imports from agent3 to avoid Pydantic issues
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import Agent-3 components directly
from agents.agent3 import (
    NewsArticle,
    GoogleAIService,
    NewsDataCollector, 
    GoogleEnhancedValidator,
    GoogleEnhancedVectorDatabase
)
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('fixed_agent3_service.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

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
    bangalore_articles: int = 0
    future_events: int = 0

class FixedAgent3DataProcessor:
    """Fixed Agent-3 data processor that bypasses Pydantic issues"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.ai_service = GoogleAIService(config)
        self.validator = GoogleEnhancedValidator(config)
        self.vector_db = GoogleEnhancedVectorDatabase(config)
        self.collector = NewsDataCollector(config)
        
    async def process_articles(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """Process articles with AI analysis and Bangalore location extraction"""
        if not articles:
            return []
            
        processed_articles = []
        
        for article in articles:
            try:
                # AI analysis with Gemini
                ai_analysis = await self.ai_service.analyze_article_with_gemini(article)
                article.ai_analysis = ai_analysis
                
                # Extract Bangalore locations and future events
                if ai_analysis:
                    # Extract category
                    if 'category' in ai_analysis:
                        article.category = ai_analysis['category']
                    
                    # Extract Bangalore locations
                    if 'bangalore_locations' in ai_analysis:
                        locations = ai_analysis['bangalore_locations']
                        if locations:
                            # Add location info to article
                            article.content += f"\n\nBangalore Locations: {', '.join(locations)}"
                    
                    # Check for future events
                    if 'future_event' in ai_analysis and ai_analysis['future_event']:
                        article.content += "\n\nFuture Event: True"
                    
                    # Extract sentiment
                    if 'sentiment' in ai_analysis:
                        article.sentiment = ai_analysis['sentiment']
                    
                    # Extract credibility
                    if 'credibility_score' in ai_analysis:
                        article.credibility_score = ai_analysis['credibility_score']
                
                processed_articles.append(article)
                
            except Exception as e:
                logger.error(f"Error processing article {article.title}: {e}")
                # Add fallback processing
                article.category = self._extract_category_fallback(article.title, article.content)
                processed_articles.append(article)
        
        return processed_articles
    
    def _extract_category_fallback(self, title: str, content: str) -> str:
        """Fallback category extraction using keywords"""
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

class FixedAutonomousAgent3Service:
    """Fixed autonomous service for Agent-3 data collection and processing"""
    
    def __init__(self):
        self.config = {
            'google_api_key': Config.GOOGLE_API_KEY,
            'newsapi_key': Config.NEWS_API_KEY,
            'google_project_id': Config.GCP_PROJECT_ID,
            'google_location': 'us-central1',
            'google_credentials_path': Config.GCP_CREDENTIALS_PATH
        }
        
        # Initialize fixed Agent-3 components
        self.agent3 = FixedAgent3DataProcessor(self.config)
        self.validator = GoogleEnhancedValidator(self.config)
        self.vector_db = GoogleEnhancedVectorDatabase(self.config)
        self.collector = NewsDataCollector(self.config)
        
        # Service state
        self.stats = ServiceStats(start_time=datetime.now())
        self.running = False
        self.stop_event = threading.Event()
        
        # Data sources configuration
        self.data_sources = {
            'news_api': {
                'enabled': bool(Config.NEWS_API_KEY and Config.NEWS_API_KEY != "your_news_api_key_here"),
                'interval': 300,  # 5 minutes
                'last_fetch': None
            },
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
            },
            'weather': {
                'enabled': bool(Config.OPENWEATHER_API_KEY and Config.OPENWEATHER_API_KEY != "your_openweather_api_key_here"),
                'interval': 600,  # 10 minutes
                'last_fetch': None
            },
            'traffic': {
                'enabled': bool(Config.GOOGLE_MAPS_API_KEY and Config.GOOGLE_MAPS_API_KEY != "your_google_maps_api_key_here"),
                'interval': 600,
                'last_fetch': None
            }
        }
        
        # Initialize stats database
        self._init_stats_db()
        
    def _init_stats_db(self):
        """Initialize statistics database"""
        try:
            conn = sqlite3.connect('agent3_service_stats.db')
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS service_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    total_runs INTEGER,
                    successful_runs INTEGER,
                    failed_runs INTEGER,
                    total_articles_collected INTEGER,
                    total_articles_processed INTEGER,
                    total_articles_stored INTEGER,
                    bangalore_articles INTEGER,
                    future_events INTEGER,
                    last_run_duration REAL,
                    last_error TEXT,
                    sources TEXT
                )
            ''')
            conn.commit()
            conn.close()
            logger.info("Statistics database initialized")
        except Exception as e:
            logger.error(f"Error initializing stats database: {e}")
    
    async def start_service(self):
        """Start the autonomous service"""
        if self.running:
            logger.warning("Service is already running")
            return
        
        logger.info("Starting Fixed Agent-3 Autonomous Service...")
        self.running = True
        self.stats.is_running = True
        self.stop_event.clear()
        
        # Start scheduler in a separate thread
        scheduler_thread = threading.Thread(target=self._run_scheduler)
        scheduler_thread.daemon = True
        scheduler_thread.start()
        
        # Run initial data collection
        await self._run_data_collection_job()
        
        logger.info("Fixed Agent-3 Service started successfully")
    
    def _run_scheduler(self):
        """Run the scheduler in a separate thread"""
        schedule.every(5).minutes.do(lambda: asyncio.run(self._run_data_collection_job()))
        
        while not self.stop_event.is_set():
            schedule.run_pending()
            time.sleep(1)
    
    async def stop_service(self):
        """Stop the autonomous service"""
        if not self.running:
            logger.warning("Service is not running")
            return
        
        logger.info("Stopping Fixed Agent-3 Service...")
        self.running = False
        self.stats.is_running = False
        self.stop_event.set()
        
        # Save final stats
        self._save_stats()
        logger.info("Fixed Agent-3 Service stopped")
    
    async def _run_data_collection_job(self):
        """Main data collection job"""
        start_time = datetime.now()
        run_time = start_time
        
        try:
            logger.info("Starting data collection job...")
            
            # Collect articles from various sources
            all_articles = []
            
            # News API
            if self.data_sources['news_api']['enabled']:
                try:
                    articles = await self.collector.fetch_newsapi_articles()
                    all_articles.extend(articles)
                    logger.info(f"Collected {len(articles)} articles from News API")
                except Exception as e:
                    logger.error(f"Error fetching from News API: {e}")
            
            # Google News
            if self.data_sources['google_news']['enabled']:
                try:
                    articles = await self.collector.fetch_google_news()
                    all_articles.extend(articles)
                    logger.info(f"Collected {len(articles)} articles from Google News")
                except Exception as e:
                    logger.error(f"Error fetching from Google News: {e}")
            
            # RSS Feeds
            if self.data_sources['rss_feeds']['enabled']:
                try:
                    articles = await self.collector.fetch_rss_feeds()
                    all_articles.extend(articles)
                    logger.info(f"Collected {len(articles)} articles from RSS feeds")
                except Exception as e:
                    logger.error(f"Error fetching from RSS feeds: {e}")
            
            # Reddit
            if self.data_sources['reddit']['enabled']:
                try:
                    articles = await self.collector.fetch_reddit_posts()
                    all_articles.extend(articles)
                    logger.info(f"Collected {len(articles)} articles from Reddit")
                except Exception as e:
                    logger.error(f"Error fetching from Reddit: {e}")
            
            # Additional data sources (weather, traffic)
            additional_articles = await self._collect_additional_data()
            all_articles.extend(additional_articles)
            
            # Validate and process articles
            valid_articles = await self._validate_and_process_articles(all_articles)
            
            # Store articles in vector database
            stored_count = self.vector_db.store_articles(valid_articles)
            
            # Update statistics
            duration = (datetime.now() - start_time).total_seconds()
            self._update_run_stats(
                run_time=run_time,
                duration=duration,
                status='success',
                collected=len(all_articles),
                processed=len(valid_articles),
                stored=stored_count,
                error=None,
                sources=list(self.data_sources.keys())
            )
            
            # Count Bangalore articles and future events
            bangalore_count = sum(1 for article in valid_articles 
                                if 'bangalore' in article.content.lower() or 
                                   'bengaluru' in article.content.lower())
            future_events_count = sum(1 for article in valid_articles 
                                    if article.ai_analysis and 
                                       article.ai_analysis.get('future_event', False))
            
            self.stats.bangalore_articles += bangalore_count
            self.stats.future_events += future_events_count
            
            logger.info(f"Data collection completed: {len(all_articles)} collected, "
                       f"{len(valid_articles)} processed, {stored_count} stored, "
                       f"{bangalore_count} Bangalore-related, {future_events_count} future events")
            
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            error_msg = str(e)
            logger.error(f"Error in data collection job: {error_msg}")
            
            self._update_run_stats(
                run_time=run_time,
                duration=duration,
                status='failed',
                collected=0,
                processed=0,
                stored=0,
                error=error_msg,
                sources=[]
            )
    
    async def _collect_additional_data(self) -> List[NewsArticle]:
        """Collect additional data from weather and traffic APIs"""
        articles = []
        
        # Weather data
        if self.data_sources['weather']['enabled']:
            weather_article = await self._fetch_weather_data()
            if weather_article:
                articles.append(weather_article)
        
        # Traffic data
        if self.data_sources['traffic']['enabled']:
            traffic_article = await self._fetch_traffic_data()
            if traffic_article:
                articles.append(traffic_article)
        
        return articles
    
    async def _fetch_weather_data(self) -> Optional[NewsArticle]:
        """Fetch weather data for Bangalore"""
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': 'Bangalore,IN',
                'appid': Config.OPENWEATHER_API_KEY,
                'units': 'metric'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        weather_article = NewsArticle(
                            title=f"Weather Update: {data['weather'][0]['description'].title()} in Bangalore",
                            content=f"Current temperature: {data['main']['temp']}°C, "
                                   f"Humidity: {data['main']['humidity']}%, "
                                   f"Wind: {data['wind']['speed']} m/s. "
                                   f"Location: Bangalore, India",
                            url="https://openweathermap.org/city/1277333",
                            source="OpenWeatherMap",
                            published_at=datetime.now(),
                            category="weather"
                        )
                        return weather_article
        except Exception as e:
            logger.error(f"Error fetching weather data: {e}")
        return None
    
    async def _fetch_traffic_data(self) -> Optional[NewsArticle]:
        """Fetch traffic data for Bangalore (mock data for now)"""
        try:
            # Mock traffic data - in real implementation, use Google Maps API
            traffic_article = NewsArticle(
                title="Traffic Update: Moderate traffic in Bangalore",
                content="Current traffic conditions in Bangalore: "
                       "Moderate congestion on major roads. "
                       "Peak hours: 8-10 AM and 6-8 PM. "
                       "Location: Bangalore, India",
                url="https://maps.google.com",
                source="Google Maps",
                published_at=datetime.now(),
                category="traffic"
            )
            return traffic_article
        except Exception as e:
            logger.error(f"Error fetching traffic data: {e}")
        return None
    
    async def _validate_and_process_articles(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """Validate and process articles with AI analysis"""
        if not articles:
            return []
        
        # Basic validation
        valid_articles = [article for article in articles if self.validator.is_valid_article(article)]
        
        # Process with AI (Agent-3)
        processed_articles = await self.agent3.process_articles(valid_articles)
        
        return processed_articles
    
    def _update_run_stats(self, run_time: datetime, duration: float, status: str, 
                         collected: int, processed: int, stored: int, 
                         error: Optional[str], sources: List[str]):
        """Update service statistics"""
        self.stats.total_runs += 1
        self.stats.last_run_time = run_time
        self.stats.last_run_duration = duration
        
        if status == 'success':
            self.stats.successful_runs += 1
            self.stats.total_articles_collected += collected
            self.stats.total_articles_processed += processed
            self.stats.total_articles_stored += stored
        else:
            self.stats.failed_runs += 1
        
        self.stats.last_error = error
        
        # Save to database
        self._save_stats()
    
    def _save_stats(self):
        """Save statistics to database"""
        try:
            conn = sqlite3.connect('agent3_service_stats.db')
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO service_stats 
                (total_runs, successful_runs, failed_runs, total_articles_collected,
                 total_articles_processed, total_articles_stored, bangalore_articles,
                 future_events, last_run_duration, last_error, sources)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.stats.total_runs, self.stats.successful_runs, self.stats.failed_runs,
                self.stats.total_articles_collected, self.stats.total_articles_processed,
                self.stats.total_articles_stored, self.stats.bangalore_articles,
                self.stats.future_events, self.stats.last_run_duration,
                self.stats.last_error, json.dumps(list(self.data_sources.keys()))
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error saving stats: {e}")
    
    def get_service_stats(self) -> Dict:
        """Get current service statistics"""
        return {
            'service_status': 'running' if self.running else 'stopped',
            'start_time': self.stats.start_time.isoformat(),
            'total_runs': self.stats.total_runs,
            'successful_runs': self.stats.successful_runs,
            'failed_runs': self.stats.failed_runs,
            'total_articles_collected': self.stats.total_articles_collected,
            'total_articles_processed': self.stats.total_articles_processed,
            'total_articles_stored': self.stats.total_articles_stored,
            'bangalore_articles': self.stats.bangalore_articles,
            'future_events': self.stats.future_events,
            'last_run_time': self.stats.last_run_time.isoformat() if self.stats.last_run_time else None,
            'last_run_duration': self.stats.last_run_duration,
            'last_error': self.stats.last_error,
            'uptime_seconds': (datetime.now() - self.stats.start_time).total_seconds(),
            'vector_db_stats': self.vector_db.get_stats()
        }
    
    def get_recent_articles(self, limit: int = 10) -> List[Dict]:
        """Get recent articles from the vector database"""
        try:
            # Get recent articles from vector database
            recent_articles = self.vector_db.search_similar("recent news", k=limit)
            return recent_articles
        except Exception as e:
            logger.error(f"Error getting recent articles: {e}")
            return []
    
    def search_bangalore_articles(self, limit: int = 10) -> List[Dict]:
        """Search for Bangalore-specific articles"""
        try:
            bangalore_articles = self.vector_db.search_similar("Bangalore Bengaluru", k=limit)
            return bangalore_articles
        except Exception as e:
            logger.error(f"Error searching Bangalore articles: {e}")
            return []
    
    def search_future_events(self, limit: int = 10) -> List[Dict]:
        """Search for future events"""
        try:
            future_events = self.vector_db.search_similar("future event upcoming", k=limit)
            return future_events
        except Exception as e:
            logger.error(f"Error searching future events: {e}")
            return []

# Global service instance
service = None

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    logger.info(f"Received signal {signum}, shutting down...")
    if service:
        asyncio.run(service.stop_service())
    sys.exit(0)

async def main():
    """Main function"""
    global service
    
    if len(sys.argv) < 2:
        print("Usage: python fixed_agent3_service.py [start|stop|status|stats|test]")
        return
    
    command = sys.argv[1].lower()
    service = FixedAutonomousAgent3Service()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    if command == 'start':
        await service.start_service()
        # Keep running
        while service.running:
            await asyncio.sleep(1)
    
    elif command == 'stop':
        await service.stop_service()
    
    elif command == 'status':
        stats = service.get_service_stats()
        print(json.dumps(stats, indent=2, default=str))
    
    elif command == 'stats':
        stats = service.get_service_stats()
        print("=== Fixed Agent-3 Service Statistics ===")
        print(f"Status: {stats['service_status']}")
        print(f"Total Runs: {stats['total_runs']}")
        print(f"Successful: {stats['successful_runs']}")
        print(f"Failed: {stats['failed_runs']}")
        print(f"Articles Collected: {stats['total_articles_collected']}")
        print(f"Articles Processed: {stats['total_articles_processed']}")
        print(f"Articles Stored: {stats['total_articles_stored']}")
        print(f"Bangalore Articles: {stats['bangalore_articles']}")
        print(f"Future Events: {stats['future_events']}")
        print(f"Last Run: {stats['last_run_time']}")
        print(f"Uptime: {stats['uptime_seconds']:.1f} seconds")
    
    elif command == 'test':
        print("Testing Fixed Agent-3 Service...")
        
        # Test data collection
        print("\n1. Testing data collection...")
        await service._run_data_collection_job()
        
        # Test statistics
        print("\n2. Testing statistics...")
        stats = service.get_service_stats()
        print(f"Articles collected: {stats['total_articles_collected']}")
        print(f"Bangalore articles: {stats['bangalore_articles']}")
        print(f"Future events: {stats['future_events']}")
        
        # Test recent articles
        print("\n3. Testing recent articles...")
        recent = service.get_recent_articles(5)
        print(f"Recent articles: {len(recent)}")
        for i, article in enumerate(recent[:3]):
            print(f"  {i+1}. {article.get('title', 'No title')}")
        
        # Test Bangalore search
        print("\n4. Testing Bangalore article search...")
        bangalore = service.search_bangalore_articles(5)
        print(f"Bangalore articles: {len(bangalore)}")
        for i, article in enumerate(bangalore[:3]):
            print(f"  {i+1}. {article.get('title', 'No title')}")
        
        # Test future events search
        print("\n5. Testing future events search...")
        future = service.search_future_events(5)
        print(f"Future events: {len(future)}")
        for i, article in enumerate(future[:3]):
            print(f"  {i+1}. {article.get('title', 'No title')}")
        
        print("\nTest completed!")
    
    else:
        print("Unknown command. Use: start, stop, status, stats, or test")

if __name__ == "__main__":
    asyncio.run(main()) 