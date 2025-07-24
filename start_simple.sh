#!/bin/bash

# Bangalore City AI Agent - Simple Mode (Node.js Compatible)
# Uses Python frontend server to avoid Node.js compatibility issues

echo "🏙️ Bangalore City AI Agent - Simple Mode"
echo "🐍 Using Python frontend server (Node.js compatible)"
echo "🎭 Demo backend with unlimited queries"
echo ""

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "🔄 Shutting down services..."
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

# Start Python Frontend Server
echo "🐍 Starting Python Frontend Server (Port 3000)..."
cd frontend

echo "🌐 Frontend will be available at http://localhost:3000"
echo ""
echo "🎯 Simple Mode Features:"
echo "   • Works with any Node.js version"
echo "   • No dependency conflicts"
echo "   • Unlimited queries (demo mode)"
echo "   • Clean, functional interface"
echo "   • Instant startup"
echo ""
echo "⏹️  Press Ctrl+C to stop all services"
echo ""

# Start Python frontend server
python simple_server.py

# If we reach here, frontend server was terminated
cleanup 