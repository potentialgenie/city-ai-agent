import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    # Note: Using Gemini 2.0 Flash via endpoint: https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "your_api_key_here")
    
    # Real API Keys (get from respective services)
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "your_openweather_api_key_here")  # openweathermap.org
    GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "your_google_maps_api_key_here")  # Google Cloud Console
    NEWS_API_KEY = os.getenv("NEWS_API_KEY", "your_news_api_key_here")  # newsapi.org
    X_API_KEY = os.getenv("X_API_KEY", "mock_x_key")  # Keep as mock for now
    
    # Real API Endpoints
    OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5"
    GOOGLE_MAPS_BASE_URL = "https://maps.googleapis.com/maps/api"
    NEWS_API_BASE_URL = "https://newsapi.org/v2"
    
    # Vector Database Configuration
    VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "./data/vector_db")
    DATA_STORAGE_PATH = os.getenv("DATA_STORAGE_PATH", "./data/processed")
    
    # Service Configuration
    CRON_JOB_INTERVAL = int(os.getenv("CRON_JOB_INTERVAL", "300"))  # seconds
    DUPLICATE_THRESHOLD = float(os.getenv("DUPLICATE_THRESHOLD", "0.85"))  # cosine similarity threshold
    
    # Bangalore specific configuration
    BANGALORE_COORDINATES = {"lat": 12.9716, "lng": 77.5946}
    BANGALORE_BOUNDS = {
        "north": 13.1394,
        "south": 12.8348,
        "east": 77.7824,
        "west": 77.4602
    }
    
    # Backward compatibility aliases (for any old code)
    WEATHER_API_KEY = OPENWEATHER_API_KEY  # Deprecated - use OPENWEATHER_API_KEY
    
    # GCP Storage Configuration (optional)
    USE_GCP_STORAGE = os.getenv("USE_GCP_STORAGE", "False").lower() == "true"
    GCP_BUCKET_NAME = os.getenv("GCP_BUCKET_NAME", "bangalore-city-ai-data")
    GCP_CREDENTIALS_PATH = os.getenv("GCP_CREDENTIALS_PATH", "")
    GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "bangalore-city-ai") 