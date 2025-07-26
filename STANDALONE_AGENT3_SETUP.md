# Standalone Agent-3 Autonomous Service Setup Guide

## Overview

This guide shows you how to set up and run the Standalone Agent-3 Autonomous Service, which collects real-time data from multiple sources every 5 minutes and stores it in a vector database.

## What the Service Does

- **Data Collection**: Collects news articles from Google News, RSS feeds, and Reddit
- **AI Processing**: Uses sentence transformers for embeddings and similarity search
- **Vector Storage**: Stores processed data in FAISS vector database with SQLite metadata
- **Autonomous Operation**: Runs continuously with cron job scheduling
- **Monitoring**: Provides comprehensive statistics and logging

## Quick Start

### 1. Prerequisites

- Python 3.8 or higher
- Virtual environment (recommended)
- Internet connection for data collection

### 2. Installation

```bash
# Clone or navigate to your project directory
cd /path/to/city-ai-agent

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install schedule psutil aiohttp feedparser requests sentence-transformers faiss-cpu python-dotenv

# Make scripts executable
chmod +x standalone_agent3_service.py standalone_cron_service.sh
```

### 3. Test the Service

```bash
# Test single collection run
python test_standalone_service.py collection

# Test full service functionality
python test_standalone_service.py
```

### 4. Start the Service

#### Method 1: Direct Python Script
```bash
# Start the service
python standalone_agent3_service.py start

# Check status
python standalone_agent3_service.py status

# View statistics
python standalone_agent3_service.py stats

# Stop the service
python standalone_agent3_service.py stop
```

#### Method 2: Using Shell Script
```bash
# Start the service
./standalone_cron_service.sh start

# Check status
./standalone_cron_service.sh status

# View statistics
./standalone_cron_service.sh stats

# Stop the service
./standalone_cron_service.sh stop
```

## Setting Up Cron Job

### 1. Edit Crontab

```bash
# Open crontab for editing
crontab -e
```

### 2. Add Cron Jobs

Add these lines to your crontab:

```bash
# Run data collection every 5 minutes
*/5 * * * * /path/to/city-ai-agent/standalone_cron_service.sh collect

# Restart service daily at midnight
0 0 * * * /path/to/city-ai-agent/standalone_cron_service.sh restart

# Check service status every hour
0 * * * * /path/to/city-ai-agent/standalone_cron_service.sh status
```

### 3. Verify Cron Jobs

```bash
# List current cron jobs
crontab -l

# Check cron service status
sudo systemctl status cron  # On Linux
sudo launchctl list | grep cron  # On macOS
```

## Monitoring and Logs

### View Logs

```bash
# Service logs
tail -f standalone_agent3.log

# Cron job logs
tail -f logs/standalone_agent3_cron.log

# Real-time monitoring
tail -f logs/standalone_agent3_cron.log | grep -E "(Starting|Completed|Error)"
```

### Check Statistics

```bash
# Get detailed statistics
python standalone_agent3_service.py stats

# Get recent articles
python standalone_agent3_service.py recent
```

### Monitor Performance

```bash
# Check service status
./standalone_cron_service.sh status

# View system resources
htop  # or top

# Check disk usage
du -sh data/standalone_agent3_vector_db/
```

## Data Sources

The service collects data from:

1. **Google News RSS Feeds**
   - World news
   - National news
   - Business news
   - Technology news

2. **RSS Feeds**
   - BBC News
   - CNN
   - Reuters (when available)

3. **Reddit**
   - r/worldnews
   - r/news
   - r/technology

## Data Processing Pipeline

1. **Collection**: Data gathered from all enabled sources
2. **Validation**: Content validation and spam detection
3. **Embedding**: Generate vector embeddings using sentence transformers
4. **Storage**: Store in FAISS vector database with SQLite metadata
5. **Deduplication**: Remove duplicate content based on similarity

## File Structure

```
city-ai-agent/
├── standalone_agent3_service.py      # Main service script
├── standalone_cron_service.sh        # Cron job script
├── test_standalone_service.py        # Test script
├── data/
│   └── standalone_agent3_vector_db/  # Vector database storage
│       ├── metadata.db               # SQLite metadata
│       └── faiss_index.bin          # FAISS vector index
├── logs/
│   └── standalone_agent3_cron.log   # Cron job logs
└── standalone_agent3.log            # Service logs
```

## Configuration

### Environment Variables (Optional)

Create a `.env` file for additional configuration:

```env
# Service Configuration
CRON_JOB_INTERVAL=300
DUPLICATE_THRESHOLD=0.85

# Data Collection Limits
MAX_ARTICLES_PER_SOURCE=10
COLLECTION_INTERVAL_SECONDS=300
```

### Data Source Configuration

You can modify the data sources in `standalone_agent3_service.py`:

```python
self.data_sources = {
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
    }
}
```

## Troubleshooting

### Common Issues

1. **Service won't start**
   ```bash
   # Check Python environment
   python --version
   pip list | grep -E "(schedule|psutil|aiohttp)"
   
   # Check logs
   tail -f standalone_agent3.log
   ```

2. **No data being collected**
   ```bash
   # Check internet connection
   ping google.com
   
   # Test individual sources
   python -c "import feedparser; print(feedparser.parse('https://news.google.com/rss'))"
   ```

3. **Cron jobs not running**
   ```bash
   # Check cron service
   sudo systemctl status cron
   
   # Check crontab
   crontab -l
   
   # Check cron logs
   sudo tail -f /var/log/cron
   ```

4. **High memory usage**
   ```bash
   # Monitor memory usage
   htop
   
   # Check vector database size
   du -sh data/standalone_agent3_vector_db/
   ```

### Debug Mode

Enable debug logging by modifying the logging configuration:

```python
logging.basicConfig(
    level=logging.DEBUG,  # Change from INFO to DEBUG
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('standalone_agent3.log'),
        logging.StreamHandler()
    ]
)
```

## Performance Tuning

### Reduce Collection Frequency

```bash
# Change cron interval from 5 minutes to 10 minutes
*/10 * * * * /path/to/city-ai-agent/standalone_cron_service.sh collect
```

### Limit Data Sources

Modify the data sources configuration to disable unused sources:

```python
'google_news': {'enabled': False},  # Disable Google News
'rss_feeds': {'enabled': True},     # Keep RSS feeds
'reddit': {'enabled': False},       # Disable Reddit
```

### Optimize Database

```python
# Increase duplicate threshold to reduce storage
DUPLICATE_THRESHOLD = 0.9  # More strict deduplication
```

## Security Considerations

1. **File Permissions**: Ensure proper file permissions
   ```bash
   chmod 600 standalone_agent3.log
   chmod 700 data/standalone_agent3_vector_db/
   ```

2. **Network Security**: The service makes outbound HTTP requests
   - Ensure firewall allows outbound connections
   - Consider using a VPN if needed

3. **Data Privacy**: Review collected data for sensitive information
   - Implement data retention policies
   - Consider GDPR compliance if applicable

## API Reference

### Service Methods

```python
from standalone_agent3_service import StandaloneAgent3Service

# Initialize service
service = StandaloneAgent3Service()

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
    "vector_database": {
        "total_articles": int,
        "unique_sources": int,
        "unique_categories": int,
        "average_credibility": float
    }
}
```

## Support

For issues and questions:

1. Check the troubleshooting section above
2. Review log files for error messages
3. Test individual components
4. Check system resources and network connectivity

## Example Output

### Successful Collection Run

```
2025-07-26 13:17:44 - standalone_agent3_service - INFO - 🚀 Standalone Agent-3 Service initialized
2025-07-26 13:17:51 - standalone_agent3_service - INFO - 🔄 Starting data collection job
2025-07-26 13:18:09 - standalone_agent3_service - INFO - 📰 Collected 20 articles from Google News
2025-07-26 13:18:12 - standalone_agent3_service - INFO - 📰 Collected 10 articles from RSS feeds
2025-07-26 13:18:18 - standalone_agent3_service - INFO - 📰 Collected 16 articles from Reddit
2025-07-26 13:18:18 - standalone_agent3_service - INFO - 📊 Validation: 46 total, 26 valid
2025-07-26 13:18:19 - standalone_agent3_service - INFO - Generated embeddings for 26 articles
2025-07-26 13:18:19 - standalone_agent3_service - INFO - Stored 11 articles in vector database
2025-07-26 13:18:19 - standalone_agent3_service - INFO - ✅ Data collection completed: 46 collected, 26 valid, 11 stored
```

### Service Statistics

```
=== Standalone Agent-3 Service Statistics ===
Status: Running
Uptime: 3600 seconds
Total Runs: 12
Success Rate: 100.0%
Articles Collected: 552
Articles Stored: 132
Vector DB Articles: 132
```

---

**Note**: This service is designed for educational and research purposes. Ensure compliance with terms of service for all data sources used. 