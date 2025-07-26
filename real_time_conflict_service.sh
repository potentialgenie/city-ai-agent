#!/bin/bash

# Real-Time Conflict Detection Service Manager
# Runs every 10 minutes for instant live updates and notifications

SERVICE_NAME="real_time_conflict_detector"
SCRIPT_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_FILE="$SCRIPT_PATH/${SERVICE_NAME}.pid"
LOG_FILE="$SCRIPT_PATH/${SERVICE_NAME}.log"
PYTHON_SCRIPT="$SCRIPT_PATH/real_time_conflict_detector.py"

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
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}  Real-Time Conflict Detection  ${NC}"
    echo -e "${BLUE}================================${NC}"
}

# Check if virtual environment is activated
check_venv() {
    if [[ "$VIRTUAL_ENV" == "" ]]; then
        print_warning "Virtual environment not detected. Activating..."
        source venv/bin/activate
        if [[ "$VIRTUAL_ENV" == "" ]]; then
            print_error "Failed to activate virtual environment"
            exit 1
        fi
    fi
    print_status "Virtual environment: $VIRTUAL_ENV"
}

# Check if required dependencies are installed
check_dependencies() {
    print_status "Checking dependencies..."
    
    # Check if schedule is installed
    if ! python -c "import schedule" 2>/dev/null; then
        print_warning "Installing schedule..."
        pip install schedule
    fi
    
    # Check if other required packages are installed
    required_packages=("asyncio" "logging" "datetime" "typing" "dataclasses" "enum")
    for package in "${required_packages[@]}"; do
        if ! python -c "import $package" 2>/dev/null; then
            print_warning "Package $package not found, but it should be built-in"
        fi
    done
    
    print_status "Dependencies check completed"
}

# Start the service
start_service() {
    print_header
    print_status "Starting Real-Time Conflict Detection Service..."
    
    check_venv
    check_dependencies
    
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p $PID > /dev/null 2>&1; then
            print_warning "Service is already running (PID: $PID)"
            return
        else
            print_warning "Stale PID file found, removing..."
            rm -f "$PID_FILE"
        fi
    fi
    
    print_status "Starting service in background..."
    print_status "Log file: $LOG_FILE"
    print_status "Check interval: Every 10 minutes"
    
    # Start the service in background
    nohup python "$PYTHON_SCRIPT" > "$LOG_FILE" 2>&1 &
    PID=$!
    echo $PID > "$PID_FILE"
    
    print_status "Service started successfully (PID: $PID)"
    print_status "Monitoring for conflicts every 10 minutes..."
    print_status "Check logs with: tail -f $LOG_FILE"
}

# Stop the service
stop_service() {
    print_header
    print_status "Stopping Real-Time Conflict Detection Service..."
    
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p $PID > /dev/null 2>&1; then
            print_status "Stopping service (PID: $PID)..."
            kill $PID
            
            # Wait for the process to stop
            for i in {1..10}; do
                if ! ps -p $PID > /dev/null 2>&1; then
                    break
                fi
                sleep 1
            done
            
            if ps -p $PID > /dev/null 2>&1; then
                print_warning "Service didn't stop gracefully, force killing..."
                kill -9 $PID
            fi
            
            rm -f "$PID_FILE"
            print_status "Service stopped successfully"
        else
            print_warning "Service is not running"
            rm -f "$PID_FILE"
        fi
    else
        print_warning "PID file not found, service may not be running"
    fi
}

# Restart the service
restart_service() {
    print_header
    print_status "Restarting Real-Time Conflict Detection Service..."
    stop_service
    sleep 2
    start_service
}

# Check service status
status_service() {
    print_header
    
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p $PID > /dev/null 2>&1; then
            print_status "Service is RUNNING (PID: $PID)"
            print_status "Log file: $LOG_FILE"
            
            # Show recent logs
            if [ -f "$LOG_FILE" ]; then
                echo ""
                print_status "Recent logs (last 10 lines):"
                echo "----------------------------------------"
                tail -n 10 "$LOG_FILE"
                echo "----------------------------------------"
            fi
            
            # Show service uptime
            START_TIME=$(ps -o lstart= -p $PID 2>/dev/null)
            if [ ! -z "$START_TIME" ]; then
                print_status "Started at: $START_TIME"
            fi
            
        else
            print_error "Service is NOT RUNNING (stale PID file)"
            rm -f "$PID_FILE"
        fi
    else
        print_warning "Service is NOT RUNNING (no PID file)"
    fi
}

# Show logs
show_logs() {
    print_header
    print_status "Showing Real-Time Conflict Detection logs..."
    
    if [ -f "$LOG_FILE" ]; then
        if [ "$1" = "follow" ]; then
            print_status "Following logs (Ctrl+C to stop)..."
            tail -f "$LOG_FILE"
        else
            print_status "Recent logs (last 50 lines):"
            echo "----------------------------------------"
            tail -n 50 "$LOG_FILE"
            echo "----------------------------------------"
        fi
    else
        print_warning "Log file not found: $LOG_FILE"
    fi
}

# Test the service
test_service() {
    print_header
    print_status "Testing Real-Time Conflict Detection Service..."
    
    check_venv
    check_dependencies
    
    print_status "Running test detection cycle..."
    python -c "
import asyncio
from real_time_conflict_detector import RealTimeConflictDetector
from user_models import UserDatabase

async def test():
    user_db = UserDatabase()
    detector = RealTimeConflictDetector(user_db)
    await detector._run_detection_cycle()
    print('✅ Test completed successfully')

asyncio.run(test())
"
    
    if [ $? -eq 0 ]; then
        print_status "Test completed successfully"
    else
        print_error "Test failed"
    fi
}

# Show configuration
show_config() {
    print_header
    print_status "Real-Time Conflict Detection Configuration:"
    echo ""
    echo "Service Name: $SERVICE_NAME"
    echo "Script Path: $SCRIPT_PATH"
    echo "Python Script: $PYTHON_SCRIPT"
    echo "PID File: $PID_FILE"
    echo "Log File: $LOG_FILE"
    echo ""
    echo "Default Configuration:"
    echo "- Check Interval: Every 10 minutes"
    echo "- Notification Types: Email, In-App"
    echo "- Min Severity: Medium"
    echo "- Max Notifications per Hour: 3"
    echo "- Notification Cooldown: 30 minutes"
    echo ""
    print_status "To modify configuration, edit DEFAULT_CONFIG in $PYTHON_SCRIPT"
}

# Show help
show_help() {
    print_header
    echo "Usage: $0 {start|stop|restart|status|logs|test|config|help}"
    echo ""
    echo "Commands:"
    echo "  start   - Start the real-time conflict detection service"
    echo "  stop    - Stop the service"
    echo "  restart - Restart the service"
    echo "  status  - Show service status and recent logs"
    echo "  logs    - Show recent logs"
    echo "  follow  - Follow logs in real-time"
    echo "  test    - Test the service functionality"
    echo "  config  - Show service configuration"
    echo "  help    - Show this help message"
    echo ""
    echo "Features:"
    echo "  ⏰ Runs every 10 minutes for instant updates"
    echo "  📧 Sends email notifications for conflicts"
    echo "  🔔 Provides in-app notifications"
    echo "  📊 Monitors system-wide conflicts"
    echo "  🚨 Alerts users about schedule conflicts"
    echo ""
    echo "Examples:"
    echo "  $0 start    # Start the service"
    echo "  $0 status   # Check if running"
    echo "  $0 logs     # View recent logs"
    echo "  $0 follow   # Follow logs in real-time"
}

# Main script logic
case "$1" in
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
        status_service
        ;;
    logs)
        show_logs
        ;;
    follow)
        show_logs follow
        ;;
    test)
        test_service
        ;;
    config)
        show_config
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

exit 0 