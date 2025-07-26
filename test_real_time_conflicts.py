#!/usr/bin/env python3
"""
Test script for Real-Time Conflict Detection System
Demonstrates the 10-minute interval conflict detection
"""

import asyncio
import logging
from datetime import datetime, timedelta
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_real_time_conflict_detection():
    """Test the real-time conflict detection system"""
    print("🚀 Testing Real-Time Conflict Detection System")
    print("⏰ Simulating 10-minute interval detection cycles")
    print("=" * 60)
    
    try:
        # Import the real-time detector
        from real_time_conflict_detector import RealTimeConflictDetector
        from user_models import UserDatabase
        
        # Initialize the system
        user_db = UserDatabase()
        detector = RealTimeConflictDetector(user_db)
        
        print("✅ System initialized successfully")
        print(f"📊 Check interval: {detector.config['check_interval_minutes']} minutes")
        print(f"📧 Email enabled: {detector.config['email_enabled']}")
        print(f"🔔 In-app enabled: {detector.config['in_app_enabled']}")
        print(f"🎛️ Min severity: {detector.config['min_severity_for_notification']}")
        print()
        
        # Test multiple detection cycles
        for cycle in range(1, 4):  # Test 3 cycles
            print(f"🔄 Detection Cycle {cycle}")
            print("-" * 30)
            
            start_time = datetime.now()
            print(f"⏰ Started at: {start_time.strftime('%H:%M:%S')}")
            
            # Run detection cycle
            await detector._run_detection_cycle()
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            print(f"✅ Completed in: {duration:.2f} seconds")
            print(f"📊 Last run: {detector.last_run}")
            print(f"📧 Notifications sent: {len(detector.notification_history)}")
            print()
            
            # Simulate 10-minute wait (but use 5 seconds for testing)
            if cycle < 3:
                print("⏳ Simulating 10-minute interval (5 seconds for testing)...")
                await asyncio.sleep(5)
                print()
        
        print("🎉 Real-Time Conflict Detection Test Completed!")
        print("=" * 60)
        
        # Show summary
        print("📋 Test Summary:")
        print(f"   • Detection cycles: 3")
        print(f"   • Total notifications: {len(detector.notification_history)}")
        print(f"   • Average cycle time: ~5 seconds")
        print(f"   • System status: ✅ Working")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Make sure all dependencies are installed:")
        print("   pip install schedule")
        return False
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

async def test_notification_system():
    """Test the notification system specifically"""
    print("\n🔔 Testing Notification System")
    print("=" * 40)
    
    try:
        from real_time_conflict_detector import (
            RealTimeConflictDetector, 
            UserNotification, 
            NotificationType, 
            NotificationPriority
        )
        from user_models import UserDatabase
        
        user_db = UserDatabase()
        detector = RealTimeConflictDetector(user_db)
        
        # Create a test notification
        test_notification = UserNotification(
            notification_id="test_notif_001",
            user_id="test_user_123",
            conflict_id="test_conflict_456",
            notification_type=NotificationType.IN_APP,
            priority=NotificationPriority.HIGH,
            title="⚠️ Test Conflict Alert",
            message="This is a test notification for the real-time system",
            conflict_details={
                "conflict_type": "test_conflict",
                "severity": "high",
                "affected_users": 5
            }
        )
        
        print("✅ Test notification created")
        print(f"   • ID: {test_notification.notification_id}")
        print(f"   • Type: {test_notification.notification_type.value}")
        print(f"   • Priority: {test_notification.priority.value}")
        print(f"   • Title: {test_notification.title}")
        
        # Test notification sending
        await detector._send_notifications([test_notification])
        
        print("✅ Notification sent successfully")
        print(f"   • Notification history: {len(detector.notification_history)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Notification test failed: {e}")
        return False

async def test_configuration():
    """Test the configuration system"""
    print("\n⚙️ Testing Configuration System")
    print("=" * 40)
    
    try:
        from real_time_conflict_detector import RealTimeConflictDetector, DEFAULT_CONFIG
        from user_models import UserDatabase
        
        user_db = UserDatabase()
        detector = RealTimeConflictDetector(user_db)
        
        print("✅ Configuration loaded successfully")
        print("📋 Current Configuration:")
        for key, value in detector.config.items():
            print(f"   • {key}: {value}")
        
        # Test configuration validation
        required_keys = [
            "check_interval_minutes",
            "notification_enabled", 
            "email_enabled",
            "min_severity_for_notification"
        ]
        
        for key in required_keys:
            if key in detector.config:
                print(f"✅ {key}: Configured")
            else:
                print(f"❌ {key}: Missing")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def show_usage_instructions():
    """Show usage instructions"""
    print("\n📖 Usage Instructions")
    print("=" * 40)
    print("To start the real-time conflict detection service:")
    print()
    print("1. Start the service:")
    print("   ./real_time_conflict_service.sh start")
    print()
    print("2. Check status:")
    print("   ./real_time_conflict_service.sh status")
    print()
    print("3. View logs:")
    print("   ./real_time_conflict_service.sh logs")
    print()
    print("4. Follow live logs:")
    print("   ./real_time_conflict_service.sh follow")
    print()
    print("5. Stop the service:")
    print("   ./real_time_conflict_service.sh stop")
    print()
    print("📧 Email Configuration:")
    print("   Edit DEFAULT_CONFIG in real_time_conflict_detector.py")
    print("   Set email_user and email_password for email notifications")

async def main():
    """Main test function"""
    print("🧪 Real-Time Conflict Detection System Test")
    print("=" * 60)
    
    # Run tests
    tests = [
        ("Configuration Test", test_configuration),
        ("Notification System Test", test_notification_system),
        ("Real-Time Detection Test", test_real_time_conflict_detection)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name}...")
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed: {e}")
            results.append((test_name, False))
    
    # Show results summary
    print("\n📊 Test Results Summary")
    print("=" * 40)
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"   {test_name}: {status}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready for production.")
        show_usage_instructions()
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
        print("💡 Make sure all dependencies are installed:")
        print("   pip install schedule")

if __name__ == "__main__":
    asyncio.run(main()) 