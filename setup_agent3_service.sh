#!/bin/bash

# Agent-3 Autonomous Service Setup Script
# This script sets up the Agent-3 service for autonomous data collection

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE_NAME="agent3-autonomous"
SERVICE_FILE="$SCRIPT_DIR/agent3-autonomous.service"
CRON_SCRIPT="$SCRIPT_DIR/agent3_cron_service.sh"

echo -e "${BLUE}🚀 Agent-3 Autonomous Service Setup${NC}"
echo "=================================="

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if running as root (for systemd installation)
check_root() {
    if [[ $EUID -eq 0 ]]; then
        print_warning "Running as root - this will install system-wide service"
    else
        print_warning "Not running as root - will install user service"
    fi
}

# Check Python environment
check_python() {
    echo "Checking Python environment..."
    
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version 2>&1)
        print_status "Found Python: $PYTHON_VERSION"
    else
        print_error "Python3 not found. Please install Python 3.8+"
        exit 1
    fi
    
    # Check virtual environment
    if [[ -d "venv" ]]; then
        print_status "Virtual environment found"
        source venv/bin/activate
    else
        print_warning "No virtual environment found. Creating one..."
        python3 -m venv venv
        source venv/bin/activate
    fi
}

# Install Python dependencies
install_dependencies() {
    echo "Installing Python dependencies..."
    
    # Check if requirements.txt exists
    if [[ -f "requirements.txt" ]]; then
        pip install -r requirements.txt
        print_status "Dependencies installed from requirements.txt"
    else
        # Install required packages
        pip install asyncio aiohttp schedule psutil sqlite3 sentence-transformers faiss-cpu google-generativeai google-cloud-aiplatform vertexai feedparser
        print_status "Core dependencies installed"
    fi
}

# Make scripts executable
make_executable() {
    echo "Making scripts executable..."
    
    chmod +x "$CRON_SCRIPT"
    chmod +x "$SCRIPT_DIR/autonomous_agent3_service.py"
    print_status "Scripts made executable"
}

# Setup data directories
setup_directories() {
    echo "Setting up data directories..."
    
    mkdir -p data/autonomous_agent3
    mkdir -p data/vector_db
    mkdir -p logs
    print_status "Data directories created"
}

# Install systemd service (if running as root)
install_systemd_service() {
    if [[ $EUID -eq 0 ]]; then
        echo "Installing systemd service..."
        
        # Copy service file to systemd directory
        cp "$SERVICE_FILE" /etc/systemd/system/
        
        # Reload systemd
        systemctl daemon-reload
        
        # Enable service
        systemctl enable "$SERVICE_NAME"
        
        print_status "Systemd service installed and enabled"
        echo "Use 'systemctl start $SERVICE_NAME' to start the service"
        echo "Use 'systemctl status $SERVICE_NAME' to check status"
    else
        print_warning "Skipping systemd installation (not running as root)"
        echo "To install systemd service, run: sudo $0"
    fi
}

# Setup cron job
setup_cron() {
    echo "Setting up cron job..."
    
    # Check if cron job already exists
    if crontab -l 2>/dev/null | grep -q "agent3_cron_service.sh"; then
        print_warning "Cron job already exists"
    else
        # Add cron job
        (crontab -l 2>/dev/null; echo "*/5 * * * * $CRON_SCRIPT collect") | crontab -
        print_status "Cron job added (runs every 5 minutes)"
    fi
    
    # Add daily restart
    (crontab -l 2>/dev/null; echo "0 0 * * * $CRON_SCRIPT restart") | crontab -
    print_status "Daily restart cron job added"
}

# Test the service
test_service() {
    echo "Testing service..."
    
    # Test single collection run
    if "$CRON_SCRIPT" collect; then
        print_status "Service test successful"
    else
        print_error "Service test failed"
        exit 1
    fi
}

# Show usage instructions
show_instructions() {
    echo ""
    echo -e "${BLUE}📋 Usage Instructions${NC}"
    echo "======================"
    echo ""
    echo "1. Start the service:"
    echo "   $CRON_SCRIPT start"
    echo ""
    echo "2. Check service status:"
    echo "   $CRON_SCRIPT status"
    echo ""
    echo "3. View statistics:"
    echo "   $CRON_SCRIPT stats"
    echo ""
    echo "4. Stop the service:"
    echo "   $CRON_SCRIPT stop"
    echo ""
    echo "5. Run single collection:"
    echo "   $CRON_SCRIPT collect"
    echo ""
    
    if [[ $EUID -eq 0 ]]; then
        echo "6. Systemd service commands:"
        echo "   sudo systemctl start $SERVICE_NAME"
        echo "   sudo systemctl status $SERVICE_NAME"
        echo "   sudo systemctl stop $SERVICE_NAME"
        echo ""
    fi
    
    echo "7. View logs:"
    echo "   tail -f logs/agent3_cron.log"
    echo ""
    echo "8. Monitor cron jobs:"
    echo "   crontab -l"
    echo ""
}

# Main setup function
main() {
    check_root
    check_python
    install_dependencies
    make_executable
    setup_directories
    install_systemd_service
    setup_cron
    test_service
    show_instructions
    
    echo -e "${GREEN}🎉 Agent-3 Autonomous Service setup completed!${NC}"
}

# Run main function
main "$@" 