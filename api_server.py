#!/usr/bin/env python3
"""
FastAPI Backend for Bangalore City AI Agent System
Exposes Agent-1 and Agent-2 functionality through REST API endpoints
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import uvicorn
import logging
from datetime import datetime
import asyncio
import json

# Import our agents and services
from agents.agent1 import query_agent # Using Agent-3 instead of Agent-2
from agents.travel_planning_agent import travel_agent, TravelRequest

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="Bangalore City AI Agent API",
    description="REST API for Bangalore City AI Agent System with real-time data processing",
    version="1.0.0"
)

# Configure CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class QueryRequest(BaseModel):
    question: str
    context: Optional[Dict[str, Any]] = None

class QueryResponse(BaseModel):
    status: str
    response: str
    query: str
    agent: str
    timestamp: str
    tools_used: Optional[List[str]] = None
    error: Optional[str] = None

class DataProcessingRequest(BaseModel):
    data: Dict[str, Any]

class DataProcessingResponse(BaseModel):
    status: str
    decision: str
    credibility_score: float
    agent: str
    timestamp: str
    error: Optional[str] = None

class Agent2TestRequest(BaseModel):
    location: Optional[str] = "Bangalore"
    count: Optional[int] = 5
    
class Agent2TestResponse(BaseModel):
    status: str
    total_fetched: int
    processed_count: int
    new_summaries: int
    duplicates_found: int
    fact_check_results: List[Dict[str, Any]]
    location_docs_updated: List[str]
    agent: str
    timestamp: str
    execution_time_seconds: float
    error: Optional[str] = None

class VectorSearchRequest(BaseModel):
    input_text: str
    top_k: Optional[int] = 10
    similarity_threshold: Optional[float] = 0.5

class VectorSearchResponse(BaseModel):
    status: str
    input_query: str
    total_similar_docs: Optional[int] = 0
    locations_found: Optional[List[str]] = []
    location_summaries: Optional[Dict[str, Any]] = {}
    agent: str
    timestamp: str
    error: Optional[str] = None

class ServiceStatusResponse(BaseModel):
    service_status: str
    fetch_interval: int
    last_fetch_time: Optional[str]
    fetch_cycle_count: int
    vector_store_stats: Dict[str, Any]
    timestamp: str

class TravelPlanningRequest(BaseModel):
    source: str
    destination: str
    start_time: str
    events: Optional[List[str]] = []

class TravelPlanningResponse(BaseModel):
    status: str
    source: str
    destination: str
    departure_time: str
    arrival_time: str
    travel_duration: str
    route_summary: str
    weather_conditions: Dict[str, Any]
    events_along_route: List[Dict[str, Any]]
    recommendations: List[str]
    timeline: List[Dict[str, str]]
    total_score: float
    timestamp: str
    error: Optional[str] = None

# Health check endpoint
@app.get("/")
async def root():
    return {
        "message": "Bangalore City AI Agent API",
        "status": "operational",
        "timestamp": datetime.now().isoformat(),
        "endpoints": {
            "query": "/api/v1/query",
            "process_data": "/api/v1/process-data",
            "vector_search": "/api/v1/vector-search",
            "service_status": "/api/v1/service/status",
            "travel_planning": "/api/v1/travel/plan",
            "weather": "/api/v1/weather/{location}",
            "traffic": "/api/v1/traffic/{area}",
            "places": "/api/v1/places/{place_type}/{location}"
        }
    }

# Agent-1 Query Endpoint
@app.post("/api/v1/query", response_model=QueryResponse)
async def query_agent_endpoint(request: QueryRequest):
    """
    Query Agent-1 with a natural language question about Bangalore
    """
    try:
        logger.info(f"Received query: {request.question}")
        
        # Process query through Agent-1
        result = query_agent.query(request.question, request.context)
        
        response = QueryResponse(
            status=result["status"],
            response=result.get("response", ""),
            query=result["query"],
            agent=result["agent"],
            timestamp=datetime.now().isoformat(),
            tools_used=result.get("tools_used", []),
            error=result.get("error")
        )
        
        logger.info(f"Query processed successfully: {request.question[:50]}...")
        return response
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        error_response = QueryResponse(
            status="error",
            response=f"An error occurred: {str(e)}",
            query=request.question,
            agent="Agent-1 (Enhanced Hybrid Agent)",
            timestamp=datetime.now().isoformat(),
            error=str(e)
        )
        return error_response

# Agent-2 Master Endpoint for End-to-End Testing
@app.get("/api/v1/agent2/test-workflow", response_model=Agent2TestResponse)
async def agent2_test_workflow():
    """
    Master endpoint to test Agent-2 end-to-end workflow:
    1. Fetch data from News API
    2. Process with Agent-2: structure → duplicate check → fact check → summarize
    3. Update location documents
    """
    import time
    start_time = time.time()
    
    try:
        logger.info("Starting Agent-2 test workflow - fetching Bangalore news")
        
        # Step 1: Fetch data from Multi-Source News API
        from real_apis.multi_news_api import MultiNewsAPI
        import random
        
        multi_news_api = MultiNewsAPI()
        
        # Random location selection to avoid starvation
        bangalore_areas = [
            "Koramangala", "Indiranagar", "Whitefield", "Electronic City",
            "Jayanagar", "Banashankari", "HSR Layout", "Marathahalli",
            "Hebbal", "Silk Board", "BTM Layout", "JP Nagar", "Rajajinagar",
            "Malleswaram", "MG Road", "Brigade Road", "Commercial Street",
            "Lalbagh", "Cubbon Park", "Chinnaswamy Stadium", "Kempegowda Airport"
        ]
        
        # Pick 2 random areas for each request to ensure diversity
        selected_areas = random.sample(bangalore_areas, 2)
        
        logger.info(f"Fetching multi-source news for areas: {selected_areas[0]}, {selected_areas[1]}")
        news_data = multi_news_api.fetch_multi_source_news(selected_areas, max_articles=15)
        
        total_fetched = len(news_data.get("articles", []))
        logger.info(f"Fetched {total_fetched} news articles from News API")
        
        # Step 2: Prepare all articles for batch processing
        articles_to_process = []
        for article in news_data.get("articles", []):
            try:
                # Prepare raw data for Agent-2
                raw_data = {
                    "id": article.get("article_id", f"news_{len(articles_to_process)}"),
                    "content": f"{article.get('title', '')} {article.get('description', '')}",
                    "username": article.get("source", {}).get("name", "unknown"),
                    "timestamp": article.get("published_at", datetime.now().isoformat()),
                    "source": article.get("source", {}).get("type", "NEWS_API"),
                    "url": article.get("url", ""),
                    "title": article.get("title", ""),
                    "description": article.get("description", ""),
                    "engagement": {
                        "relevance_score": article.get("relevance_score", 1.0)
                    }
                }
                articles_to_process.append(raw_data)
            except Exception as e:
                logger.error(f"Error preparing article {article.get('url', 'unknown')}: {e}")
                continue
        
        # Step 3: Process all articles in batch using location-based grouping
        logger.info(f"Starting batch processing for {len(articles_to_process)} articles")
        
        # Debug: Print first article
        if articles_to_process:
            logger.info(f"First article: {articles_to_process[0]}")
        
        batch_results = data_processing_agent.batch_process(articles_to_process)
        logger.info(f"Batch processing completed. Results: {len(batch_results)} items")
        
        # Debug: Print first few results
        for i, result in enumerate(batch_results[:3]):
            logger.info(f"Result {i}: {result}")
        
        # If no results, try individual processing as fallback
        if not batch_results:
            logger.warning("No batch results, trying individual processing...")
            batch_results = []
            for article in articles_to_process[:2]:  # Process first 2 as fallback
                try:
                    result = data_processing_agent.process_data(article)
                    batch_results.append(result)
                    logger.info(f"Individual result: {result}")
                except Exception as e:
                    logger.error(f"Error in individual processing: {e}")
        
        # Step 4: Process batch results
        processed_count = 0
        new_summaries = 0
        duplicates_found = 0
        fact_check_results = []
        location_docs_updated = []
        
        for result in batch_results:
            logger.info(f"Processing result: {result.get('status')} - Decision: {result.get('decision')} - Score: {result.get('credibility_score')}")
            
            if result["status"] == "success":
                processed_count += 1
                
                # Track results
                if result.get("decision") == "accept":
                    new_summaries += 1
                    logger.info(f"✅ Accepted article: {result.get('location')} - {result.get('summary', '')[:50]}...")
                    if result.get("location_updated"):
                        location = result.get("location", "Unknown")
                        if location not in location_docs_updated:
                            location_docs_updated.append(location)
                            logger.info(f"📄 Updated location document: {location}")
                elif result.get("decision") == "duplicate":
                    duplicates_found += 1
                    logger.info(f"🔄 Duplicate found: {result.get('location')}")
                else:
                    logger.info(f"❌ Rejected: {result.get('location')} - Score: {result.get('credibility_score')}")
                
                # Store fact check result
                fact_check_results.append({
                    "data_id": result.get("original_data", {}).get("id", "unknown"),
                    "decision": result.get("decision", "unknown"),
                    "credibility_score": result.get("credibility_score", 0.0),
                    "location": result.get("location", "Unknown"),
                    "summary": result.get("summary", "")[:100] + "..." if result.get("summary") else None
                })
            else:
                logger.error(f"❌ Failed result: {result.get('error', 'Unknown error')}")
        
        execution_time = time.time() - start_time
        
        response = Agent2TestResponse(
            status="success",
            total_fetched=total_fetched,
            processed_count=processed_count,
            new_summaries=new_summaries,
            duplicates_found=duplicates_found,
            fact_check_results=fact_check_results,
            location_docs_updated=location_docs_updated,
            agent="Agent-2 (Data Processing Agent)",
            timestamp=datetime.now().isoformat(),
            execution_time_seconds=round(execution_time, 2)
        )
        
        logger.info(f"Agent-2 workflow completed: {processed_count}/{total_fetched} processed, {new_summaries} new summaries")
        return response
        
    except Exception as e:
        execution_time = time.time() - start_time
        logger.error(f"Error in Agent-2 workflow: {e}")
        
        error_response = Agent2TestResponse(
            status="error",
            total_fetched=0,
            processed_count=0,
            new_summaries=0,
            duplicates_found=0,
            fact_check_results=[],
            location_docs_updated=[],
            agent="Agent-2 (Data Processing Agent)",
            timestamp=datetime.now().isoformat(),
            execution_time_seconds=round(execution_time, 2),
            error=str(e)
        )
        return error_response

# Agent-2 Process Single Data Endpoint
@app.post("/api/v1/process-data", response_model=DataProcessingResponse)
async def process_data_endpoint(request: DataProcessingRequest):
    """
    Process data through Agent-2 for fact-checking and verification
    """
    try:
        logger.info(f"Processing data: {request.data.get('id', 'unknown')}")
        
        # Process data through Agent-2
        result = data_processing_agent.process_data(request.data)
        
        response = DataProcessingResponse(
            status=result["status"],
            decision=result.get("decision", "unknown"),
            credibility_score=result.get("credibility_score", 0.0),
            agent=result["agent"],
            timestamp=datetime.now().isoformat(),
            error=result.get("error")
        )
        
        logger.info(f"Data processed: {result.get('decision', 'unknown')}")
        return response
        
    except Exception as e:
        logger.error(f"Error processing data: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing data: {str(e)}"
        )

# Agent-2 Vector Search and Summarization Endpoint
@app.post("/api/v1/vector-search", response_model=VectorSearchResponse)
async def vector_search_endpoint(request: VectorSearchRequest):
    """
    Vectorize input, find similar documents, separate by location, and summarize using LLM
    """
    try:
        logger.info(f"Vector search for: {request.input_text[:50]}...")
        
        # Process through Agent-2's new vector search functionality
        result = data_processing_agent.vectorize_and_summarize_by_location(
            input_text=request.input_text,
            top_k=request.top_k,
            similarity_threshold=request.similarity_threshold
        )
        
        response = VectorSearchResponse(
            status=result["status"],
            input_query=result["input_query"],
            total_similar_docs=result.get("total_similar_docs", 0),
            locations_found=result.get("locations_found", []),
            location_summaries=result.get("location_summaries", {}),
            agent=result["agent"],
            timestamp=datetime.now().isoformat(),
            error=result.get("error")
        )
        
        logger.info(f"Vector search completed: {len(result.get('locations_found', []))} locations found")
        return response
        
    except Exception as e:
        logger.error(f"Error in vector search: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error in vector search: {str(e)}"
        )

# Travel Planning Endpoint
@app.post("/api/v1/travel/plan", response_model=TravelPlanningResponse)
async def plan_travel(request: TravelPlanningRequest):
    """
    Create a comprehensive travel plan with route analysis, weather, and events
    """
    try:
        logger.info(f"Planning travel: {request.source} → {request.destination}")
        
        # Create travel request
        travel_request = TravelRequest(
            source=request.source,
            destination=request.destination,
            start_time=request.start_time,
            events=request.events
        )
        
        # Get travel plan from agent
        travel_plan = travel_agent.plan_journey(travel_request)
        
        response = TravelPlanningResponse(
            status="success",
            source=travel_plan.source,
            destination=travel_plan.destination,
            departure_time=travel_plan.departure_time,
            arrival_time=travel_plan.arrival_time,
            travel_duration=travel_plan.travel_duration,
            route_summary=travel_plan.route_summary,
            weather_conditions=travel_plan.weather_conditions,
            events_along_route=travel_plan.events_along_route,
            recommendations=travel_plan.recommendations,
            timeline=travel_plan.timeline,
            total_score=travel_plan.total_score,
            timestamp=datetime.now().isoformat()
        )
        
        logger.info(f"Travel plan created successfully: {travel_plan.total_score:.2f} score")
        return response
        
    except Exception as e:
        logger.error(f"Error in travel planning: {e}")
        
        error_response = TravelPlanningResponse(
            status="error",
            source=request.source,
            destination=request.destination,
            departure_time="TBD",
            arrival_time="TBD",
            travel_duration="TBD",
            route_summary="Planning failed",
            weather_conditions={"error": str(e)},
            events_along_route=[],
            recommendations=["Please try again or contact support"],
            timeline=[],
            total_score=0.0,
            timestamp=datetime.now().isoformat(),
            error=str(e)
        )
        return error_response

# Service Management Endpoints
@app.get("/api/v1/service/status", response_model=ServiceStatusResponse)
async def get_service_status():
    """Get current status of the data service"""
    try:
        stats = data_service.get_service_stats()
        
        response = ServiceStatusResponse(
            service_status=stats["service_status"],
            fetch_interval=stats["fetch_interval"],
            last_fetch_time=stats.get("last_fetch_time"),
            fetch_cycle_count=stats["fetch_cycle_count"],
            vector_store_stats=stats["vector_store_stats"],
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/service/start")
async def start_service(background_tasks: BackgroundTasks):
    """Start the data service"""
    try:
        data_service.start_service()
        return {
            "message": "Data service started successfully",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/service/stop")
async def stop_service():
    """Stop the data service"""
    try:
        data_service.stop_service()
        return {
            "message": "Data service stopped successfully",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/service/manual-fetch")
async def manual_fetch():
    """Trigger manual data fetch"""
    try:
        result = data_service.manual_fetch()
        return {
            "message": "Manual fetch completed",
            "stats": result,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Conversation Management
@app.delete("/api/v1/conversation/reset")
async def reset_conversation():
    """Reset Agent-1 conversation memory"""
    try:
        query_agent.reset_conversation()
        return {
            "message": "Conversation reset successfully",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/conversation/history")
async def get_conversation_history():
    """Get Agent-1 conversation history"""
    try:
        history = query_agent.get_conversation_history()
        return {
            "history": history,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# WebSocket endpoint for real-time updates (optional)
from fastapi import WebSocket, WebSocketDisconnect

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                self.disconnect(connection)

manager = ConnectionManager()

@app.websocket("/ws/updates")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and send periodic updates
            await asyncio.sleep(30)
            await websocket.send_text(json.dumps({
                "type": "heartbeat",
                "timestamp": datetime.now().isoformat()
            }))
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    print("🚀 Starting Bangalore City AI Agent API Server...")
    print("📊 API Documentation: http://localhost:8000/docs")
    print("🏙️ Agent endpoints ready for frontend integration")
    
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 