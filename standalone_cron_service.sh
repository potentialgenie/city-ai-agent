#!/bin/bash

# Standalone Agent-3 Autonomous Service Cron Job
# This script runs the standalone Agent-3 data collection service every 5 minutes
# Add to crontab with: */5 * * * * /path/to/standalone_cron_service.sh

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_PATH="python3"
SERVICE_SCRIPT="$SCRIPT_DIR/standalone_agent3_service.py"
LOG_FILE="$SCRIPT_DIR/logs/standalone_agent3_cron.log"
PID_FILE="$SCRIPT_DIR/standalone_agent3_cron.pid"

# Create logs directory if it doesn't exist
mkdir -p "$(dirname "$LOG_FILE")"

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

# Function to check if service is already running
is_service_running() {
    if [ -f "$PID_FILE" ]; then
        pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0  # Service is running
        else
            # PID file exists but process is dead
            rm -f "$PID_FILE"
        fi
    fi
    return 1  # Service is not running
}

# Function to start the service
start_service() {
    log_message "Starting Standalone Agent-3 service..."
    
    # Change to script directory
    cd "$SCRIPT_DIR"
    
    # Activate virtual environment if it exists
    if [ -d "venv" ]; then
        source venv/bin/activate
    fi
    
    # Start the service in background
    nohup "$PYTHON_PATH" "$SERVICE_SCRIPT" start > "$LOG_FILE" 2>&1 &
    
    # Save PID
    echo $! > "$PID_FILE"
    
    log_message "Standalone Agent-3 service started with PID: $!"
}

# Function to stop the service
stop_service() {
    if is_service_running; then
        pid=$(cat "$PID_FILE")
        log_message "Stopping Standalone Agent-3 service (PID: $pid)..."
        
        # Send SIGTERM
        kill -TERM "$pid"
        
        # Wait for graceful shutdown
        for i in {1..30}; do
            if ! ps -p "$pid" > /dev/null 2>&1; then
                break
            fi
            sleep 1
        done
        
        # Force kill if still running
        if ps -p "$pid" > /dev/null 2>&1; then
            log_message "Force killing Standalone Agent-3 service..."
            kill -KILL "$pid"
        fi
        
        rm -f "$PID_FILE"
        log_message "Standalone Agent-3 service stopped"
    else
        log_message "Standalone Agent-3 service is not running"
    fi
}

# Function to check service status
check_status() {
    if is_service_running; then
        pid=$(cat "$PID_FILE")
        log_message "Standalone Agent-3 service is running (PID: $pid)"
        
        # Get basic stats
        if [ -f "$SERVICE_SCRIPT" ]; then
            cd "$SCRIPT_DIR"
            if [ -d "venv" ]; then
                source venv/bin/activate
            fi
            "$PYTHON_PATH" "$SERVICE_SCRIPT" stats 2>/dev/null | head -10
        fi
    else
        log_message "Standalone Agent-3 service is not running"
    fi
}

# Function to restart the service
restart_service() {
    log_message "Restarting Standalone Agent-3 service..."
    stop_service
    sleep 2
    start_service
}

# Function to run a single collection job
run_collection() {
    log_message "Running single data collection job..."
    cd "$SCRIPT_DIR"
    
    # Activate virtual environment if it exists
    if [ -d "venv" ]; then
        source venv/bin/activate
    fi
    
    # Create a temporary script for single run
    cat > /tmp/standalone_single_run.py << 'EOF'
#!/usr/bin/env python3
import asyncio
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from standalone_agent3_service import StandaloneAgent3Service

async def single_run():
    service = StandaloneAgent3Service()
    await service._run_data_collection_job()
    await service.stop_service()

if __name__ == "__main__":
    asyncio.run(single_run())
EOF

    "$PYTHON_PATH" /tmp/standalone_single_run.py >> "$LOG_FILE" 2>&1
    rm -f /tmp/standalone_single_run.py
    
    log_message "Single collection job completed"
}

# Main script logic
case "${1:-start}" in
    start)
        if is_service_running; then
            log_message "Standalone Agent-3 service is already running"
        else
            start_service
        fi
        ;;
    stop)
        stop_service
        ;;
    restart)
        restart_service
        ;;
    status)
        check_status
        ;;
    stats)
        if is_service_running; then
            cd "$SCRIPT_DIR"
            if [ -d "venv" ]; then
                source venv/bin/activate
            fi
            "$PYTHON_PATH" "$SERVICE_SCRIPT" stats
        else
            log_message "Service is not running"
        fi
        ;;
    collect)
        run_collection
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|stats|collect}"
        echo ""
        echo "Commands:"
        echo "  start   - Start the Standalone Agent-3 service"
        echo "  stop    - Stop the Standalone Agent-3 service"
        echo "  restart - Restart the Standalone Agent-3 service"
        echo "  status  - Check service status and basic stats"
        echo "  stats   - Show detailed service statistics"
        echo "  collect - Run a single data collection job"
        echo ""
        echo "Cron job usage:"
        echo "  */5 * * * * $0 collect  # Run collection every 5 minutes"
        echo "  0 0 * * * $0 restart    # Restart service daily at midnight"
        exit 1
        ;;
esac 