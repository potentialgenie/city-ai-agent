#!/usr/bin/env python3
"""
Real-Time Enhanced Conflict Detection System
Runs every 10 minutes for instant live updates and notifications
"""

import asyncio
import logging
import schedule
import time
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests

from user_models import UserDatabase, UserProfile, UserEvent, FetchedEvent, EventConflict
from enhanced_conflict_detection import EnhancedConflictDetector, SystemConflict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('real_time_conflicts.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class NotificationType(Enum):
    """Types of notifications"""
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    IN_APP = "in_app"

class NotificationPriority(Enum):
    """Notification priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class UserNotification:
    """User notification for conflicts"""
    notification_id: str
    user_id: str
    conflict_id: str
    notification_type: NotificationType
    priority: NotificationPriority
    title: str
    message: str
    conflict_details: Dict[str, Any]
    sent_at: datetime = None
    read_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.sent_at is None:
            self.sent_at = datetime.now()

class RealTimeConflictDetector:
    """Real-time conflict detection system running every 10 minutes"""
    
    def __init__(self, user_db: UserDatabase, config: Dict[str, Any] = None):
        self.user_db = user_db
        self.enhanced_detector = EnhancedConflictDetector(user_db)
        self.config = config or self._default_config()
        self.last_run = None
        self.notification_history = []
        
        # Initialize Travel Planning Agent
        from agents.travel_planning_agent import TravelPlanningAgent
        self.travel_agent = TravelPlanningAgent()
        
        # Initialize notification services
        self._init_notification_services()
    
    def _default_config(self) -> Dict[str, Any]:
        """Default configuration"""
        return {
            "check_interval_minutes": 10,
            "notification_enabled": True,
            "email_enabled": True,
            "sms_enabled": False,
            "push_enabled": False,
            "in_app_enabled": True,
            "min_severity_for_notification": "medium",
            "max_notifications_per_user_per_hour": 3,
            "notification_cooldown_minutes": 30
        }
    
    def _init_notification_services(self):
        """Initialize notification services"""
        self.email_service = EmailNotificationService(self.config)
        self.sms_service = SMSNotificationService(self.config)
        self.push_service = PushNotificationService(self.config)
        self.in_app_service = InAppNotificationService(self.config)
    
    async def start_real_time_detection(self):
        """Start the real-time conflict detection service"""
        logger.info("🚀 Starting Real-Time Conflict Detection Service")
        logger.info(f"⏰ Running every {self.config['check_interval_minutes']} minutes")
        
        # Schedule the detection job
        schedule.every(self.config['check_interval_minutes']).minutes.do(
            self._run_detection_cycle
        )
        
        # Run initial detection
        await self._run_detection_cycle()
        
        # Keep the service running
        while True:
            try:
                schedule.run_pending()
                await asyncio.sleep(60)  # Check every minute
            except KeyboardInterrupt:
                logger.info("🛑 Stopping Real-Time Conflict Detection Service")
                break
            except Exception as e:
                logger.error(f"❌ Error in detection cycle: {e}")
                await asyncio.sleep(60)  # Wait before retrying
    
    async def _run_detection_cycle(self):
        """Run one detection cycle"""
        try:
            start_time = datetime.now()
            logger.info(f"🔄 Starting detection cycle at {start_time}")
            
            # 1. Get conflicting user events (users who will be traveling soon)
            conflicting_events = self.get_conflicting_user_events()
            
            if conflicting_events:
                logger.info(f"🚨 Found {len(conflicting_events)} conflicting user events")
                
                # 2. Use Travel Planning Agent to create notifications
                notifications = self.create_travel_notifications_for_conflicts(conflicting_events)
                
                logger.info(f"✅ Created {len(notifications)} travel notifications using Travel Planning Agent")
                
                # 3. Store notifications in database (you can add this if needed)
                # self._store_notifications(notifications)
            else:
                logger.info("✅ No conflicting user events found")
            
            # 4. Update tracking
            self.last_run = start_time
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            logger.info(f"✅ Detection cycle completed in {duration:.2f} seconds")
            
        except Exception as e:
            logger.error(f"❌ Error in detection cycle: {e}")
    
    async def _detect_conflicts(self) -> List[SystemConflict]:
        """Detect all system conflicts"""
        try:
            # Get conflicts for next 24 hours
            tomorrow = datetime.now() + timedelta(days=1)
            conflicts = await self.enhanced_detector.detect_system_conflicts(tomorrow)
            
            # Also check today's conflicts
            today_conflicts = await self.enhanced_detector.detect_system_conflicts(datetime.now())
            conflicts.extend(today_conflicts)
            
            return conflicts
        except Exception as e:
            logger.error(f"❌ Error detecting conflicts: {e}")
            return []
    
    async def _filter_new_conflicts(self, conflicts: List[SystemConflict]) -> List[SystemConflict]:
        """Filter out conflicts that have already been notified"""
        new_conflicts = []
        
        for conflict in conflicts:
            # Check if this conflict is new or severity has increased
            if self._is_new_or_escalated_conflict(conflict):
                new_conflicts.append(conflict)
        
        return new_conflicts
    
    def _is_new_or_escalated_conflict(self, conflict: SystemConflict) -> bool:
        """Check if conflict is new or severity has increased"""
        # Check notification history for this conflict
        for notification in self.notification_history:
            if (notification.conflict_id == conflict.conflict_id and
                notification.sent_at > datetime.now() - timedelta(hours=1)):
                # Conflict was notified recently, check if severity increased
                if self._severity_increased(notification, conflict):
                    return True
                return False
        
        return True
    
    def _severity_increased(self, previous_notification: UserNotification, 
                          current_conflict: SystemConflict) -> bool:
        """Check if conflict severity has increased"""
        severity_levels = {
            "low": 1,
            "medium": 2,
            "high": 3,
            "critical": 4
        }
        
        previous_severity = severity_levels.get(previous_notification.priority.value, 1)
        current_severity = severity_levels.get(current_conflict.severity, 1)
        
        return current_severity > previous_severity
    
    async def _generate_notifications(self, conflicts: List[SystemConflict]) -> List[UserNotification]:
        """Generate notifications for conflicts"""
        notifications = []
        
        for conflict in conflicts:
            # Check if severity meets notification threshold
            if not self._should_notify(conflict):
                continue
            
            # Generate notifications for each affected user
            for user_id in conflict.affected_users:
                # Check notification limits
                if self._exceeded_notification_limit(user_id):
                    continue
                
                notification = await self._create_user_notification(user_id, conflict)
                if notification:
                    notifications.append(notification)
        
        return notifications
    
    def _should_notify(self, conflict: SystemConflict) -> bool:
        """Check if conflict should trigger notification"""
        severity_levels = {
            "low": 1,
            "medium": 2,
            "high": 3,
            "critical": 4
        }
        
        min_severity = severity_levels.get(self.config["min_severity_for_notification"], 2)
        conflict_severity = severity_levels.get(conflict.severity, 1)
        
        return conflict_severity >= min_severity
    
    def _exceeded_notification_limit(self, user_id: str) -> bool:
        """Check if user has exceeded notification limits"""
        recent_notifications = [
            n for n in self.notification_history
            if n.user_id == user_id and 
            n.sent_at > datetime.now() - timedelta(hours=1)
        ]
        
        return len(recent_notifications) >= self.config["max_notifications_per_user_per_hour"]
    
    async def _create_user_notification(self, user_id: str, 
                                      conflict: SystemConflict) -> Optional[UserNotification]:
        """Create notification for specific user"""
        try:
            # Get user details
            user = self.user_db.get_user(user_id=user_id)
            if not user:
                return None
            
            # Create notification content
            title, message = self._create_notification_content(user, conflict)
            
            # Determine priority
            priority = self._determine_priority(conflict)
            
            # Create notification
            notification = UserNotification(
                notification_id=f"notif_{user_id}_{conflict.conflict_id}_{int(datetime.now().timestamp())}",
                user_id=user_id,
                conflict_id=conflict.conflict_id,
                notification_type=NotificationType.IN_APP,
                priority=priority,
                title=title,
                message=message,
                conflict_details=conflict.__dict__
            )
            
            return notification
            
        except Exception as e:
            logger.error(f"❌ Error creating notification for user {user_id}: {e}")
            return None
    
    def _create_notification_content(self, user: UserProfile, 
                                   conflict: SystemConflict) -> tuple[str, str]:
        """Create notification title and message"""
        conflict_type_names = {
            "multi_user_time_conflict": "Time Conflict",
            "location_capacity_conflict": "Location Conflict", 
            "traffic_impact_conflict": "Traffic Impact",
            "resource_conflict": "Resource Conflict"
        }
        
        conflict_name = conflict_type_names.get(conflict.conflict_type.value, "Conflict")
        
        title = f"⚠️ {conflict_name} Alert"
        
        message = f"""
Hello {user.username},

{conflict.description}

**Impact Analysis:**
- Affected Users: {len(conflict.affected_users)}
- Severity: {conflict.severity.upper()}

**Suggested Actions:**
{chr(10).join(f"• {resolution}" for resolution in conflict.suggested_resolutions[:3])}

**City Events Involved:**
{chr(10).join(f"• {event.get('title', 'Unknown Event')}" for event in conflict.city_events[:2])}

Please check your schedule and consider adjusting your plans.

Best regards,
City AI Agent
        """.strip()
        
        return title, message
    
    def _determine_priority(self, conflict: SystemConflict) -> NotificationPriority:
        """Determine notification priority based on conflict severity"""
        priority_map = {
            "low": NotificationPriority.LOW,
            "medium": NotificationPriority.MEDIUM,
            "high": NotificationPriority.HIGH,
            "critical": NotificationPriority.CRITICAL
        }
        
        return priority_map.get(conflict.severity, NotificationPriority.MEDIUM)
    
    async def _send_notifications(self, notifications: List[UserNotification]):
        """Send notifications to users"""
        for notification in notifications:
            try:
                # Send based on notification type
                if notification.notification_type == NotificationType.EMAIL:
                    await self.email_service.send_notification(notification)
                elif notification.notification_type == NotificationType.SMS:
                    await self.sms_service.send_notification(notification)
                elif notification.notification_type == NotificationType.PUSH:
                    await self.push_service.send_notification(notification)
                elif notification.notification_type == NotificationType.IN_APP:
                    await self.in_app_service.send_notification(notification)
                
                # Add to history
                self.notification_history.append(notification)
                
                logger.info(f"📧 Sent {notification.notification_type.value} notification to user {notification.user_id}")
                
            except Exception as e:
                logger.error(f"❌ Error sending notification to user {notification.user_id}: {e}")

    def get_conflicting_user_events(self) -> List[Dict[str, Any]]:
        """
        Get user events that are conflicting (user will be traveling soon)
        
        Returns:
            List of conflicting user events with route information
        """
        try:
            logger.info("🔍 Checking for conflicting user events...")
            
            current_time = datetime.now()
            check_time = current_time + timedelta(minutes=10)  # t+1 (next 10 minutes)
            
            # Ensure timezone-naive datetimes for comparison
            if current_time.tzinfo is not None:
                current_time = current_time.replace(tzinfo=None)
            if check_time.tzinfo is not None:
                check_time = check_time.replace(tzinfo=None)
            
            conflicting_events = []
            
            # Get all users
            all_users = self._get_all_users()
            
            for user in all_users:
                # Get user events for today
                today_start = current_time.replace(hour=0, minute=0, second=0, microsecond=0)
                today_end = current_time.replace(hour=23, minute=59, second=59, microsecond=999999)
                
                user_events = self.user_db.get_user_events(user.user_id, today_start, today_end)
                
                for user_event in user_events:
                    # Ensure event datetimes are timezone-naive for comparison
                    start_time = user_event.start_time
                    end_time = user_event.end_time
                    
                    if start_time and start_time.tzinfo is not None:
                        start_time = start_time.replace(tzinfo=None)
                    if end_time and end_time.tzinfo is not None:
                        end_time = end_time.replace(tzinfo=None)
                    
                    # Check if check_time falls between start_time and end_time
                    if (start_time and end_time and 
                        start_time <= check_time <= end_time):
                        
                        # This is a conflicting event - user will be traveling soon!
                        if user_event.source_location and user_event.destination_location:
                            conflicting_event = {
                                "user_id": user.user_id,
                                "event_id": user_event.event_id,
                                "title": user_event.title,
                                "source": user_event.source_location.name,
                                "destination": user_event.destination_location.name,
                                "start_time": user_event.start_time,
                                "end_time": user_event.end_time,
                                "event_type": user_event.event_type.value,
                                "description": user_event.description
                            }
                            conflicting_events.append(conflicting_event)
                            
                            logger.info(f"🚨 Conflicting event found: {user.username} traveling from {conflicting_event['source']} to {conflicting_event['destination']}")
            
            logger.info(f"✅ Found {len(conflicting_events)} conflicting user events")
            return conflicting_events
            
        except Exception as e:
            logger.error(f"❌ Error getting conflicting user events: {e}")
            return []
    
    def create_travel_notifications_for_conflicts(self, conflicting_events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Use Travel Planning Agent to create notifications for conflicting events
        
        Args:
            conflicting_events: List of conflicting user events
            
        Returns:
            List of travel notifications with summaries
        """
        try:
            logger.info(f"🤖 Using Travel Planning Agent to create notifications for {len(conflicting_events)} conflicts")
            
            notifications = []
            
            for event in conflicting_events:
                try:
                    user_id = event["user_id"]
                    source = event["source"]
                    destination = event["destination"]
                    start_time = event["start_time"]
                    
                    # Format date and time for Travel Agent
                    travel_date = start_time.strftime("%Y-%m-%d")
                    travel_time = start_time.strftime("%H:%M")
                    
                    logger.info(f"🔍 Travel Agent analyzing route: {source} → {destination}")
                    
                    # Create TravelRequest for the agent
                    from agents.travel_planning_agent import TravelRequest
                    travel_request = TravelRequest(
                        source=source,
                        destination=destination,
                        start_time=f"{travel_date} {travel_time}:00"
                    )
                    
                    # Use Travel Agent to get comprehensive analysis
                    travel_plan = self.travel_agent.plan_journey(travel_request)
                    
                    # Extract summary from travel plan
                    route_summary = travel_plan.route_summary
                    events_along_route = travel_plan.events_along_route
                    recommendations = travel_plan.recommendations
                    
                    # Create notification summary
                    if events_along_route:
                        event_count = len(events_along_route)
                        event_names = [event.get("title", "Event") for event in events_along_route[:3]]
                        events_text = ", ".join(event_names)
                        
                        summary = f"As you are going from {source} to {destination} on {travel_date} at {travel_time}, please note that there are {event_count} events along your route including {events_text} that might affect your travel time."
                    else:
                        summary = f"As you are going from {source} to {destination} on {travel_date} at {travel_time}, there are no significant events that will affect your travel."
                    
                    # Add time recommendation if available
                    if recommendations:
                        time_recommendation = ""
                        for rec in recommendations:
                            if any(keyword in rec.lower() for keyword in ["start early", "start after", "leave early", "delay", "wait"]):
                                time_recommendation = rec
                                break
                        
                        if time_recommendation:
                            summary += f" {time_recommendation}"
                    
                    # Create notification record
                    notification = {
                        "notification_id": f"notif_{user_id}_{int(datetime.now().timestamp())}",
                        "user_id": user_id,
                        "source": source,
                        "destination": destination,
                        "travel_date": travel_date,
                        "travel_time": travel_time,
                        "summary": summary,
                        "created_at": datetime.now().isoformat()
                    }
                    
                    notifications.append(notification)
                    
                    logger.info(f"✅ Created travel notification for user {user_id}")
                    logger.info(f"📝 Summary: {summary[:100]}...")
                    
                except Exception as e:
                    logger.error(f"❌ Error creating notification for event {event.get('event_id')}: {e}")
                    continue
            
            logger.info(f"✅ Created {len(notifications)} travel notifications using Travel Planning Agent")
            return notifications
            
        except Exception as e:
            logger.error(f"❌ Error creating travel notifications: {e}")
            return []
    
    def _get_all_users(self) -> List[UserProfile]:
        """Get all users from the database"""
        try:
            # Get all users from the database
            users = self.user_db.get_all_users()
            logger.info(f"📊 Retrieved {len(users)} users from database")
            return users
        except Exception as e:
            logger.error(f"❌ Error getting users from database: {e}")
            return []
    


class EmailNotificationService:
    """Email notification service"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.smtp_server = config.get("smtp_server", "smtp.gmail.com")
        self.smtp_port = config.get("smtp_port", 587)
        self.email_user = config.get("email_user")
        self.email_password = config.get("email_password")
    
    async def send_notification(self, notification: UserNotification):
        """Send email notification"""
        if not self.email_user or not self.email_password:
            logger.warning("⚠️ Email credentials not configured")
            return
        
        try:
            # Get user email
            user = UserDatabase().get_user(user_id=notification.user_id)
            if not user:
                return
            
            # Create email
            msg = MIMEMultipart()
            msg['From'] = self.email_user
            msg['To'] = user.email
            msg['Subject'] = notification.title
            
            msg.attach(MIMEText(notification.message, 'plain'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_user, self.email_password)
                server.send_message(msg)
                
        except Exception as e:
            logger.error(f"❌ Error sending email: {e}")

class SMSNotificationService:
    """SMS notification service"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.api_key = config.get("sms_api_key")
        self.api_url = config.get("sms_api_url")
    
    async def send_notification(self, notification: UserNotification):
        """Send SMS notification"""
        if not self.api_key:
            logger.warning("⚠️ SMS API not configured")
            return
        
        try:
            # Get user phone number (would need to be added to user model)
            user = UserDatabase().get_user(user_id=notification.user_id)
            if not user:
                return
            
            # Send SMS (implementation depends on SMS provider)
            # This is a placeholder for actual SMS implementation
            logger.info(f"📱 SMS notification would be sent to user {notification.user_id}")
            
        except Exception as e:
            logger.error(f"❌ Error sending SMS: {e}")

class PushNotificationService:
    """Push notification service"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.api_key = config.get("push_api_key")
    
    async def send_notification(self, notification: UserNotification):
        """Send push notification"""
        if not self.api_key:
            logger.warning("⚠️ Push notification API not configured")
            return
        
        try:
            # Send push notification (implementation depends on provider)
            # This is a placeholder for actual push notification implementation
            logger.info(f"📲 Push notification would be sent to user {notification.user_id}")
            
        except Exception as e:
            logger.error(f"❌ Error sending push notification: {e}")

class InAppNotificationService:
    """In-app notification service"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
    
    async def send_notification(self, notification: UserNotification):
        """Send in-app notification"""
        try:
            # Store notification in database for in-app display
            # This would be implemented based on your frontend requirements
            logger.info(f"🔔 In-app notification stored for user {notification.user_id}")
            
            # Example: Store in database for frontend to retrieve
            self._store_in_app_notification(notification)
            
        except Exception as e:
            logger.error(f"❌ Error sending in-app notification: {e}")
    
    def _store_in_app_notification(self, notification: UserNotification):
        """Store notification for in-app display"""
        # This would store the notification in a database table
        # for the frontend to retrieve and display
        pass

# Configuration example
DEFAULT_CONFIG = {
    "check_interval_minutes": 10,
    "notification_enabled": True,
    "email_enabled": True,
    "sms_enabled": False,
    "push_enabled": False,
    "in_app_enabled": True,
    "min_severity_for_notification": "medium",
    "max_notifications_per_user_per_hour": 3,
    "notification_cooldown_minutes": 30,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "email_user": "your-email@gmail.com",
    "email_password": "your-app-password"
}

# Usage example
async def main():
    """Start the real-time conflict detection service"""
    print("🚀 Starting Real-Time Conflict Detection Service")
    print("⏰ Running every 10 minutes for instant updates")
    
    # Initialize services
    user_db = UserDatabase()
    detector = RealTimeConflictDetector(user_db, DEFAULT_CONFIG)
    
    # Start the service
    await detector.start_real_time_detection()

if __name__ == "__main__":
    asyncio.run(main()) 