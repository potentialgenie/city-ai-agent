# Bangalore City AI Agent - Frontend

A minimalistic React frontend for testing the Bangalore City AI Agent system.

## Features

- **Chat Interface**: Clean, modern chat UI for interacting with the AI agent
- **Quick Questions**: Pre-defined questions for common queries
- **Real-time Status**: Shows service status and vector database stats
- **Responsive Design**: Works on desktop and mobile devices
- **Loading States**: Visual feedback during API calls

## Quick Start

### Prerequisites

Make sure you have Node.js (v16+) installed.

### Installation

```bash
cd frontend
npm install
```

### Running the Frontend

1. **Start the backend first** (from the project root):
```bash
python api_server.py
```

2. **Start the React frontend** (in a new terminal):
```bash
cd frontend
npm start
```

The frontend will be available at `http://localhost:3000`

## API Integration

The frontend communicates with the FastAPI backend running on `http://localhost:8000`

### Available Endpoints:
- `POST /api/v1/query` - Send queries to Agent-1
- `GET /api/v1/service/status` - Get service status
- `GET /api/v1/weather/{location}` - Quick weather queries
- `GET /api/v1/traffic/{area}` - Quick traffic queries

## Usage

1. **Ask Questions**: Type any question about Bangalore in the input field
2. **Quick Questions**: Click on predefined questions for common queries
3. **Service Status**: Monitor the system status in the header
4. **Conversation**: View chat history and agent responses

## Example Queries

- "What's the weather in Koramangala?"
- "How is traffic in Whitefield?"
- "Find hospitals near Electronic City"
- "What's trending in Bangalore today?"
- "Plan a journey from Indiranagar to Electronic City"

## Tech Stack

- **React 18** - Frontend framework
- **Axios** - HTTP client for API calls
- **Lucide React** - Icons
- **CSS3** - Custom styling with gradients and animations

## Development

```bash
npm start          # Start development server
npm run build      # Build for production
npm test           # Run tests
```

## Production Build

```bash
npm run build
```

The build files will be in the `build/` directory and can be served by any static file server.

---

**Built for testing the Bangalore City AI Agent System** 🏙️ 