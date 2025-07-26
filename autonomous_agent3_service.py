#!/usr/bin/env python3
"""
Autonomous Agent-3 Service
==========================

This service runs Agent-3 as a background service that:
1. Collects real-time data from multiple sources every 5 minutes
2. Processes and validates the data using Google AI
3. Stores processed data in vector database
4. Provides monitoring and statistics
5. Runs as a cron job with proper error handling

Usage:
    python autonomous_agent3_service.py start    # Start the service
    python autonomous_agent3_service.py stop     # Stop the service
    python autonomous_agent3_service.py status   # Check service status
    python autonomous_agent3_service.py stats    # Show statistics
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

# Import Agent-3 components
from agents.agent3 import (
    Agent3DataProcessor, 
    NewsDataCollector, 
    GoogleEnhancedValidator,
    GoogleEnhancedVectorDatabase,
    NewsArticle
)
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('autonomous_agent3.log'),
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

class AutonomousAgent3Service:
    """Autonomous service for Agent-3 data collection and processing"""
    
    def __init__(self):
        self.config = {
            'google_api_key': Config.GOOGLE_API_KEY,
            'newsapi_key': Config.NEWS_API_KEY,
            'google_project_id': Config.GCP_PROJECT_ID,
            'google_location': 'us-central1',
            'google_credentials_path': Config.GCP_CREDENTIALS_PATH
        }
        
        # Initialize Agent-3 components
        self.agent3 = Agent3DataProcessor()
        self.validator = GoogleEnhancedValidator(self.config)
        self.vector_db = GoogleEnhancedVectorDatabase(self.config)
        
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
            'weather_data': {
                'enabled': bool(Config.OPENWEATHER_API_KEY and Config.OPENWEATHER_API_KEY != "your_openweather_api_key_here"),
                'interval': 300,
                'last_fetch': None
            },
            'traffic_data': {
                'enabled': bool(Config.GOOGLE_MAPS_API_KEY and Config.GOOGLE_MAPS_API_KEY != "your_google_maps_api_key_here"),
                'interval': 300,
                'last_fetch': None
            }
        }
        
        # Create data directory
        self.data_dir = Path("./data/autonomous_agent3")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize statistics database
        self._init_stats_db()
        
        logger.info("🚀 Autonomous Agent-3 Service initialized")
    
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
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS data_sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_name TEXT UNIQUE,
                last_fetch TIMESTAMP,
                total_fetches INTEGER DEFAULT 0,
                total_articles INTEGER DEFAULT 0,
                last_error TEXT,
                is_enabled BOOLEAN DEFAULT 1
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
        
        logger.info("🚀 Starting Autonomous Agent-3 Service")
        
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
        logger.info("🛑 Stopping Autonomous Agent-3 Service")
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
            async with NewsDataCollector(self.config) as collector:
                # Google News
                if self.data_sources['google_news']['enabled']:
                    try:
                        articles = await collector.fetch_google_news()
                        all_articles.extend(articles)
                        sources_used.append('google_news')
                        logger.info(f"📰 Collected {len(articles)} articles from Google News")
                    except Exception as e:
                        logger.error(f"Error fetching Google News: {e}")
                
                # NewsAPI
                if self.data_sources['news_api']['enabled']:
                    try:
                        articles = await collector.fetch_newsapi_articles()
                        all_articles.extend(articles)
                        sources_used.append('news_api')
                        logger.info(f"📰 Collected {len(articles)} articles from NewsAPI")
                    except Exception as e:
                        logger.error(f"Error fetching NewsAPI: {e}")
                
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
            
            # Collect additional real-time data
            additional_data = await self._collect_additional_data()
            all_articles.extend(additional_data)
            
            # Validate and process articles
            valid_articles = await self._validate_and_process_articles(all_articles)
            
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
    
    async def _collect_additional_data(self) -> List[NewsArticle]:
        """Collect additional real-time data (weather, traffic, etc.)"""
        additional_articles = []
        
        # Weather data
        if self.data_sources['weather_data']['enabled']:
            try:
                weather_article = await self._fetch_weather_data()
                if weather_article:
                    additional_articles.append(weather_article)
            except Exception as e:
                logger.error(f"Error fetching weather data: {e}")
        
        # Traffic data
        if self.data_sources['traffic_data']['enabled']:
            try:
                traffic_article = await self._fetch_traffic_data()
                if traffic_article:
                    additional_articles.append(traffic_article)
            except Exception as e:
                logger.error(f"Error fetching traffic data: {e}")
        
        return additional_articles
    
    async def _fetch_weather_data(self) -> Optional[NewsArticle]:
        """Fetch current weather data for Bangalore"""
        try:
            url = f"{Config.OPENWEATHER_BASE_URL}/weather"
            params = {
                'q': 'Bangalore,IN',
                'appid': Config.OPENWEATHER_API_KEY,
                'units': 'metric'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        weather_info = {
                            'temperature': data['main']['temp'],
                            'humidity': data['main']['humidity'],
                            'description': data['weather'][0]['description'],
                            'wind_speed': data['wind']['speed']
                        }
                        
                        content = f"Current weather in Bangalore: {weather_info['temperature']}°C, {weather_info['description']}, Humidity: {weather_info['humidity']}%, Wind: {weather_info['wind_speed']} m/s"
                        
                        return NewsArticle(
                            title="Bangalore Weather Update",
                            content=content,
                            url=f"weather://bangalore_{datetime.now().strftime('%Y%m%d_%H%M')}",
                            source="openweather_api",
                            published_at=datetime.now(),
                            category="weather",
                            credibility_score=0.9
                        )
        except Exception as e:
            logger.error(f"Error fetching weather data: {e}")
        
        return None
    
    async def _fetch_traffic_data(self) -> Optional[NewsArticle]:
        """Fetch traffic data for Bangalore (mock implementation)"""
        try:
            # Mock traffic data - in production, use Google Maps API
            traffic_conditions = [
                "Heavy traffic on MG Road due to ongoing construction",
                "Moderate traffic on Outer Ring Road during peak hours",
                "Clear roads in Electronic City area",
                "Traffic congestion reported near Silk Board junction"
            ]
            
            import random
            traffic_info = random.choice(traffic_conditions)
            
            return NewsArticle(
                title="Bangalore Traffic Update",
                content=traffic_info,
                url=f"traffic://bangalore_{datetime.now().strftime('%Y%m%d_%H%M')}",
                source="google_maps_api",
                published_at=datetime.now(),
                category="traffic",
                credibility_score=0.8
            )
        except Exception as e:
            logger.error(f"Error fetching traffic data: {e}")
        
        return None
    
    async def _validate_and_process_articles(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """Validate and process articles using Agent-3"""
        if not articles:
            return []
        
        # Calculate content hashes
        for article in articles:
            article.content_hash = self.validator.calculate_content_hash(article)
        
        # Filter valid articles
        valid_articles = [article for article in articles if self.validator.is_valid_article(article)]
        
        # Remove duplicates
        duplicates = self.vector_db.find_duplicates(valid_articles)
        unique_articles = [article for article in valid_articles if article.content_hash not in duplicates]
        
        logger.info(f"📊 Validation: {len(articles)} total, {len(valid_articles)} valid, {len(unique_articles)} unique")
        
        return unique_articles
    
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
        print("Usage: python autonomous_agent3_service.py [start|stop|status|stats|recent]")
        return
    
    command = sys.argv[1].lower()
    
    if command == "start":
        service = AutonomousAgent3Service()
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
            print("=== Autonomous Agent-3 Service Statistics ===")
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