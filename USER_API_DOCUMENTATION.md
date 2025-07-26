# User Management API Documentation

## Overview
The User Management API provides comprehensive functionality for managing users, events, and detecting conflicts with city events. It integrates with the Agent-3 service to provide intelligent conflict detection and event management.

**Base URL**: `http://localhost:8002`

## Authentication
All protected endpoints require JWT authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

## API Endpoints

### 1. Health Check
**GET** `/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-07-27T00:00:35.656989"
}
```

**cURL:**
```bash
curl -X GET http://localhost:8002/health
```

---

### 2. Create User
**POST** `/users`

Create a new user account.

**Request Body:**
```json
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "password123",
  "interests": ["music", "bangalore_news", "traffic"]
}
```

**Response:**
```json
{
  "message": "User created successfully",
  "user_id": "ccd62816-98e4-4f94-9cd7-19adeea75893",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**cURL:**
```bash
curl -X POST http://localhost:8002/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123",
    "interests": ["music", "bangalore_news", "traffic"]
  }'
```

---

### 3. Login User
**POST** `/users/login`

Authenticate user and get JWT token.

**Request Body:**
```json
{
  "email": "test@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "message": "Login successful",
  "user_id": "ccd62816-98e4-4f94-9cd7-19adeea75893",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**cURL:**
```bash
curl -X POST http://localhost:8002/users/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

---

### 4. Get User Profile
**GET** `/users/me`

Get current user's profile information.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "user_id": "ccd62816-98e4-4f94-9cd7-19adeea75893",
  "username": "testuser",
  "email": "test@example.com",
  "interests": ["music", "bangalore_news", "traffic"],
  "home_location": {
    "name": "Koramangala",
    "latitude": 12.9352,
    "longitude": 77.6245,
    "address": "Koramangala, Bangalore"
  },
  "work_location": {
    "name": "Electronic City",
    "latitude": 12.8458,
    "longitude": 77.6658,
    "address": "Electronic City, Bangalore"
  },
  "created_at": "2025-07-26T23:57:42.929261",
  "updated_at": "2025-07-26T23:57:42.929268"
}
```

**cURL:**
```bash
curl -X GET http://localhost:8002/users/me \
  -H "Authorization: Bearer <your_token>"
```

---

### 5. Update User Profile
**PUT** `/users/me`

Update current user's profile information.

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "interests": ["music", "bangalore_news", "traffic", "business"],
  "home_location": {
    "name": "Koramangala",
    "latitude": 12.9352,
    "longitude": 77.6245,
    "address": "Koramangala, Bangalore"
  },
  "work_location": {
    "name": "Electronic City",
    "latitude": 12.8458,
    "longitude": 77.6658,
    "address": "Electronic City, Bangalore"
  }
}
```

**cURL:**
```bash
curl -X PUT http://localhost:8002/users/me \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_token>" \
  -d '{
    "interests": ["music", "bangalore_news", "traffic", "business"],
    "home_location": {
      "name": "Koramangala",
      "latitude": 12.9352,
      "longitude": 77.6245,
      "address": "Koramangala, Bangalore"
    },
    "work_location": {
      "name": "Electronic City",
      "latitude": 12.8458,
      "longitude": 77.6658,
      "address": "Electronic City, Bangalore"
    }
  }'
```

---

### 6. Create User Event
**POST** `/users/me/events`

Create a new user event.

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "title": "Team Meeting",
  "description": "Weekly team standup meeting",
  "event_type": "meeting",
  "start_time": "2025-07-27T10:00:00",
  "end_time": "2025-07-27T11:00:00",
  "source_location": {
    "name": "Home",
    "latitude": 12.9352,
    "longitude": 77.6245,
    "address": "Koramangala, Bangalore"
  },
  "destination_location": {
    "name": "Office",
    "latitude": 12.8458,
    "longitude": 77.6658,
    "address": "Electronic City, Bangalore"
  },
  "is_recurring": true,
  "recurrence_pattern": "weekly"
}
```

**Event Types:**
- `work` - Work-related events
- `personal` - Personal events
- `meeting` - Meetings
- `travel` - Travel events
- `leisure` - Leisure activities
- `other` - Other events

**Response:**
```json
{
  "event_id": "94e793d0-e0a2-4465-ad14-a54a7b12fd3d",
  "title": "Team Meeting",
  "description": "Weekly team standup meeting",
  "event_type": "meeting",
  "start_time": "2025-07-27T10:00:00",
  "end_time": "2025-07-27T11:00:00",
  "source_location": {
    "name": "Home",
    "latitude": 12.9352,
    "longitude": 77.6245,
    "address": "Koramangala, Bangalore"
  },
  "destination_location": {
    "name": "Office",
    "latitude": 12.8458,
    "longitude": 77.6658,
    "address": "Electronic City, Bangalore"
  },
  "is_recurring": true,
  "recurrence_pattern": "weekly",
  "created_at": "2025-07-27T00:00:35.809776",
  "updated_at": "2025-07-27T00:00:35.809798"
}
```

**cURL:**
```bash
curl -X POST http://localhost:8002/users/me/events \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_token>" \
  -d '{
    "title": "Team Meeting",
    "description": "Weekly team standup meeting",
    "event_type": "meeting",
    "start_time": "2025-07-27T10:00:00",
    "end_time": "2025-07-27T11:00:00",
    "source_location": {
      "name": "Home",
      "latitude": 12.9352,
      "longitude": 77.6245,
      "address": "Koramangala, Bangalore"
    },
    "destination_location": {
      "name": "Office",
      "latitude": 12.8458,
      "longitude": 77.6658,
      "address": "Electronic City, Bangalore"
    },
    "is_recurring": true,
    "recurrence_pattern": "weekly"
  }'
```

---

### 7. Get User Events
**GET** `/users/me/events`

Get all user events with optional date filtering.

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `start_date` (optional): Start date filter (YYYY-MM-DD)
- `end_date` (optional): End date filter (YYYY-MM-DD)

**Response:**
```json
[
  {
    "event_id": "94e793d0-e0a2-4465-ad14-a54a7b12fd3d",
    "title": "Team Meeting",
    "description": "Weekly team standup meeting",
    "event_type": "meeting",
    "start_time": "2025-07-27T10:00:00",
    "end_time": "2025-07-27T11:00:00",
    "source_location": {
      "name": "Home",
      "latitude": 12.9352,
      "longitude": 77.6245,
      "address": "Koramangala, Bangalore"
    },
    "destination_location": {
      "name": "Office",
      "latitude": 12.8458,
      "longitude": 77.6658,
      "address": "Electronic City, Bangalore"
    },
    "is_recurring": true,
    "recurrence_pattern": "weekly",
    "created_at": "2025-07-27T00:00:35.809776",
    "updated_at": "2025-07-27T00:00:35.809798"
  }
]
```

**cURL:**
```bash
# Get all events
curl -X GET http://localhost:8002/users/me/events \
  -H "Authorization: Bearer <your_token>"

# Get events within date range
curl -X GET "http://localhost:8002/users/me/events?start_date=2025-07-27&end_date=2025-07-28" \
  -H "Authorization: Bearer <your_token>"
```

---

### 8. Get Specific User Event
**GET** `/users/me/events/{event_id}`

Get a specific user event by ID.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "event_id": "94e793d0-e0a2-4465-ad14-a54a7b12fd3d",
  "title": "Team Meeting",
  "description": "Weekly team standup meeting",
  "event_type": "meeting",
  "start_time": "2025-07-27T10:00:00",
  "end_time": "2025-07-27T11:00:00",
  "source_location": {
    "name": "Home",
    "latitude": 12.9352,
    "longitude": 77.6245,
    "address": "Koramangala, Bangalore"
  },
  "destination_location": {
    "name": "Office",
    "latitude": 12.8458,
    "longitude": 77.6658,
    "address": "Electronic City, Bangalore"
  },
  "is_recurring": true,
  "recurrence_pattern": "weekly",
  "created_at": "2025-07-27T00:00:35.809776",
  "updated_at": "2025-07-27T00:00:35.809798"
}
```

**cURL:**
```bash
curl -X GET http://localhost:8002/users/me/events/94e793d0-e0a2-4465-ad14-a54a7b12fd3d \
  -H "Authorization: Bearer <your_token>"
```

---

### 9. Update User Event
**PUT** `/users/me/events/{event_id}`

Update a specific user event.

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "title": "Updated Team Meeting",
  "description": "Updated weekly team standup meeting"
}
```

**cURL:**
```bash
curl -X PUT http://localhost:8002/users/me/events/94e793d0-e0a2-4465-ad14-a54a7b12fd3d \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_token>" \
  -d '{
    "title": "Updated Team Meeting",
    "description": "Updated weekly team standup meeting"
  }'
```

---

### 10. Delete User Event
**DELETE** `/users/me/events/{event_id}`

Delete a specific user event.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** 204 No Content

**cURL:**
```bash
curl -X DELETE http://localhost:8002/users/me/events/94e793d0-e0a2-4465-ad14-a54a7b12fd3d \
  -H "Authorization: Bearer <your_token>"
```

---

### 11. Get Fetched Events
**GET** `/events/fetched`

Get events fetched from external sources (Agent-3 service).

**Query Parameters:**
- `category` (optional): Filter by event category
- `start_date` (optional): Start date filter (YYYY-MM-DD)
- `end_date` (optional): End date filter (YYYY-MM-DD)

**Response:**
```json
[
  {
    "event_id": "event_123",
    "title": "Music Festival in Koramangala",
    "description": "A grand music festival will be held in Koramangala...",
    "source": "AllEvents.in",
    "category": "events",
    "start_time": "2025-07-28T18:00:00",
    "end_time": "2025-07-28T22:00:00",
    "location": {
      "name": "Koramangala",
      "latitude": 12.9352,
      "longitude": 77.6245,
      "address": "Koramangala, Bangalore"
    },
    "url": "https://example.com/music-festival",
    "fetched_at": "2025-07-26T23:57:42.929261"
  }
]
```

**cURL:**
```bash
# Get all fetched events
curl -X GET http://localhost:8002/events/fetched

# Get events by category
curl -X GET "http://localhost:8002/events/fetched?category=events"

# Get events within date range
curl -X GET "http://localhost:8002/events/fetched?start_date=2025-07-27&end_date=2025-07-28"
```

---

### 12. Detect Conflicts
**POST** `/users/me/conflicts`

Detect conflicts between user events and fetched events.

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "date": "2025-07-27"
}
```

**Response:**
```json
[
  {
    "conflict_id": "conflict_123",
    "user_event": {
      "event_id": "94e793d0-e0a2-4465-ad14-a54a7b12fd3d",
      "title": "Team Meeting",
      "description": "Weekly team standup meeting",
      "event_type": "meeting",
      "start_time": "2025-07-27T10:00:00",
      "end_time": "2025-07-27T11:00:00",
      "source_location": {
        "name": "Home",
        "latitude": 12.9352,
        "longitude": 77.6245,
        "address": "Koramangala, Bangalore"
      },
      "destination_location": {
        "name": "Office",
        "latitude": 12.8458,
        "longitude": 77.6658,
        "address": "Electronic City, Bangalore"
      },
      "is_recurring": true,
      "recurrence_pattern": "weekly",
      "created_at": "2025-07-27T00:00:35.809776",
      "updated_at": "2025-07-27T00:00:35.809798"
    },
    "fetched_event": {
      "event_id": "event_123",
      "title": "Music Festival in Koramangala",
      "description": "A grand music festival...",
      "source": "AllEvents.in",
      "category": "events",
      "start_time": "2025-07-27T10:30:00",
      "end_time": "2025-07-27T12:30:00",
      "location": {
        "name": "Koramangala",
        "latitude": 12.9352,
        "longitude": 77.6245,
        "address": "Koramangala, Bangalore"
      },
      "url": "https://example.com/music-festival",
      "fetched_at": "2025-07-26T23:57:42.929261"
    },
    "conflict_type": "time_overlap",
    "severity": "medium",
    "description": "Time overlap of 30 minutes between 'Team Meeting' and 'Music Festival in Koramangala'",
    "suggested_resolution": "Consider rescheduling one of the events or checking if they can be combined",
    "detected_at": "2025-07-27T00:00:35.809776"
  }
]
```

**Conflict Types:**
- `time_overlap` - Events overlap in time
- `location_conflict` - Events are at nearby locations
- `route_conflict` - Event affects travel route

**Severity Levels:**
- `low` - Minor conflict
- `medium` - Moderate conflict
- `high` - Significant conflict
- `critical` - Critical conflict

**cURL:**
```bash
curl -X POST http://localhost:8002/users/me/conflicts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_token>" \
  -d '{"date": "2025-07-27"}'
```

---

### 13. Delete User Account
**DELETE** `/users/me`

Delete current user account and all associated data.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** 204 No Content

**cURL:**
```bash
curl -X DELETE http://localhost:8002/users/me \
  -H "Authorization: Bearer <your_token>"
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "User with this email already exists"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid email or password"
}
```

### 404 Not Found
```json
{
  "detail": "User not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "email"],
      "msg": "Field required",
      "input": null
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Error creating user: Database connection failed"
}
```

---

## Data Models

### Location
```json
{
  "name": "Koramangala",
  "latitude": 12.9352,
  "longitude": 77.6245,
  "address": "Koramangala, Bangalore"
}
```

### User Event
```json
{
  "event_id": "uuid",
  "title": "Event Title",
  "description": "Event Description",
  "event_type": "meeting",
  "start_time": "2025-07-27T10:00:00",
  "end_time": "2025-07-27T11:00:00",
  "source_location": {
    "name": "Home",
    "latitude": 12.9352,
    "longitude": 77.6245,
    "address": "Koramangala, Bangalore"
  },
  "destination_location": {
    "name": "Office",
    "latitude": 12.8458,
    "longitude": 77.6658,
    "address": "Electronic City, Bangalore"
  },
  "is_recurring": true,
  "recurrence_pattern": "weekly",
  "created_at": "2025-07-27T00:00:35.809776",
  "updated_at": "2025-07-27T00:00:35.809798"
}
```

### Fetched Event
```json
{
  "event_id": "event_123",
  "title": "Event Title",
  "description": "Event Description",
  "source": "AllEvents.in",
  "category": "events",
  "start_time": "2025-07-28T18:00:00",
  "end_time": "2025-07-28T22:00:00",
  "location": {
    "name": "Koramangala",
    "latitude": 12.9352,
    "longitude": 77.6245,
    "address": "Koramangala, Bangalore"
  },
  "url": "https://example.com/event",
  "fetched_at": "2025-07-26T23:57:42.929261"
}
```

---

## Integration with Agent-3 Service

The User Management API integrates with the Agent-3 service to:

1. **Store Fetched Events**: Events collected by Agent-3 are stored in the user database
2. **Location Extraction**: Automatically extracts location coordinates from event descriptions
3. **Conflict Detection**: Analyzes user events against fetched events for conflicts
4. **Interest Matching**: Filters events based on user interests

### Integration Flow:
1. Agent-3 collects events from multiple sources
2. Events are converted to `FetchedEvent` objects with location data
3. Events are stored in the user database
4. Users can view events matching their interests
5. Conflict detection runs automatically when requested

---

## Testing

Use the provided test script to verify all endpoints:

```bash
# Run the test script
python test_user_api.py

# Or run individual curl commands
./user_api_curl_commands.sh
```

---

## Setup and Installation

1. **Install Dependencies:**
```bash
pip install fastapi uvicorn "pydantic[email]" pyjwt
```

2. **Start the Server:**
```bash
python user_api.py
```

3. **Access API Documentation:**
```
http://localhost:8002/docs
```

---

## Security Notes

- JWT tokens expire after 7 days
- Passwords are hashed using SHA-256
- All sensitive endpoints require authentication
- Input validation is performed on all requests
- SQL injection protection through parameterized queries 