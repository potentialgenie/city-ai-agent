# Agent-3 Autonomous Service

## Overview

The Agent-3 Autonomous Service is a real-time data collection and processing system that runs continuously to gather information from multiple sources every 5 minutes. It uses Google AI services for data validation, processing, and storage in a vector database.

## Features

- **Real-time Data Collection**: Collects data from multiple sources every 5 minutes
- **Google AI Integration**: Uses Gemini and Vertex AI for data processing and validation
- **Vector Database Storage**: Stores processed data with embeddings for similarity search
- **Multiple Data Sources**: 
  - Google News RSS feeds
  - NewsAPI (with API key)
  - RSS feeds from major news sources
  - Reddit posts
  - Weather data (OpenWeather API)
  - Traffic data (Google Maps API)
- **Autonomous Operation**: Runs as a background service with cron job scheduling
- **Comprehensive Monitoring**: Detailed statistics and logging
- **Error Handling**: Robust error handling and recovery mechanisms

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Data Sources  │───▶│  Agent-3        │───▶│  Vector Database│
│                 │    │  Processor      │    │                 │
│ • Google News   │    │                 │    │ • FAISS Index   │
│ • NewsAPI       │    │ • Validation    │    │ • SQLite        │
│ • RSS Feeds     │    │ • AI Analysis   │    │ • Embeddings    │
│ • Reddit        │    │ • Fact Checking │    │                 │
│ • Weather       │    │ • Summarization │    └─────────────────┘
│ • Traffic       │    └─────────────────┘
└─────────────────┘
```

## Installation

### Prerequisites

- Python 3.8 or higher
- Required API keys (see Configuration section)
- Virtual environment (recommended)

### Quick Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd city-ai-agent
   ```

2. **Run the setup script**:
   ```bash
   chmod +x setup_agent3_service.sh
   ./setup_agent3_service.sh
   ```

3. **Test the service**:
   ```bash
   python test_agent3_service.py
   ```

### Manual Installation

1. **Create virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Make scripts executable**:
   ```bash
   chmod +x autonomous_agent3_service.py agent3_cron_service.sh
   ```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Required API Keys
GOOGLE_API_KEY=your_google_api_key_here
NEWS_API_KEY=your_news_api_key_here
OPENWEATHER_API_KEY=your_openweather_api_key_here
GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here

# Optional GCP Configuration
GCP_PROJECT_ID=your_gcp_project_id
GCP_CREDENTIALS_PATH=/path/to/service-account.json

# Service Configuration
CRON_JOB_INTERVAL=300
DUPLICATE_THRESHOLD=0.85
```

### API Keys Required

1. **Google API Key**: For Gemini AI and Google Maps
   - Get from: [Google Cloud Console](https://console.cloud.google.com/)
   - Enable: Generative AI API, Maps API

2. **NewsAPI Key**: For news articles
   - Get from: [NewsAPI.org](https://newsapi.org/)
   - Free tier: 1,000 requests/day

3. **OpenWeather API Key**: For weather data
   - Get from: [OpenWeatherMap](https://openweathermap.org/api)
   - Free tier: 1,000 calls/day

4. **Google Maps API Key**: For traffic data
   - Get from: [Google Cloud Console](https://console.cloud.google.com/)
   - Enable: Maps JavaScript API

## Usage

### Starting the Service

#### Method 1: Direct Python Script
```bash
# Start the service
python autonomous_agent3_service.py start

# Check status
python autonomous_agent3_service.py status

# View statistics
python autonomous_agent3_service.py stats

# Stop the service
python autonomous_agent3_service.py stop
```

#### Method 2: Using the Shell Script
```bash
# Start the service
./agent3_cron_service.sh start

# Check status
./agent3_cron_service.sh status

# View statistics
./agent3_cron_service.sh stats

# Stop the service
./agent3_cron_service.sh stop
```

#### Method 3: Systemd Service (Linux)
```bash
# Install service (as root)
sudo ./setup_agent3_service.sh

# Start service
sudo systemctl start agent3-autonomous

# Check status
sudo systemctl status agent3-autonomous

# Enable auto-start
sudo systemctl enable agent3-autonomous
```

### Cron Job Setup

The service automatically sets up cron jobs, but you can also set them manually:

```bash
# Edit crontab
crontab -e

# Add these lines:
*/5 * * * * /path/to/city-ai-agent/agent3_cron_service.sh collect
0 0 * * * /path/to/city-ai-agent/agent3_cron_service.sh restart
```

### Monitoring

#### View Logs
```bash
# Service logs
tail -f autonomous_agent3.log

# Cron job logs
tail -f logs/agent3_cron.log

# Systemd logs (if using systemd)
sudo journalctl -u agent3-autonomous -f
```

#### Check Statistics
```bash
# Get detailed statistics
python autonomous_agent3_service.py stats

# Get recent articles
python autonomous_agent3_service.py recent
```

#### Monitor Cron Jobs
```bash
# List cron jobs
crontab -l

# Check cron service status
sudo systemctl status cron
```

## Data Sources

### Enabled Sources

1. **Google News** (Always enabled)
   - RSS feeds from Google News
   - Categories: World, Nation, Business, Technology, Sports
   - No API key required

2. **NewsAPI** (Requires API key)
   - Top headlines and breaking news
   - Reputable sources: Reuters, BBC, CNN, AP
   - Rate limit: 1,000 requests/day (free tier)

3. **RSS Feeds** (Always enabled)
   - BBC News, CNN, Reuters, NPR, AP, Washington Post, NY Times
   - No API key required

4. **Reddit** (Always enabled)
   - Subreddits: worldnews, news, politics, technology, science
   - No API key required

5. **Weather Data** (Requires OpenWeather API key)
   - Current weather for Bangalore
   - Temperature, humidity, wind speed, conditions

6. **Traffic Data** (Requires Google Maps API key)
   - Mock traffic conditions for Bangalore
   - Can be extended with real Google Maps API

### Data Processing Pipeline

1. **Collection**: Data gathered from all enabled sources
2. **Validation**: Content validation and spam detection
3. **AI Analysis**: Google AI analysis for sentiment, credibility, bias
4. **Fact Checking**: Automated fact-checking for high-priority articles
5. **Embedding**: Generate vector embeddings for similarity search
6. **Storage**: Store in FAISS vector database with SQLite metadata
7. **Deduplication**: Remove duplicate content based on similarity

## API Reference

### Service Methods

```python
from autonomous_agent3_service import AutonomousAgent3Service

# Initialize service
service = AutonomousAgent3Service()

# Start the service
await service.start_service()

# Run single collection job
await service._run_data_collection_job()

# Get statistics
stats = service.get_service_stats()

# Get recent articles
articles = service.get_recent_articles(limit=10)

# Stop the service
await service.stop_service()
```

### Statistics Structure

```python
{
    "service_status": {
        "is_running": bool,
        "start_time": "ISO timestamp",
        "uptime_seconds": float
    },
    "run_statistics": {
        "total_runs": int,
        "successful_runs": int,
        "failed_runs": int,
        "success_rate": float
    },
    "data_statistics": {
        "total_articles_collected": int,
        "total_articles_processed": int,
        "total_articles_stored": int,
        "processing_efficiency": float
    },
    "performance": {
        "last_run_time": "ISO timestamp",
        "last_run_duration": float,
        "average_run_duration_24h": float,
        "runs_last_24h": int
    },
    "vector_database": {
        "total_articles": int,
        "unique_sources": int,
        "unique_categories": int,
        "average_credibility": float
    }
}
```

## Troubleshooting

### Common Issues

1. **Service won't start**
   - Check Python environment and dependencies
   - Verify API keys in `.env` file
   - Check log files for errors

2. **No data being collected**
   - Verify internet connection
   - Check API key validity and quotas
   - Review data source configuration

3. **High memory usage**
   - Reduce batch sizes in configuration
   - Increase cron interval
   - Monitor with `htop` or `top`

4. **Cron jobs not running**
   - Check cron service status: `sudo systemctl status cron`
   - Verify crontab entries: `crontab -l`
   - Check cron logs: `sudo tail -f /var/log/cron`

### Debug Mode

Enable debug logging by modifying the logging configuration in `autonomous_agent3_service.py`:

```python
logging.basicConfig(
    level=logging.DEBUG,  # Change from INFO to DEBUG
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('autonomous_agent3.log'),
        logging.StreamHandler()
    ]
)
```

### Performance Tuning

1. **Reduce collection frequency**:
   - Change cron interval from 5 minutes to 10-15 minutes
   - Modify `CRON_JOB_INTERVAL` in `.env`

2. **Limit data sources**:
   - Disable unused sources in `data_sources` configuration
   - Reduce article limits per source

3. **Optimize database**:
   - Increase `DUPLICATE_THRESHOLD` to reduce storage
   - Implement data retention policies

## Security Considerations

1. **API Key Protection**:
   - Store API keys in `.env` file (not in code)
   - Use environment variables in production
   - Rotate keys regularly

2. **Service Security**:
   - Run service with limited user privileges
   - Use systemd security features
   - Implement proper logging and monitoring

3. **Data Privacy**:
   - Review collected data for sensitive information
   - Implement data retention policies
   - Consider GDPR compliance if applicable

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review log files
3. Create an issue on GitHub
4. Contact the development team

---

**Note**: This service is designed for educational and research purposes. Ensure compliance with terms of service for all data sources and APIs used. 