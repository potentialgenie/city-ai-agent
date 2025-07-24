#!/bin/bash

# Bangalore City AI Agent - Demo Mode Startup
# Uses mock responses to avoid API rate limits

echo "🎭 Starting Bangalore City AI Agent - DEMO MODE"
echo "📝 This mode uses mock responses to avoid API rate limits"
echo "🚀 Perfect for testing the UI without quota restrictions!"
echo ""

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "🔄 Shutting down demo services..."
    kill $(jobs -p) 2>/dev/null
    exit 0
}

# Set up signal handling
trap cleanup SIGINT SIGTERM

# Kill any existing processes on ports
echo "🧹 Cleaning up existing processes..."
lsof -ti:8001 | xargs kill -9 2>/dev/null || true
lsof -ti:3000 | xargs kill -9 2>/dev/null || true

# Start Demo Backend
echo "🎭 Starting Demo Backend (Port 8001)..."
python demo_mode_server.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Check if demo backend is running
if curl -s http://localhost:8001 > /dev/null; then
    echo "✅ Demo Backend is running on http://localhost:8001"
    echo "📊 Demo API Documentation: http://localhost:8001/docs"
else
    echo "❌ Demo Backend failed to start"
    exit 1
fi

echo ""

# Start React Frontend in Demo Mode
echo "🎨 Starting React Frontend in Demo Mode (Port 3000)..."
cd frontend

# Set demo mode environment variable
export REACT_APP_DEMO_MODE=true

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    npm install
fi

echo "🌐 Frontend will be available at http://localhost:3000"
echo "🎯 Demo Mode Features:"
echo "   • Unlimited queries (no rate limits)"
echo "   • Instant responses"
echo "   • Realistic mock data"
echo "   • All UI features working"
echo ""
echo "⏹️  Press Ctrl+C to stop all services"
echo ""

# Start React development server
REACT_APP_DEMO_MODE=true npm start

# If we reach here, npm start was terminated
cleanup 