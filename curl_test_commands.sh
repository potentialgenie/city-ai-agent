#!/bin/bash

echo "🚀 Agent-1 API Testing with curl"
echo "================================="
echo "Make sure backend is running: python api_server.py"
echo ""

# Health check
echo "🔍 1. Health Check:"
curl -X GET "http://localhost:8000/" | jq .
echo ""

# Agent-1 Query Tests
echo "🤖 2. Agent-1 Query - Weather:"
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the weather in Bangalore today?"}' | jq .
echo ""

echo "🤖 3. Agent-1 Query - Restaurants:" 
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "Find good restaurants near Koramangala"}' | jq .
echo ""

echo "🤖 4. Agent-1 Query - Traffic:"
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "How is the traffic to Electronic City?"}' | jq .
echo ""

# Direct Tool Tests
echo "🛠️  5. Direct Weather Tool:"
curl -X GET "http://localhost:8000/api/v1/weather/Bangalore" | jq .
echo ""

echo "🛠️  6. Direct Traffic Tool:"
curl -X GET "http://localhost:8000/api/v1/traffic/Koramangala" | jq .
echo ""

echo "🛠️  7. Direct Places Tool:"
curl -X GET "http://localhost:8000/api/v1/places/restaurant/Indiranagar" | jq .
echo ""

echo "✅ All curl tests completed!"
echo ""
echo "💡 For interactive testing:"
echo "   • Swagger UI: http://localhost:8000/docs"
echo "   • Python script: python test_agent1_api.py" 