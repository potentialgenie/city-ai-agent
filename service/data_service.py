import schedule
import time
import threading
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
import json
import random

from mock_apis.weather_api import MockWeatherAPI
from mock_apis.maps_api import MockGoogleMapsAPI
from mock_apis.x_api import MockXAPI
from mock_apis.news_api import MockNewsAPI
from vector_db.vector_store import CityVectorStore
from agents.agent2 import data_processing_agent
from config import Config

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_service.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CityDataService:
    """
    Continuous Data Fetching and Processing Service
    
    This service:
    1. Runs on a cron job schedule
    2. Fetches data from various sources
    3. Filters and converts data to vectors
    4. Checks for duplicates using cosine similarity
    5. Passes new data to Agent-2 for processing
    """
    
    def __init__(self):
        # Initialize APIs
        self.weather_api = MockWeatherAPI(Config.WEATHER_API_KEY)
        self.maps_api = MockGoogleMapsAPI(Config.GOOGLE_MAPS_API_KEY)
        self.x_api = MockXAPI("mock_x_api_key")
        self.news_api = MockNewsAPI(Config.NEWS_API_KEY)
        
        # Initialize vector store for duplicate detection
        self.vector_store = CityVectorStore()
        
        # Service configuration
        self.is_running = False
        self.fetch_interval = Config.CRON_JOB_INTERVAL
        self.last_fetch_time = None
        
        # Data sources configuration
        self.data_sources = {
            'social_media': {
                'enabled': True,
                'keywords': ['Bangalore', 'Bengaluru', 'traffic', 'weather', 'metro', 'civic'],
                'fetch_count': 10
            },
            'weather': {
                'enabled': True,
                'locations': ['Bangalore', 'Koramangala', 'Whitefield', 'Electronic City']
            },
            'traffic': {
                'enabled': True,
                'areas': ['Bangalore', 'Outer Ring Road', 'Electronic City', 'Whitefield']
            },
            'civic_issues': {
                'enabled': True,
                'check_frequency': 2  # Every 2 cycles
            },
            'news': {
                'enabled': True,
                'topics': ['Bangalore traffic', 'Bangalore weather', 'Bangalore metro', 'Bangalore civic'],
                'fetch_frequency': 3  # Every 3 cycles
            }
        }
        
        self.fetch_cycle_count = 0
        
        logger.info("CityDataService initialized")
    
    def start_service(self):
        """Start the continuous data service"""
        if self.is_running:
            logger.warning("Service is already running")
            return
        
        self.is_running = True
        logger.info(f"Starting CityDataService with {self.fetch_interval} second intervals")
        
        # Schedule the data fetching job
        schedule.every(self.fetch_interval).seconds.do(self._fetch_and_process_data)
        
        # Run the scheduler in a separate thread
        scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        scheduler_thread.start()
        
        logger.info("CityDataService started successfully")
    
    def stop_service(self):
        """Stop the continuous data service"""
        self.is_running = False
        schedule.clear()
        logger.info("CityDataService stopped")
    
    def _run_scheduler(self):
        """Run the scheduler in a loop"""
        while self.is_running:
            schedule.run_pending()
            time.sleep(1)
    
    def _fetch_and_process_data(self):
        """Main method that fetches and processes data from all sources"""
        try:
            logger.info(f"Starting data fetch cycle #{self.fetch_cycle_count + 1}")
            self.fetch_cycle_count += 1
            
            all_fetched_data = []
            
            # Fetch data from all enabled sources
            if self.data_sources['social_media']['enabled']:
                social_data = self._fetch_social_media_data()
                all_fetched_data.extend(social_data)
            
            if self.data_sources['weather']['enabled']:
                weather_data = self._fetch_weather_data()
                all_fetched_data.extend(weather_data)
            
            if self.data_sources['traffic']['enabled']:
                traffic_data = self._fetch_traffic_data()
                all_fetched_data.extend(traffic_data)
            
            if self.data_sources['civic_issues']['enabled'] and self.fetch_cycle_count % self.data_sources['civic_issues']['check_frequency'] == 0:
                civic_data = self._fetch_civic_issues()
                all_fetched_data.extend(civic_data)
            
            if self.data_sources['news']['enabled'] and self.fetch_cycle_count % self.data_sources['news']['fetch_frequency'] == 0:
                news_data = self._fetch_news_data()
                all_fetched_data.extend(news_data)
            
            logger.info(f"Fetched {len(all_fetched_data)} data items from all sources")
            
            # Filter data and check for duplicates
            filtered_data = self._filter_and_deduplicate(all_fetched_data)
            logger.info(f"After filtering and deduplication: {len(filtered_data)} items remain")
            
            # Process data through Agent-2
            processed_count = self._process_through_agent2(filtered_data)
            
            self.last_fetch_time = datetime.now()
            logger.info(f"Completed data fetch cycle. Processed {processed_count} items.")
            
        except Exception as e:
            logger.error(f"Error in data fetch cycle: {str(e)}")
    
    def _fetch_social_media_data(self) -> List[Dict[str, Any]]:
        """Fetch data from social media sources"""
        try:
            social_data = []
            config = self.data_sources['social_media']
            
            # Fetch tweets for each keyword
            for keyword in config['keywords']:
                tweets = self.x_api.search_tweets(keyword, config['fetch_count'])
                
                for tweet in tweets['tweets']:
                    social_data.append({
                        'source': 'social_media',
                        'platform': 'x_twitter',
                        'id': tweet['id'],
                        'text': tweet['text'],
                        'user': tweet['user']['username'],
                        'location': tweet['location'],
                        'coordinates': tweet['coordinates'],
                        'timestamp': tweet['created_at'],
                        'engagement': {
                            'retweets': tweet['retweet_count'],
                            'likes': tweet['like_count'],
                            'replies': tweet['reply_count']
                        },
                        'hashtags': tweet['hashtags'],
                        'sentiment': tweet['sentiment'],
                        'topic': tweet['topic'],
                        'keyword_searched': keyword
                    })
            
            # Also fetch trending topics
            trending = self.x_api.get_trending_topics()
            for topic in trending['trending_topics']:
                social_data.append({
                    'source': 'social_media',
                    'platform': 'x_twitter',
                    'type': 'trending_topic',
                    'id': f"trending_{topic['name'].replace('#', '')}",
                    'text': f"Trending topic: {topic['name']}",
                    'name': topic['name'],
                    'tweet_volume': topic['tweet_volume'],
                    'location': 'Bangalore',
                    'timestamp': datetime.now().isoformat(),
                    'category': topic.get('category', 'general')
                })
            
            logger.info(f"Fetched {len(social_data)} social media items")
            return social_data
            
        except Exception as e:
            logger.error(f"Error fetching social media data: {str(e)}")
            return []
    
    def _fetch_weather_data(self) -> List[Dict[str, Any]]:
        """Fetch weather data"""
        try:
            weather_data = []
            
            for location in self.data_sources['weather']['locations']:
                # Current weather
                current = self.weather_api.get_current_weather(location)
                weather_data.append({
                    'source': 'weather',
                    'type': 'current_weather',
                    'id': f"weather_{location}_{datetime.now().strftime('%Y%m%d_%H')}",
                    'location': current['location'],
                    'coordinates': current['coordinates'],
                    'temperature': current['temperature'],
                    'humidity': current['humidity'],
                    'condition': current['condition'],
                    'wind_speed': current['wind_speed'],
                    'air_quality_index': current['air_quality_index'],
                    'timestamp': current['timestamp'],
                    'description': f"Current weather in {location}: {current['condition']}, {current['temperature']}°C"
                })
                
                # Weather alerts
                alerts = self.weather_api.get_weather_alerts(location)
                for alert in alerts['alerts']:
                    weather_data.append({
                        'source': 'weather',
                        'type': 'weather_alert',
                        'id': f"alert_{location}_{alert['type']}_{datetime.now().strftime('%Y%m%d_%H%M')}",
                        'location': location,
                        'alert_type': alert['type'],
                        'severity': alert['severity'],
                        'description': alert['description'],
                        'start_time': alert['start_time'],
                        'end_time': alert['end_time'],
                        'timestamp': datetime.now().isoformat()
                    })
            
            logger.info(f"Fetched {len(weather_data)} weather items")
            return weather_data
            
        except Exception as e:
            logger.error(f"Error fetching weather data: {str(e)}")
            return []
    
    def _fetch_traffic_data(self) -> List[Dict[str, Any]]:
        """Fetch traffic data"""
        try:
            traffic_data = []
            
            for area in self.data_sources['traffic']['areas']:
                traffic_info = self.maps_api.get_traffic_conditions(area)
                
                # Overall traffic condition
                traffic_data.append({
                    'source': 'traffic',
                    'type': 'traffic_overview',
                    'id': f"traffic_{area}_{datetime.now().strftime('%Y%m%d_%H%M')}",
                    'area': area,
                    'overall_condition': traffic_info['overall_condition'],
                    'timestamp': traffic_info['timestamp'],
                    'description': f"Traffic condition in {area}: {traffic_info['overall_condition']}"
                })
                
                # Specific area traffic data
                for traffic_area in traffic_info['traffic_data']:
                    traffic_data.append({
                        'source': 'traffic',
                        'type': 'area_traffic',
                        'id': f"traffic_{traffic_area['area']}_{datetime.now().strftime('%Y%m%d_%H%M')}",
                        'area': traffic_area['area'],
                        'coordinates': traffic_area['coordinates'],
                        'traffic_level': traffic_area['traffic_level'],
                        'average_speed': traffic_area['average_speed'],
                        'congestion_level': traffic_area['congestion_level'],
                        'estimated_delay': traffic_area['estimated_delay'],
                        'timestamp': datetime.now().isoformat(),
                        'description': f"Traffic in {traffic_area['area']}: {traffic_area['traffic_level']} congestion"
                    })
            
            logger.info(f"Fetched {len(traffic_data)} traffic items")
            return traffic_data
            
        except Exception as e:
            logger.error(f"Error fetching traffic data: {str(e)}")
            return []
    
    def _fetch_civic_issues(self) -> List[Dict[str, Any]]:
        """Fetch civic issues data"""
        try:
            civic_data = []
            
            issues = self.x_api.get_civic_issues()
            
            for issue in issues['civic_issues']:
                civic_data.append({
                    'source': 'civic_issues',
                    'type': 'civic_complaint',
                    'id': issue['id'],
                    'issue_type': issue['type'],
                    'location': issue['location'],
                    'coordinates': issue['coordinates'],
                    'description': issue['description'],
                    'severity': issue['severity'],
                    'reported_by': issue['reported_by'],
                    'status': issue['status'],
                    'timestamp': issue['timestamp']
                })
            
            logger.info(f"Fetched {len(civic_data)} civic issues")
            return civic_data
            
        except Exception as e:
            logger.error(f"Error fetching civic issues: {str(e)}")
            return []
    
    def _fetch_news_data(self) -> List[Dict[str, Any]]:
        """Fetch news data"""
        try:
            news_data = []
            
            for topic in self.data_sources['news']['topics']:
                news_results = self.news_api.search_news(topic, "Bangalore")
                
                for article in news_results['articles']:
                    news_data.append({
                        'source': 'news',
                        'type': 'news_article',
                        'id': article['id'],
                        'title': article['title'],
                        'content': article['content'],
                        'source_name': article['source']['name'],
                        'source_reliability': article['source']['reliability'],
                        'category': article['category'],
                        'published_at': article['published_at'],
                        'url': article['url'],
                        'location': article['location'],
                        'credibility_score': article['credibility_score'],
                        'fact_check_status': article['fact_check_status'],
                        'sentiment': article['sentiment'],
                        'search_topic': topic,
                        'timestamp': datetime.now().isoformat()
                    })
            
            logger.info(f"Fetched {len(news_data)} news items")
            return news_data
            
        except Exception as e:
            logger.error(f"Error fetching news data: {str(e)}")
            return []
    
    def _filter_and_deduplicate(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter data and remove duplicates using vector similarity"""
        try:
            filtered_data = []
            
            for item in data:
                # Basic filtering
                if not self._is_valid_data(item):
                    continue
                
                # Check for duplicates using vector store
                text_content = self._extract_text_for_similarity(item)
                
                if not self.vector_store._is_duplicate(text_content, Config.DUPLICATE_THRESHOLD):
                    filtered_data.append(item)
                else:
                    logger.debug(f"Duplicate detected and filtered: {item.get('id', 'unknown')}")
            
            return filtered_data
            
        except Exception as e:
            logger.error(f"Error in filtering and deduplication: {str(e)}")
            return data  # Return original data if filtering fails
    
    def _is_valid_data(self, item: Dict[str, Any]) -> bool:
        """Check if data item is valid"""
        # Must have required fields
        if not item.get('source') or not item.get('timestamp'):
            return False
        
        # Must have some content
        content = self._extract_text_for_similarity(item)
        if len(content.strip()) < 10:  # Minimum content length
            return False
        
        # Check for spam or irrelevant content
        spam_indicators = ['spam', 'advertisement', 'promotion', 'buy now', 'click here']
        content_lower = content.lower()
        
        for indicator in spam_indicators:
            if indicator in content_lower:
                return False
        
        return True
    
    def _extract_text_for_similarity(self, item: Dict[str, Any]) -> str:
        """Extract text content for similarity comparison"""
        text_parts = []
        
        # Extract various text fields
        text_fields = ['text', 'content', 'description', 'title', 'name']
        
        for field in text_fields:
            if field in item and item[field]:
                text_parts.append(str(item[field]))
        
        # Add location information
        if 'location' in item:
            text_parts.append(str(item['location']))
        
        return ' '.join(text_parts)
    
    def _process_through_agent2(self, data: List[Dict[str, Any]]) -> int:
        """Process filtered data through Agent-2"""
        processed_count = 0
        
        try:
            for item in data:
                # Process each item through Agent-2
                result = data_processing_agent.process_data(item)
                
                if result.get('status') == 'processed':
                    processed_count += 1
                    
                    if result.get('decision') == 'accept':
                        logger.info(f"Data accepted and stored: {item.get('id', 'unknown')}")
                    elif result.get('decision') == 'flag_for_review':
                        logger.warning(f"Data flagged for review: {item.get('id', 'unknown')}")
                    else:
                        logger.info(f"Data rejected: {item.get('id', 'unknown')}")
                else:
                    logger.error(f"Processing failed for item: {item.get('id', 'unknown')}")
            
            return processed_count
            
        except Exception as e:
            logger.error(f"Error processing data through Agent-2: {str(e)}")
            return processed_count
    
    def get_service_stats(self) -> Dict[str, Any]:
        """Get service statistics"""
        return {
            'service_status': 'running' if self.is_running else 'stopped',
            'fetch_interval': self.fetch_interval,
            'last_fetch_time': self.last_fetch_time.isoformat() if self.last_fetch_time else None,
            'fetch_cycle_count': self.fetch_cycle_count,
            'data_sources': self.data_sources,
            'vector_store_stats': self.vector_store.get_stats(),
            'timestamp': datetime.now().isoformat()
        }
    
    def manual_fetch(self) -> Dict[str, Any]:
        """Manually trigger a data fetch (useful for testing)"""
        logger.info("Manual data fetch triggered")
        self._fetch_and_process_data()
        return self.get_service_stats()

# Create a global service instance
data_service = CityDataService() 