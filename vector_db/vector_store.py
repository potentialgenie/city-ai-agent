"""
GCP-Enabled Vector Store for Bangalore City AI Agent

This module provides a FAISS-based vector database with Google Cloud Storage integration
for storing and retrieving city data with semantic search capabilities.

Features:
- FAISS vector indexing for efficient similarity search
- TF-IDF vectorization for text processing
- GCP Cloud Storage integration for persistent storage
- Duplicate detection using cosine similarity
- Automatic backup and sync with cloud storage
"""

import os
import json
import pickle
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import faiss

# GCP imports
try:
    from google.cloud import storage
    from google.oauth2 import service_account
    GCP_AVAILABLE = True
except ImportError:
    GCP_AVAILABLE = False
    print("Warning: Google Cloud Storage libraries not installed. Install with: pip install google-cloud-storage")

from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CityVectorStore:
    """
    FAISS-based vector store with GCP Cloud Storage integration
    
    This class provides:
    - Vector indexing and similarity search using FAISS
    - Text vectorization using TF-IDF
    - Persistent storage with GCP Cloud Storage
    - Duplicate detection and data management
    """
    
    def __init__(self):
        """Initialize the vector store with GCP integration"""
        self.dimension = 1000  # TF-IDF feature dimension
        self.index = None
        self.vectorizer = None
        self.data_records = []
        self.is_trained = False
        
        # Local storage paths
        self.local_storage_path = Config.VECTOR_DB_PATH
        self.data_storage_path = Config.DATA_STORAGE_PATH
        
        # GCP configuration
        self.use_gcp = Config.USE_GCP_STORAGE
        self.gcp_bucket_name = Config.GCP_BUCKET_NAME
        self.gcp_credentials_path = Config.GCP_CREDENTIALS_PATH
        self.gcp_project_id = Config.GCP_PROJECT_ID
        
        # Initialize GCP client if enabled
        self.gcp_client = None
        self.gcp_bucket = None
        
        if self.use_gcp and GCP_AVAILABLE:
            self._initialize_gcp()
        
        # Create local directories
        os.makedirs(self.local_storage_path, exist_ok=True)
        os.makedirs(self.data_storage_path, exist_ok=True)
        
        # File paths
        self.index_path = os.path.join(self.local_storage_path, "faiss_index.bin")
        self.vectorizer_path = os.path.join(self.local_storage_path, "vectorizer.pkl")
        self.data_path = os.path.join(self.data_storage_path, "data_records.json")
        
        # Load existing data
        self._load_from_storage()
        
        logger.info(f"CityVectorStore initialized with {len(self.data_records)} records")
    
    def _initialize_gcp(self):
        """Initialize Google Cloud Storage client"""
        try:
            if self.gcp_credentials_path and os.path.exists(self.gcp_credentials_path):
                # Use service account credentials
                credentials = service_account.Credentials.from_service_account_file(
                    self.gcp_credentials_path
                )
                self.gcp_client = storage.Client(
                    credentials=credentials,
                    project=self.gcp_project_id
                )
            else:
                # Use default credentials (e.g., from gcloud CLI or environment)
                self.gcp_client = storage.Client(project=self.gcp_project_id)
            
            # Get or create bucket
            try:
                self.gcp_bucket = self.gcp_client.bucket(self.gcp_bucket_name)
                # Test bucket access
                self.gcp_bucket.exists()
                logger.info(f"Connected to GCP bucket: {self.gcp_bucket_name}")
            except Exception as e:
                logger.warning(f"Could not access GCP bucket {self.gcp_bucket_name}: {e}")
                self.use_gcp = False
                
        except Exception as e:
            logger.error(f"Failed to initialize GCP client: {e}")
            self.use_gcp = False
    
    def _load_from_storage(self):
        """Load vector store from local storage and sync with GCP if enabled"""
        try:
            # Try to load from GCP first if enabled
            if self.use_gcp and self.gcp_bucket:
                self._download_from_gcp()
            
            # Load FAISS index
            if os.path.exists(self.index_path):
                self.index = faiss.read_index(self.index_path)
                logger.info(f"Loaded FAISS index with {self.index.ntotal} vectors")
            
            # Load data records
            if os.path.exists(self.data_path):
                with open(self.data_path, 'r', encoding='utf-8') as f:
                    self.data_records = json.load(f)
                logger.info(f"Loaded {len(self.data_records)} data records")
            
            # Load vectorizer
            if os.path.exists(self.vectorizer_path):
                with open(self.vectorizer_path, 'rb') as f:
                    self.vectorizer = pickle.load(f)
                self.is_trained = True
                logger.info("Loaded trained vectorizer")
            
            # Initialize empty structures if nothing loaded
            if self.index is None:
                self.index = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
            
            if self.vectorizer is None:
                self.vectorizer = TfidfVectorizer(
                    max_features=self.dimension,
                    stop_words='english',
                    ngram_range=(1, 2),
                    lowercase=True,
                    strip_accents='unicode'
                )
                
        except Exception as e:
            logger.error(f"Error loading from storage: {e}")
            # Initialize empty structures
            self.index = faiss.IndexFlatIP(self.dimension)
            self.vectorizer = TfidfVectorizer(
                max_features=self.dimension,
                stop_words='english',
                ngram_range=(1, 2),
                lowercase=True,
                strip_accents='unicode'
            )
            self.data_records = []
            self.is_trained = False
    
    def _download_from_gcp(self):
        """Download vector store files from GCP Cloud Storage"""
        if not self.use_gcp or not self.gcp_bucket:
            return
        
        try:
            # Download files if they exist in GCP
            files_to_download = [
                ("faiss_index.bin", self.index_path),
                ("vectorizer.pkl", self.vectorizer_path),
                ("data_records.json", self.data_path)
            ]
            
            for gcp_filename, local_path in files_to_download:
                blob = self.gcp_bucket.blob(f"vector_db/{gcp_filename}")
                if blob.exists():
                    blob.download_to_filename(local_path)
                    logger.info(f"Downloaded {gcp_filename} from GCP")
                    
        except Exception as e:
            logger.warning(f"Failed to download from GCP: {e}")
    
    def _upload_to_gcp(self):
        """Upload vector store files to GCP Cloud Storage"""
        if not self.use_gcp or not self.gcp_bucket:
            return
        
        try:
            # Upload files that exist locally
            files_to_upload = [
                (self.index_path, "faiss_index.bin"),
                (self.vectorizer_path, "vectorizer.pkl"),
                (self.data_path, "data_records.json")
            ]
            
            for local_path, gcp_filename in files_to_upload:
                if os.path.exists(local_path):
                    blob = self.gcp_bucket.blob(f"vector_db/{gcp_filename}")
                    blob.upload_from_filename(local_path)
                    logger.info(f"Uploaded {gcp_filename} to GCP")
                    
        except Exception as e:
            logger.error(f"Failed to upload to GCP: {e}")
    
    def _save_to_storage(self):
        """Save vector store to local storage and sync with GCP"""
        try:
            # Save FAISS index
            if self.index and self.index.ntotal > 0:
                faiss.write_index(self.index, self.index_path)
            
            # Save vectorizer
            if self.vectorizer and self.is_trained:
                with open(self.vectorizer_path, 'wb') as f:
                    pickle.dump(self.vectorizer, f)
            
            # Save data records
            with open(self.data_path, 'w', encoding='utf-8') as f:
                json.dump(self.data_records, f, indent=2, ensure_ascii=False)
            
            # Upload to GCP if enabled
            if self.use_gcp:
                self._upload_to_gcp()
                
            logger.info("Vector store saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving to storage: {e}")
    
    def add_data(self, data: Dict[str, Any]) -> bool:
        """
        Add new data to the vector store
        
        Args:
            data: Dictionary containing data to add with keys:
                - id: unique identifier
                - content: text content to vectorize
                - category: data category
                - location: location information
                - timestamp: when data was created
                - other metadata fields
        
        Returns:
            bool: True if data was added successfully
        """
        try:
            content = data.get('content', '')
            if not content or len(content.strip()) < 10:
                logger.warning("Content too short, skipping")
                return False
            
            # Check for duplicates
            if self._is_duplicate(content):
                logger.info(f"Duplicate content detected, skipping: {data.get('id', 'unknown')}")
                return False
            
            # Train vectorizer if not trained yet
            if not self.is_trained:
                self._train_vectorizer([content])
            
            # Vectorize the content
            vector = self._vectorize_text(content)
            if vector is None:
                return False
            
            # Add to FAISS index
            self.index.add(vector)
            
            # Add to data records
            data_record = {
                'id': data.get('id', f"record_{len(self.data_records)}"),
                'content': content,
                'category': data.get('category', 'general'),
                'location': data.get('location', 'Bangalore'),
                'timestamp': data.get('timestamp', datetime.now().isoformat()),
                'credibility_score': data.get('credibility_score', 0.0),
                'original_data': data.get('original_data', {}),
                'fact_checked': data.get('fact_checked', False),
                'vector_index': self.index.ntotal - 1  # Index of this vector in FAISS
            }
            
            self.data_records.append(data_record)
            
            # Save to storage
            self._save_to_storage()
            
            logger.info(f"Added data record: {data_record['id']}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding data: {e}")
            return False
    
    def _train_vectorizer(self, texts: List[str]):
        """Train the TF-IDF vectorizer with initial texts"""
        try:
            # Add some default texts if the list is too small
            if len(texts) < 5:
                default_texts = [
                    "Bangalore weather is pleasant today",
                    "Traffic is heavy on Outer Ring Road",
                    "Metro services are running normally",
                    "Koramangala area has good restaurants",
                    "Electronic City has many IT companies"
                ]
                texts.extend(default_texts)
            
            self.vectorizer.fit(texts)
            self.is_trained = True
            logger.info("Vectorizer trained successfully")
            
        except Exception as e:
            logger.error(f"Error training vectorizer: {e}")
    
    def _vectorize_text(self, text: str) -> Optional[np.ndarray]:
        """Convert text to vector using TF-IDF"""
        try:
            if not self.is_trained:
                logger.warning("Vectorizer not trained")
                return None
            
            vector = self.vectorizer.transform([text]).toarray()
            
            # Normalize for cosine similarity (FAISS IndexFlatIP expects normalized vectors)
            norm = np.linalg.norm(vector)
            if norm > 0:
                vector = vector / norm
            
            return vector.astype('float32')
            
        except Exception as e:
            logger.error(f"Error vectorizing text: {e}")
            return None
    
    def _is_duplicate(self, content: str, threshold: float = None) -> bool:
        """Check if content is a duplicate using cosine similarity"""
        if threshold is None:
            threshold = Config.DUPLICATE_THRESHOLD
        
        try:
            if self.index.ntotal == 0 or not self.is_trained:
                return False
            
            # Vectorize the content
            vector = self._vectorize_text(content)
            if vector is None:
                return False
            
            # Search for similar vectors
            k = min(5, self.index.ntotal)  # Search top 5 or all available
            distances, indices = self.index.search(vector, k)
            
            # Check if any similarity is above threshold
            for distance in distances[0]:
                if distance >= threshold:  # IndexFlatIP returns inner product (cosine similarity for normalized vectors)
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking duplicates: {e}")
            return False
    
    def search_similar(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar content using semantic similarity
        
        Args:
            query: Search query text
            k: Number of results to return
        
        Returns:
            List of similar data records with similarity scores
        """
        try:
            if self.index.ntotal == 0 or not self.is_trained:
                return []
            
            # Vectorize the query
            query_vector = self._vectorize_text(query)
            if query_vector is None:
                return []
            
            # Search in FAISS index
            k = min(k, self.index.ntotal)
            distances, indices = self.index.search(query_vector, k)
            
            # Format results
            results = []
            for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
                if idx < len(self.data_records):
                    record = self.data_records[idx].copy()
                    record['similarity_score'] = float(distance)
                    record['rank'] = i + 1
                    results.append(record)
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching similar content: {e}")
            return []
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store"""
        return {
            'total_records': len(self.data_records),
            'index_size': self.index.ntotal if self.index else 0,
            'dimension': self.dimension,
            'is_trained': self.is_trained,
            'storage_path': self.local_storage_path,
            'data_path': self.data_storage_path,
            'gcp_enabled': self.use_gcp,
            'gcp_bucket': self.gcp_bucket_name if self.use_gcp else None,
            'last_updated': datetime.now().isoformat()
        }
    
    def clear_all_data(self) -> bool:
        """Clear all data from the vector store (use with caution)"""
        try:
            # Clear in-memory structures
            self.index = faiss.IndexFlatIP(self.dimension)
            self.data_records = []
            self.is_trained = False
            self.vectorizer = TfidfVectorizer(
                max_features=self.dimension,
                stop_words='english',
                ngram_range=(1, 2),
                lowercase=True,
                strip_accents='unicode'
            )
            
            # Remove local files
            for file_path in [self.index_path, self.vectorizer_path, self.data_path]:
                if os.path.exists(file_path):
                    os.remove(file_path)
            
            # Remove from GCP if enabled
            if self.use_gcp and self.gcp_bucket:
                for filename in ["faiss_index.bin", "vectorizer.pkl", "data_records.json"]:
                    blob = self.gcp_bucket.blob(f"vector_db/{filename}")
                    if blob.exists():
                        blob.delete()
            
            logger.info("All vector store data cleared")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing data: {e}")
            return False
    
    def backup_to_gcp(self) -> bool:
        """Manually trigger backup to GCP"""
        if not self.use_gcp:
            logger.warning("GCP storage not enabled")
            return False
        
        try:
            self._upload_to_gcp()
            logger.info("Manual backup to GCP completed")
            return True
        except Exception as e:
            logger.error(f"Manual backup failed: {e}")
            return False
    
    def restore_from_gcp(self) -> bool:
        """Manually restore from GCP"""
        if not self.use_gcp:
            logger.warning("GCP storage not enabled")
            return False
        
        try:
            self._download_from_gcp()
            self._load_from_storage()
            logger.info("Manual restore from GCP completed")
            return True
        except Exception as e:
            logger.error(f"Manual restore failed: {e}")
            return False 