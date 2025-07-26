#!/bin/bash

# Working Agent-3 Cron Service Script
# ===================================
#
# This script manages the Working Agent-3 service as a cron job.
# It provides functions to start, stop, restart, and monitor the service.
#
# Usage:
#   ./working_agent3_cron_service.sh start    # Start the service
#   ./working_agent3_cron_service.sh stop     # Stop the service
#   ./working_agent3_cron_service.sh restart  # Restart the service
#   ./working_agent3_cron_service.sh status   # Check service status
#   ./working_agent3_cron_service.sh collect  # Run data collection manually
#   ./working_agent3_cron_service.sh logs     # Show recent logs
#   ./working_agent3_cron_service.sh stats    # Show service statistics

# Configuration
SERVICE_NAME="working_agent3_service"
SERVICE_SCRIPT="working_agent3_service.py"
PID_FILE="/tmp/${SERVICE_NAME}.pid"
LOG_FILE="working_agent3_service.log"
STATS_FILE="working_agent3_service_stats.db"
VENV_PATH="venv"
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}=== $1 ===${NC}"
}

# Function to check if service is running
is_service_running() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0
        else
            # PID file exists but process is dead
            rm -f "$PID_FILE"
            return 1
        fi
    fi
    return 1
}

# Function to activate virtual environment
activate_venv() {
    if [ -d "$VENV_PATH" ]; then
        source "$VENV_PATH/bin/activate"
        return 0
    else
        print_error "Virtual environment not found at $VENV_PATH"
        return 1
    fi
}

# Function to start the service
start_service() {
    print_header "Starting Working Agent-3 Service"
    
    if is_service_running; then
        print_warning "Service is already running (PID: $(cat $PID_FILE))"
        return 1
    fi
    
    # Change to project directory
    cd "$PROJECT_DIR" || {
        print_error "Failed to change to project directory"
        return 1
    }
    
    # Activate virtual environment
    if ! activate_venv; then
        return 1
    fi
    
    # Start the service in background
    print_status "Starting service..."
    nohup python "$SERVICE_SCRIPT" start > "$LOG_FILE" 2>&1 &
    local pid=$!
    
    # Save PID
    echo "$pid" > "$PID_FILE"
    
    # Wait a moment and check if service started successfully
    sleep 2
    if is_service_running; then
        print_status "Service started successfully (PID: $pid)"
        print_status "Log file: $LOG_FILE"
        print_status "Stats database: $STATS_FILE"
        return 0
    else
        print_error "Failed to start service"
        rm -f "$PID_FILE"
        return 1
    fi
}

# Function to stop the service
stop_service() {
    print_header "Stopping Working Agent-3 Service"
    
    if ! is_service_running; then
        print_warning "Service is not running"
        return 0
    fi
    
    local pid=$(cat "$PID_FILE")
    print_status "Stopping service (PID: $pid)..."
    
    # Try graceful shutdown first
    kill "$pid" 2>/dev/null
    
    # Wait for graceful shutdown
    local count=0
    while [ $count -lt 10 ] && is_service_running; do
        sleep 1
        ((count++))
    done
    
    # Force kill if still running
    if is_service_running; then
        print_warning "Force killing service..."
        kill -9 "$pid" 2>/dev/null
        sleep 1
    fi
    
    # Remove PID file
    rm -f "$PID_FILE"
    
    if ! is_service_running; then
        print_status "Service stopped successfully"
        return 0
    else
        print_error "Failed to stop service"
        return 1
    fi
}

# Function to restart the service
restart_service() {
    print_header "Restarting Working Agent-3 Service"
    
    stop_service
    sleep 2
    start_service
}

# Function to check service status
check_status() {
    print_header "Working Agent-3 Service Status"
    
    if is_service_running; then
        local pid=$(cat "$PID_FILE")
        print_status "Service is running (PID: $pid)"
        
        # Show basic stats
        if [ -f "$STATS_FILE" ]; then
            print_status "Stats database exists"
        else
            print_warning "Stats database not found"
        fi
        
        # Show log file info
        if [ -f "$LOG_FILE" ]; then
            local log_size=$(du -h "$LOG_FILE" | cut -f1)
            print_status "Log file: $LOG_FILE (size: $log_size)"
        else
            print_warning "Log file not found"
        fi
        
        return 0
    else
        print_warning "Service is not running"
        return 1
    fi
}

# Function to run data collection manually
run_collection() {
    print_header "Running Manual Data Collection"
    
    # Change to project directory
    cd "$PROJECT_DIR" || {
        print_error "Failed to change to project directory"
        return 1
    }
    
    # Activate virtual environment
    if ! activate_venv; then
        return 1
    fi
    
    print_status "Running data collection job..."
    python "$SERVICE_SCRIPT" test
    
    if [ $? -eq 0 ]; then
        print_status "Data collection completed successfully"
        return 0
    else
        print_error "Data collection failed"
        return 1
    fi
}

# Function to show recent logs
show_logs() {
    print_header "Recent Service Logs"
    
    if [ -f "$LOG_FILE" ]; then
        print_status "Last 20 lines of log file:"
        echo "----------------------------------------"
        tail -20 "$LOG_FILE"
        echo "----------------------------------------"
    else
        print_warning "Log file not found: $LOG_FILE"
        return 1
    fi
}

# Function to show service statistics
show_stats() {
    print_header "Working Agent-3 Service Statistics"
    
    # Change to project directory
    cd "$PROJECT_DIR" || {
        print_error "Failed to change to project directory"
        return 1
    }
    
    # Activate virtual environment
    if ! activate_venv; then
        return 1
    fi
    
    print_status "Fetching service statistics..."
    python "$SERVICE_SCRIPT" stats
}

# Function to show help
show_help() {
    print_header "Working Agent-3 Cron Service Help"
    echo "Usage: $0 [command]"
    echo ""
    echo "Commands:"
    echo "  start     - Start the Working Agent-3 service"
    echo "  stop      - Stop the Working Agent-3 service"
    echo "  restart   - Restart the Working Agent-3 service"
    echo "  status    - Check service status"
    echo "  collect   - Run data collection manually"
    echo "  logs      - Show recent service logs"
    echo "  stats     - Show service statistics"
    echo "  help      - Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 start"
    echo "  $0 status"
    echo "  $0 collect"
    echo ""
    echo "The service will run data collection every 5 minutes when started."
}

# Main script logic
case "${1:-help}" in
    start)
        start_service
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
    collect)
        run_collection
        ;;
    logs)
        show_logs
        ;;
    stats)
        show_stats
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac

exit $? 