# Bangalore City AI Agent System

An AI-powered agentic platform that synthesizes Bengaluru's real-time data streams — traffic, civic issues, events — into a living digital twin of the city, featuring predictive alerts, multimodal citizen reporting, and intelligent data processing using Google Gemini 2.0 Flash and LangChain.

## 🏗️ System Architecture

This system consists of three main components:

### 1. **Agent-1: Query Answering Agent**
- **Purpose**: Answers user queries about Bangalore using real-time and historical data
- **LLM**: Google Gemini 2.0 Flash
- **Tools**: Weather API, Google Maps API, X (Twitter) API, Vector Database
- **Capabilities**:
  - Weather updates and forecasts
  - Traffic conditions and route planning
  - Location information and nearby places
  - Social media trends and discussions
  - Historical data patterns from knowledge base

### 2. **Agent-2: Data Processing Agent**
- **Purpose**: Processes incoming data for factual verification and location segregation
- **LLM**: Google Gemini 2.0 Flash (with lower temperature for factual processing)
- **Tools**: News API, Google Maps API, X (Twitter) API, Vector Database
- **Capabilities**:
  - Factual verification against news sources
  - Location-based data segregation
  - Content summarization and structuring  
  - Credibility assessment and scoring
  - Misinformation detection

### 3. **Data Service: Continuous Data Processing**
- **Purpose**: Runs continuously to fetch, filter, and process data
- **Features**:
  - Cron job scheduling (configurable interval)  
  - Multi-source data fetching (social media, weather, traffic, news, civic issues)
  - Vector-based duplicate detection using cosine similarity
  - Automatic data filtering and validation
  - Integration with Agent-2 for processing

## 🚀 Quick Start

### Prerequisites
```bash
pip install -r requirements.txt
```

### Configuration
1. Copy the configuration template:
```bash
# Set your API keys in config.py (currently using mock APIs)
GOOGLE_API_KEY=your_gemini_api_key_here
```

### Running the System

#### Full Stack Web UI (Recommended for Testing)

**🐍 Simple Mode (Recommended - Node.js Compatible)**
```bash
# Python-based frontend server (works with any Node.js version)
./start_simple.sh
```

**🎭 Demo Mode (React Frontend - Node.js 16-18 Required)**
```bash
# Full React frontend with demo backend (unlimited testing)
./start_demo.sh
```

**🤖 Full Mode (With Gemini API)**
```bash
# Start both backend API and React frontend
./start_fullstack.sh

# Or manually:
# Terminal 1 - Backend API
python api_server.py

# Terminal 2 - React Frontend  
cd frontend && npm start
```

Then open `http://localhost:3000` in your browser for the web interface.

> **💡 Node.js Issues?** If you encounter `fsevents` or dependency errors, use Simple Mode (`./start_simple.sh`) which works with any Node.js version.
> **💡 Rate Limit Issues?** If you hit Gemini API quotas (50 requests/day on free tier), use Simple or Demo mode for unlimited testing.

#### Command Line Interface

##### Interactive Mode (Default)
```bash
python main.py
```

##### Demo Mode
```bash
python main.py --mode demo
```

##### Service Mode (Continuous Data Processing)
```bash
python main.py --mode service
```

##### Quick Query
```bash
python main.py --query "What's the weather in Bangalore?"
```

##### Run Tests
```bash
python main.py --mode test
```

##### System Help & Status
```bash
python help.py
```

## 💬 Interactive Commands

Once in interactive mode, use these commands:

### 🤖 Agent Operations
- `query <question>` - Ask Agent-1 a question about Bangalore
- `weather [location]` - Get weather update
- `traffic [area]` - Get traffic conditions  
- `places <type> [location]` - Find nearby places
- `journey <from> <to>` - Plan a journey

### 🔧 Service Operations
- `start-service` - Start the continuous data service
- `stop-service` - Stop the data service
- `service-status` - Check service status
- `manual-fetch` - Trigger manual data fetch

### 📊 System Operations
- `stats` - Show system statistics
- `demo` - Run comprehensive demo
- `test` - Run system tests

## 📁 Project Structure

```
city-ai-agent/
├── agents/
│   ├── agent1.py          # Query Answering Agent
│   ├── agent2.py          # Data Processing Agent
│   └── __init__.py
├── mock_apis/
│   ├── weather_api.py     # Mock Weather API
│   ├── maps_api.py        # Mock Google Maps API
│   ├── x_api.py           # Mock X (Twitter) API
│   ├── news_api.py        # Mock News API
│   └── __init__.py
├── tools/
│   ├── city_tools.py      # LangChain Tools for both agents
│   └── __init__.py
├── vector_db/
│   ├── vector_store.py    # FAISS-based vector database
│   └── __init__.py
├── service/
│   ├── data_service.py    # Continuous data fetching service
│   └── __init__.py
├── frontend/              # React Web UI
│   ├── src/
│   │   ├── App.js         # Main React component
│   │   ├── App.css        # Styles
│   │   └── index.js       # React entry point
│   ├── public/
│   │   └── index.html     # HTML template
│   ├── simple_server.py   # Python frontend server (Node.js compatible)
│   ├── package.json       # Node.js dependencies
│   └── README.md          # Frontend documentation
├── data/                  # Data storage directory (auto-created)
│   ├── vector_db/         # Vector database files
│   └── processed/         # Processed data storage
├── config.py              # Configuration settings
├── main.py                # CLI application entry point
├── api_server.py          # FastAPI backend server (full mode)
├── demo_mode_server.py    # FastAPI demo server (no rate limits)
├── start_fullstack.sh     # Full-stack startup script
├── start_demo.sh          # Demo mode startup script
├── start_simple.sh        # Simple mode startup script (Node.js compatible)
├── test_fullstack.py      # Backend testing script
├── help.py                # System diagnostics and help
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## 🔧 System Components

### Vector Database
- **Technology**: FAISS + TF-IDF Vectorization
- **Purpose**: Store processed data and detect duplicates
- **Features**:
  - Cosine similarity-based duplicate detection
  - Efficient vector search and storage
  - Persistent storage with automatic loading
  - Statistics and management utilities

### Mock APIs (Production-Ready Interfaces)
All APIs are mocked for demonstration but follow real API patterns:

- **Weather API**: Current conditions, forecasts, alerts
- **Google Maps API**: Geocoding, traffic, nearby places, directions
- **X (Twitter) API**: Tweet search, trending topics, civic issues
- **News API**: Article search, fact-checking, breaking news

### LangChain Integration
- **Agent Framework**: ReAct agents with Google Gemini 2.0 Flash
- **Memory**: Conversation buffer for context retention
- **Tools**: Custom tool implementations for each API
- **Error Handling**: Robust error handling and recovery

### Web Interface (Frontend)
- **React 18**: Modern frontend framework with hooks
- **Minimalistic UI**: Clean chat interface for testing
- **Real-time Updates**: Service status and conversation history
- **Quick Actions**: Pre-defined questions for common queries
- **Responsive Design**: Works on desktop and mobile devices
- **FastAPI Integration**: RESTful API communication with backend
- **Dual Mode Support**: Works with both full Gemini API and demo mode

### Operating Modes
- **🎭 Demo Mode**: Mock responses for unlimited testing (no API limits)
  - Instant responses with realistic data
  - Perfect for UI testing and demonstrations
  - No API keys required
- **🤖 Full Mode**: Real Gemini 2.0 Flash integration
  - Actual AI reasoning and responses
  - Uses Google Gemini API (subject to rate limits)
  - Requires valid API key

## 📊 Data Flow

1. **Data Service** continuously fetches data from multiple sources
2. Raw data is **filtered and deduplicated** using vector similarity
3. **Agent-2** processes each data item:
   - Performs fact-checking against news sources
   - Analyzes and segregates by location
   - Assigns credibility scores
   - Makes accept/reject/flag decisions
4. Accepted data is stored in the **Vector Database**
5. **Agent-1** uses this processed data to answer user queries

## 🎯 Key Features

### For Agent-1 (Query Agent)
- Natural language query processing
- Multi-tool integration for comprehensive answers
- Context-aware responses with conversation memory
- Specialized methods for common queries (weather, traffic, places)
- Emergency information assistance

### For Agent-2 (Data Processing)
- Multi-step fact verification process
- Location-specific data segregation  
- Automated credibility scoring
- Structured data formatting
- Batch processing capabilities

### For Data Service
- Configurable data source management
- Intelligent duplicate detection
- Automatic data validation and filtering
- Comprehensive logging and monitoring
- Manual and scheduled operation modes

## 🛠️ Configuration Options

### Environment Variables (.env file)
```bash
GOOGLE_API_KEY=your_gemini_api_key
WEATHER_API_KEY=your_weather_api_key  
GOOGLE_MAPS_API_KEY=your_maps_api_key
NEWS_API_KEY=your_news_api_key

VECTOR_DB_PATH=./data/vector_db
DATA_STORAGE_PATH=./data/processed

CRON_JOB_INTERVAL=300  # seconds
DUPLICATE_THRESHOLD=0.85  # cosine similarity threshold
```

### Service Configuration
The data service can be configured to enable/disable specific data sources and adjust fetch frequencies in `service/data_service.py`.

## 🧪 Testing

The system includes comprehensive testing capabilities:

```bash
# Run all tests
python main.py --mode test

# Test individual components  
python -c "from agents.agent1 import query_agent; print(query_agent.query('test'))"
python -c "from agents.agent2 import data_processing_agent; print(data_processing_agent.get_processing_stats())"
```

## 📈 Monitoring and Logging

- **Service Logs**: Automatic logging to `data_service.log`
- **Statistics**: Real-time system statistics available via `stats` command
- **Vector DB Metrics**: Database size, performance, and health metrics
- **Processing Analytics**: Data processing success rates and credibility scores

## 🔮 Future Enhancements

- Replace mock APIs with real API integrations
- Add web interface using FastAPI/Streamlit
- Implement real-time notifications and alerts
- Add more sophisticated NLP for better entity extraction
- Integrate with actual Bangalore city data sources
- Add multi-language support (Kannada, Hindi)
- Implement user authentication and personalization

## 🤝 Contributing

This is a demonstration project showcasing the architecture for a city AI agent system. The mock APIs can be easily replaced with real implementations for production use.

## 📝 License

This project is for demonstration purposes. Please ensure you comply with the terms of service of any real APIs you integrate.

---

**Built with ❤️ for Bangalore** 🏙️

*Demonstrating the power of LangChain agents, Google Gemini 2.0 Flash, and intelligent data processing for smart city applications.*
