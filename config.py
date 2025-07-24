import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    # Note: Using Gemini 2.0 Flash via endpoint: https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "your_api_key_here")
    WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "mock_weather_key")
    GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "mock_maps_key")
    NEWS_API_KEY = os.getenv("NEWS_API_KEY", "mock_news_key")
    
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