import asyncio
import aiohttp
import json
import hashlib
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Set, Optional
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
from concurrent.futures import ThreadPoolExecutor
import schedule
import threading
import google.generativeai as genai
from google.cloud import aiplatform
from google.oauth2 import service_account
import vertexai
from vertexai.generative_models import GenerativeModel, Part, FinishReason
from vertexai.language_models import TextEmbeddingModel
import requests
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('news_agent.log'),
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

class GoogleAIService:
    """Google AI services integration for LLM and embeddings"""
    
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
            if self.gemini_api_key:
                genai.configure(api_key=self.gemini_api_key)
                self.gemini_model = genai.GenerativeModel('gemini-2.0-flash-exp')
                logger.info("Gemini API initialized successfully")
            
            # Initialize Vertex AI (if credentials provided)
            if self.credentials_path and self.project_id:
                credentials = service_account.Credentials.from_service_account_file(
                    self.credentials_path
                )
                vertexai.init(
                    project=self.project_id,
                    location=self.location,
                    credentials=credentials
                )
                
                # Initialize models
                self.vertex_gemini = GenerativeModel("gemini-2.0-flash-exp")
                self.embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
                logger.info("Vertex AI initialized successfully")
                
        except Exception as e:
            logger.error(f"Error initializing Google AI services: {e}")
    
    async def analyze_article_with_gemini(self, article: NewsArticle) -> Dict:
        """Analyze article using Gemini Pro"""
        try:
            prompt = f"""
            Analyze this news article comprehensively:
            
            Title: {article.title}
            Content: {article.content[:2000]}...
            Source: {article.source}
            
            Please provide a JSON response with:
            1. sentiment: float (-1 to 1, where -1 is very negative, 1 is very positive)
            2. credibility_assessment: float (0 to 1, where 1 is highly credible)
            3. bias_score: float (-1 to 1, where -1 is left-leaning, 1 is right-leaning, 0 is neutral)
            4. fact_check_score: float (0 to 1, where 1 means highly factual)
            5. category: string (politics, technology, health, business, sports, entertainment, other)
            6. key_topics: array of strings (main topics/entities mentioned)
            7. urgency_level: integer (1-5, where 5 is breaking news)
            8. quality_indicators: object with sub-scores for writing_quality, source_citations, factual_accuracy
            9. potential_issues: array of strings (bias, misinformation, clickbait, etc.)
            10. summary: string (2-3 sentence summary)
            
            Respond only with valid JSON.
            """
            
            if hasattr(self, 'gemini_model'):
                response = await asyncio.to_thread(
                    self.gemini_model.generate_content, prompt
                )
                
                try:
                    # Parse JSON response
                    analysis = json.loads(response.text)
                    return analysis
                except json.JSONDecodeError:
                    # Fallback parsing if JSON is malformed
                    return self._extract_analysis_from_text(response.text)
                    
        except Exception as e:
            logger.error(f"Error in Gemini analysis: {e}")
            return self._get_fallback_analysis()
    
    async def batch_analyze_articles(self, articles: List[NewsArticle]) -> List[Dict]:
        """Batch analyze multiple articles efficiently"""
        try:
            # Create batch prompt for efficiency
            batch_prompt = """
            Analyze these news articles and return a JSON array with analysis for each:
            
            """
            
            for i, article in enumerate(articles[:5]):  # Limit batch size
                batch_prompt += f"""
                Article {i+1}:
                Title: {article.title}
                Content: {article.content[:1000]}...
                Source: {article.source}
                
                """
            
            batch_prompt += """
            For each article, provide the same analysis format as requested earlier.
            Return as JSON array: [{"article_1_analysis": {...}}, {"article_2_analysis": {...}}, ...]
            """
            
            if hasattr(self, 'gemini_model'):
                response = await asyncio.to_thread(
                    self.gemini_model.generate_content, batch_prompt
                )
                
                try:
                    analyses = json.loads(response.text)
                    return analyses if isinstance(analyses, list) else [analyses]
                except json.JSONDecodeError:
                    return [self._get_fallback_analysis() for _ in articles]
                    
        except Exception as e:
            logger.error(f"Error in batch analysis: {e}")
            return [self._get_fallback_analysis() for _ in articles]
    
    def get_embeddings_vertex(self, texts: List[str]) -> np.ndarray:
        """Get embeddings using Vertex AI text-embedding-004"""
        try:
            if hasattr(self, 'embedding_model'):
                embeddings = []
                
                # Process in batches to respect API limits
                batch_size = 5
                for i in range(0, len(texts), batch_size):
                    batch = texts[i:i + batch_size]
                    batch_embeddings = self.embedding_model.get_embeddings(batch)
                    embeddings.extend([emb.values for emb in batch_embeddings])
                    time.sleep(1)  # Rate limiting
                
                return np.array(embeddings)
                
        except Exception as e:
            logger.error(f"Error getting Vertex AI embeddings: {e}")
            # Fallback to sentence transformers
            return None
    
    async def fact_check_with_search(self, article: NewsArticle) -> float:
        """Fact-check article using Google Search and Gemini"""
        try:
            # Use Google Custom Search API for fact verification
            search_api_key = self.config.get('google_search_api_key')
            search_engine_id = self.config.get('google_search_engine_id')
            
            if not search_api_key or not search_engine_id:
                return 0.5  # Neutral score if search not available
            
            # Extract key claims from article
            claims_prompt = f"""
            Extract 3-5 key factual claims from this article that can be verified:
            Title: {article.title}
            Content: {article.content[:1500]}
            
            Return as JSON array of strings: ["claim1", "claim2", "claim3"]
            """
            
            if hasattr(self, 'gemini_model'):
                claims_response = await asyncio.to_thread(
                    self.gemini_model.generate_content, claims_prompt
                )
                
                try:
                    claims = json.loads(claims_response.text)
                except:
                    claims = [article.title]  # Fallback
                
                # Search for each claim
                verification_results = []
                for claim in claims[:3]:  # Limit to 3 claims
                    search_url = f"https://www.googleapis.com/customsearch/v1"
                    params = {
                        'key': search_api_key,
                        'cx': search_engine_id,
                        'q': claim,
                        'num': 3
                    }
                    
                    async with aiohttp.ClientSession() as session:
                        async with session.get(search_url, params=params) as response:
                            if response.status == 200:
                                search_data = await response.json()
                                verification_results.append(search_data)
                    
                    await asyncio.sleep(1)  # Rate limit
                
                # Analyze verification results with Gemini
                verification_prompt = f"""
                Based on these search results, rate the factual accuracy of the original article from 0.0 to 1.0:
                
                Original Article Title: {article.title}
                Claims to verify: {claims}
                Search Results: {json.dumps(verification_results, indent=2)[:3000]}
                
                Consider:
                - Do reputable sources support the claims?
                - Are there contradictions?
                - Is the information current and accurate?
                
                Return only a number between 0.0 and 1.0
                """
                
                fact_response = await asyncio.to_thread(
                    self.gemini_model.generate_content, verification_prompt
                )
                
                try:
                    fact_score = float(re.search(r'(\d+\.?\d*)', fact_response.text).group(1))
                    return min(max(fact_score, 0.0), 1.0)
                except:
                    return 0.6  # Default moderate score
                    
        except Exception as e:
            logger.error(f"Error in fact checking: {e}")
            return 0.5
    
    def _extract_analysis_from_text(self, text: str) -> Dict:
        """Extract analysis from non-JSON text response"""
        try:
            # Basic pattern matching for key metrics
            sentiment_match = re.search(r'sentiment.*?(-?\d+\.?\d*)', text, re.IGNORECASE)
            credibility_match = re.search(r'credibility.*?(\d+\.?\d*)', text, re.IGNORECASE)
            
            return {
                'sentiment': float(sentiment_match.group(1)) if sentiment_match else 0.0,
                'credibility_assessment': float(credibility_match.group(1)) if credibility_match else 0.5,
                'bias_score': 0.0,
                'fact_check_score': 0.5,
                'category': 'other',
                'key_topics': [],
                'urgency_level': 3,
                'quality_indicators': {'writing_quality': 0.5, 'source_citations': 0.5, 'factual_accuracy': 0.5},
                'potential_issues': [],
                'summary': text[:200] + '...'
            }
        except:
            return self._get_fallback_analysis()
    
    def _get_fallback_analysis(self) -> Dict:
        """Fallback analysis when AI fails"""
        return {
            'sentiment': 0.0,
            'credibility_assessment': 0.5,
            'bias_score': 0.0,
            'fact_check_score': 0.5,
            'category': 'other',
            'key_topics': [],
            'urgency_level': 3,
            'quality_indicators': {'writing_quality': 0.5, 'source_citations': 0.5, 'factual_accuracy': 0.5},
            'potential_issues': [],
            'summary': 'Analysis unavailable'
        }

class NewsDataCollector:
    """Enhanced news collector with Google Search integration"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.session = None
        self.google_ai = GoogleAIService(config)
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            headers={'User-Agent': 'GoogleNewsAgent/1.0'}
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def fetch_google_news(self) -> List[NewsArticle]:
        """Fetch news using Google News API"""
        articles = []
        
        try:
            # Google News RSS feed (free)
            google_news_urls = [
                'https://news.google.com/rss?topic=w&hl=en&gl=US&ceid=US:en',  # World
                'https://news.google.com/rss?topic=n&hl=en&gl=US&ceid=US:en',  # Nation
                'https://news.google.com/rss?topic=b&hl=en&gl=US&ceid=US:en',  # Business
                'https://news.google.com/rss?topic=t&hl=en&gl=US&ceid=US:en',  # Technology
                'https://news.google.com/rss?topic=s&hl=en&gl=US&ceid=US:en',  # Sports
            ]
            
            import feedparser
            
            for feed_url in google_news_urls:
                try:
                    async with self.session.get(feed_url) as response:
                        if response.status == 200:
                            content = await response.text()
                            feed = feedparser.parse(content)
                            
                            for entry in feed.entries[:10]:  # Limit per category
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
                                
                    await asyncio.sleep(2)  # Rate limiting
                    
                except Exception as e:
                    logger.error(f"Error fetching Google News feed {feed_url}: {e}")
                    
        except Exception as e:
            logger.error(f"Error fetching Google News: {e}")
            
        return articles
    
    async def fetch_newsapi_articles(self) -> List[NewsArticle]:
        """Fetch from NewsAPI with enhanced error handling"""
        articles = []
        api_key = self.config.get('newsapi_key')
        if not api_key:
            logger.warning("NewsAPI key not provided")
            return articles
        
        try:
            endpoints = [
                f"https://newsapi.org/v2/top-headlines?country=us&pageSize=50&apiKey={api_key}",
                f"https://newsapi.org/v2/everything?q=breaking&sortBy=publishedAt&pageSize=50&from={datetime.now().strftime('%Y-%m-%d')}&apiKey={api_key}",
                f"https://newsapi.org/v2/everything?domains=reuters.com,bbc.com,cnn.com,apnews.com&sortBy=publishedAt&pageSize=50&apiKey={api_key}"
            ]
            
            for endpoint in endpoints:
                async with self.session.get(endpoint) as response:
                    if response.status == 200:
                        data = await response.json()
                        for article in data.get('articles', []):
                            if article.get('title') and article.get('content'):
                                articles.append(NewsArticle(
                                    title=article['title'],
                                    content=article['content'] or article.get('description', ''),
                                    url=article['url'],
                                    source=f"newsapi_{article['source']['name']}",
                                    published_at=datetime.fromisoformat(article['publishedAt'].replace('Z', '+00:00')),
                                    author=article.get('author')
                                ))
                    await asyncio.sleep(1)
                    
        except Exception as e:
            logger.error(f"Error fetching NewsAPI: {e}")
        
        return articles
    
    async def fetch_rss_feeds(self) -> List[NewsArticle]:
        """Enhanced RSS feed fetching"""
        import feedparser
        articles = []
        
        rss_feeds = [
            'http://feeds.bbci.co.uk/news/rss.xml',
            'http://rss.cnn.com/rss/edition.rss',
            'https://feeds.reuters.com/reuters/topNews',
            'https://feeds.npr.org/1001/rss.xml',
            'https://rss.ap.org/article/apf-topnews',
            'https://feeds.washingtonpost.com/rss/world',
            'https://www.nytimes.com/services/xml/rss/nyt/World.xml'
        ]
        
        for feed_url in rss_feeds:
            try:
                async with self.session.get(feed_url) as response:
                    if response.status == 200:
                        content = await response.text()
                        feed = feedparser.parse(content)
                        
                        for entry in feed.entries[:15]:  # More articles per feed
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
        """Enhanced Reddit fetching with more subreddits"""
        articles = []
        
        try:
            subreddits = [
                'worldnews', 'news', 'politics', 'technology', 'science',
                'economics', 'geopolitics', 'UpliftingNews', 'business'
            ]
            
            for subreddit in subreddits:
                url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit=20"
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
                                
                await asyncio.sleep(1.5)
                
        except Exception as e:
            logger.error(f"Error fetching Reddit posts: {e}")
            
        return articles

class GoogleEnhancedValidator:
    """Enhanced validator using Google AI services"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.google_ai = GoogleAIService(config)
        self.last_llm_request = 0
        self.llm_interval = 300  # 5 minutes
        
    def calculate_content_hash(self, article: NewsArticle) -> str:
        """Enhanced content hashing"""
        content = f"{article.title}{article.content}".lower()
        content = re.sub(r'[^\w\s]', '', content)
        content = re.sub(r'\s+', ' ', content).strip()
        return hashlib.sha256(content.encode()).hexdigest()
    
    def is_valid_article(self, article: NewsArticle) -> bool:
        """Enhanced validation with AI insights"""
        if not article.title or len(article.title) < 10:
            return False
        if not article.content or len(article.content) < 50:
            return False
        if not article.url or not self._is_valid_url(article.url):
            return False
        if article.published_at > datetime.now() + timedelta(hours=1):
            return False
        
        # Additional AI-based validation
        spam_indicators = ['click here', 'amazing trick', 'doctors hate', 'you won\'t believe']
        if any(indicator in article.title.lower() for indicator in spam_indicators):
            return False
            
        return True
    
    def _is_valid_url(self, url: str) -> bool:
        """Enhanced URL validation"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc]) and result.scheme in ['http', 'https']
        except:
            return False
    
    async def validate_with_google_ai(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """Use Google AI for comprehensive validation"""
        current_time = time.time()
        
        if current_time - self.last_llm_request < self.llm_interval:
            logger.info("Skipping Google AI validation due to rate limit")
            return articles
        
        try:
            # Batch analyze articles with Gemini
            batch_size = 5
            validated_articles = []
            
            for i in range(0, len(articles), batch_size):
                batch = articles[i:i + batch_size]
                
                # Analyze batch with Google AI
                analyses = await self.google_ai.batch_analyze_articles(batch)
                
                for article, analysis in zip(batch, analyses):
                    if analysis:
                        article.ai_analysis = analysis
                        article.sentiment = analysis.get('sentiment', 0.0)
                        article.credibility_score = analysis.get('credibility_assessment', 0.5)
                        article.category = analysis.get('category', 'other')
                        
                        # Fact check high-priority articles
                        if analysis.get('urgency_level', 3) >= 4:
                            article.fact_check_score = await self.google_ai.fact_check_with_search(article)
                        
                    validated_articles.append(article)
                
                await asyncio.sleep(2)  # Rate limiting between batches
            
            self.last_llm_request = current_time
            logger.info(f"Google AI validated {len(validated_articles)} articles")
            
            return validated_articles
            
        except Exception as e:
            logger.error(f"Google AI validation error: {e}")
            return articles

class GoogleEnhancedVectorDatabase:
    """Enhanced vector database using Google embeddings"""
    
    def __init__(self, config: Dict, db_path: str = "google_news_vector_db"):
        self.config = config
        self.db_path = Path(db_path)
        self.db_path.mkdir(exist_ok=True)
        
        # Initialize Google AI service
        self.google_ai = GoogleAIService(config)
        
        # Fallback sentence transformer
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize FAISS index (Google embeddings are 768-dimensional)
        self.dimension = 768  # text-embedding-004 dimension
        self.index = faiss.IndexFlatIP(self.dimension)
        
        # SQLite for metadata
        self.metadata_db = sqlite3.connect(self.db_path / "metadata.db", check_same_thread=False)
        self._init_metadata_db()
        
        self._load_index()
    
    def _init_metadata_db(self):
        """Enhanced metadata database schema"""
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
                urgency_level INTEGER DEFAULT 3,
                bias_score REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                embedding_type TEXT DEFAULT 'google'
            )
        ''')
        
        # Enhanced indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_content_hash ON articles(content_hash)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_published_at ON articles(published_at)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_source ON articles(source)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON articles(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_credibility ON articles(credibility_score)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_urgency ON articles(urgency_level)')
        
        self.metadata_db.commit()
    
    def _load_index(self):
        """Load existing FAISS index"""
        index_path = self.db_path / "google_faiss_index.bin"
        if index_path.exists():
            try:
                self.index = faiss.read_index(str(index_path))
                logger.info(f"Loaded existing Google index with {self.index.ntotal} vectors")
            except Exception as e:
                logger.error(f"Error loading index: {e}")
    
    def _save_index(self):
        """Save FAISS index to disk"""
        try:
            faiss.write_index(self.index, str(self.db_path / "google_faiss_index.bin"))
        except Exception as e:
            logger.error(f"Error saving index: {e}")
    
    def generate_embeddings(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """Generate embeddings using Google's text-embedding-004"""
        texts = [f"{article.title} {article.content}" for article in articles]
        
        try:
            # Try Google Vertex AI embeddings first
            google_embeddings = self.google_ai.get_embeddings_vertex(texts)
            
            if google_embeddings is not None and len(google_embeddings) == len(articles):
                for article, embedding in zip(articles, google_embeddings):
                    article.embedding = embedding.tolist()
                logger.info("Used Google Vertex AI embeddings")
                return articles
        except Exception as e:
            logger.error(f"Error with Google embeddings: {e}")
        
        # Fallback to sentence transformers
        try:
            fallback_embeddings = self.encoder.encode(texts, convert_to_numpy=True)
            # Pad to 768 dimensions to match Google embedding size
            if fallback_embeddings.shape[1] < 768:
                padding = np.zeros((fallback_embeddings.shape[0], 768 - fallback_embeddings.shape[1]))
                fallback_embeddings = np.concatenate([fallback_embeddings, padding], axis=1)
            
            for article, embedding in zip(articles, fallback_embeddings):
                article.embedding = embedding.tolist()
            logger.info("Used fallback sentence transformer embeddings")
        except Exception as e:
            logger.error(f"Error with fallback embeddings: {e}")
        
        return articles
    
    def store_articles(self, articles: List[NewsArticle]) -> int:
        """Enhanced article storage with Google AI features"""
        if not articles:
            return 0
        
        # Generate embeddings
        articles = self.generate_embeddings(articles)
        
        # Find and remove duplicates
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
                     fact_check_score, ai_analysis, urgency_level, bias_score, embedding_type)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    article.title, article.content, article.url, article.source,
                    article.published_at, article.author, article.category,
                    article.sentiment, article.content_hash, article.social_mentions,
                    article.credibility_score, article.fact_check_score, ai_analysis_json,
                    article.ai_analysis.get('urgency_level', 3) if article.ai_analysis else 3,
                    article.ai_analysis.get('bias_score', 0.0) if article.ai_analysis else 0.0,
                    'google'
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
        
        logger.info(f"Stored {stored_count} articles in Google Enhanced Vector Database")
        
        return stored_count
    
    def find_duplicates(self, articles: List[NewsArticle]) -> Set[str]:
        """Find duplicate articles using content hashing"""
        existing_hashes = set()
        cursor = self.metadata_db.cursor()
        
        for article in articles:
            cursor.execute('SELECT content_hash FROM articles WHERE content_hash = ?', (article.content_hash,))
            if cursor.fetchone():
                existing_hashes.add(article.content_hash)
        
        return existing_hashes
    
    def search_similar(self, query: str, k: int = 10) -> List[Dict]:
        """Search for similar articles using Google embeddings"""
        try:
            # Generate query embedding
            query_embedding = self.google_ai.get_embeddings_vertex([query])
            if query_embedding is None:
                # Fallback to sentence transformer
                query_embedding = self.encoder.encode([query], convert_to_numpy=True)
                if query_embedding.shape[1] < 768:
                    padding = np.zeros((1, 768 - query_embedding.shape[1]))
                    query_embedding = np.concatenate([query_embedding, padding], axis=1)
            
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

# Create a simplified interface for Agent-3 to replace Agent-2
class Agent3DataProcessor:
    """Simplified Agent-3 interface to replace Agent-2"""
    
    def __init__(self):
        # Initialize with default config
        self.config = {
            'google_api_key': Config.GOOGLE_API_KEY,
            'newsapi_key': Config.NEWS_API_KEY,
            'google_project_id': Config.GCP_PROJECT_ID,
            'google_location': 'us-central1',
            'google_credentials_path': Config.GCP_CREDENTIALS_PATH
        }
        
        # Initialize components
        self.validator = GoogleEnhancedValidator(self.config)
        self.vector_db = GoogleEnhancedVectorDatabase(self.config)
        self.google_ai = GoogleAIService(self.config)
        
        print("🚀 Agent-3 (Google Enhanced) initialized successfully")
    
    def process_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process data using Agent-3 (replaces Agent-2's process_data)
        """
        try:
            print(f"🔄 Agent-3 processing data: {raw_data.get('id', 'unknown')}")
            
            # Convert raw data to NewsArticle format
            article = self._convert_to_news_article(raw_data)
            
            # Validate article
            if not self.validator.is_valid_article(article):
                return {
                    "status": "rejected",
                    "reason": "invalid_article",
                    "data_id": raw_data.get('id', 'unknown'),
                    "agent": "Agent-3 (Google Enhanced)",
                    "timestamp": datetime.now().isoformat()
                }
            
            # Check for duplicates
            if article.content_hash in self.vector_db.find_duplicates([article]):
                return {
                    "status": "skipped",
                    "reason": "duplicate_detected",
                    "data_id": raw_data.get('id', 'unknown'),
                    "agent": "Agent-3 (Google Enhanced)",
                    "timestamp": datetime.now().isoformat()
                }
            
            # Store in vector database
            stored_count = self.vector_db.store_articles([article])
            
            if stored_count > 0:
                print(f"✅ Agent-3 successfully processed and stored data")
                return {
                    "status": "processed_and_stored",
                    "location": article.category or "general",
                    "summary": article.title,
                    "credibility_score": article.credibility_score,
                    "data_id": raw_data.get('id', 'unknown'),
                    "agent": "Agent-3 (Google Enhanced)",
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "failed",
                    "reason": "storage_failed",
                    "data_id": raw_data.get('id', 'unknown'),
                    "agent": "Agent-3 (Google Enhanced)",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            print(f"❌ Agent-3 error processing data: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "raw_data": raw_data,
                "agent": "Agent-3 (Google Enhanced)",
                "timestamp": datetime.now().isoformat()
            }
    
    def _convert_to_news_article(self, raw_data: Dict[str, Any]) -> NewsArticle:
        """Convert raw data to NewsArticle format"""
        # Extract content
        content = raw_data.get('text', raw_data.get('content', str(raw_data)))
        
        # Extract location
        location = raw_data.get('location', 'Bangalore')
        
        # Create NewsArticle
        article = NewsArticle(
            title=f"Data from {raw_data.get('source', 'unknown')}",
            content=content,
            url=raw_data.get('url', f"data://{raw_data.get('id', 'unknown')}"),
            source=raw_data.get('source', 'unknown'),
            published_at=datetime.fromisoformat(raw_data.get('timestamp', datetime.now().isoformat())),
            author=raw_data.get('author'),
            category=raw_data.get('category', 'general')
        )
        
        # Calculate content hash
        article.content_hash = self.validator.calculate_content_hash(article)
        
        return article
    
    def vectorize_and_summarize_by_location(self, input_text: str, top_k: int = 10, similarity_threshold: float = 0.5) -> Dict[str, Any]:
        """Search and summarize by location (compatible with Agent-2 interface)"""
        try:
            # Search for similar articles
            similar_articles = self.vector_db.search_similar(input_text, k=top_k)
            
            # Filter by similarity threshold
            filtered_articles = [article for article in similar_articles if article.get('similarity_score', 0) >= similarity_threshold]
            
            # Group by category (as location)
            location_groups = {}
            for article in filtered_articles:
                category = article.get('category', 'general')
                if category not in location_groups:
                    location_groups[category] = []
                location_groups[category].append(article)
            
            # Generate summaries for each location/category
            location_summaries = {}
            for category, articles in location_groups.items():
                if articles:
                    # Create simple summary
                    titles = [article['title'] for article in articles[:3]]
                    summary = f"Found {len(articles)} articles about {category}: {', '.join(titles[:2])}..."
                    location_summaries[category] = summary
            
            return {
                "status": "success",
                "input_query": input_text,
                "total_similar_docs": len(filtered_articles),
                "locations_found": list(location_groups.keys()),
                "location_summaries": location_summaries,
                "agent": "Agent-3 (Google Enhanced)",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "status": "error",
                "input_query": input_text,
                "total_similar_docs": 0,
                "locations_found": [],
                "location_summaries": {},
                "agent": "Agent-3 (Google Enhanced)",
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processing statistics"""
        vector_stats = self.vector_db.get_stats()
        
        return {
            "vector_db_stats": vector_stats,
            "agent": "Agent-3 (Google Enhanced)",
            "timestamp": datetime.now().isoformat()
        }

# Create global instance to replace Agent-2
data_processing_agent = Agent3DataProcessor()