#!/usr/bin/env python3
"""
Bangalore City AI Agent System
Main Application Entry Point

This application demonstrates the complete city AI agent system with:
- Agent-1: Query answering agent for user queries
- Agent-2: Data processing agent for factual verification
- Service: Continuous data fetching and processing service
"""

import asyncio
import time
import json
from typing import Dict, Any
import argparse
from datetime import datetime

from agents.agent1 import query_agent
from agents.agent2 import data_processing_agent
from service.data_service import data_service
from config import Config

def print_banner():
    """Print application banner"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                 Bangalore City AI Agent System               ║
    ║                                                              ║
    ║  🏙️  A comprehensive AI-powered city information platform    ║
    ║  🤖  Two specialized agents + continuous data service       ║
    ║  📊  Real-time data processing and fact verification        ║
    ╚══════════════════════════════════════════════════════════════╝
    """)

def print_help():
    """Print help information"""
    print("""
    Available Commands:
    
    🤖 AGENT OPERATIONS:
    • query <question>          - Ask Agent-1 a question about Bangalore
    • process <data>           - Process data through Agent-2
    • vector-search <text>     - Search & summarize docs by location (Agent-2)
    • weather [location]       - Get weather update
    • traffic [area]          - Get traffic conditions
    • places <type> [location] - Find nearby places
    • journey <from> <to>     - Plan a journey
    
    🔧 SERVICE OPERATIONS:
    • start-service           - Start the continuous data service
    • stop-service           - Stop the data service
    • service-status         - Check service status
    • manual-fetch           - Trigger manual data fetch
    
    📊 SYSTEM OPERATIONS:
    • stats                  - Show system statistics
    • demo                   - Run a comprehensive demo
    • test                   - Run system tests
    
    ❓ HELP & UTILITY:
    • help                   - Show this help message
    • exit/quit             - Exit the application
    """)

def demo_agent1():
    """Demonstrate Agent-1 capabilities"""
    print("\n🤖 === AGENT-1 DEMO: Query Answering Agent ===")
    
    demo_queries = [
        "What's the current weather in Bangalore?",
        "How is the traffic in Koramangala right now?",
        "Find hospitals near Whitefield",
        "What are the trending topics about Bangalore on social media?",
        "Plan a journey from Indiranagar to Electronic City"
    ]
    
    for i, query in enumerate(demo_queries, 1):
        print(f"\n📝 Demo Query {i}: {query}")
        print("=" * 60)
        
        try:
            response = query_agent.query(query)
            if response['status'] == 'success':
                print(f"✅ Response: {response['response']}")
            else:
                print(f"❌ Error: {response.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        time.sleep(2)  # Brief pause between queries

def demo_agent2():
    """Demonstrate Agent-2 capabilities"""
    print("\n🔍 === AGENT-2 DEMO: Data Processing Agent ===")
    
    # Sample data for processing
    sample_data = [
        {
            "id": "social_001",
            "text": "Heavy traffic jam on Outer Ring Road due to accident near Silk Board",
            "location": "Silk Board",
            "coordinates": {"lat": 12.9165, "lng": 77.6229},
            "source": "social_media",
            "timestamp": datetime.now().isoformat(),
            "user": "BangaloreTrafficAlert"
        },
        {
            "id": "weather_001", 
            "text": "Sudden heavy rainfall causing waterlogging in Koramangala area",
            "location": "Koramangala",
            "coordinates": {"lat": 12.9279, "lng": 77.6271},
            "source": "weather_report",
            "timestamp": datetime.now().isoformat(),
            "severity": "medium"
        },
        {
            "id": "civic_001",
            "text": "Multiple potholes reported on 100 Feet Road affecting traffic flow",
            "location": "Indiranagar",
            "coordinates": {"lat": 12.9784, "lng": 77.6408},
            "source": "civic_complaint",
            "timestamp": datetime.now().isoformat(),
            "issue_type": "road_maintenance"
        }
    ]
    
    for i, data in enumerate(sample_data, 1):
        print(f"\n📊 Processing Data Item {i}:")
        print(f"Content: {data['text']}")
        print(f"Location: {data['location']}")
        print("-" * 50)
        
        try:
            result = data_processing_agent.process_data(data)
            
            print(f"🎯 Processing Result: {result['status']}")
            print(f"📋 Decision: {result.get('decision', 'unknown')}")
            print(f"🔢 Credibility Score: {result.get('credibility_score', 0.0)}")
            print(f"⚡ Action: {result.get('action', 'none')}")
            
        except Exception as e:
            print(f"❌ Processing Error: {str(e)}")
        
        time.sleep(1)

def demo_service():
    """Demonstrate the data service"""
    print("\n🔄 === SERVICE DEMO: Continuous Data Processing ===")
    
    # Show service status
    stats = data_service.get_service_stats()
    print(f"Service Status: {stats['service_status']}")
    print(f"Fetch Interval: {stats['fetch_interval']} seconds")
    print(f"Data Sources: {len(stats['data_sources'])} configured")
    
    # Manual fetch demonstration
    print("\n🔄 Triggering manual data fetch...")
    try:
        result = data_service.manual_fetch()
        print("✅ Manual fetch completed successfully")
        print(f"Cycle Count: {result['fetch_cycle_count']}")
        print(f"Vector DB Records: {result['vector_store_stats']['total_records']}")
    except Exception as e:
        print(f"❌ Manual fetch error: {str(e)}")

def run_comprehensive_demo():
    """Run a comprehensive demonstration of all system components"""
    print("\n🚀 === COMPREHENSIVE SYSTEM DEMO ===")
    
    print("\n🎬 Starting comprehensive demo of Bangalore City AI Agent System...")
    time.sleep(2)
    
    # Demo Agent-1
    demo_agent1()
    
    print("\n" + "="*80)
    
    # Demo Agent-2
    demo_agent2()
    
    print("\n" + "="*80)
    
    # Demo Service
    demo_service()
    
    print("\n✨ === DEMO COMPLETED ===")
    print("🎉 All system components demonstrated successfully!")

def show_system_stats():
    """Show comprehensive system statistics"""
    print("\n📊 === SYSTEM STATISTICS ===")
    
    # Service stats
    service_stats = data_service.get_service_stats()
    print(f"\n🔄 SERVICE STATUS:")
    print(f"  Status: {service_stats['service_status']}")
    print(f"  Fetch Cycles: {service_stats['fetch_cycle_count']}")
    print(f"  Last Fetch: {service_stats.get('last_fetch_time', 'Never')}")
    
    # Vector DB stats
    vector_stats = service_stats['vector_store_stats']
    print(f"\n📚 KNOWLEDGE BASE:")
    print(f"  Total Records: {vector_stats['total_records']}")
    print(f"  Index Size: {vector_stats['index_size']}")
    print(f"  Dimension: {vector_stats['dimension']}")
    print(f"  Trained: {vector_stats['is_trained']}")
    
    # Agent-2 processing stats
    agent2_stats = data_processing_agent.get_processing_stats()
    print(f"\n🤖 AGENT-2 PROCESSING:")
    print(f"  Vector DB Stats: {agent2_stats['vector_db_stats']['total_records']} records")
    
    print(f"\n⚙️ CONFIGURATION:")
    print(f"  Duplicate Threshold: {Config.DUPLICATE_THRESHOLD}")
    print(f"  Cron Interval: {Config.CRON_JOB_INTERVAL} seconds")

def test_system():
    """Run basic system tests"""
    print("\n🧪 === SYSTEM TESTS ===")
    
    tests_passed = 0
    total_tests = 0
    
    # Test 1: Agent-1 basic query
    total_tests += 1
    print("\n🧪 Test 1: Agent-1 Basic Query")
    try:
        response = query_agent.query("What's the weather like?")
        if response['status'] == 'success':
            print("✅ PASSED: Agent-1 responded successfully")
            tests_passed += 1
        else:
            print("❌ FAILED: Agent-1 returned error")
    except Exception as e:
        print(f"❌ FAILED: Agent-1 exception: {str(e)}")
    
    # Test 2: Agent-2 data processing
    total_tests += 1
    print("\n🧪 Test 2: Agent-2 Data Processing")
    try:
        test_data = {
            "id": "test_001",
            "text": "Test traffic update for Bangalore",
            "location": "Bangalore",
            "source": "test",
            "timestamp": datetime.now().isoformat()
        }
        result = data_processing_agent.process_data(test_data)
        if result['status'] == 'processed':
            print("✅ PASSED: Agent-2 processed data successfully")
            tests_passed += 1
        else:
            print("❌ FAILED: Agent-2 processing failed")
    except Exception as e:
        print(f"❌ FAILED: Agent-2 exception: {str(e)}")
    
    # Test 3: Service stats
    total_tests += 1
    print("\n🧪 Test 3: Service Statistics")
    try:
        stats = data_service.get_service_stats()
        if 'service_status' in stats:
            print("✅ PASSED: Service stats retrieved successfully")
            tests_passed += 1
        else:
            print("❌ FAILED: Service stats incomplete")
    except Exception as e:
        print(f"❌ FAILED: Service stats exception: {str(e)}")
    
    # Test Results
    print(f"\n📋 === TEST RESULTS ===")
    print(f"Tests Passed: {tests_passed}/{total_tests}")
    if tests_passed == total_tests:
        print("🎉 ALL TESTS PASSED!")
    else:
        print("⚠️ Some tests failed. Check system configuration.")

def interactive_mode():
    """Run the application in interactive mode"""
    print("\n💬 === INTERACTIVE MODE ===")
    print("Type 'help' for available commands or 'exit' to quit.")
    
    while True:
        try:
            user_input = input("\n🏙️ Bangalore AI > ").strip()
            
            if not user_input:
                continue
            
            parts = user_input.split(' ', 1)
            command = parts[0].lower()
            args = parts[1] if len(parts) > 1 else ""
            
            if command in ['exit', 'quit']:
                print("👋 Goodbye!")
                break
            
            elif command == 'help':
                print_help()
            
            elif command == 'query':
                if args:
                    print(f"🤖 Processing query: {args}")
                    response = query_agent.query(args)
                    if response['status'] == 'success':
                        print(f"💡 Response: {response['response']}")
                    else:
                        print(f"❌ Error: {response.get('error', 'Unknown error')}")
                else:
                    print("❗ Please provide a query. Example: query What's the weather?")
            
            elif command == 'weather':
                location = args if args else "Bangalore"
                response = query_agent.get_weather_update(location)
                if response['status'] == 'success':
                    print(f"🌤️ Weather: {response['response']}")
                else:
                    print(f"❌ Error: {response.get('error', 'Unknown error')}")
            
            elif command == 'traffic':
                area = args if args else None
                response = query_agent.get_traffic_update(area)
                if response['status'] == 'success':
                    print(f"🚗 Traffic: {response['response']}")
                else:
                    print(f"❌ Error: {response.get('error', 'Unknown error')}")
            
            elif command == 'places':
                if args:
                    parts = args.split(' ', 1)
                    place_type = parts[0]
                    location = parts[1] if len(parts) > 1 else "Bangalore"
                    response = query_agent.find_places(place_type, location)
                    if response['status'] == 'success':
                        print(f"📍 Places: {response['response']}")
                    else:
                        print(f"❌ Error: {response.get('error', 'Unknown error')}")
                else:
                    print("❗ Please specify place type. Example: places hospital Koramangala")
            
            elif command == 'vector-search':
                if args:
                    print(f"🔍 Searching and summarizing: {args}")
                    result = data_processing_agent.vectorize_and_summarize_by_location(args)
                    
                    if result['status'] == 'success':
                        print(f"📊 Found {result['total_similar_docs']} similar documents")
                        print(f"📍 Locations: {', '.join(result['locations_found'])}")
                        
                        for location, summary in result['location_summaries'].items():
                            print(f"\n🏢 {location} ({summary['document_count']} docs, avg similarity: {summary.get('avg_similarity', 0):.3f}):")
                            if 'llm_summary' in summary:
                                print(f"📝 Summary: {summary['llm_summary'][:300]}...")
                            elif 'error' in summary:
                                print(f"❌ Error: {summary['error']}")
                    
                    elif result['status'] == 'no_similar_docs':
                        print(f"📭 {result['message']}")
                    
                    else:
                        print(f"❌ Error: {result.get('error', 'Unknown error')}")
                else:
                    print("❗ Please provide search text. Example: vector-search traffic issues in Bangalore")
            
            elif command == 'start-service':
                data_service.start_service()
                print("✅ Data service started")
            
            elif command == 'stop-service':
                data_service.stop_service()
                print("⏹️ Data service stopped")
            
            elif command == 'service-status':
                stats = data_service.get_service_stats()
                print(f"📊 Service Status: {stats['service_status']}")
                print(f"📈 Fetch Cycles: {stats['fetch_cycle_count']}")
            
            elif command == 'manual-fetch':
                print("🔄 Triggering manual data fetch...")
                result = data_service.manual_fetch()
                print("✅ Manual fetch completed")
            
            elif command == 'stats':
                show_system_stats()
            
            elif command == 'demo':
                run_comprehensive_demo()
            
            elif command == 'test':
                test_system()
            
            else:
                print(f"❓ Unknown command: {command}")
                print("Type 'help' for available commands.")
        
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")

def main():
    """Main application entry point"""
    parser = argparse.ArgumentParser(
        description="Bangalore City AI Agent System",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--mode', 
        choices=['interactive', 'demo', 'test', 'service'],
        default='interactive',
        help='Application mode (default: interactive)'
    )
    
    parser.add_argument(
        '--query',
        type=str,
        help='Single query to process (for quick testing)'
    )
    
    parser.add_argument(
        '--start-service',
        action='store_true',
        help='Start the data service automatically'
    )
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Handle single query mode
    if args.query:
        print(f"🤖 Processing query: {args.query}")
        response = query_agent.query(args.query)
        if response['status'] == 'success':
            print(f"💡 Response: {response['response']}")
        else:
            print(f"❌ Error: {response.get('error', 'Unknown error')}")
        return
    
    # Start service if requested
    if args.start_service:
        print("🔄 Starting data service...")
        data_service.start_service()
    
    # Run based on mode
    if args.mode == 'demo':
        run_comprehensive_demo()
    elif args.mode == 'test':
        test_system()
    elif args.mode == 'service':
        print("🔄 Service mode - starting data service...")
        data_service.start_service()
        try:
            print("✅ Data service is running. Press Ctrl+C to stop.")
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n⏹️ Stopping service...")
            data_service.stop_service()
    else:
        interactive_mode()

if __name__ == "__main__":
    main() 