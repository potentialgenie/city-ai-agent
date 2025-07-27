#!/usr/bin/env python3
"""
FastAPI Backend for Bangalore City AI Agent System
Exposes Agent-1, Agent-2, and Agent-3 functionality through REST API endpoints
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
import threading
import time

# Import our agents and services
from agents.agent1 import query_agent
from agents.travel_planning_agent import travel_agent, TravelRequest

# Import working_agent3_service components
try:
    from working_agent3_service import WorkingAutonomousAgent3Service
    AGENT3_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Agent-3 not available: {e}")
    AGENT3_AVAILABLE = False

# Import real-time conflict detector components
try:
    from real_time_conflict_detector import RealTimeConflictDetector
    from user_models import UserDatabase
    CONFLICT_DETECTOR_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Conflict detector not available: {e}")
    CONFLICT_DETECTOR_AVAILABLE = False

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

# Global service instances
agent3_service = None
agent3_service_lock = threading.Lock()

conflict_detector = None
conflict_detector_lock = threading.Lock()
conflict_detector_task = None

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

# Agent-3 specific models
class Agent3StatusResponse(BaseModel):
    service_status: str
    is_running: bool
    total_runs: int
    successful_runs: int
    failed_runs: int
    total_articles_collected: int
    total_articles_processed: int
    total_articles_stored: int
    bangalore_articles: int
    future_events: int
    last_run_time: Optional[str]
    last_run_duration: float
    last_error: Optional[str]
    uptime_seconds: float
    vector_db_stats: Dict[str, Any]
    timestamp: str

class Agent3StartRequest(BaseModel):
    auto_start: Optional[bool] = True

class Agent3StopRequest(BaseModel):
    force: Optional[bool] = False

class Agent3SearchRequest(BaseModel):
    query: str
    limit: Optional[int] = 10
    search_type: Optional[str] = "general"  # general, bangalore, events, positive, negative, neutral

class Agent3SearchResponse(BaseModel):
    status: str
    query: str
    search_type: str
    results: List[Dict[str, Any]]
    total_found: int
    timestamp: str
    error: Optional[str] = None

class Agent3ManualFetchResponse(BaseModel):
    status: str
    collected: int
    processed: int
    stored: int
    bangalore_articles: int
    future_events: int
    execution_time: float
    error: Optional[str] = None
    timestamp: str
    note: Optional[str] = None

# Conflict Detector Models
class ConflictDetectorStatusResponse(BaseModel):
    service_status: str
    is_running: bool
    check_interval_minutes: int
    last_run_time: Optional[str]
    total_conflicts_detected: int
    total_notifications_sent: int
    notification_enabled: bool
    email_enabled: bool
    sms_enabled: bool
    push_enabled: bool
    in_app_enabled: bool
    uptime_seconds: float
    timestamp: str

class ConflictDetectorStartRequest(BaseModel):
    auto_start: Optional[bool] = True
    check_interval_minutes: Optional[int] = 10

class ConflictDetectorStopRequest(BaseModel):
    force: Optional[bool] = False

class ConflictDetectorManualRunResponse(BaseModel):
    status: str
    conflicts_detected: int
    new_conflicts: int
    notifications_sent: int
    execution_time: float
    error: Optional[str] = None
    timestamp: str

# Health check endpoint
@app.get("/")
async def root():
    return {
        "message": "Bangalore City AI Agent API",
        "status": "operational",
        "timestamp": datetime.now().isoformat(),
        "agents": {
            "agent1": "available",
            "agent2": "available", 
            "agent3": "available" if AGENT3_AVAILABLE else "unavailable",
            "conflict_detector": "available" if CONFLICT_DETECTOR_AVAILABLE else "unavailable"
        },
        "endpoints": {
            "query": "/api/v1/query",
            "process_data": "/api/v1/process-data",
            "vector_search": "/api/v1/vector-search",
            "service_status": "/api/v1/service/status",
            "travel_planning": "/api/v1/travel/plan",
            "agent3_status": "/api/v1/agent3/status",
            "agent3_start": "/api/v1/agent3/start",
            "agent3_stop": "/api/v1/agent3/stop",
            "agent3_search": "/api/v1/agent3/search",
            "agent3_search_sentiment": "/api/v1/agent3/search/sentiment",
            "agent3_articles_sentiment": "/api/v1/agent3/articles/sentiment/{sentiment_type}",
            "agent3_articles_category": "/api/v1/agent3/articles/category/{category}",
            "agent3_articles_all": "/api/v1/agent3/articles/all",
            "agent3_manual_fetch": "/api/v1/agent3/manual-fetch",
            "conflict_detector_status": "/api/v1/conflict-detector/status",
            "conflict_detector_start": "/api/v1/conflict-detector/start",
            "conflict_detector_stop": "/api/v1/conflict-detector/stop",
            "conflict_detector_manual_run": "/api/v1/conflict-detector/manual-run",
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
        
        # Placeholder for Agent-2 data processing (not implemented yet)
        batch_results = []
        for article in articles_to_process:
            batch_results.append({
                "status": "success",
                "decision": "accept",
                "credibility_score": 0.7,
                "location": "Bangalore",
                "summary": f"Processed: {article.get('title', 'Unknown')}",
                "original_data": article
            })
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
        # Placeholder for Agent-2 data processing (not implemented yet)
        result = {
            "status": "success",
            "decision": "accept",
            "credibility_score": 0.7,
            "agent": "Agent-2 (Data Processing Agent)",
            "location": "Bangalore",
            "summary": f"Processed: {request.data.get('id', 'Unknown')}"
        }
        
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
        # Placeholder for Agent-2 vector search (not implemented yet)
        result = {
            "status": "success",
            "input_query": request.input_text,
            "total_similar_docs": 0,
            "locations_found": ["Bangalore"],
            "location_summaries": {
                "Bangalore": f"Summary for: {request.input_text}"
            },
            "agent": "Agent-2 (Data Processing Agent)"
        }
        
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
        # Placeholder for data service stats (not implemented yet)
        stats = {
            "service_status": "stopped",
            "fetch_interval": 300,
            "last_fetch_time": None,
            "fetch_cycle_count": 0,
            "vector_store_stats": {"total_articles": 0, "categories": 0}
        }
        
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
        # Placeholder for data service start (not implemented yet)
        pass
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
        # Placeholder for data service stop (not implemented yet)
        pass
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
        # Placeholder for data service manual fetch (not implemented yet)
        result = {"status": "success", "articles_fetched": 0}
        return {
            "message": "Manual fetch completed",
            "stats": result,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Agent-3 Service Management Functions
def get_agent3_service():
    """Get or create Agent-3 service instance with thread safety"""
    global agent3_service
    
    with agent3_service_lock:
        if agent3_service is None and AGENT3_AVAILABLE:
            try:
                agent3_service = WorkingAutonomousAgent3Service()
                logger.info("Agent-3 service instance created")
            except Exception as e:
                logger.error(f"Error creating Agent-3 service: {e}")
                return None
        return agent3_service

async def start_agent3_service_async():
    """Start Agent-3 service asynchronously in background"""
    service = get_agent3_service()
    if not service:
        logger.error("Agent-3 service not available")
        return False
    
    try:
        # Start service without timeout since it runs in background
        await service.start_service()
        logger.info("Agent-3 service started successfully in background")
        return True
    except Exception as e:
        logger.error(f"Error starting Agent-3 service in background: {e}")
        return False

async def stop_agent3_service_async():
    """Stop Agent-3 service asynchronously with timeout protection"""
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not available")
    
    try:
        # Stop service with timeout protection
        await asyncio.wait_for(service.stop_service(), timeout=30.0)
        return True
    except asyncio.TimeoutError:
        logger.error("Timeout stopping Agent-3 service")
        raise HTTPException(status_code=408, detail="Timeout stopping Agent-3 service")
    except Exception as e:
        logger.error(f"Error stopping Agent-3 service: {e}")
        raise HTTPException(status_code=500, detail=f"Error stopping Agent-3 service: {str(e)}")

# Conflict Detector helper functions
def get_conflict_detector():
    """Get the global conflict detector instance"""
    global conflict_detector
    return conflict_detector

async def start_conflict_detector_async(check_interval_minutes: int = 10):
    """Start conflict detector service asynchronously"""
    global conflict_detector, conflict_detector_task
    
    if not CONFLICT_DETECTOR_AVAILABLE:
        logger.error("Conflict detector not available")
        return False
    
    with conflict_detector_lock:
        if conflict_detector is None:
            try:
                # Initialize user database and conflict detector
                user_db = UserDatabase()
                conflict_detector = RealTimeConflictDetector(user_db)
                conflict_detector.config['check_interval_minutes'] = check_interval_minutes
                
                # Start the conflict detector in a background task
                conflict_detector_task = asyncio.create_task(
                    conflict_detector.start_real_time_detection()
                )
                
                logger.info("Conflict detector started successfully")
                return True
            except Exception as e:
                logger.error(f"Error starting conflict detector: {e}")
                return False
        return True

async def stop_conflict_detector_async():
    """Stop conflict detector service asynchronously"""
    global conflict_detector, conflict_detector_task
    
    with conflict_detector_lock:
        if conflict_detector_task and not conflict_detector_task.done():
            try:
                conflict_detector_task.cancel()
                await conflict_detector_task
                conflict_detector = None
                conflict_detector_task = None
                logger.info("Conflict detector stopped successfully")
                return True
            except asyncio.CancelledError:
                logger.info("Conflict detector task cancelled")
                return True
            except Exception as e:
                logger.error(f"Error stopping conflict detector: {e}")
                return False
        return True

# Agent-3 Endpoints
@app.get("/api/v1/agent3/status", response_model=Agent3StatusResponse)
async def get_agent3_status():
    """Get Agent-3 service status"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        stats = service.get_service_stats()
        
        response = Agent3StatusResponse(
            service_status=stats.get("service_status", "unknown"),
            is_running=stats.get("service_status") == "running",
            total_runs=stats.get("total_runs", 0),
            successful_runs=stats.get("successful_runs", 0),
            failed_runs=stats.get("failed_runs", 0),
            total_articles_collected=stats.get("total_articles_collected", 0),
            total_articles_processed=stats.get("total_articles_processed", 0),
            total_articles_stored=stats.get("total_articles_stored", 0),
            bangalore_articles=stats.get("bangalore_articles", 0),
            future_events=stats.get("future_events", 0),
            last_run_time=stats.get("last_run_time"),
            last_run_duration=stats.get("last_run_duration", 0.0),
            last_error=stats.get("last_error"),
            uptime_seconds=stats.get("uptime_seconds", 0.0),
            vector_db_stats=stats.get("vector_db_stats", {}),
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error getting Agent-3 status: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting Agent-3 status: {str(e)}")

@app.post("/api/v1/agent3/start")
async def start_agent3_service(request: Agent3StartRequest, background_tasks: BackgroundTasks):
    """Start Agent-3 service and conflict detector as background tasks"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    try:
        # Add Agent-3 service start to background tasks
        background_tasks.add_task(start_agent3_service_async)
        
        # Add conflict detector start to background tasks if available
        conflict_detector_started = False
        if CONFLICT_DETECTOR_AVAILABLE:
            background_tasks.add_task(start_conflict_detector_async)
            conflict_detector_started = True
            logger.info("Conflict detector start added to background tasks")
        
        return {
            "message": "Agent-3 service starting in background",
            "conflict_detector_started": conflict_detector_started,
            "auto_start": request.auto_start,
            "timestamp": datetime.now().isoformat(),
            "note": "Check status endpoint to monitor startup progress"
        }
        
    except Exception as e:
        logger.error(f"Error scheduling Agent-3 service start: {e}")
        raise HTTPException(status_code=500, detail=f"Error scheduling Agent-3 service start: {str(e)}")

@app.post("/api/v1/agent3/stop")
async def stop_agent3_service(request: Agent3StopRequest):
    """Stop Agent-3 service and conflict detector synchronously"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    try:
        # Stop Agent-3 service synchronously
        await stop_agent3_service_async()
        
        # Stop conflict detector if available
        conflict_detector_stopped = False
        if CONFLICT_DETECTOR_AVAILABLE:
            try:
                await stop_conflict_detector_async()
                conflict_detector_stopped = True
                logger.info("Conflict detector stopped successfully with Agent-3")
            except Exception as e:
                logger.warning(f"Failed to stop conflict detector: {e}")
        
        return {
            "message": "Agent-3 service stopped successfully",
            "conflict_detector_stopped": conflict_detector_stopped,
            "force": request.force,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error stopping Agent-3 service: {e}")
        raise HTTPException(status_code=500, detail=f"Error stopping Agent-3 service: {str(e)}")

@app.post("/api/v1/agent3/search", response_model=Agent3SearchResponse)
async def search_agent3_articles(request: Agent3SearchRequest):
    """Search articles in Agent-3 vector database"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Perform search based on type
        if request.search_type == "bangalore":
            results = service.search_bangalore_articles(limit=request.limit)
        elif request.search_type == "events":
            results = service.search_future_events(limit=request.limit)
        elif request.search_type in ["positive", "negative", "neutral"]:
            results = service.search_by_sentiment(request.search_type, limit=request.limit)
        else:
            results = service.get_recent_articles(limit=request.limit)
        
        response = Agent3SearchResponse(
            status="success",
            query=request.query,
            search_type=request.search_type,
            results=results,
            total_found=len(results),
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error searching Agent-3 articles: {e}")
        raise HTTPException(status_code=500, detail=f"Error searching articles: {str(e)}")

@app.post("/api/v1/agent3/search/sentiment", response_model=Agent3SearchResponse)
async def search_agent3_articles_by_sentiment(request: Agent3SearchRequest):
    """Search articles in Agent-3 vector database by sentiment"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Validate sentiment type
        valid_sentiments = ["positive", "negative", "neutral"]
        if request.search_type not in valid_sentiments:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid sentiment type. Must be one of: {', '.join(valid_sentiments)}"
            )
        
        # Perform sentiment-based search
        results = service.search_by_sentiment(request.search_type, limit=request.limit)
        
        response = Agent3SearchResponse(
            status="success",
            query=request.query,
            search_type=f"sentiment_{request.search_type}",
            results=results,
            total_found=len(results),
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching Agent-3 articles by sentiment: {e}")
        raise HTTPException(status_code=500, detail=f"Error searching articles by sentiment: {str(e)}")

# Direct SQLite Database Query Endpoints
@app.get("/api/v1/agent3/articles/sentiment/{sentiment_type}")
async def get_articles_by_sentiment(sentiment_type: str, limit: int = 10):
    """Direct SQLite query for articles by sentiment"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Validate sentiment type
        valid_sentiments = ["positive", "negative", "neutral"]
        if sentiment_type.lower() not in valid_sentiments:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid sentiment type. Must be one of: {', '.join(valid_sentiments)}"
            )
        
        # Direct database query
        results = service.query_articles_by_sentiment(sentiment_type.lower(), limit)
        
        return {
            "status": "success",
            "sentiment_type": sentiment_type,
            "limit": limit,
            "total_found": len(results),
            "articles": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error querying articles by sentiment: {e}")
        raise HTTPException(status_code=500, detail=f"Error querying articles: {str(e)}")

@app.get("/api/v1/agent3/articles/category/{category}")
async def get_articles_by_category(category: str, limit: int = 10):
    """Direct SQLite query for articles by category"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Direct database query
        results = service.query_articles_by_category(category, limit)
        
        return {
            "status": "success",
            "category": category,
            "limit": limit,
            "total_found": len(results),
            "articles": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error querying articles by category: {e}")
        raise HTTPException(status_code=500, detail=f"Error querying articles: {str(e)}")

@app.get("/api/v1/agent3/articles/all")
async def get_all_articles(limit: int = 10, offset: int = 0):
    """Direct SQLite query for all articles with pagination"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Direct database query
        results = service.get_all_articles_direct(limit, offset)
        
        return {
            "status": "success",
            "limit": limit,
            "offset": offset,
            "total_found": len(results),
            "articles": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error querying all articles: {e}")
        raise HTTPException(status_code=500, detail=f"Error querying articles: {str(e)}")

@app.get("/api/v1/agent3/articles/mood/{mood_type}")
async def get_articles_by_mood(mood_type: str, limit: int = 10):
    """Get articles by mood type"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    # Validate mood type
    valid_moods = [
        "joyful", "excited", "grateful", "optimistic", "proud", "relieved", "inspired", "peaceful",
        "frustrated", "angry", "sad", "worried", "disappointed", "confused", "anxious", "exhausted",
        "curious", "surprised", "indifferent", "focused", "calm"
    ]
    
    if mood_type.lower() not in valid_moods:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid mood type. Must be one of: {', '.join(valid_moods)}"
        )
    
    try:
        # Direct database query
        results = service.query_articles_by_mood(mood_type.lower(), limit)
        
        return {
            "status": "success",
            "mood_type": mood_type.lower(),
            "limit": limit,
            "total_found": len(results),
            "articles": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error querying articles by mood: {e}")
        raise HTTPException(status_code=500, detail=f"Error querying articles: {str(e)}")

@app.post("/api/v1/agent3/manual-fetch", response_model=Agent3ManualFetchResponse)
async def manual_fetch_agent3_data(background_tasks: BackgroundTasks):
    """Trigger manual data fetch for Agent-3 as background task"""
    if not AGENT3_AVAILABLE:
        raise HTTPException(status_code=503, detail="Agent-3 service not available")
    
    service = get_agent3_service()
    if not service:
        raise HTTPException(status_code=500, detail="Agent-3 service not initialized")
    
    try:
        # Add manual fetch to background tasks
        background_tasks.add_task(service._run_data_collection_job)
        
        return Agent3ManualFetchResponse(
            status="scheduled",
            collected=0,
            processed=0,
            stored=0,
            bangalore_articles=0,
            future_events=0,
            execution_time=0.0,
            timestamp=datetime.now().isoformat(),
            note="Manual fetch scheduled in background. Check status endpoint for progress."
        )
        
    except Exception as e:
        logger.error(f"Error scheduling manual fetch: {e}")
        raise HTTPException(status_code=500, detail=f"Error scheduling manual fetch: {str(e)}")

# Conflict Detector Endpoints
@app.get("/api/v1/conflict-detector/status", response_model=ConflictDetectorStatusResponse)
async def get_conflict_detector_status():
    """Get conflict detector service status"""
    if not CONFLICT_DETECTOR_AVAILABLE:
        raise HTTPException(status_code=503, detail="Conflict detector service not available")
    
    detector = get_conflict_detector()
    if not detector:
        raise HTTPException(status_code=500, detail="Conflict detector service not initialized")
    
    try:
        # Get basic status information
        is_running = conflict_detector_task is not None and not conflict_detector_task.done()
        
        response = ConflictDetectorStatusResponse(
            service_status="running" if is_running else "stopped",
            is_running=is_running,
            check_interval_minutes=detector.config.get('check_interval_minutes', 10),
            last_run_time=detector.last_run.isoformat() if detector.last_run else None,
            total_conflicts_detected=len(detector.notification_history),
            total_notifications_sent=len([n for n in detector.notification_history if n.sent_at]),
            notification_enabled=detector.config.get('notification_enabled', True),
            email_enabled=detector.config.get('email_enabled', True),
            sms_enabled=detector.config.get('sms_enabled', False),
            push_enabled=detector.config.get('push_enabled', False),
            in_app_enabled=detector.config.get('in_app_enabled', True),
            uptime_seconds=time.time() - detector.last_run.timestamp() if detector.last_run else 0.0,
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error getting conflict detector status: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting conflict detector status: {str(e)}")

@app.post("/api/v1/conflict-detector/start")
async def start_conflict_detector_service(request: ConflictDetectorStartRequest):
    """Start conflict detector service"""
    if not CONFLICT_DETECTOR_AVAILABLE:
        raise HTTPException(status_code=503, detail="Conflict detector service not available")
    
    try:
        await start_conflict_detector_async(request.check_interval_minutes)
        
        return {
            "message": "Conflict detector service started successfully",
            "check_interval_minutes": request.check_interval_minutes,
            "auto_start": request.auto_start,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error starting conflict detector service: {e}")
        raise HTTPException(status_code=500, detail=f"Error starting conflict detector service: {str(e)}")

@app.post("/api/v1/conflict-detector/stop")
async def stop_conflict_detector_service(request: ConflictDetectorStopRequest):
    """Stop conflict detector service"""
    if not CONFLICT_DETECTOR_AVAILABLE:
        raise HTTPException(status_code=503, detail="Conflict detector service not available")
    
    try:
        await stop_conflict_detector_async()
        
        return {
            "message": "Conflict detector service stopped successfully",
            "force": request.force,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error stopping conflict detector service: {e}")
        raise HTTPException(status_code=500, detail=f"Error stopping conflict detector service: {str(e)}")

@app.post("/api/v1/conflict-detector/manual-run", response_model=ConflictDetectorManualRunResponse)
async def manual_run_conflict_detection():
    """Manually run conflict detection cycle"""
    if not CONFLICT_DETECTOR_AVAILABLE:
        raise HTTPException(status_code=503, detail="Conflict detector service not available")
    
    detector = get_conflict_detector()
    if not detector:
        raise HTTPException(status_code=500, detail="Conflict detector service not initialized")
    
    try:
        start_time = time.time()
        
        # Run detection cycle with timeout protection
        await asyncio.wait_for(detector._run_detection_cycle(), timeout=300.0)  # 5 minute timeout
        
        execution_time = time.time() - start_time
        
        # Get results from the last run
        conflicts_detected = len(detector.notification_history)
        new_conflicts = len([n for n in detector.notification_history 
                           if n.sent_at and (datetime.now() - n.sent_at).total_seconds() < execution_time])
        notifications_sent = new_conflicts
        
        response = ConflictDetectorManualRunResponse(
            status="success",
            conflicts_detected=conflicts_detected,
            new_conflicts=new_conflicts,
            notifications_sent=notifications_sent,
            execution_time=execution_time,
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except asyncio.TimeoutError:
        logger.error("Timeout during manual conflict detection")
        raise HTTPException(status_code=408, detail="Manual conflict detection timed out")
    except Exception as e:
        logger.error(f"Error in manual conflict detection: {e}")
        raise HTTPException(status_code=500, detail=f"Error in manual conflict detection: {str(e)}")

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

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global agent3_service, conflict_detector
    
    if AGENT3_AVAILABLE:
        try:
            logger.info("Initializing Agent-3 service...")
            agent3_service = WorkingAutonomousAgent3Service()
            logger.info("Agent-3 service initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing Agent-3 service: {e}")
    
    if CONFLICT_DETECTOR_AVAILABLE:
        try:
            logger.info("Initializing conflict detector service...")
            user_db = UserDatabase()
            conflict_detector = RealTimeConflictDetector(user_db)
            logger.info("Conflict detector service initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing conflict detector service: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup services on shutdown"""
    global agent3_service, conflict_detector, conflict_detector_task
    
    if agent3_service and agent3_service.running:
        try:
            logger.info("Stopping Agent-3 service...")
            await agent3_service.stop_service()
            logger.info("Agent-3 service stopped successfully")
        except Exception as e:
            logger.error(f"Error stopping Agent-3 service: {e}")
    
    if conflict_detector_task and not conflict_detector_task.done():
        try:
            logger.info("Stopping conflict detector service...")
            conflict_detector_task.cancel()
            await conflict_detector_task
            logger.info("Conflict detector service stopped successfully")
        except Exception as e:
            logger.error(f"Error stopping conflict detector service: {e}")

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