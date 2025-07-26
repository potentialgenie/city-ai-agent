# Postman Setup Guide for User Management API

## 📋 Overview
This guide will help you import and set up the User Management API collection in Postman for testing all endpoints.

## 🚀 Quick Setup

### Step 1: Import Collection
1. Open Postman
2. Click **Import** button
3. Select **Upload Files**
4. Choose `User_Management_API_Collection.json`
5. Click **Import**

### Step 2: Import Environment
1. Click **Import** button again
2. Select **Upload Files**
3. Choose `User_Management_API_Environment.json`
4. Click **Import**

### Step 3: Select Environment
1. In the top-right corner of Postman, click the environment dropdown
2. Select **"User Management API Environment"**

## 📁 Collection Structure

The collection is organized into 4 main folders:

### 1. Health Check
- **GET** `/health` - Check API status

### 2. User Management
- **POST** `/users` - Create user account
- **POST** `/users/login` - User login
- **GET** `/users/me` - Get user profile
- **PUT** `/users/me` - Update user profile
- **DELETE** `/users/me` - Delete user account

### 3. User Events
- **POST** `/users/me/events` - Create user event
- **GET** `/users/me/events` - Get all user events
- **GET** `/users/me/events?start_date=...&end_date=...` - Get events with date filter
- **GET** `/users/me/events/{event_id}` - Get specific event
- **PUT** `/users/me/events/{event_id}` - Update event
- **DELETE** `/users/me/events/{event_id}` - Delete event

### 4. Fetched Events
- **GET** `/events/fetched` - Get all fetched events
- **GET** `/events/fetched?category=events` - Get events by category
- **GET** `/events/fetched?start_date=...&end_date=...` - Get events by date range

### 5. Conflict Detection
- **POST** `/users/me/conflicts` - Detect conflicts

## 🔧 Environment Variables

The environment includes these variables:

| Variable | Description | Default Value |
|----------|-------------|---------------|
| `base_url` | API base URL | `http://localhost:8002` |
| `auth_token` | JWT authentication token | (empty) |
| `event_id` | Event ID for testing | (empty) |
| `user_id` | User ID for testing | (empty) |
| `test_email` | Test user email | `test@example.com` |
| `test_password` | Test user password | `password123` |
| `test_username` | Test username | `testuser` |

## 🧪 Testing Workflow

### 1. Start the API Server
```bash
# Make sure the server is running
source venv/bin/activate
python user_api.py
```

### 2. Test Health Check
1. Open **Health Check** request
2. Click **Send**
3. Should return: `{"status": "healthy", "timestamp": "..."}`

### 3. Create and Login User
1. **Create User** request:
   - Click **Send**
   - Copy the `token` from response
   - Set environment variable `auth_token` to this token

2. **Login User** request:
   - Click **Send**
   - Copy the `token` from response
   - Update environment variable `auth_token` if needed

### 4. Test User Profile
1. **Get User Profile** - Should return user details
2. **Update User Profile** - Modify interests and locations

### 5. Test User Events
1. **Create User Event** - Create a new event
2. Copy the `event_id` from response
3. Set environment variable `event_id` to this ID
4. **Get User Events** - Should show the created event
5. **Get Specific User Event** - Get the event by ID
6. **Update User Event** - Modify event details
7. **Delete User Event** - Remove the event

### 6. Test Fetched Events
1. **Get All Fetched Events** - View events from Agent-3
2. **Get Fetched Events by Category** - Filter by category
3. **Get Fetched Events by Date Range** - Filter by dates

### 7. Test Conflict Detection
1. **Detect Conflicts** - Check for conflicts between user and fetched events

## 🔄 Automated Testing

### Using Collection Runner
1. Click **Runner** in the top menu
2. Select the **User Management API Collection**
3. Choose the **User Management API Environment**
4. Click **Start Run**

### Using Newman (Command Line)
```bash
# Install Newman
npm install -g newman

# Run collection
newman run User_Management_API_Collection.json -e User_Management_API_Environment.json
```

## 📝 Request Examples

### Create User
```json
{
  "username": "{{test_username}}",
  "email": "{{test_email}}",
  "password": "{{test_password}}",
  "interests": ["music", "bangalore_news", "traffic"]
}
```

### Login User
```json
{
  "email": "{{test_email}}",
  "password": "{{test_password}}"
}
```

### Create Event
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

### Update Profile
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

### Detect Conflicts
```json
{
  "date": "2025-07-27"
}
```

## 🔐 Authentication

All protected endpoints require JWT authentication:

1. **Get Token**: Use **Login User** or **Create User** request
2. **Set Token**: Copy the `token` from response to `auth_token` environment variable
3. **Use Token**: All subsequent requests will automatically include the Authorization header

## 🚨 Common Issues

### 1. Server Not Running
**Error**: `Could not get any response`
**Solution**: Start the API server with `python user_api.py`

### 2. Invalid Token
**Error**: `401 Unauthorized`
**Solution**: Re-run **Login User** request and update `auth_token`

### 3. Missing Event ID
**Error**: `404 Not Found`
**Solution**: Create an event first and set the `event_id` environment variable

### 4. Port Already in Use
**Error**: `Address already in use`
**Solution**: Kill existing process or change port in `user_api.py`

## 📊 Expected Responses

### Successful User Creation
```json
{
  "message": "User created successfully",
  "user_id": "uuid-here",
  "token": "jwt-token-here"
}
```

### Successful Login
```json
{
  "message": "Login successful",
  "user_id": "uuid-here",
  "token": "jwt-token-here"
}
```

### User Profile
```json
{
  "user_id": "uuid-here",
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

### Event Created
```json
{
  "event_id": "uuid-here",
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

## 🎯 Tips for Testing

1. **Start with Health Check** - Always verify the server is running
2. **Use Environment Variables** - Don't hardcode values in requests
3. **Save Token Automatically** - Use Postman's "Tests" tab to auto-save tokens
4. **Test Error Cases** - Try invalid data to test error handling
5. **Use Collection Runner** - For automated testing of all endpoints

## 🔗 Integration with Agent-3

The User Management API integrates with your Agent-3 service:

1. **Fetched Events** - Events collected by Agent-3 are stored and accessible
2. **Conflict Detection** - Analyzes user events against fetched events
3. **Location Tracking** - Extracts coordinates from event descriptions
4. **Interest Matching** - Filters events based on user preferences

## 📞 Support

If you encounter issues:
1. Check the server logs for detailed error messages
2. Verify all environment variables are set correctly
3. Ensure the API server is running on the correct port
4. Check the `USER_API_DOCUMENTATION.md` for detailed API specifications 