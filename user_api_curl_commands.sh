#!/bin/bash

# User Management API Test Commands
# Base URL
BASE_URL="http://localhost:8002"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 User Management API Test Commands${NC}"
echo "=================================================="

# Test 1: Health Check
echo -e "\n${YELLOW}1. Health Check${NC}"
echo "curl -X GET $BASE_URL/health"
curl -X GET $BASE_URL/health
echo -e "\n"

# Test 2: Create User
echo -e "${YELLOW}2. Create User${NC}"
echo "curl -X POST $BASE_URL/users \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{\"username\": \"testuser\", \"email\": \"test@example.com\", \"password\": \"password123\", \"interests\": [\"music\", \"bangalore_news\", \"traffic\"]}'"
curl -X POST $BASE_URL/users \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "email": "test@example.com", "password": "password123", "interests": ["music", "bangalore_news", "traffic"]}'
echo -e "\n"

# Test 3: Login User
echo -e "${YELLOW}3. Login User${NC}"
echo "curl -X POST $BASE_URL/users/login \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{\"email\": \"test@example.com\", \"password\": \"password123\"}'"
LOGIN_RESPONSE=$(curl -s -X POST $BASE_URL/users/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}')
echo $LOGIN_RESPONSE

# Extract token from login response
TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"token":"[^"]*"' | cut -d'"' -f4)
echo -e "\n${GREEN}Extracted Token: $TOKEN${NC}\n"

# Test 4: Get User Profile
echo -e "${YELLOW}4. Get User Profile${NC}"
echo "curl -X GET $BASE_URL/users/me \\"
echo "  -H \"Authorization: Bearer $TOKEN\""
curl -X GET $BASE_URL/users/me \
  -H "Authorization: Bearer $TOKEN"
echo -e "\n"

# Test 5: Update User Profile
echo -e "${YELLOW}5. Update User Profile${NC}"
echo "curl -X PUT $BASE_URL/users/me \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -H \"Authorization: Bearer $TOKEN\" \\"
echo "  -d '{\"interests\": [\"music\", \"bangalore_news\", \"traffic\", \"business\"], \"home_location\": {\"name\": \"Koramangala\", \"latitude\": 12.9352, \"longitude\": 77.6245, \"address\": \"Koramangala, Bangalore\"}, \"work_location\": {\"name\": \"Electronic City\", \"latitude\": 12.8458, \"longitude\": 77.6658, \"address\": \"Electronic City, Bangalore\"}}'"
curl -X PUT $BASE_URL/users/me \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"interests": ["music", "bangalore_news", "traffic", "business"], "home_location": {"name": "Koramangala", "latitude": 12.9352, "longitude": 77.6245, "address": "Koramangala, Bangalore"}, "work_location": {"name": "Electronic City", "latitude": 12.8458, "longitude": 77.6658, "address": "Electronic City, Bangalore"}}'
echo -e "\n"

# Test 6: Create User Event
echo -e "${YELLOW}6. Create User Event${NC}"
echo "curl -X POST $BASE_URL/users/me/events \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -H \"Authorization: Bearer $TOKEN\" \\"
echo "  -d '{\"title\": \"Team Meeting\", \"description\": \"Weekly team standup meeting\", \"event_type\": \"meeting\", \"start_time\": \"2025-07-27T10:00:00\", \"end_time\": \"2025-07-27T11:00:00\", \"source_location\": {\"name\": \"Home\", \"latitude\": 12.9352, \"longitude\": 77.6245, \"address\": \"Koramangala, Bangalore\"}, \"destination_location\": {\"name\": \"Office\", \"latitude\": 12.8458, \"longitude\": 77.6658, \"address\": \"Electronic City, Bangalore\"}, \"is_recurring\": true, \"recurrence_pattern\": \"weekly\"}'"
EVENT_RESPONSE=$(curl -s -X POST $BASE_URL/users/me/events \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"title": "Team Meeting", "description": "Weekly team standup meeting", "event_type": "meeting", "start_time": "2025-07-27T10:00:00", "end_time": "2025-07-27T11:00:00", "source_location": {"name": "Home", "latitude": 12.9352, "longitude": 77.6245, "address": "Koramangala, Bangalore"}, "destination_location": {"name": "Office", "latitude": 12.8458, "longitude": 77.6658, "address": "Electronic City, Bangalore"}, "is_recurring": true, "recurrence_pattern": "weekly"}')
echo $EVENT_RESPONSE

# Extract event ID from response
EVENT_ID=$(echo $EVENT_RESPONSE | grep -o '"event_id":"[^"]*"' | cut -d'"' -f4)
echo -e "\n${GREEN}Extracted Event ID: $EVENT_ID${NC}\n"

# Test 7: Get User Events
echo -e "${YELLOW}7. Get User Events${NC}"
echo "curl -X GET $BASE_URL/users/me/events \\"
echo "  -H \"Authorization: Bearer $TOKEN\""
curl -X GET $BASE_URL/users/me/events \
  -H "Authorization: Bearer $TOKEN"
echo -e "\n"

# Test 8: Get Specific User Event
echo -e "${YELLOW}8. Get Specific User Event${NC}"
echo "curl -X GET $BASE_URL/users/me/events/$EVENT_ID \\"
echo "  -H \"Authorization: Bearer $TOKEN\""
curl -X GET $BASE_URL/users/me/events/$EVENT_ID \
  -H "Authorization: Bearer $TOKEN"
echo -e "\n"

# Test 9: Update User Event
echo -e "${YELLOW}9. Update User Event${NC}"
echo "curl -X PUT $BASE_URL/users/me/events/$EVENT_ID \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -H \"Authorization: Bearer $TOKEN\" \\"
echo "  -d '{\"title\": \"Updated Team Meeting\", \"description\": \"Updated weekly team standup meeting\"}'"
curl -X PUT $BASE_URL/users/me/events/$EVENT_ID \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"title": "Updated Team Meeting", "description": "Updated weekly team standup meeting"}'
echo -e "\n"

# Test 10: Get Fetched Events
echo -e "${YELLOW}10. Get Fetched Events${NC}"
echo "curl -X GET $BASE_URL/events/fetched"
curl -X GET $BASE_URL/events/fetched
echo -e "\n"

# Test 11: Get Fetched Events with Category Filter
echo -e "${YELLOW}11. Get Fetched Events with Category Filter${NC}"
echo "curl -X GET \"$BASE_URL/events/fetched?category=events\""
curl -X GET "$BASE_URL/events/fetched?category=events"
echo -e "\n"

# Test 12: Detect Conflicts
echo -e "${YELLOW}12. Detect Conflicts${NC}"
echo "curl -X POST $BASE_URL/users/me/conflicts \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -H \"Authorization: Bearer $TOKEN\" \\"
echo "  -d '{\"date\": \"2025-07-27\"}'"
curl -X POST $BASE_URL/users/me/conflicts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"date": "2025-07-27"}'
echo -e "\n"

# Test 13: Delete User Event
echo -e "${YELLOW}13. Delete User Event${NC}"
echo "curl -X DELETE $BASE_URL/users/me/events/$EVENT_ID \\"
echo "  -H \"Authorization: Bearer $TOKEN\""
curl -X DELETE $BASE_URL/users/me/events/$EVENT_ID \
  -H "Authorization: Bearer $TOKEN"
echo -e "\n"

# Test 14: Verify Event Deletion
echo -e "${YELLOW}14. Verify Event Deletion${NC}"
echo "curl -X GET $BASE_URL/users/me/events \\"
echo "  -H \"Authorization: Bearer $TOKEN\""
curl -X GET $BASE_URL/users/me/events \
  -H "Authorization: Bearer $TOKEN"
echo -e "\n"

# Test 15: Delete User Account
echo -e "${YELLOW}15. Delete User Account${NC}"
echo "curl -X DELETE $BASE_URL/users/me \\"
echo "  -H \"Authorization: Bearer $TOKEN\""
curl -X DELETE $BASE_URL/users/me \
  -H "Authorization: Bearer $TOKEN"
echo -e "\n"

echo -e "${GREEN}✅ All API tests completed!${NC}"
echo -e "${BLUE}📝 Note: Some endpoints may return empty results if no data exists${NC}" 