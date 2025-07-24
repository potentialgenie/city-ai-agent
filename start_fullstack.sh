#!/bin/bash

# Bangalore City AI Agent - Full Stack Startup Script

echo "🏙️ Starting Bangalore City AI Agent Full Stack..."
echo ""

# Check if Python virtual environment is activated
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "⚠️  Warning: No virtual environment detected. Consider activating your venv first."
    echo "   Run: source venv/bin/activate"
    echo ""
fi

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "🔄 Shutting down services..."
    kill $(jobs -p) 2>/dev/null
    exit 0
}

# Set up signal handling
trap cleanup SIGINT SIGTERM

# Kill any existing processes on ports first
echo "🧹 Cleaning up existing processes..."
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
lsof -ti:3000 | xargs kill -9 2>/dev/null || true

# Start FastAPI Backend
echo "🚀 Starting FastAPI Backend (Port 8000)..."
python api_server.py &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Check if backend is running
if curl -s http://localhost:8000 > /dev/null; then
    echo "✅ Backend is running on http://localhost:8000"
    echo "📊 API Documentation: http://localhost:8000/docs"
else
    echo "❌ Backend failed to start (possibly port conflict)"
    echo "💡 Tip: Try demo mode instead: ./start_demo.sh"
    exit 1
fi

echo ""

# Start React Frontend
echo "🎨 Starting React Frontend (Port 3000)..."
cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    npm install
fi

echo "🌐 Frontend will be available at http://localhost:3000"
echo ""
echo "🎯 Ready to test! Open http://localhost:3000 in your browser"
echo "⏹️  Press Ctrl+C to stop all services"
echo ""

# Start React development server
npm start

# If we reach here, npm start was terminated
cleanup 