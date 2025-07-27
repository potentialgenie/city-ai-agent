# Bangalore City AI Agent API Documentation

## Overview

The Bangalore City AI Agent API provides a comprehensive REST API for managing multiple AI agents and services for city-related data processing, conflict detection, and intelligent analysis.

**Base URL**: `http://localhost:8000`  
**API Version**: v1  
**Documentation**: `http://localhost:8000/docs` (Swagger UI)

---

## 🏗️ System Architecture

The API integrates three main components:
- **Agent-1**: Natural language query processing for Bangalore city information
- **Agent-2**: Data processing and fact-checking agent
- **Agent-3**: Real-time news collection and analysis service
- **Conflict Detector**: Real-time event conflict detection and notification system

---

## 📋 API Endpoints

### 🔍 System Status & Health

#### Get API Status
```http
GET /
```

**Response:**
```json
{
  "message": "Bangalore City AI Agent API",
  "status": "operational",
  "timestamp": "2024-01-15T10:30:00",
  "agents": {
    "agent1": "available",
    "agent2": "available",
    "agent3": "available",
    "conflict_detector": "available"
  },
  "endpoints": {
    "query": "/api/v1/query",
    "process_data": "/api/v1/process-data",
    "vector_search": "/api/v1/vector-search",
    "service_status": "/api/v1/service/status",
    "travel_planning": "/api/v1/travel/plan",
    "agent3_status": "/api/v1/agent3/status",
    "agent3_start": "/api/v1/agent3/start",
    "agent3_stop": "/api/v1/agent3/stop",
    "agent3_search": "/api/v1/agent3/search",
    "agent3_search_sentiment": "/api/v1/agent3/search/sentiment",
    "agent3_articles_sentiment": "/api/v1/agent3/articles/sentiment/{sentiment_type}",
    "agent3_articles_category": "/api/v1/agent3/articles/category/{category}",
    "agent3_articles_all": "/api/v1/agent3/articles/all",
    "agent3_manual_fetch": "/api/v1/agent3/manual-fetch",
    "conflict_detector_status": "/api/v1/conflict-detector/status",
    "conflict_detector_start": "/api/v1/conflict-detector/start",
    "conflict_detector_stop": "/api/v1/conflict-detector/stop",
    "conflict_detector_manual_run": "/api/v1/conflict-detector/manual-run"
  }
}
```

---

## 🤖 Agent-1: Natural Language Query Processing

### Query Agent
```http
POST /api/v1/query
```

**Request Body:**
```json
{
  "question": "What's the weather like in Koramangala?",
  "context": {
    "location": "Koramangala",
    "time": "now"
  }
}
```

**Response:**
```json
{
  "status": "success",
  "response": "The weather in Koramangala is currently 28°C with partly cloudy skies...",
  "query": "What's the weather like in Koramangala?",
  "agent": "Agent-1 (Enhanced Hybrid Agent)",
  "timestamp": "2024-01-15T10:30:00",
  "tools_used": ["weather_api", "location_service"],
  "error": null
}
```

### Reset Conversation
```http
DELETE /api/v1/conversation/reset
```

### Get Conversation History
```http
GET /api/v1/conversation/history
```

---

## 🔧 Agent-2: Data Processing & Fact Checking

### Test Workflow
```http
GET /api/v1/agent2/test-workflow
```

**Response:**
```json
{
  "status": "success",
  "total_fetched": 15,
  "processed_count": 12,
  "new_summaries": 8,
  "duplicates_found": 4,
  "fact_check_results": [
    {
      "title": "Article Title",
      "credibility_score": 0.85,
      "fact_check_status": "verified"
    }
  ],
  "location_docs_updated": ["Koramangala", "Indiranagar"],
  "agent": "Agent-2",
  "timestamp": "2024-01-15T10:30:00",
  "execution_time_seconds": 45.2,
  "error": null
}
```

### Process Data
```http
POST /api/v1/process-data
```

**Request Body:**
```json
{
  "data": {
    "content": "Article content to process...",
    "source": "news_source",
    "metadata": {}
  }
}
```

### Vector Search
```http
POST /api/v1/vector-search
```

**Request Body:**
```json
{
  "input_text": "Bangalore traffic conditions",
  "top_k": 10,
  "similarity_threshold": 0.5
}
```

---

## 📰 Agent-3: Real-time News Collection & Analysis

### Service Management

#### Get Agent-3 Status
```http
GET /api/v1/agent3/status
```

**Response:**
```json
{
  "service_status": "running",
  "is_running": true,
  "total_runs": 45,
  "successful_runs": 42,
  "failed_runs": 3,
  "total_articles_collected": 1250,
  "total_articles_processed": 1200,
  "total_articles_stored": 1180,
  "bangalore_articles": 890,
  "future_events": 45,
  "last_run_time": "2024-01-15T10:25:00",
  "last_run_duration": 120.5,
  "last_error": null,
  "uptime_seconds": 86400.0,
  "vector_db_stats": {
    "total_articles": 1180,
    "index_size": "45.2MB",
    "last_updated": "2024-01-15T10:25:00"
  },
  "timestamp": "2024-01-15T10:30:00"
}
```

#### Start Agent-3 (and Conflict Detector)
```http
POST /api/v1/agent3/start
```

**Request Body:**
```json
{
  "auto_start": true
}
```

**Response:**
```json
{
  "message": "Agent-3 service started successfully",
  "conflict_detector_started": true,
  "auto_start": true,
  "timestamp": "2024-01-15T10:30:00"
}
```

#### Stop Agent-3 (and Conflict Detector)
```http
POST /api/v1/agent3/stop
```

**Request Body:**
```json
{
  "force": false
}
```

**Response:**
```json
{
  "message": "Agent-3 service stopped successfully",
  "conflict_detector_stopped": true,
  "force": false,
  "timestamp": "2024-01-15T10:30:00"
}
```

#### Manual Data Fetch
```http
POST /api/v1/agent3/manual-fetch
```

**Response:**
```json
{
  "status": "success",
  "collected": 25,
  "processed": 23,
  "stored": 22,
  "bangalore_articles": 18,
  "future_events": 3,
  "execution_time": 45.2,
  "timestamp": "2024-01-15T10:30:00"
}
```

### Article Search & Retrieval

#### Search Articles
```http
POST /api/v1/agent3/search
```

**Request Body:**
```json
{
  "query": "traffic congestion",
  "limit": 10,
  "search_type": "bangalore"
}
```

**Search Types:**
- `general` - General search across all articles
- `bangalore` - Bangalore-specific articles
- `events` - Future events
- `positive` - Positive sentiment articles
- `negative` - Negative sentiment articles
- `neutral` - Neutral sentiment articles

#### Search by Sentiment
```http
POST /api/v1/agent3/search/sentiment
```

**Request Body:**
```json
{
  "query": "infrastructure",
  "limit": 10,
  "search_type": "positive"
}
```

#### Get Articles by Sentiment (Direct SQLite)
```http
GET /api/v1/agent3/articles/sentiment/{sentiment_type}?limit=10
```

**Parameters:**
- `sentiment_type`: `positive`, `negative`, `neutral`
- `limit`: Number of articles to return (default: 10)

**Example:**
```http
GET /api/v1/agent3/articles/sentiment/positive?limit=15
```

**Response includes mood and emoji:**
```json
{
  "id": 1,
  "title": "Amazing weather in Bangalore today!",
  "content": "The sun is shining and the temperature is perfect...",
  "sentiment": "positive",
  "mood": "joyful",
  "emoji": "😊",
  "emoji_unicode": "\\U0001F60A",
  "emoji_name": "mood_joyful",
  "sentiment_analysis": {
    "sentiment": "positive",
    "confidence_score": 0.85,
    "mood": "joyful",
    "mood_confidence": 0.80,
    "emoji": "😊",
    "reasoning": "Text expresses happiness and love for the city"
  }
}
```

#### Get Articles by Category (Direct SQLite)
```http
GET /api/v1/agent3/articles/category/{category}?limit=10
```

**Parameters:**
- `category`: Article category (e.g., `technology`, `traffic`, `events`)
- `limit`: Number of articles to return (default: 10)

**Example:**
```http
GET /api/v1/agent3/articles/category/technology?limit=20
```

#### Get All Articles (Direct SQLite)
```http
GET /api/v1/agent3/articles/all?limit=10&offset=0
```

**Parameters:**
- `limit`: Number of articles to return (default: 10)
- `offset`: Pagination offset (default: 0)

#### Get Articles by Mood (Direct SQLite)
```http
GET /api/v1/agent3/articles/mood/{mood_type}?limit=10
```

**Parameters:**
- `mood_type`: `joyful`, `excited`, `grateful`, `optimistic`, `proud`, `relieved`, `inspired`, `peaceful`, `frustrated`, `angry`, `sad`, `worried`, `disappointed`, `confused`, `anxious`, `exhausted`, `curious`, `surprised`, `indifferent`, `focused`, `calm`
- `limit`: Number of articles to return (default: 10)

**Example:**
```http
GET /api/v1/agent3/articles/mood/joyful?limit=10
```

**Response:**
```json
{
  "id": 1,
  "title": "Amazing weather in Bangalore today!",
  "content": "The sun is shining and the temperature is perfect...",
  "sentiment": "positive",
  "mood": "joyful",
  "emoji": "😊",
  "emoji_unicode": "\\U0001F60A",
  "emoji_name": "mood_joyful"
}
```

---

## ⚠️ Conflict Detector: Event Conflict Detection

### Service Management

#### Get Conflict Detector Status
```http
GET /api/v1/conflict-detector/status
```

**Response:**
```json
{
  "service_status": "running",
  "is_running": true,
  "check_interval_minutes": 10,
  "last_run_time": "2024-01-15T10:20:00",
  "total_conflicts_detected": 12,
  "total_notifications_sent": 8,
  "notification_enabled": true,
  "email_enabled": true,
  "sms_enabled": false,
  "push_enabled": false,
  "in_app_enabled": true,
  "uptime_seconds": 3600.0,
  "timestamp": "2024-01-15T10:30:00"
}
```

#### Start Conflict Detector
```http
POST /api/v1/conflict-detector/start
```

**Request Body:**
```json
{
  "auto_start": true,
  "check_interval_minutes": 10
}
```

**Response:**
```json
{
  "message": "Conflict detector service started successfully",
  "check_interval_minutes": 10,
  "auto_start": true,
  "timestamp": "2024-01-15T10:30:00"
}
```

#### Stop Conflict Detector
```http
POST /api/v1/conflict-detector/stop
```

**Request Body:**
```json
{
  "force": false
}
```

**Response:**
```json
{
  "message": "Conflict detector service stopped successfully",
  "force": false,
  "timestamp": "2024-01-15T10:30:00"
}
```

#### Manual Conflict Detection Run
```http
POST /api/v1/conflict-detector/manual-run
```

**Response:**
```json
{
  "status": "success",
  "conflicts_detected": 5,
  "new_conflicts": 2,
  "notifications_sent": 2,
  "execution_time": 12.5,
  "timestamp": "2024-01-15T10:30:00"
}
```

---

## 🚗 Travel Planning

### Plan Travel Route
```http
POST /api/v1/travel/plan
```

**Request Body:**
```json
{
  "source": "Koramangala",
  "destination": "Electronic City",
  "start_time": "2024-01-15T14:00:00",
  "events": ["Tech Conference", "Lunch Meeting"]
}
```

**Response:**
```json
{
  "status": "success",
  "source": "Koramangala",
  "destination": "Electronic City",
  "departure_time": "2024-01-15T13:30:00",
  "arrival_time": "2024-01-15T14:45:00",
  "travel_duration": "1h 15m",
  "route_summary": "Take ORR → Hosur Road",
  "weather_conditions": {
    "temperature": 28,
    "condition": "partly_cloudy",
    "rain_chance": 20
  },
  "events_along_route": [
    {
      "name": "Tech Conference",
      "location": "Electronic City",
      "time": "2024-01-15T15:00:00"
    }
  ],
  "recommendations": [
    "Leave 15 minutes early due to traffic",
    "Consider metro for last mile connectivity"
  ],
  "timeline": [
    {
      "time": "13:30",
      "action": "Depart from Koramangala"
    },
    {
      "time": "14:45",
      "action": "Arrive at Electronic City"
    }
  ],
  "total_score": 0.85,
  "timestamp": "2024-01-15T10:30:00"
}
```

---

## 🔧 Legacy Service Endpoints

### Get Service Status
```http
GET /api/v1/service/status
```

### Start Service
```http
POST /api/v1/service/start
```

### Stop Service
```http
POST /api/v1/service/stop
```

### Manual Fetch
```http
POST /api/v1/service/manual-fetch
```

---

## 📊 Response Models

### Common Response Fields
All API responses include:
- `status`: `success` | `error`
- `timestamp`: ISO 8601 timestamp
- `error`: Error message (if applicable)

### Error Responses
```json
{
  "detail": "Error description",
  "status_code": 400
}
```

**Common Status Codes:**
- `200` - Success
- `400` - Bad Request
- `404` - Not Found
- `408` - Request Timeout
- `500` - Internal Server Error
- `503` - Service Unavailable

---

## 🚀 Getting Started

### 1. Start the API Server
```bash
python3 api_server.py
```

### 2. Check System Status
```bash
curl http://localhost:8000/
```

### 3. Start Agent-3 and Conflict Detector
```bash
curl -X POST "http://localhost:8000/api/v1/agent3/start" \
     -H "Content-Type: application/json" \
     -d '{"auto_start": true}'
```

### 4. Query Agent-1
```bash
curl -X POST "http://localhost:8000/api/v1/query" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is the traffic situation in Bangalore?"}'
```

### 5. Check Agent-3 Status
```bash
curl http://localhost:8000/api/v1/agent3/status
```

---

## 🧪 Testing

### Run Integration Tests
```bash
# Test Agent-3 integration
python3 test_agent3_integration.py

# Test sentiment search
python3 test_sentiment_search.py

# Test direct SQLite APIs
python3 test_direct_sqlite_api.py

# Test conflict detector integration
python3 test_conflict_detector_integration.py
```

---

## 📝 Notes

### Rate Limiting
- Agent-3 has built-in rate limit handling for external APIs
- Conflict detector runs every 10 minutes by default
- Manual operations have 5-minute timeout protection

### Data Sources
- **Agent-3**: Google News, RSS feeds, Reddit, AllEvents
- **Conflict Detector**: User events database, real-time conflict analysis
- **Agent-1**: Multiple city data sources and APIs

### Configuration
- All services use environment variables for configuration
- Database paths and API keys are configurable
- Logging is enabled for all services

---

## 🔗 Related Documentation

- [Integrated System README](INTEGRATED_SYSTEM_README.md)
- [Working Agent-3 Service](working_agent3_service.py)
- [Real-time Conflict Detector](real_time_conflict_detector.py)
- [API Server Source](api_server.py)

---

*Last Updated: January 15, 2024*  
*API Version: 1.0.0* 