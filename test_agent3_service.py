#!/usr/bin/env python3
"""
Test script for Agent-3 Autonomous Service
This script tests the basic functionality of the service
"""

import asyncio
import json
import sys
import os
from datetime import datetime

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from autonomous_agent3_service import AutonomousAgent3Service

async def test_service():
    """Test the Agent-3 service functionality"""
    print("🧪 Testing Agent-3 Autonomous Service")
    print("=" * 50)
    
    try:
        # Initialize service
        print("1. Initializing service...")
        service = AutonomousAgent3Service()
        print("✅ Service initialized successfully")
        
        # Test single data collection
        print("\n2. Testing data collection...")
        await service._run_data_collection_job()
        print("✅ Data collection completed")
        
        # Get statistics
        print("\n3. Getting service statistics...")
        stats = service.get_service_stats()
        print("✅ Statistics retrieved")
        
        # Display key stats
        print("\n📊 Service Statistics:")
        print(f"   Status: {'Running' if stats['service_status']['is_running'] else 'Stopped'}")
        print(f"   Total Runs: {stats['run_statistics']['total_runs']}")
        print(f"   Success Rate: {stats['run_statistics']['success_rate']:.1f}%")
        print(f"   Articles Collected: {stats['data_statistics']['total_articles_collected']}")
        print(f"   Articles Stored: {stats['data_statistics']['total_articles_stored']}")
        print(f"   Vector DB Articles: {stats['vector_database']['total_articles']}")
        
        # Test recent articles
        print("\n4. Testing recent articles retrieval...")
        recent_articles = service.get_recent_articles(3)
        print(f"✅ Retrieved {len(recent_articles)} recent articles")
        
        if recent_articles:
            print("\n📰 Recent Articles:")
            for i, article in enumerate(recent_articles, 1):
                print(f"   {i}. {article.get('title', 'No title')[:50]}...")
                print(f"      Source: {article.get('source', 'Unknown')}")
                print(f"      Category: {article.get('category', 'Unknown')}")
        
        # Test data sources
        print("\n5. Testing data sources...")
        for source, config in service.data_sources.items():
            status = "✅ Enabled" if config['enabled'] else "❌ Disabled"
            print(f"   {source}: {status}")
        
        # Clean up
        print("\n6. Cleaning up...")
        await service.stop_service()
        print("✅ Service stopped successfully")
        
        print("\n🎉 All tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def test_single_collection():
    """Test a single data collection run"""
    print("🔄 Testing single data collection run...")
    
    try:
        service = AutonomousAgent3Service()
        
        # Run collection
        start_time = datetime.now()
        await service._run_data_collection_job()
        duration = (datetime.now() - start_time).total_seconds()
        
        # Get stats
        stats = service.get_service_stats()
        
        print(f"✅ Collection completed in {duration:.2f} seconds")
        print(f"   Articles collected: {stats['data_statistics']['total_articles_collected']}")
        print(f"   Articles stored: {stats['data_statistics']['total_articles_stored']}")
        
        await service.stop_service()
        return True
        
    except Exception as e:
        print(f"❌ Single collection test failed: {str(e)}")
        return False

def main():
    """Main test function"""
    if len(sys.argv) > 1 and sys.argv[1] == "collection":
        # Test only collection
        success = asyncio.run(test_single_collection())
    else:
        # Run full test
        success = asyncio.run(test_service())
    
    if success:
        print("\n✅ All tests completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    main() 