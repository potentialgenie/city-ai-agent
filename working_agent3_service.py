#!/usr/bin/env python3
"""
Working Autonomous Agent-3 Service
==================================

This service runs Agent-3 as a background service that:
1. Collects real-time data from multiple sources every 5 minutes
2. Processes and validates the data using AI analysis
3. Stores processed data in vector database with Bangalore location support
4. Provides monitoring and statistics
5. Runs as a cron job with proper error handling

This version bypasses Pydantic dependency issues and provides full Agent-3 capabilities.

Usage:
    python working_agent3_service.py start    # Start the service
    python working_agent3_service.py stop     # Stop the service
    python working_agent3_service.py status   # Check service status
    python working_agent3_service.py stats    # Show statistics
    python working_agent3_service.py test     # Test the service
"""

import asyncio
import json
import logging
import signal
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
import threading
import schedule
import google.generativeai as genai
from google.cloud import aiplatform
from google.oauth2 import service_account
import vertexai
from vertexai.generative_models import GenerativeModel, Part, FinishReason
from vertexai.language_models import TextEmbeddingModel
from bs4 import BeautifulSoup

# Import sentiment analyzer
from agents.sentiment_analyzer import LLMSentimentAnalyzer

# Import maps API for location coordinates
try:
    from real_apis.maps_api import RealGoogleMapsAPI
    MAPS_API_AVAILABLE = True
except ImportError:
    MAPS_API_AVAILABLE = False
    print("⚠️  WARNING: Maps API not available. Location coordinates will not be fetched.")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('working_agent3_service.log'),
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
    sentiment_analysis: Optional[Dict] = None,  # Comprehensive sentiment analysis
    mood: Optional[str] = None,  # Detected mood
    emoji: Optional[str] = None,  # Associated emoji
    emoji_unicode: Optional[str] = None,  # Emoji unicode
    location_coordinates: Optional[Dict[str, float]] = None,  # lat, lng coordinates
    location_name: Optional[str] = None,  # Extracted location name
    is_bangalore_related: bool = False  # Flag for Bangalore-specific content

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
    positive_sentiment_articles: int = 0
    negative_sentiment_articles: int = 0
    neutral_sentiment_articles: int = 0

class WorkingAIService:
    """Working AI service for Agent-3 with Google LLM integration"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.gemini_api_key = config.get('google_api_key')
        self.project_id = config.get('google_project_id')
        self.location = config.get('google_location', 'us-central1')
        self.credentials_path = config.get('google_credentials_path')
        
        # Initialize Google AI services
        self._init_services()
        
    def _init_services(self):
        """Initialize Google AI services"""
        try:
            # Initialize Gemini API
            if self.gemini_api_key and self.gemini_api_key != 'test_key':
                genai.configure(api_key=self.gemini_api_key)
                self.gemini_model = genai.GenerativeModel('gemini-2.5-flash')
                logger.info("Gemini API initialized successfully")
            else:
                self.gemini_model = None
                logger.warning("Gemini API key not configured, using fallback methods")
            
            # Initialize Vertex AI (if credentials provided)
            if self.credentials_path and self.project_id and self.project_id != 'test_project':
                try:
                    credentials = service_account.Credentials.from_service_account_file(
                        self.credentials_path
                    )
                    vertexai.init(
                        project=self.project_id,
                        location=self.location,
                        credentials=credentials
                    )
                    
                    # Initialize models
                    self.vertex_gemini = GenerativeModel("gemini-2.5-flash")
                    self.embedding_model_vertex = TextEmbeddingModel.from_pretrained("text-embedding-004")
                    logger.info("Vertex AI initialized successfully")
                except Exception as e:
                    logger.error(f"Error initializing Vertex AI: {e}")
                    self.vertex_gemini = None
                    self.embedding_model_vertex = None
            else:
                self.vertex_gemini = None
                self.embedding_model_vertex = None
                
        except Exception as e:
            logger.error(f"Error initializing Google AI services: {e}")
            self.gemini_model = None
            self.vertex_gemini = None
            self.embedding_model_vertex = None
        
        # Initialize sentiment analyzer
        self._init_sentiment_analyzer()
        
        # Initialize Maps API for location coordinates
        if MAPS_API_AVAILABLE:
            self.maps_api = RealGoogleMapsAPI()
            logger.info("Maps API initialized successfully")
        else:
            self.maps_api = None
            logger.warning("Maps API not available - location coordinates will not be fetched")
        
    def _init_sentiment_analyzer(self):
        """Initialize the enhanced sentiment analyzer with LLM"""
        try:
            # Create a mock LLM agent that wraps our existing Gemini model
            class MockLLMAgent:
                def __init__(self, gemini_model):
                    self.gemini_model = gemini_model
                
                def invoke(self, input_dict):
                    if self.gemini_model:
                        response = self.gemini_model.generate_content(input_dict["input"])
                        return {"output": response.text}
                    else:
                        return {"output": "Neutral sentiment analysis"}
            
            # Try to import and use enhanced sentiment analyzer
            try:
                from agents.enhanced_sentiment_analyzer import EnhancedSentimentAnalyzer
                self.sentiment_analyzer = EnhancedSentimentAnalyzer(
                    llm_agent=MockLLMAgent(self.gemini_model)
                )
                logger.info("Enhanced sentiment analyzer initialized successfully")
            except ImportError:
                # Fallback to original sentiment analyzer
                from agents.sentiment_analyzer import LLMSentimentAnalyzer
                self.sentiment_analyzer = LLMSentimentAnalyzer(
                    llm_agent=MockLLMAgent(self.gemini_model)
                )
                logger.info("Original sentiment analyzer initialized successfully")
                
        except Exception as e:
            logger.error(f"Error initializing sentiment analyzer: {e}")
            self.sentiment_analyzer = None
        
    async def analyze_article_with_gemini(self, article: NewsArticle) -> Dict:
        """Analyze article with Google LLM (single article)"""
        try:
            # Prepare article text for analysis
            article_text = f"Title: {article.title}\n\nContent: {article.content}\n\nSource: {article.source}\n\nURL: {article.url}"
            
            # Use Google LLM for comprehensive analysis
            if self.gemini_model:
                analysis = await self._analyze_with_gemini(article_text)
            elif self.vertex_gemini:
                analysis = await self._analyze_with_vertex(article_text)
            else:
                # Fallback to rule-based analysis
                analysis = self._fallback_analysis(article)
            
            # Perform sentiment analysis
            sentiment_analysis = await self._perform_sentiment_analysis(article)
            analysis['sentiment_analysis'] = sentiment_analysis
            
            return analysis
        except Exception as e:
            logger.error(f"Error in AI analysis: {e}")
            return self._fallback_analysis(article)
    
    async def analyze_articles_batch(self, articles: List[NewsArticle], batch_size: int = 3) -> List[Dict]:
        """Analyze multiple articles individually to avoid JSON truncation"""
        if not articles:
            return []
        
        total_articles = len(articles)
        logger.info(f"🔄 Starting AI analysis for {total_articles} articles (individual processing)")
        results = []
        
        # Process articles individually for reliability
        for i, article in enumerate(articles):
            current_article = i + 1
            progress_percent = (current_article / total_articles) * 100
            
            try:
                logger.info(f"📊 AI Analysis Progress: {current_article}/{total_articles} ({progress_percent:.1f}%) - Processing: '{article.title[:50]}...'")
                
                if self.gemini_model:
                    # Use individual analysis instead of batch
                    analysis = await self.analyze_article_with_gemini(article)
                    logger.info(f"✅ Article {current_article}/{total_articles} analyzed successfully")
                else:
                    analysis = self._fallback_analysis(article)
                    logger.info(f"⚠️ Article {current_article}/{total_articles} using fallback analysis")
                
                results.append(analysis)
                
                # Add small delay between requests to respect rate limits
                if i < len(articles) - 1:
                    logger.info(f"⏳ Waiting 1 second before next article...")
                    await asyncio.sleep(1)  # 1 second delay between articles
                    
            except Exception as e:
                logger.error(f"❌ Error processing article {current_article}/{total_articles}: {e}")
                results.append(self._fallback_analysis(article))
        
        logger.info(f"🎉 AI Analysis completed! Processed {total_articles} articles successfully")
        return results
    
    async def _analyze_with_gemini(self, article_text: str) -> Dict:
        """Analyze article using Gemini API with rate limit handling"""
        try:
            # Extract title for logging
            title_start = article_text.find("Title: ")
            title_end = article_text.find("\n", title_start) if title_start != -1 else -1
            title = article_text[title_start+7:title_end] if title_start != -1 and title_end != -1 else "Unknown"
            
            logger.info(f"🤖 Making Gemini API call for: '{title[:50]}...'")
            
            prompt = f"""
            Analyze the following news article and provide a comprehensive analysis in JSON format:

            {article_text}

            Please provide the analysis in the following JSON format:
            {{
                "category": "one of: traffic, weather, events, bangalore_news, health, crime, education, business, general",
                "sentiment": "a float between 0.0 (very negative) and 1.0 (very positive)",
                "credibility_score": "a float between 0.0 (low credibility) and 1.0 (high credibility)",
                "bangalore_locations": ["list of bangalore locations mentioned, if any"],
                "future_event": "true if article mentions future events, false otherwise",
                "summary": "a concise 2-3 sentence summary of the article",
                "key_topics": ["list of 3-5 key topics or themes"],
                "urgency_level": "one of: low, medium, high"
            }}

            Focus on:
            1. Bangalore-specific content and locations
            2. Future events and scheduled activities
            3. Traffic, weather, and local news
            4. Credibility based on source and content quality
            5. Sentiment analysis of the content
            """
            
            # Add timeout and rate limit handling
            try:
                logger.info(f"⏳ Waiting for Gemini API response (30s timeout)...")
                response = await asyncio.wait_for(
                    asyncio.to_thread(self.gemini_model.generate_content, prompt),
                    timeout=30.0  # 30 second timeout
                )
                logger.info(f"✅ Gemini API response received successfully")
            except asyncio.TimeoutError:
                logger.warning("⏰ Gemini API request timed out, using fallback analysis")
                return self._fallback_analysis(NewsArticle("", "", "", "", datetime.now()))
            except Exception as api_error:
                if "429" in str(api_error) or "quota" in str(api_error).lower():
                    logger.warning("🚫 Gemini API rate limit reached, using fallback analysis")
                    return self._fallback_analysis(NewsArticle("", "", "", "", datetime.now()))
                else:
                    logger.error(f"❌ Gemini API error: {api_error}")
                    raise api_error
            
            if response.text:
                # Extract JSON from response
                json_start = response.text.find('{')
                json_end = response.text.rfind('}') + 1
                if json_start != -1 and json_end != 0:
                    json_str = response.text[json_start:json_end]
                    analysis = json.loads(json_str)
                    
                    # Convert string values to appropriate types
                    if isinstance(analysis.get('sentiment'), str):
                        try:
                            analysis['sentiment'] = float(analysis['sentiment'])
                        except:
                            analysis['sentiment'] = 0.5
                    
                    if isinstance(analysis.get('credibility_score'), str):
                        try:
                            analysis['credibility_score'] = float(analysis['credibility_score'])
                        except:
                            analysis['credibility_score'] = 0.5
                    
                    if isinstance(analysis.get('future_event'), str):
                        analysis['future_event'] = analysis['future_event'].lower() == 'true'
                    
                    return analysis
            
            return self._fallback_analysis(NewsArticle("", "", "", "", datetime.now()))
            
        except Exception as e:
            logger.error(f"Error in Gemini analysis: {e}")
            return self._fallback_analysis(NewsArticle("", "", "", "", datetime.now()))
    
    async def _analyze_batch_with_gemini(self, articles: List[NewsArticle]) -> List[Dict]:
        """Analyze multiple articles in a single Gemini API call"""
        import re
        try:
            # Prepare batch text
            articles_text = ""
            for i, article in enumerate(articles, 1):
                articles_text += f"""
                ARTICLE {i}:
                Title: {article.title}
                Content: {article.content}
                Source: {article.source}
                URL: {article.url}
                ---
                """
            
            prompt = f"""
            Analyze {len(articles)} news articles. Return JSON format:

            {articles_text}

            Return exactly this JSON structure:
            {{
                "articles": [
                    {{
                        "article_index": 1,
                        "category": "traffic|weather|events|bangalore_news|health|crime|education|business|general",
                        "sentiment": 0.0-1.0,
                        "credibility_score": 0.0-1.0,
                        "bangalore_locations": ["locations"],
                        "future_event": true/false,
                        "summary": "2-3 sentence summary",
                        "key_topics": ["topic1", "topic2", "topic3"],
                        "urgency_level": "low|medium|high"
                    }}
                ]
            }}

            Focus on Bangalore content, future events, and local news.
            """
            
            response = self.gemini_model.generate_content(prompt)
            
            if response.text:
                # Use regex to extract the largest JSON block
                matches = list(re.finditer(r'\{[\s\S]*\}', response.text))
                if matches:
                    # Pick the largest JSON block
                    json_str = max((m.group(0) for m in matches), key=len)
                    try:
                        batch_result = json.loads(json_str)
                    except Exception as e:
                        logger.error(f"Malformed JSON from Gemini: {e}\nRaw: {json_str[:500]}...")
                        # Try to fix common JSON issues
                        try:
                            # Try to complete truncated JSON
                            if json_str.count('{') > json_str.count('}'):
                                # Missing closing braces
                                missing_braces = json_str.count('{') - json_str.count('}')
                                json_str += '}' * missing_braces
                                batch_result = json.loads(json_str)
                                logger.info("Successfully fixed truncated JSON")
                            else:
                                raise e
                        except:
                            # Fallback to individual analysis
                            return [self._fallback_analysis(article) for article in articles]
                    # Extract individual article analyses
                    analyses = []
                    if 'articles' in batch_result:
                        for article_analysis in batch_result['articles']:
                            # Convert string values to appropriate types
                            if isinstance(article_analysis.get('sentiment'), str):
                                try:
                                    article_analysis['sentiment'] = float(article_analysis['sentiment'])
                                except:
                                    article_analysis['sentiment'] = 0.5
                            if isinstance(article_analysis.get('credibility_score'), str):
                                try:
                                    article_analysis['credibility_score'] = float(article_analysis['credibility_score'])
                                except:
                                    article_analysis['credibility_score'] = 0.5
                            if isinstance(article_analysis.get('future_event'), str):
                                article_analysis['future_event'] = article_analysis['future_event'].lower() == 'true'
                            # Remove article_index from the analysis
                            if 'article_index' in article_analysis:
                                del article_analysis['article_index']
                            analyses.append(article_analysis)
                    # If we don't have enough analyses, fill with fallbacks
                    while len(analyses) < len(articles):
                        analyses.append(self._fallback_analysis(articles[len(analyses)]))
                    return analyses
                else:
                    logger.error(f"No JSON block found in Gemini response. Raw: {response.text[:500]}...")
                    return [self._fallback_analysis(article) for article in articles]
            # Fallback to individual analysis
            return [self._fallback_analysis(article) for article in articles]
        except Exception as e:
            logger.error(f"Error in batch Gemini analysis: {e}")
            # Fallback to individual analysis
            return [self._fallback_analysis(article) for article in articles]
    
    async def _analyze_with_vertex(self, article_text: str) -> Dict:
        """Analyze article using Vertex AI"""
        try:
            prompt = f"""
            Analyze the following news article and provide a comprehensive analysis in JSON format:

            {article_text}

            Please provide the analysis in the following JSON format:
            {{
                "category": "one of: traffic, weather, events, bangalore_news, health, crime, education, business, general",
                "sentiment": "a float between 0.0 (very negative) and 1.0 (very positive)",
                "credibility_score": "a float between 0.0 (low credibility) and 1.0 (high credibility)",
                "bangalore_locations": ["list of bangalore locations mentioned, if any"],
                "future_event": "true if article mentions future events, false otherwise",
                "summary": "a concise 2-3 sentence summary of the article",
                "key_topics": ["list of 3-5 key topics or themes"],
                "urgency_level": "one of: low, medium, high"
            }}
            """
            
            response = self.vertex_gemini.generate_content(prompt)
            
            if response.text:
                # Extract JSON from response
                json_start = response.text.find('{')
                json_end = response.text.rfind('}') + 1
                if json_start != -1 and json_end != 0:
                    json_str = response.text[json_start:json_end]
                    analysis = json.loads(json_str)
                    
                    # Convert string values to appropriate types
                    if isinstance(analysis.get('sentiment'), str):
                        try:
                            analysis['sentiment'] = float(analysis['sentiment'])
                        except:
                            analysis['sentiment'] = 0.5
                    
                    if isinstance(analysis.get('credibility_score'), str):
                        try:
                            analysis['credibility_score'] = float(analysis['credibility_score'])
                        except:
                            analysis['credibility_score'] = 0.5
                    
                    if isinstance(analysis.get('future_event'), str):
                        analysis['future_event'] = analysis['future_event'].lower() == 'true'
                    
                    return analysis
            
            return self._fallback_analysis(NewsArticle("", "", "", "", datetime.now()))
            
        except Exception as e:
            logger.error(f"Error in Vertex AI analysis: {e}")
            return self._fallback_analysis(NewsArticle("", "", "", "", datetime.now()))
    
    async def _analyze_batch_with_vertex(self, articles: List[NewsArticle]) -> List[Dict]:
        """Analyze multiple articles in a single Vertex AI call"""
        try:
            # Prepare batch text
            articles_text = ""
            for i, article in enumerate(articles, 1):
                articles_text += f"""
                ARTICLE {i}:
                Title: {article.title}
                Content: {article.content}
                Source: {article.source}
                URL: {article.url}
                ---
                """
            
            prompt = f"""
            Analyze the following {len(articles)} news articles and provide a comprehensive analysis for each one in JSON format.

            {articles_text}

            Please provide the analysis for each article in the following JSON format:
            {{
                "articles": [
                    {{
                        "article_index": 1,
                        "category": "one of: traffic, weather, events, bangalore_news, health, crime, education, business, general",
                        "sentiment": "a float between 0.0 (very negative) and 1.0 (very positive)",
                        "credibility_score": "a float between 0.0 (low credibility) and 1.0 (high credibility)",
                        "bangalore_locations": ["list of bangalore locations mentioned, if any"],
                        "future_event": "true if article mentions future events, false otherwise",
                        "summary": "a concise 2-3 sentence summary of the article",
                        "key_topics": ["list of 3-5 key topics or themes"],
                        "urgency_level": "one of: low, medium, high"
                    }},
                    // ... repeat for each article
                ]
            }}

            Focus on:
            1. Bangalore-specific content and locations
            2. Future events and scheduled activities
            3. Traffic, weather, and local news
            4. Credibility based on source and content quality
            5. Sentiment analysis of the content

            Ensure you analyze ALL {len(articles)} articles and return exactly {len(articles)} analysis objects.
            """
            
            response = self.vertex_gemini.generate_content(prompt)
            
            if response.text:
                # Extract JSON from response
                json_start = response.text.find('{')
                json_end = response.text.rfind('}') + 1
                if json_start != -1 and json_end != 0:
                    json_str = response.text[json_start:json_end]
                    batch_result = json.loads(json_str)
                    
                    # Extract individual article analyses
                    analyses = []
                    if 'articles' in batch_result:
                        for article_analysis in batch_result['articles']:
                            # Convert string values to appropriate types
                            if isinstance(article_analysis.get('sentiment'), str):
                                try:
                                    article_analysis['sentiment'] = float(article_analysis['sentiment'])
                                except:
                                    article_analysis['sentiment'] = 0.5
                            
                            if isinstance(article_analysis.get('credibility_score'), str):
                                try:
                                    article_analysis['credibility_score'] = float(article_analysis['credibility_score'])
                                except:
                                    article_analysis['credibility_score'] = 0.5
                            
                            if isinstance(article_analysis.get('future_event'), str):
                                article_analysis['future_event'] = article_analysis['future_event'].lower() == 'true'
                            
                            # Remove article_index from the analysis
                            if 'article_index' in article_analysis:
                                del article_analysis['article_index']
                            
                            analyses.append(article_analysis)
                    
                    # If we don't have enough analyses, fill with fallbacks
                    while len(analyses) < len(articles):
                        analyses.append(self._fallback_analysis(articles[len(analyses)]))
                    
                    return analyses
            
            # Fallback to individual analysis
            return [self._fallback_analysis(article) for article in articles]
            
        except Exception as e:
            logger.error(f"Error in batch Vertex AI analysis: {e}")
            # Fallback to individual analysis
            return [self._fallback_analysis(article) for article in articles]
    
    def _fallback_analysis(self, article: NewsArticle) -> Dict:
        """Fallback analysis when Google LLM is not available"""
        try:
            # Fallback category extraction
            category = self._extract_category_fallback(article.title, article.content)
            
            # Fallback sentiment analysis
            sentiment = self._extract_sentiment_fallback(article.content)
            
            # Fallback credibility calculation
            credibility = self._calculate_credibility_fallback(article)
            
            # Fallback location extraction
            locations = self._extract_bangalore_locations_fallback(article.content)
            
            # Fallback future event detection
            future_event = self._detect_future_event_fallback(article.content)
            
            # Fallback summary generation
            summary = self._generate_summary_fallback(article.content)
            
            # Fallback key topics extraction
            key_topics = self._extract_key_topics_fallback(article.content)
            
            # Fallback urgency assessment
            urgency = self._assess_urgency_fallback(article.content)
            
            return {
                'category': category,
                'sentiment': sentiment,
                'credibility_score': credibility,
                'bangalore_locations': locations,
                'future_event': future_event,
                'summary': summary,
                'key_topics': key_topics,
                'urgency_level': urgency
            }
        except Exception as e:
            logger.error(f"Error in fallback analysis: {e}")
            return {
                'category': 'general',
                'sentiment': 0.5,
                'credibility_score': 0.5,
                'bangalore_locations': [],
                'future_event': False,
                'summary': article.content[:200] + "..." if len(article.content) > 200 else article.content,
                'key_topics': [],
                'urgency_level': 'low'
            }
    
    def _extract_category_fallback(self, title: str, content: str) -> str:
        """Fallback category extraction"""
        text = (title + " " + content).lower()
        
        if any(word in text for word in ['traffic', 'road', 'vehicle', 'transport', 'congestion', 'jam']):
            return 'traffic'
        elif any(word in text for word in ['weather', 'rain', 'temperature', 'climate', 'storm', 'flood']):
            return 'weather'
        elif any(word in text for word in ['event', 'festival', 'celebration', 'concert', 'party', 'exhibition']):
            return 'events'
        elif any(word in text for word in ['bangalore', 'bengaluru', 'koramangala', 'whitefield', 'indiranagar']):
            return 'bangalore_news'
        elif any(word in text for word in ['covid', 'virus', 'health', 'medical', 'hospital', 'disease']):
            return 'health'
        elif any(word in text for word in ['crime', 'police', 'arrest', 'robbery', 'theft']):
            return 'crime'
        elif any(word in text for word in ['education', 'school', 'college', 'university', 'student']):
            return 'education'
        elif any(word in text for word in ['business', 'economy', 'market', 'stock', 'finance']):
            return 'business'
        else:
            return 'general'
    
    def _extract_sentiment_fallback(self, content: str) -> float:
        """Fallback sentiment analysis"""
        positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'positive', 'success', 'win']
        negative_words = ['bad', 'terrible', 'awful', 'horrible', 'negative', 'problem', 'fail', 'loss']
        
        text = content.lower()
        positive_count = sum(1 for word in positive_words if word in text)
        negative_count = sum(1 for word in negative_words if word in text)
        
        if positive_count > negative_count:
            return 0.7 + (positive_count * 0.1)
        elif negative_count > positive_count:
            return 0.3 - (negative_count * 0.1)
        else:
            return 0.5
    
    def _calculate_credibility_fallback(self, article: NewsArticle) -> float:
        """Fallback credibility calculation"""
        score = 0.5  # Base score
        
        # Source credibility
        credible_sources = ['bbc', 'cnn', 'reuters', 'ap', 'bloomberg', 'economist']
        if any(source in article.source.lower() for source in credible_sources):
            score += 0.2
        
        # Content length
        if len(article.content) > 200:
            score += 0.1
        
        # URL validity
        if self._is_valid_url(article.url):
            score += 0.1
        
        # Has author
        if article.author:
            score += 0.1
        
        return min(score, 1.0)
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def _extract_bangalore_locations_fallback(self, content: str) -> List[str]:
        """Fallback Bangalore location extraction"""
        bangalore_locations = [
            'koramangala', 'whitefield', 'indiranagar', 'jayanagar', 'basavanagudi',
            'malleshwaram', 'rajajinagar', 'yeshwanthpur', 'hebbal', 'electronic city',
            'marathahalli', 'bellandur', 'sarjapur', 'hsr layout', 'bommanahalli',
            'domlur', 'ulsoor', 'cunningham road', 'mg road', 'brigade road',
            'commercial street', 'church street', 'lavelle road', 'residency road',
            'richmond road', 'st marks road', 'queens road', 'palace road'
        ]
        
        text = content.lower()
        found_locations = [loc for loc in bangalore_locations if loc in text]
        return found_locations
    
    def _detect_future_event_fallback(self, content: str) -> bool:
        """Fallback future event detection"""
        future_indicators = [
            'tomorrow', 'next week', 'next month', 'upcoming', 'scheduled',
            'will be', 'going to', 'planning', 'announced', 'event on',
            'this weekend', 'next year', 'in the future', 'planned for'
        ]
        
        text = content.lower()
        return any(indicator in text for indicator in future_indicators)
    
    def _generate_summary_fallback(self, content: str) -> str:
        """Fallback summary generation"""
        if len(content) <= 200:
            return content
        else:
            # Simple summary: first sentence + key points
            sentences = content.split('.')
            if sentences:
                summary = sentences[0] + "."
                if len(sentences) > 1:
                    summary += " " + sentences[1] + "."
                return summary
            return content[:200] + "..."
    
    def _extract_key_topics_fallback(self, content: str) -> List[str]:
        """Fallback key topics extraction"""
        keywords = ['bangalore', 'traffic', 'weather', 'event', 'news', 'update']
        text = content.lower()
        found_keywords = [kw for kw in keywords if kw in text]
        return found_keywords[:5]  # Limit to 5 topics
    
    def _assess_urgency_fallback(self, content: str) -> str:
        """Fallback urgency assessment"""
        urgent_words = ['breaking', 'urgent', 'emergency', 'alert', 'warning', 'immediate']
        text = content.lower()
        
        if any(word in text for word in urgent_words):
            return 'high'
        elif 'update' in text or 'latest' in text:
            return 'medium'
        else:
            return 'low'
    
    async def _perform_sentiment_analysis(self, article: NewsArticle) -> Dict[str, Any]:
        """Perform comprehensive sentiment analysis with mood detection and emoji generation"""
        try:
            if not self.sentiment_analyzer:
                return self._create_fallback_sentiment_analysis(article)
            
            # Prepare text for sentiment analysis
            text_for_analysis = f"Title: {article.title}\n\nContent: {article.content}"
            
            # Perform enhanced sentiment analysis with mood detection and emoji
            # Location extraction is now integrated into the sentiment analysis
            try:
                # Try to use enhanced analyzer if available
                if hasattr(self.sentiment_analyzer, 'analyze_sentiment_with_mood_and_emoji'):
                    sentiment_result = await asyncio.wait_for(
                        asyncio.to_thread(
                            self.sentiment_analyzer.analyze_sentiment_with_mood_and_emoji, 
                            text_for_analysis
                        ),
                        timeout=20.0  # 20 second timeout for enhanced analysis
                    )
                else:
                    # Fallback to original method
                    sentiment_result = await asyncio.wait_for(
                        asyncio.to_thread(self.sentiment_analyzer.analyze_sentiment_detailed, text_for_analysis),
                        timeout=15.0  # 15 second timeout for sentiment analysis
                    )
                    
            except asyncio.TimeoutError:
                logger.warning("Sentiment analysis timed out, using fallback")
                return self._create_fallback_sentiment_analysis(article)
            except Exception as e:
                if "429" in str(e) or "quota" in str(e).lower():
                    logger.warning("Sentiment analysis rate limit reached, using fallback")
                    return self._create_fallback_sentiment_analysis(article)
                else:
                    raise e
            
            # Enrich analysis with article metadata
            # Extract location from sentiment analysis result
            extracted_location = sentiment_result.get("extracted_location", "None")
            if extracted_location and extracted_location.lower() not in ["none", "null", ""]:
                location_context = extracted_location
            else:
                location_context = None
            
            enriched_analysis = {
                "sentiment": sentiment_result.get("sentiment", "neutral"),
                "confidence_score": sentiment_result.get("confidence_score", 0.5),
                "mood": sentiment_result.get("mood", "indifferent"),
                "mood_confidence": sentiment_result.get("mood_confidence", 0.5),
                "emoji": sentiment_result.get("emoji", "😐"),
                "emoji_unicode": sentiment_result.get("emoji_unicode", "\\U0001F610"),
                "emoji_name": sentiment_result.get("emoji_name", "mood_indifferent"),
                "emotions": sentiment_result.get("emotions", []),
                "reasoning": sentiment_result.get("reasoning", "No reasoning provided"),
                "key_indicators": sentiment_result.get("key_indicators", []),
                "context": sentiment_result.get("context", "general"),
                "urgency_level": sentiment_result.get("urgency_level", "low"),
                "actionable": sentiment_result.get("actionable", False),
                "local_relevance": sentiment_result.get("local_relevance", "general"),
                "location_context": location_context,
                "extracted_location": extracted_location,
                "source": article.source,
                "published_at": article.published_at.isoformat(),
                "analysis_timestamp": datetime.now().isoformat(),
                "method": sentiment_result.get("method", "enhanced_mood_analysis")
            }
            
            return enriched_analysis
            
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {e}")
            return self._create_fallback_sentiment_analysis(article)
    
    async def _extract_location_from_content(self, content: str) -> Optional[str]:
        """Extract location context from content using LLM analysis"""
        try:
            if not self.gemini_model:
                # Fallback to keyword-based extraction
                return self._extract_location_fallback(content)
            
            # Create a focused prompt for location extraction
            location_prompt = f"""
            Analyze the following news content and extract the primary location mentioned.
            
            CONTENT:
            {content[:1000]}  # Limit content length for efficiency
            
            INSTRUCTIONS:
            1. Identify the main location where the event/incident is happening
            2. Focus on specific areas, neighborhoods, or landmarks in Bangalore/Karnataka
            3. If multiple locations are mentioned, choose the most relevant one
            4. Return ONLY the location name, nothing else
            5. If no specific location is found, return "None"
            
            EXAMPLES:
            - "Traffic jam in Koramangala" → "Koramangala"
            - "New restaurant opens in Indiranagar" → "Indiranagar"
            - "Protest in front of Vidhana Soudha" → "Vidhana Soudha"
            - "Weather update for Bangalore" → "Bangalore"
            - "National news about politics" → "None"
            
            LOCATION:"""
            
            # Use timeout to prevent hanging
            response = await asyncio.wait_for(
                asyncio.to_thread(self.gemini_model.generate_content, location_prompt),
                timeout=10.0
            )
            
            location = response.text.strip()
            
            # Clean up the response
            if location.lower() in ['none', 'no location', 'not found', 'n/a', '']:
                return None
            
            # Validate that it's a reasonable location name
            if len(location) > 50 or len(location) < 2:
                return None
                
            return location
            
        except asyncio.TimeoutError:
            logger.warning("Timeout in location extraction, using fallback")
            return self._extract_location_fallback(content)
        except Exception as e:
            logger.error(f"Error in LLM location extraction: {e}")
            return self._extract_location_fallback(content)
    
    def _extract_location_fallback(self, content: str) -> Optional[str]:
        """Fallback keyword-based location extraction"""
        bangalore_keywords = [
            'bangalore', 'bengaluru', 'karnataka', 'koramangala', 'whitefield', 
            'indiranagar', 'jayanagar', 'basavanagudi', 'malleshwaram', 'rajajinagar',
            'vijayanagar', 'hebbal', 'yeshwanthpur', 'peenya', 'electronic city',
            'marathahalli', 'bellandur', 'sarjapur', 'hsr layout', 'btm layout',
            'domlur', 'cunningham road', 'church street', 'commercial street', 
            'brigade road', 'mg road', 'residency road', 'cubbon park', 'lalbagh',
            'ub city', 'phoenix marketcity', 'orion mall', 'forum mall', 'mantri mall',
            'vidhana soudha', 'cubbon park', 'lalbagh', 'bangalore palace'
        ]
        
        content_lower = content.lower()
        
        # Find the most specific location mentioned
        for keyword in bangalore_keywords:
            if keyword in content_lower:
                return keyword.title()  # Return with proper capitalization
        
        return None
    
    def _get_location_coordinates(self, location_name: str) -> Optional[Dict[str, float]]:
        """Get coordinates for a location using Maps API"""
        if not self.maps_api or not location_name:
            return None
        
        try:
            location_data = self.maps_api.geocode_location(location_name)
            
            if location_data.get('api_status') == 'success' and location_data.get('coordinates'):
                coordinates = location_data['coordinates']
                return {
                    'lat': coordinates['lat'],
                    'lng': coordinates['lng']
                }
            else:
                logger.warning(f"Could not get coordinates for location: {location_name}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting coordinates for {location_name}: {e}")
            return None
    
    def _create_fallback_sentiment_analysis(self, article: NewsArticle) -> Dict[str, Any]:
        """Create fallback sentiment analysis when LLM is not available"""
        location_context = self._extract_location_fallback(article.content)
        extracted_location = location_context if location_context else "None"
        
        return {
            "sentiment": "neutral",
            "confidence_score": 0.3,
            "mood": "indifferent",
            "mood_confidence": 0.3,
            "emoji": "😐",
            "emoji_unicode": "\\U0001F610",
            "emoji_name": "mood_indifferent",
            "emotions": [],
            "reasoning": "Fallback analysis - LLM not available",
            "key_indicators": [],
            "context": "general",
            "urgency_level": "low",
            "actionable": False,
            "local_relevance": "general",
            "location_context": location_context,
            "extracted_location": extracted_location,
            "source": article.source,
            "published_at": article.published_at.isoformat(),
            "analysis_timestamp": datetime.now().isoformat(),
            "method": "fallback_analysis",
            "fallback": True
        }

class WorkingDataCollector:
    """Working data collector for Agent-3"""
    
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
        """Fetch Bangalore-focused news from Google News RSS with strict filtering"""
        articles = []
        try:
            # More specific Bangalore-focused Google News RSS feeds
            bangalore_feeds = [
                "https://news.google.com/rss/search?q=Bangalore+news&hl=en-IN&gl=IN&ceid=IN:en",
                "https://news.google.com/rss/search?q=Bengaluru+news&hl=en-IN&gl=IN&ceid=IN:en",
                "https://news.google.com/rss/search?q=Karnataka+news&hl=en-IN&gl=IN&ceid=IN:en",
                "https://news.google.com/rss/search?q=Koramangala+Bangalore&hl=en-IN&gl=IN&ceid=IN:en",
                "https://news.google.com/rss/search?q=Whitefield+Bangalore&hl=en-IN&gl=IN&ceid=IN:en",
                "https://news.google.com/rss/search?q=Indiranagar+Bangalore&hl=en-IN&gl=IN&ceid=IN:en",
                "https://news.google.com/rss/search?q=Electronic+City+Bangalore&hl=en-IN&gl=IN&ceid=IN:en",
                "https://news.google.com/rss/search?q=Bellandur+Bangalore&hl=en-IN&gl=IN&ceid=IN:en"
            ]
            
            bangalore_keywords = [
                'bangalore', 'bengaluru', 'karnataka', 'koramangala', 'whitefield', 
                'indiranagar', 'jayanagar', 'basavanagudi', 'malleshwaram', 'rajajinagar',
                'vijayanagar', 'hebbal', 'yeshwanthpur', 'peenya', 'electronic city',
                'marathahalli', 'bellandur', 'sarjapur', 'hsr layout', 'btm layout',
                'domlur', 'cunningham road', 'church street', 'commercial street', 
                'brigade road', 'mg road', 'residency road', 'cubbon park', 'lalbagh',
                'ub city', 'phoenix marketcity', 'orion mall', 'forum mall', 'mantri mall'
            ]
            
            # Bangalore-specific news sources
            bangalore_sources = [
                'bangalore mirror', 'deccan herald', 'the hindu bangalore', 'times of india bangalore',
                'bangalore times', 'bangalore mirror', 'bangalore news', 'bengaluru news',
                'karnataka news', 'bangalore city news', 'bangalore local news'
            ]
            
            for feed_url in bangalore_feeds:
                if self.session:
                    async with self.session.get(feed_url) as response:
                        if response.status == 200:
                            content = await response.text()
                            feed = feedparser.parse(content)
                            
                            for entry in feed.entries[:15]:  # Get more articles for better filtering
                                title_lower = entry.title.lower()
                                content_lower = entry.get('summary', '').lower()
                                source_lower = entry.get('source', {}).get('title', '').lower()
                                
                                # Strict Bangalore relevance check
                                has_bangalore_keyword = any(keyword in title_lower or keyword in content_lower 
                                                          for keyword in bangalore_keywords)
                                is_bangalore_source = any(source in source_lower for source in bangalore_sources)
                                
                                # Only include articles that are clearly Bangalore-related
                                is_bangalore_related = has_bangalore_keyword or is_bangalore_source
                                
                                # Additional content-based filtering
                                if is_bangalore_related:
                                    # Check for non-Bangalore content that might slip through
                                    non_bangalore_indicators = [
                                        'trump', 'biden', 'us ', 'united states', 'washington', 'new york',
                                        'california', 'texas', 'florida', 'epstein', 'sex trafficking',
                                        'white house', 'congress', 'senate', 'democrat', 'republican'
                                    ]
                                    
                                    has_non_bangalore_content = any(indicator in title_lower or indicator in content_lower 
                                                                   for indicator in non_bangalore_indicators)
                                    
                                    # If it has non-Bangalore content, require stronger Bangalore indicators
                                    if has_non_bangalore_content:
                                        # Must have multiple Bangalore keywords to override
                                        bangalore_keyword_count = sum(1 for keyword in bangalore_keywords 
                                                                     if keyword in title_lower or keyword in content_lower)
                                        is_bangalore_related = bangalore_keyword_count >= 2
                                
                                if is_bangalore_related:
                                    article = NewsArticle(
                                        title=entry.title,
                                        content=entry.get('summary', ''),
                                        url=entry.link,
                                        source=entry.get('source', {}).get('title', 'Google News'),
                                        published_at=datetime.now(),
                                        category='bangalore_news',
                                        is_bangalore_related=True
                                    )
                                    articles.append(article)
                                    logger.info(f"✅ Added Bangalore article: {entry.title}")
                                else:
                                    logger.debug(f"❌ Skipped non-Bangalore article: {entry.title}")
                                
        except Exception as e:
            logger.error(f"Error fetching Google News: {e}")
        
        logger.info(f"Collected {len(articles)} Bangalore-related articles from Google News")
        return articles
    
    async def fetch_rss_feeds(self) -> List[NewsArticle]:
        """Fetch from Bangalore-focused RSS feeds with strict filtering"""
        articles = []
        
        # Bangalore-specific RSS feeds
        bangalore_rss_feeds = [
            "https://feeds.feedburner.com/ndtvnews-top-stories",  # NDTV often has Bangalore news
            "https://feeds.feedburner.com/timesofindia",  # Times of India has Bangalore edition
            "https://www.deccanherald.com/rss/bangalore.xml",  # Deccan Herald Bangalore
            "https://bangaloremirror.indiatimes.com/rss.cms"  # Bangalore Mirror
        ]
        
        bangalore_keywords = [
            'bangalore', 'bengaluru', 'karnataka', 'koramangala', 'whitefield', 
            'indiranagar', 'jayanagar', 'basavanagudi', 'malleshwaram', 'rajajinagar',
            'vijayanagar', 'hebbal', 'yeshwanthpur', 'peenya', 'electronic city',
            'marathahalli', 'bellandur', 'sarjapur', 'hsr layout', 'btm layout',
            'domlur', 'cunningham road', 'church street', 'commercial street', 
            'brigade road', 'mg road', 'residency road', 'cubbon park', 'lalbagh'
        ]
        
        try:
            for feed_url in bangalore_rss_feeds:
                if self.session:
                    async with self.session.get(feed_url) as response:
                        if response.status == 200:
                            content = await response.text()
                            feed = feedparser.parse(content)
                            
                            for entry in feed.entries[:15]:  # Get more articles for filtering
                                title_lower = entry.title.lower()
                                content_lower = entry.get('summary', '').lower()
                                
                                # Check if article is Bangalore-related
                                is_bangalore_related = any(keyword in title_lower or keyword in content_lower 
                                                         for keyword in bangalore_keywords)
                                
                                # Only include Bangalore-related articles
                                if is_bangalore_related:
                                    article = NewsArticle(
                                        title=entry.title,
                                        content=entry.get('summary', ''),
                                        url=entry.link,
                                        source=feed.feed.get('title', 'RSS Feed'),
                                        published_at=datetime.now(),
                                        category='bangalore_news',
                                        is_bangalore_related=True
                                    )
                                    articles.append(article)
                                    logger.info(f"✅ Added Bangalore RSS article: {entry.title}")
                                else:
                                    logger.debug(f"❌ Skipped non-Bangalore RSS article: {entry.title}")
                                
        except Exception as e:
            logger.error(f"Error fetching RSS feeds: {e}")
        
        logger.info(f"Collected {len(articles)} Bangalore-related articles from RSS feeds")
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
                        
                        for post in data.get('data', {}).get('children', [])[:10]:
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
    
    async def fetch_allevents_events(self) -> List[NewsArticle]:
        """Fetch events from AllEvents.in for Bangalore"""
        articles = []
        try:
            base_url = "https://allevents.in/bangalore/all"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
                "Accept-Encoding": "gzip, deflate",
                "Connection": "keep-alive",
                "Upgrade-Insecure-Requests": "1",
            }
            
            if self.session:
                async with self.session.get(base_url, headers=headers, timeout=10) as response:
                    if response.status == 200:
                        content = await response.text()
                        soup = BeautifulSoup(content, "html.parser")
                        
                        # Try multiple selectors for event cards
                        selectors = [
                            ".event-card",
                            ".event-card-wrapper",
                            ".card",
                            "[data-event-id]",
                            ".event-item",
                            ".event-listing",
                            "article",
                            ".event"
                        ]
                        
                        event_cards = []
                        for selector in selectors:
                            cards = soup.select(selector)
                            if cards:
                                logger.info(f"Found {len(cards)} event cards with selector: {selector}")
                                event_cards = cards
                                break
                        
                        if not event_cards:
                            # Fallback: look for any links that might be events
                            all_links = soup.find_all("a", href=True)
                            event_links = [link for link in all_links if "/event/" in link.get("href", "")]
                            logger.info(f"Found {len(event_links)} potential event links")
                            
                            for link in event_links[:10]:  # Limit to first 10
                                title = link.get_text(strip=True)
                                href = link.get("href")
                                if href and not href.startswith("http"):
                                    href = "https://allevents.in" + href
                                
                                if title and len(title) > 5:  # Reasonable title length
                                    article = NewsArticle(
                                        title=title,
                                        content=f"Event in Bangalore: {title}. Find more details at {href}",
                                        url=href,
                                        source='AllEvents.in Bangalore',
                                        published_at=datetime.now(),
                                        category='events'
                                    )
                                    articles.append(article)
                        else:
                            # Process found event cards
                            for card in event_cards[:15]:  # Limit to first 15
                                try:
                                    # Try multiple selectors for title
                                    title_selectors = [".card-title", ".event-title", "h3", "h4", ".title", "a"]
                                    title = None
                                    for selector in title_selectors:
                                        title_elem = card.select_one(selector)
                                        if title_elem:
                                            title = title_elem.get_text(strip=True)
                                            break
                                    
                                    # Try multiple selectors for date
                                    date_selectors = [".date", ".event-date", ".time", ".datetime"]
                                    date = None
                                    for selector in date_selectors:
                                        date_elem = card.select_one(selector)
                                        if date_elem:
                                            date = date_elem.get_text(strip=True)
                                            break
                                    
                                    # Get link
                                    link_elem = card.find("a", href=True)
                                    link = None
                                    if link_elem:
                                        link = link_elem.get("href")
                                        if link and not link.startswith("http"):
                                            link = "https://allevents.in" + link
                                    
                                    # Try multiple selectors for location
                                    location_selectors = [".card-venue", ".event-venue", ".location", ".venue"]
                                    location = "Bangalore"
                                    for selector in location_selectors:
                                        location_elem = card.select_one(selector)
                                        if location_elem:
                                            location = location_elem.get_text(strip=True)
                                            break
                                    
                                    if title and link:
                                        content = f"Event: {title}"
                                        if date:
                                            content += f" on {date}"
                                        if location:
                                            content += f" at {location}"
                                        content += f". Find more details at {link}"
                                        
                                        article = NewsArticle(
                                            title=title,
                                            content=content,
                                            url=link,
                                            source='AllEvents.in Bangalore',
                                            published_at=datetime.now(),
                                            category='events'
                                        )
                                        articles.append(article)
                                        
                                except Exception as e:
                                    logger.error(f"Error processing event card: {e}")
                                    continue
                        
                        logger.info(f"Successfully extracted {len(articles)} events from AllEvents.in")
                        
        except Exception as e:
            logger.error(f"Error fetching AllEvents.in events: {e}")
        
        return articles

class WorkingValidator:
    """Working validator for Agent-3"""
    
    def __init__(self, config: Dict):
        self.config = config
    
    def calculate_content_hash(self, article: NewsArticle) -> str:
        """Calculate content hash for deduplication"""
        content = f"{article.title}{article.content}{article.url}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def is_valid_article(self, article: NewsArticle) -> bool:
        """Validate article with Bangalore focus"""
        if not article.title or not article.content:
            return False
        
        if len(article.title) < 10 or len(article.content) < 50:
            return False
        
        if not self._is_valid_url(article.url):
            return False
        
        # Additional Bangalore relevance check
        if not self._is_bangalore_relevant(article):
            return False
        
        return True
    
    def _is_bangalore_relevant(self, article: NewsArticle) -> bool:
        """Check if article is Bangalore-relevant"""
        title_lower = article.title.lower()
        content_lower = article.content.lower()
        
        # Bangalore keywords
        bangalore_keywords = [
            'bangalore', 'bengaluru', 'karnataka', 'koramangala', 'whitefield', 
            'indiranagar', 'jayanagar', 'basavanagudi', 'malleshwaram', 'rajajinagar',
            'vijayanagar', 'hebbal', 'yeshwanthpur', 'peenya', 'electronic city',
            'marathahalli', 'bellandur', 'sarjapur', 'hsr layout', 'btm layout',
            'domlur', 'cunningham road', 'church street', 'commercial street', 
            'brigade road', 'mg road', 'residency road', 'cubbon park', 'lalbagh'
        ]
        
        # Check for Bangalore keywords
        has_bangalore_keyword = any(keyword in title_lower or keyword in content_lower 
                                   for keyword in bangalore_keywords)
        
        # If no Bangalore keywords, check for non-Bangalore indicators
        if not has_bangalore_keyword:
            non_bangalore_indicators = [
                'trump', 'biden', 'us ', 'united states', 'washington', 'new york',
                'california', 'texas', 'florida', 'epstein', 'sex trafficking',
                'white house', 'congress', 'senate', 'democrat', 'republican',
                'uk ', 'london', 'paris', 'france', 'germany', 'berlin', 'moscow',
                'russia', 'china', 'beijing', 'tokyo', 'japan', 'australia', 'sydney'
            ]
            
            has_non_bangalore_content = any(indicator in title_lower or indicator in content_lower 
                                           for indicator in non_bangalore_indicators)
            
            if has_non_bangalore_content:
                return False
        
        return has_bangalore_keyword
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False

class WorkingVectorDatabase:
    """Working vector database for Agent-3"""
    
    def __init__(self, config: Dict, db_path: str = "working_news_vector_db"):
        self.config = config
        self.db_path = db_path
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.index = None
        self.article_ids = []  # Track article IDs for search
        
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
                    sentiment_analysis TEXT,
                    mood TEXT,
                    emoji TEXT,
                    emoji_unicode TEXT,
                    location_name TEXT,
                    location_lat REAL,
                    location_lng REAL,
                    is_bangalore_related BOOLEAN DEFAULT FALSE,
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
            embeddings = self.embedding_model.encode(texts, show_progress_bar=False)
            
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
                    
                    # Ensure all values are properly typed for database insertion
                    title = str(article.title) if article.title else None
                    content = str(article.content) if article.content else None
                    url = str(article.url) if article.url else None
                    source = str(article.source) if article.source else None
                    published_at = article.published_at.isoformat() if article.published_at else None
                    category = str(article.category) if article.category else None
                    sentiment = float(article.sentiment) if article.sentiment is not None else None
                    content_hash = str(article.content_hash) if article.content_hash else None
                    credibility_score = float(article.credibility_score) if article.credibility_score is not None else 0.5
                    ai_analysis_json = json.dumps(article.ai_analysis) if article.ai_analysis else None
                    sentiment_analysis_json = json.dumps(article.sentiment_analysis) if article.sentiment_analysis else None
                    mood = str(article.mood) if article.mood else 'indifferent'
                    emoji = str(article.emoji) if article.emoji else '😐'
                    emoji_unicode = str(article.emoji_unicode) if article.emoji_unicode else '\\U0001F610'
                    
                    # Location fields
                    location_name = str(article.location_name) if article.location_name else None
                    location_lat = float(article.location_coordinates['lat']) if article.location_coordinates and 'lat' in article.location_coordinates else None
                    location_lng = float(article.location_coordinates['lng']) if article.location_coordinates and 'lng' in article.location_coordinates else None
                    is_bangalore_related = bool(article.is_bangalore_related)
                    
                    # Insert article
                    cursor.execute('''
                        INSERT INTO articles 
                        (title, content, url, source, published_at, category, 
                         sentiment, content_hash, credibility_score, ai_analysis, sentiment_analysis,
                         mood, emoji, emoji_unicode, location_name, location_lat, location_lng, is_bangalore_related)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        title, content, url, source, published_at, category, sentiment,
                        content_hash, credibility_score, ai_analysis_json, sentiment_analysis_json,
                        mood, emoji, emoji_unicode, location_name, location_lat, location_lng, is_bangalore_related
                    ))
                    
                    article_id = cursor.lastrowid
                    
                    # Add to FAISS index
                    if article.embedding:
                        embedding_array = np.array([article.embedding], dtype=np.float32)
                        self.index.add(embedding_array)
                        self.article_ids.append(article_id)
                    
                    stored_count += 1
                    
                except Exception as e:
                    logger.error(f"Error storing article {article.title}: {e}")
                    logger.error(f"Article data: title={type(article.title)}, content={type(article.content)}, "
                               f"url={type(article.url)}, source={type(article.source)}, "
                               f"category={type(article.category)}, sentiment={type(article.sentiment)}, "
                               f"mood={type(article.mood)}, emoji={type(article.emoji)}, "
                               f"emoji_unicode={type(article.emoji_unicode)}")
            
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
                    if idx < 0 or idx >= len(self.article_ids):  # Invalid index
                        continue
                    
                    article_id = self.article_ids[idx]
                    cursor.execute('''
                        SELECT title, content, url, source, published_at, category, 
                               sentiment, ai_analysis, sentiment_analysis
                        FROM articles 
                        WHERE id = ?
                    ''', (article_id,))
                    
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
                            'sentiment_analysis': json.loads(row[8]) if row[8] else None,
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
    
    def query_articles_by_sentiment(self, sentiment_type: str, limit: int = 10) -> List[Dict]:
        """Direct SQLite query for articles by sentiment"""
        try:
            conn = sqlite3.connect(f'{self.db_path}/metadata.db')
            cursor = conn.cursor()
            
            # Filter based on sentiment_analysis.sentiment string value
            if sentiment_type.lower() == "positive":
                where_clause = "json_extract(sentiment_analysis, '$.sentiment') = 'positive'"
            elif sentiment_type.lower() == "negative":
                where_clause = "json_extract(sentiment_analysis, '$.sentiment') = 'negative'"
            elif sentiment_type.lower() == "neutral":
                where_clause = "json_extract(sentiment_analysis, '$.sentiment') = 'neutral'"
            else:
                conn.close()
                return []
            
            # Direct SQL query
            query = f'''
                SELECT id, title, content, url, source, published_at, category, 
                       sentiment, ai_analysis, sentiment_analysis, credibility_score,
                       mood, emoji, emoji_unicode, location_name, location_lat, location_lng, is_bangalore_related
                FROM articles 
                WHERE {where_clause}
                ORDER BY published_at DESC
                LIMIT ?
            '''
            
            cursor.execute(query, (limit,))
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                results.append({
                    'id': row[0],
                    'title': row[1],
                    'content': row[2],
                    'url': row[3],
                    'source': row[4],
                    'published_at': row[5],
                    'category': row[6],
                    'sentiment': row[7],
                    'ai_analysis': json.loads(row[8]) if row[8] else None,
                    'sentiment_analysis': json.loads(row[9]) if row[9] else None,
                    'credibility_score': row[10],
                    'mood': row[11],
                    'emoji': row[12],
                    'emoji_unicode': row[13]
                })
            
            conn.close()
            return results
            
        except Exception as e:
            logger.error(f"Error querying articles by sentiment: {e}")
            return []
    
    def query_articles_by_category(self, category: str, limit: int = 10) -> List[Dict]:
        """Direct SQLite query for articles by category"""
        try:
            conn = sqlite3.connect(f'{self.db_path}/metadata.db')
            cursor = conn.cursor()
            
            query = '''
                SELECT id, title, content, url, source, published_at, category, 
                       sentiment, ai_analysis, sentiment_analysis, credibility_score,
                       mood, emoji, emoji_unicode, location_name, location_lat, location_lng, is_bangalore_related
                FROM articles 
                WHERE category = ?
                ORDER BY published_at DESC
                LIMIT ?
            '''
            
            cursor.execute(query, (category, limit))
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                results.append({
                    'id': row[0],
                    'title': row[1],
                    'content': row[2],
                    'url': row[3],
                    'source': row[4],
                    'published_at': row[5],
                    'category': row[6],
                    'sentiment': row[7],
                    'ai_analysis': json.loads(row[8]) if row[8] else None,
                    'sentiment_analysis': json.loads(row[9]) if row[9] else None,
                    'credibility_score': row[10],
                    'mood': row[11],
                    'emoji': row[12],
                    'emoji_unicode': row[13]
                })
            
            conn.close()
            return results
            
        except Exception as e:
            logger.error(f"Error querying articles by category: {e}")
            return []
    
    def get_all_articles(self, limit: int = 10, offset: int = 0) -> List[Dict]:
        """Direct SQLite query for all articles with pagination"""
        try:
            conn = sqlite3.connect(f'{self.db_path}/metadata.db')
            cursor = conn.cursor()
            
            query = '''
                SELECT id, title, content, url, source, published_at, category, 
                       sentiment, ai_analysis, sentiment_analysis, credibility_score,
                       mood, emoji, emoji_unicode
                FROM articles 
                ORDER BY published_at DESC
                LIMIT ? OFFSET ?
            '''
            
            cursor.execute(query, (limit, offset))
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                results.append({
                    'id': row[0],
                    'title': row[1],
                    'content': row[2],
                    'url': row[3],
                    'source': row[4],
                    'published_at': row[5],
                    'category': row[6],
                    'sentiment': row[7],
                    'ai_analysis': json.loads(row[8]) if row[8] else None,
                    'sentiment_analysis': json.loads(row[9]) if row[9] else None,
                    'credibility_score': row[10],
                    'mood': row[11],
                    'emoji': row[12],
                    'emoji_unicode': row[13]
                })
            
            conn.close()
            return results
            
        except Exception as e:
            logger.error(f"Error querying all articles: {e}")
            return []
    
    def query_articles_by_mood(self, mood_type: str, limit: int = 10) -> List[Dict]:
        """Direct SQLite query for articles by mood"""
        try:
            conn = sqlite3.connect(f'{self.db_path}/metadata.db')
            cursor = conn.cursor()
            
            # Direct SQL query for mood
            query = '''
                SELECT id, title, content, url, source, published_at, category, 
                       sentiment, ai_analysis, sentiment_analysis, credibility_score,
                       mood, emoji, emoji_unicode
                FROM articles 
                WHERE mood = ?
                ORDER BY published_at DESC
                LIMIT ?
            '''
            
            cursor.execute(query, (mood_type.lower(), limit))
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                results.append({
                    'id': row[0],
                    'title': row[1],
                    'content': row[2],
                    'url': row[3],
                    'source': row[4],
                    'published_at': row[5],
                    'category': row[6],
                    'sentiment': row[7],
                    'ai_analysis': json.loads(row[8]) if row[8] else None,
                    'sentiment_analysis': json.loads(row[9]) if row[9] else None,
                    'credibility_score': row[10],
                    'mood': row[11],
                    'emoji': row[12],
                    'emoji_unicode': row[13]
                })
            
            conn.close()
            return results
            
        except Exception as e:
            logger.error(f"Error querying articles by mood: {e}")
            return []
    
    def query_articles_by_location(self, location_name: str, limit: int = 10) -> List[Dict]:
        """Direct SQLite query for articles by location name"""
        try:
            conn = sqlite3.connect(f'{self.db_path}/metadata.db')
            cursor = conn.cursor()
            
            query = '''
                SELECT id, title, content, url, source, published_at, category, 
                       sentiment, ai_analysis, sentiment_analysis, credibility_score,
                       mood, emoji, emoji_unicode, location_name, location_lat, location_lng, is_bangalore_related
                FROM articles 
                WHERE location_name = ?
                ORDER BY published_at DESC
                LIMIT ?
            '''
            
            cursor.execute(query, (location_name, limit))
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                results.append({
                    'id': row[0],
                    'title': row[1],
                    'content': row[2],
                    'url': row[3],
                    'source': row[4],
                    'published_at': row[5],
                    'category': row[6],
                    'sentiment': row[7],
                    'ai_analysis': json.loads(row[8]) if row[8] else None,
                    'sentiment_analysis': json.loads(row[9]) if row[9] else None,
                    'credibility_score': row[10],
                    'mood': row[11],
                    'emoji': row[12],
                    'emoji_unicode': row[13],
                    'location_name': row[14],
                    'location_coordinates': {'lat': row[15], 'lng': row[16]} if row[15] and row[16] else None,
                    'is_bangalore_related': bool(row[17]) if row[17] else False
                })
            
            conn.close()
            return results
            
        except Exception as e:
            logger.error(f"Error querying articles by location: {e}")
            return []
    
    def query_articles_by_bangalore(self, limit: int = 10) -> List[Dict]:
        """Direct SQLite query for Bangalore-related articles"""
        try:
            conn = sqlite3.connect(f'{self.db_path}/metadata.db')
            cursor = conn.cursor()
            
            query = '''
                SELECT id, title, content, url, source, published_at, category, 
                       sentiment, ai_analysis, sentiment_analysis, credibility_score,
                       mood, emoji, emoji_unicode, location_name, location_lat, location_lng, is_bangalore_related
                FROM articles 
                WHERE is_bangalore_related = 1
                ORDER BY published_at DESC
                LIMIT ?
            '''
            
            cursor.execute(query, (limit,))
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                results.append({
                    'id': row[0],
                    'title': row[1],
                    'content': row[2],
                    'url': row[3],
                    'source': row[4],
                    'published_at': row[5],
                    'category': row[6],
                    'sentiment': row[7],
                    'ai_analysis': json.loads(row[8]) if row[8] else None,
                    'sentiment_analysis': json.loads(row[9]) if row[9] else None,
                    'credibility_score': row[10],
                    'mood': row[11],
                    'emoji': row[12],
                    'emoji_unicode': row[13],
                    'location_name': row[14],
                    'location_coordinates': {'lat': row[15], 'lng': row[16]} if row[15] and row[16] else None,
                    'is_bangalore_related': bool(row[17]) if row[17] else False
                })
            
            conn.close()
            return results
            
        except Exception as e:
            logger.error(f"Error querying Bangalore articles: {e}")
            return []

class WorkingAutonomousAgent3Service:
    """Working autonomous service for Agent-3"""
    
    def __init__(self):
        # Import config here to avoid circular imports
        try:
            from config import Config
            self.config = {
                'google_api_key': Config.GOOGLE_API_KEY,
                'google_project_id': Config.GCP_PROJECT_ID,
                'google_location': 'us-central1',
                'google_credentials_path': Config.GCP_CREDENTIALS_PATH
            }
        except ImportError:
            # Fallback config if config.py is not available
            self.config = {
                'google_api_key': 'test_key',
                'google_project_id': 'test_project',
                'google_location': 'us-central1',
                'google_credentials_path': None
            }
        
        # Initialize components
        self.ai_service = WorkingAIService(self.config)
        self.validator = WorkingValidator(self.config)
        self.vector_db = WorkingVectorDatabase(self.config)
        self.collector = WorkingDataCollector(self.config)
        
        # Service state
        self.stats = ServiceStats(start_time=datetime.now())
        self.running = False
        self.stop_event = threading.Event()
        
        # Initialize stats database
        self._init_stats_db()
    
    def _init_stats_db(self):
        """Initialize statistics database"""
        try:
            conn = sqlite3.connect('working_agent3_service_stats.db')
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
                    positive_sentiment_articles INTEGER,
                    negative_sentiment_articles INTEGER,
                    neutral_sentiment_articles INTEGER,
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
        
        logger.info("Starting Working Agent-3 Autonomous Service...")
        self.running = True
        self.stats.is_running = True
        self.stop_event.clear()
        
        # Start scheduler in a separate thread
        scheduler_thread = threading.Thread(target=self._run_scheduler)
        scheduler_thread.daemon = True
        scheduler_thread.start()
        
        # Run initial data collection
        await self._run_data_collection_job()
        
        logger.info("Working Agent-3 Service started successfully")
    
    def _run_scheduler(self):
        """Run the scheduler in a separate thread"""
        schedule.every(10).minutes.do(lambda: asyncio.run(self._run_data_collection_job()))
        
        while not self.stop_event.is_set():
            schedule.run_pending()
            time.sleep(1)
    
    async def stop_service(self):
        """Stop the autonomous service"""
        if not self.running:
            logger.warning("Service is not running")
            return
        
        logger.info("Stopping Working Agent-3 Service...")
        self.running = False
        self.stats.is_running = False
        self.stop_event.set()
        
        # Save final stats
        self._save_stats()
        logger.info("Working Agent-3 Service stopped")
    
    async def _run_data_collection_job(self):
        """Main data collection job"""
        start_time = datetime.now()
        run_time = start_time
        
        try:
            logger.info("🚀 Starting data collection job...")
            
            # Collect articles from various sources
            all_articles = []
            logger.info("📡 Step 1/4: Collecting articles from various sources...")
            
            async with self.collector:
                # Google News
                try:
                    articles = await self.collector.fetch_google_news()
                    all_articles.extend(articles)
                    logger.info(f"Collected {len(articles)} articles from Google News")
                except Exception as e:
                    logger.error(f"Error fetching from Google News: {e}")
                
                # RSS Feeds
                try:
                    articles = await self.collector.fetch_rss_feeds()
                    all_articles.extend(articles)
                    logger.info(f"Collected {len(articles)} articles from RSS feeds")
                except Exception as e:
                    logger.error(f"Error fetching from RSS feeds: {e}")
                
                # Reddit
                try:
                    articles = await self.collector.fetch_reddit_posts()
                    all_articles.extend(articles)
                    logger.info(f"Collected {len(articles)} articles from Reddit")
                except Exception as e:
                    logger.error(f"Error fetching from Reddit: {e}")
                
                # AllEvents.in
                try:
                    articles = await self.collector.fetch_allevents_events()
                    all_articles.extend(articles)
                    logger.info(f"Collected {len(articles)} events from AllEvents.in")
                except Exception as e:
                    logger.error(f"Error fetching from AllEvents.in: {e}")
            
            logger.info(f"📊 Step 2/4: Validating and processing {len(all_articles)} articles...")
            # Validate and process articles
            valid_articles = await self._validate_and_process_articles(all_articles)
            
            logger.info(f"💾 Step 3/4: Storing {len(valid_articles)} articles in vector database...")
            # Store articles in vector database
            stored_count = self.vector_db.store_articles(valid_articles)
            
            logger.info(f"📈 Step 4/4: Updating statistics and finalizing...")
            # Count sentiment statistics
            sentiment_stats = self._count_sentiment_statistics(valid_articles)
            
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
                sources=['google_news', 'rss_feeds', 'reddit', 'allevents'],
                sentiment_stats=sentiment_stats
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
            
            logger.info(f"🎉 Data collection completed successfully!")
            logger.info(f"📊 Summary: {len(all_articles)} collected, "
                       f"{len(valid_articles)} processed, {stored_count} stored, "
                       f"{bangalore_count} Bangalore-related, {future_events_count} future events")
            logger.info(f"⏱️ Total duration: {duration:.2f} seconds")
            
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
                sources=['google_news', 'rss_feeds', 'reddit', 'allevents'],
                sentiment_stats=None
            )
    
    async def _validate_and_process_articles(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """Validate and process articles with AI analysis using batch processing"""
        if not articles:
            return []
        
        # Basic validation
        valid_articles = [article for article in articles if self.validator.is_valid_article(article)]
        
        if not valid_articles:
            return []
        
        # Calculate content hashes
        for article in valid_articles:
            article.content_hash = self.validator.calculate_content_hash(article)
        
        # Process with AI using batch analysis (much more efficient!)
        try:
            logger.info(f"Processing {len(valid_articles)} articles with batch AI analysis...")
            
            # Use batch analysis instead of individual calls
            batch_analyses = await self.ai_service.analyze_articles_batch(valid_articles, batch_size=3)
            
            # Apply AI analysis to articles
            processed_articles = []
            for i, (article, ai_analysis) in enumerate(zip(valid_articles, batch_analyses)):
                try:
                    article.ai_analysis = ai_analysis
                    
                    # Update article with AI analysis
                    if ai_analysis:
                        article.category = ai_analysis.get('category', article.category)
                        article.sentiment = ai_analysis.get('sentiment', article.sentiment)
                        article.credibility_score = ai_analysis.get('credibility_score', article.credibility_score)
                        article.sentiment_analysis = ai_analysis.get('sentiment_analysis')
                        
                        # Extract mood and emoji from sentiment analysis
                        if article.sentiment_analysis:
                            article.mood = article.sentiment_analysis.get('mood', 'indifferent')
                            article.emoji = article.sentiment_analysis.get('emoji', '😐')
                            article.emoji_unicode = article.sentiment_analysis.get('emoji_unicode', '\\U0001F610')
                    
                    # Extract location information from sentiment analysis and get coordinates
                    if article.sentiment_analysis and article.sentiment_analysis.get('extracted_location'):
                        location_name = article.sentiment_analysis.get('extracted_location')
                        if location_name and location_name.lower() not in ["none", "null", ""]:
                            article.location_name = location_name
                            article.location_coordinates = self.ai_service._get_location_coordinates(location_name)
                            if article.location_coordinates:
                                logger.info(f"📍 Found location for article '{article.title}': {location_name} at {article.location_coordinates}")
                    
                    processed_articles.append(article)
                    
                except Exception as e:
                    logger.error(f"Error applying AI analysis to article {article.title}: {e}")
                    processed_articles.append(article)
            
            logger.info(f"Successfully processed {len(processed_articles)} articles with batch AI analysis")
            return processed_articles
            
        except Exception as e:
            logger.error(f"Error in batch AI processing: {e}, falling back to individual processing")
            
            # Fallback to individual processing
            logger.info(f"🔄 Falling back to individual processing for {len(valid_articles)} articles...")
            processed_articles = []
            for i, article in enumerate(valid_articles):
                current_article = i + 1
                total_articles = len(valid_articles)
                progress_percent = (current_article / total_articles) * 100
                
                try:
                    logger.info(f"📊 Individual Processing Progress: {current_article}/{total_articles} ({progress_percent:.1f}%) - Processing: '{article.title[:50]}...'")
                    
                    # AI analysis
                    ai_analysis = await self.ai_service.analyze_article_with_gemini(article)
                    article.ai_analysis = ai_analysis
                    
                    # Update article with AI analysis
                    if ai_analysis:
                        article.category = ai_analysis.get('category', article.category)
                        article.sentiment = ai_analysis.get('sentiment', article.sentiment)
                        article.credibility_score = ai_analysis.get('credibility_score', article.credibility_score)
                        article.sentiment_analysis = ai_analysis.get('sentiment_analysis')
                        
                        # Extract mood and emoji from sentiment analysis
                        if article.sentiment_analysis:
                            article.mood = article.sentiment_analysis.get('mood', 'indifferent')
                            article.emoji = article.sentiment_analysis.get('emoji', '😐')
                            article.emoji_unicode = article.sentiment_analysis.get('emoji_unicode', '\\U0001F610')
                    
                    # Extract location information from sentiment analysis and get coordinates
                    if article.sentiment_analysis and article.sentiment_analysis.get('extracted_location'):
                        location_name = article.sentiment_analysis.get('extracted_location')
                        if location_name and location_name.lower() not in ["none", "null", ""]:
                            article.location_name = location_name
                            article.location_coordinates = self.ai_service._get_location_coordinates(location_name)
                            if article.location_coordinates:
                                logger.info(f"📍 Found location for article '{article.title}': {location_name} at {article.location_coordinates}")
                    
                    processed_articles.append(article)
                    
                except Exception as e:
                    logger.error(f"Error processing article {article.title}: {e}")
                    processed_articles.append(article)
            
            return processed_articles
    
    def _count_sentiment_statistics(self, articles: List[NewsArticle]) -> Dict[str, int]:
        """Count sentiment distribution from processed articles"""
        positive_count = 0
        negative_count = 0
        neutral_count = 0
        
        for article in articles:
            if article.sentiment_analysis:
                sentiment = article.sentiment_analysis.get('sentiment', 'neutral')
                if sentiment == 'positive':
                    positive_count += 1
                elif sentiment == 'negative':
                    negative_count += 1
                else:
                    neutral_count += 1
        
        return {
            'positive': positive_count,
            'negative': negative_count,
            'neutral': neutral_count
        }
    
    def _update_run_stats(self, run_time: datetime, duration: float, status: str, 
                         collected: int, processed: int, stored: int, 
                         error: Optional[str], sources: List[str], sentiment_stats: Dict[str, int] = None):
        """Update service statistics"""
        self.stats.total_runs += 1
        self.stats.last_run_time = run_time
        self.stats.last_run_duration = duration
        
        if status == 'success':
            self.stats.successful_runs += 1
            self.stats.total_articles_collected += collected
            self.stats.total_articles_processed += processed
            self.stats.total_articles_stored += stored
            
            # Update sentiment statistics
            if sentiment_stats:
                self.stats.positive_sentiment_articles += sentiment_stats.get('positive', 0)
                self.stats.negative_sentiment_articles += sentiment_stats.get('negative', 0)
                self.stats.neutral_sentiment_articles += sentiment_stats.get('neutral', 0)
        else:
            self.stats.failed_runs += 1
        
        self.stats.last_error = error
        
        # Save to database
        self._save_stats()
    
    def _save_stats(self):
        """Save statistics to database"""
        try:
            conn = sqlite3.connect('working_agent3_service_stats.db')
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO service_stats 
                (total_runs, successful_runs, failed_runs, total_articles_collected,
                 total_articles_processed, total_articles_stored, bangalore_articles,
                 future_events, positive_sentiment_articles, negative_sentiment_articles,
                 neutral_sentiment_articles, last_run_duration, last_error, sources)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.stats.total_runs, self.stats.successful_runs, self.stats.failed_runs,
                self.stats.total_articles_collected, self.stats.total_articles_processed,
                self.stats.total_articles_stored, self.stats.bangalore_articles,
                self.stats.future_events, self.stats.positive_sentiment_articles,
                self.stats.negative_sentiment_articles, self.stats.neutral_sentiment_articles,
                self.stats.last_run_duration, self.stats.last_error, 
                json.dumps(['google_news', 'rss_feeds', 'reddit'])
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
            'positive_sentiment_articles': self.stats.positive_sentiment_articles,
            'negative_sentiment_articles': self.stats.negative_sentiment_articles,
            'neutral_sentiment_articles': self.stats.neutral_sentiment_articles,
            'last_run_time': self.stats.last_run_time.isoformat() if self.stats.last_run_time else None,
            'last_run_duration': self.stats.last_run_duration,
            'last_error': self.stats.last_error,
            'uptime_seconds': (datetime.now() - self.stats.start_time).total_seconds(),
            'vector_db_stats': self.vector_db.get_stats()
        }
    
    def get_recent_articles(self, limit: int = 10) -> List[Dict]:
        """Get recent articles from the vector database"""
        try:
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
    
    def search_by_sentiment(self, sentiment: str, limit: int = 10) -> List[Dict]:
        """Search articles by sentiment (positive, negative, neutral)"""
        try:
            # Get all recent articles first
            all_articles = self.get_recent_articles(limit=100)  # Get more to filter from
            
            # Filter by sentiment
            filtered_articles = []
            for article in all_articles:
                article_sentiment = self._extract_sentiment_from_article(article)
                if article_sentiment.lower() == sentiment.lower():
                    filtered_articles.append(article)
                    if len(filtered_articles) >= limit:
                        break
            
            return filtered_articles
        except Exception as e:
            logger.error(f"Error searching by sentiment: {e}")
            return []
    
    def _extract_sentiment_from_article(self, article: Dict) -> str:
        """Extract sentiment from article data"""
        try:
            # Try to get sentiment from AI analysis first
            if article.get('ai_analysis') and isinstance(article['ai_analysis'], dict):
                sentiment_score = article['ai_analysis'].get('sentiment', 0.5)
                if sentiment_score > 0.6:
                    return 'positive'
                elif sentiment_score < 0.4:
                    return 'negative'
                else:
                    return 'neutral'
            
            # Try to get sentiment from sentiment_analysis
            if article.get('sentiment_analysis') and isinstance(article['sentiment_analysis'], dict):
                sentiment = article['sentiment_analysis'].get('sentiment', 'neutral')
                return sentiment
            
            # Try to get sentiment from direct sentiment field
            if article.get('sentiment'):
                sentiment_score = float(article['sentiment'])
                if sentiment_score > 0.6:
                    return 'positive'
                elif sentiment_score < 0.4:
                    return 'negative'
                else:
                    return 'neutral'
            
            # Fallback to neutral
            return 'neutral'
        except Exception as e:
            logger.error(f"Error extracting sentiment from article: {e}")
            return 'neutral'
    
    def query_articles_by_sentiment(self, sentiment_type: str, limit: int = 10) -> List[Dict]:
        """Direct SQLite query for articles by sentiment"""
        return self.vector_db.query_articles_by_sentiment(sentiment_type, limit)
    
    def query_articles_by_category(self, category: str, limit: int = 10) -> List[Dict]:
        """Direct SQLite query for articles by category"""
        return self.vector_db.query_articles_by_category(category, limit)
    
    def get_all_articles_direct(self, limit: int = 10, offset: int = 0) -> List[Dict]:
        """Direct SQLite query for all articles with pagination"""
        return self.vector_db.get_all_articles(limit, offset)
    
    def query_articles_by_mood(self, mood_type: str, limit: int = 10) -> List[Dict]:
        """Query articles by mood directly from database"""
        return self.vector_db.query_articles_by_mood(mood_type, limit)
    
    def query_articles_by_location(self, location_name: str, limit: int = 10) -> List[Dict]:
        """Query articles by location name"""
        return self.vector_db.query_articles_by_location(location_name, limit)
    
    def query_articles_by_bangalore(self, limit: int = 10) -> List[Dict]:
        """Query Bangalore-related articles"""
        return self.vector_db.query_articles_by_bangalore(limit)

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
        print("Usage: python working_agent3_service.py [start|stop|status|stats|test]")
        return
    
    command = sys.argv[1].lower()
    service = WorkingAutonomousAgent3Service()
    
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
        print("=== Working Agent-3 Service Statistics ===")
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
        print("Testing Working Agent-3 Service...")
        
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