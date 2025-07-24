#!/usr/bin/env python3
"""
Simple HTTP Server for React Frontend
Alternative to npm start for Node.js compatibility issues
"""

import http.server
import socketserver
import os
import sys
import threading
import time
import webbrowser
from pathlib import Path

# Configuration
PORT = 3000
DIRECTORY = "build"  # React build directory

def create_build():
    """Create a simple build directory with static files"""
    build_dir = Path("build")
    build_dir.mkdir(exist_ok=True)
    
    # Create index.html
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Bangalore City AI Agent</title>
    <style>
        body {
            margin: 0;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        .container {
            max-width: 800px;
            width: 90%;
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
            text-align: center;
        }
        h1 {
            color: #333;
            margin-bottom: 20px;
            font-size: 2.5em;
        }
        .status {
            color: #666;
            margin-bottom: 30px;
            font-size: 1.2em;
        }
        .query-form {
            margin-bottom: 30px;
        }
        #queryInput {
            width: 70%;
            padding: 15px;
            border: 2px solid #667eea;
            border-radius: 10px;
            font-size: 16px;
            margin-right: 10px;
        }
        #queryButton {
            padding: 15px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            cursor: pointer;
        }
        #queryButton:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }
        .quick-questions {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }
        .quick-btn {
            padding: 12px;
            background: #f1f5f9;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s ease;
        }
        .quick-btn:hover {
            background: #e2e8f0;
            transform: translateY(-1px);
        }
        .response-area {
            min-height: 200px;
            background: #f8fafc;
            border-radius: 10px;
            padding: 20px;
            text-align: left;
            border: 1px solid #e2e8f0;
            white-space: pre-wrap;
        }
        .loading {
            color: #667eea;
            font-style: italic;
        }
        .error {
            color: #ef4444;
        }
        .success {
            color: #22c55e;
        }
        .note {
            background: #fef3cd;
            border: 1px solid #fbbf24;
            border-radius: 8px;
            padding: 15px;
            margin-top: 20px;
            color: #92400e;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏙️ Bangalore City AI Agent</h1>
        <div class="status">Your intelligent assistant for Bangalore city information</div>
        
        <div class="query-form">
            <input type="text" id="queryInput" placeholder="Ask me anything about Bangalore..." />
            <button id="queryButton" onclick="sendQuery()">Send</button>
        </div>
        
        <div class="quick-questions">
            <button class="quick-btn" onclick="setQuery('What\\'s the weather in Koramangala?')">
                ☀️ Weather in Koramangala
            </button>
            <button class="quick-btn" onclick="setQuery('How is traffic in Whitefield?')">
                🚗 Traffic in Whitefield
            </button>
            <button class="quick-btn" onclick="setQuery('Find hospitals near Electronic City')">
                🏥 Hospitals near Electronic City
            </button>
            <button class="quick-btn" onclick="setQuery('What\\'s trending in Bangalore today?')">
                📱 Trending in Bangalore
            </button>
        </div>
        
        <div class="response-area" id="responseArea">
            Welcome! Ask me anything about Bangalore - weather, traffic, places, events, and more.
            
Try asking:
• "What's the weather like in Koramangala?"
• "How is traffic in Whitefield right now?"
• "Find good restaurants near Indiranagar"
• "What events are happening in Bangalore this weekend?"
        </div>
        
        <div class="note">
            <strong>Note:</strong> This is a simplified interface. For the full React experience, resolve the Node.js compatibility issues or use an older Node.js version (16-18).
        </div>
    </div>

    <script>
        const API_BASE_URL = 'http://localhost:8001/api/v1'; // Demo mode
        
        function setQuery(query) {
            document.getElementById('queryInput').value = query;
        }
        
        async function sendQuery() {
            const input = document.getElementById('queryInput');
            const responseArea = document.getElementById('responseArea');
            const query = input.value.trim();
            
            if (!query) return;
            
            // Show loading
            responseArea.innerHTML = '<div class="loading">🤔 Thinking...</div>';
            
            try {
                const response = await fetch(`${API_BASE_URL}/query`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ question: query })
                });
                
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}`);
                }
                
                const data = await response.json();
                
                responseArea.innerHTML = `
                    <div class="success"><strong>Response:</strong></div>
                    <div>${data.response}</div>
                    <br>
                    <div style="color: #666; font-size: 0.9em;">
                        Agent: ${data.agent} | Tools used: ${data.tools_used ? data.tools_used.join(', ') : 'None'}
                    </div>
                `;
                
            } catch (error) {
                responseArea.innerHTML = `
                    <div class="error"><strong>Error:</strong></div>
                    <div>Failed to get response: ${error.message}</div>
                    <br>
                    <div style="color: #666;">
                        Make sure the demo backend is running: <code>python demo_mode_server.py</code>
                    </div>
                `;
            }
            
            // Clear input
            input.value = '';
        }
        
        // Allow Enter key to send query
        document.getElementById('queryInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendQuery();
            }
        });
        
        // Test backend connection on load
        fetch(`${API_BASE_URL}/service/status`)
            .then(response => response.json())
            .then(data => {
                console.log('Backend status:', data);
            })
            .catch(error => {
                console.log('Backend not accessible:', error);
            });
    </script>
</body>
</html>"""
    
    with open(build_dir / "index.html", "w") as f:
        f.write(html_content)
    
    print(f"✅ Created static build in {build_dir}/")

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', '*')
        self.send_header('Access-Control-Allow-Headers', '*')
        super().end_headers()

def start_server():
    """Start the HTTP server"""
    try:
        with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
            print(f"🌐 Server running at http://localhost:{PORT}")
            print(f"📁 Serving files from {DIRECTORY}/ directory")
            print("⏹️  Press Ctrl+C to stop")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🔄 Server stopped")
    except OSError as e:
        if e.errno == 48:  # Address already in use
            print(f"❌ Port {PORT} is already in use")
            print(f"💡 Kill existing process: lsof -ti:{PORT} | xargs kill -9")
        else:
            print(f"❌ Server error: {e}")

def main():
    print("🏙️ Bangalore City AI Agent - Simple Frontend Server")
    print("=" * 50)
    
    # Create build directory if it doesn't exist
    if not os.path.exists(DIRECTORY):
        print("📦 Creating static build...")
        create_build()
    
    # Start server
    start_server()

if __name__ == "__main__":
    main() 