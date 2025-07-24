#!/usr/bin/env python3
"""
Quick Demo Script for Bangalore City AI Agent System
This script demonstrates the key functionality of the system
"""

import time
from datetime import datetime

def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'='*60}")
    print(f"🎯 {title}")
    print(f"{'='*60}")

def demo_quick():
    """Quick demonstration of the system"""
    print("""
    🏙️ BANGALORE CITY AI AGENT SYSTEM - QUICK DEMO
    
    This demo shows the complete system with:
    • Agent-1: Query answering for user questions
    • Agent-2: Data processing and fact verification  
    • Service: Continuous data fetching and processing
    • Vector DB: Intelligent duplicate detection and storage
    """)
    
    try:
        # Import components
        print("\n🔄 Loading system components...")
        from agents.agent1 import query_agent
        from agents.agent2 import data_processing_agent
        from service.data_service import data_service
        
        print("✅ All components loaded successfully!")
        
        # Demo Agent-1
        print_section("AGENT-1 DEMO: Query Answering")
        
        demo_queries = [
            "What's the weather like in Bangalore?",
            "How is traffic in Koramangala?",
            "Find hospitals near Whitefield"
        ]
        
        for query in demo_queries:
            print(f"\n❓ Query: {query}")
            try:
                response = query_agent.query(query)
                if response['status'] == 'success':
                    print(f"✅ Agent-1 Response: {response['response'][:200]}...")
                else:
                    print(f"❌ Agent-1 Error: {response.get('error', 'Unknown')}")
            except Exception as e:
                print(f"❌ Error: {str(e)}")
            
            time.sleep(1)
        
        # Demo Agent-2
        print_section("AGENT-2 DEMO: Data Processing")
        
        sample_data = {
            "id": "demo_001",
            "text": "Heavy traffic reported on Silk Board junction due to construction work",
            "location": "Silk Board",
            "coordinates": {"lat": 12.9165, "lng": 77.6229},
            "source": "social_media",
            "timestamp": datetime.now().isoformat()
        }
        
        print(f"📊 Processing sample data: {sample_data['text']}")
        
        try:
            result = data_processing_agent.process_data(sample_data)
            print(f"✅ Processing Status: {result['status']}")
            print(f"📋 Decision: {result.get('decision', 'unknown')}")
            print(f"🔢 Credibility Score: {result.get('credibility_score', 0.0)}")
        except Exception as e:
            print(f"❌ Processing Error: {str(e)}")
        
        # Demo Service
        print_section("SERVICE DEMO: Data Fetching")
        
        try:
            stats = data_service.get_service_stats()
            print(f"📊 Service Status: {stats['service_status']}")
            print(f"🔄 Fetch Interval: {stats['fetch_interval']} seconds")
            print(f"📈 Total Cycles: {stats['fetch_cycle_count']}")
            print(f"📚 Vector DB Records: {stats['vector_store_stats']['total_records']}")
            
            print("\n🔄 Triggering manual data fetch...")
            data_service.manual_fetch()
            print("✅ Manual fetch completed!")
            
        except Exception as e:
            print(f"❌ Service Error: {str(e)}")
        
        # System Stats
        print_section("SYSTEM STATISTICS")
        
        try:
            updated_stats = data_service.get_service_stats()
            print(f"📊 Total Vector DB Records: {updated_stats['vector_store_stats']['total_records']}")
            print(f"🧠 Vector Dimension: {updated_stats['vector_store_stats']['dimension']}")
            print(f"✅ System Trained: {updated_stats['vector_store_stats']['is_trained']}")
        except Exception as e:
            print(f"❌ Stats Error: {str(e)}")
        
        print(f"\n🎉 DEMO COMPLETED SUCCESSFULLY!")
        print(f"""
        Next Steps:
        1. Run 'python main.py' for interactive mode
        2. Run 'python main.py --mode demo' for full demo
        3. Run 'python main.py --mode service' to start continuous service
        4. Check README.md for complete documentation
        """)
        
    except ImportError as e:
        print(f"❌ Import Error: {str(e)}")
        print("💡 Make sure you've installed all dependencies: pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ Unexpected Error: {str(e)}")

if __name__ == "__main__":
    demo_quick() 