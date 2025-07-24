#!/usr/bin/env python3
"""
Help script for Bangalore City AI Agent System
Shows available options and resolves common issues
"""

import subprocess
import sys
import requests
from datetime import datetime

def check_port(port, service_name):
    """Check if a port is in use"""
    try:
        result = subprocess.run(['lsof', '-ti', f':{port}'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            return True, f"Port {port} is in use by PID {result.stdout.strip()}"
        else:
            return False, f"Port {port} is available"
    except:
        return False, f"Cannot check port {port}"

def check_service(url, service_name):
    """Check if a service is responding"""
    try:
        response = requests.get(url, timeout=3)
        if response.status_code == 200:
            return True, f"{service_name} is running"
        else:
            return False, f"{service_name} returned HTTP {response.status_code}"
    except requests.exceptions.RequestException:
        return False, f"{service_name} is not responding"

def main():
    print("🏙️ Bangalore City AI Agent - Help & Status")
    print("=" * 50)
    print()

    # Check system status
    print("📊 System Status Check:")
    
    # Check ports
    port_8000_status, port_8000_msg = check_port(8000, "Backend API")
    port_8001_status, port_8001_msg = check_port(8001, "Demo API")
    port_3000_status, port_3000_msg = check_port(3000, "React Frontend")
    
    print(f"   • {port_8000_msg}")
    print(f"   • {port_8001_msg}")
    print(f"   • {port_3000_msg}")
    print()

    # Check services
    print("🔍 Service Availability:")
    
    backend_status, backend_msg = check_service("http://localhost:8000", "Full Backend")
    demo_status, demo_msg = check_service("http://localhost:8001", "Demo Backend")
    frontend_status, frontend_msg = check_service("http://localhost:3000", "React Frontend")
    
    print(f"   • {backend_msg}")
    print(f"   • {demo_msg}")  
    print(f"   • {frontend_msg}")
    print()

    # Running options
    print("🚀 Available Options:")
    print()
    
    print("1️⃣ Simple Mode (Recommended - Node.js Compatible)")
    print("   ./start_simple.sh")
    print("   • Python frontend server (no Node.js issues)")
    print("   • Mock responses (unlimited queries)")
    print("   • Works with any Node.js version")
    print("   • Runs on ports 8001 (backend) + 3000 (frontend)")
    print()
    
    print("2️⃣ Demo Mode (React Frontend - Node.js 16-18)")
    print("   ./start_demo.sh")
    print("   • Full React frontend experience")
    print("   • Mock responses (unlimited queries)")
    print("   • Requires compatible Node.js version")
    print("   • Runs on ports 8001 (backend) + 3000 (frontend)")
    print()
    
    print("3️⃣ Full Mode (Real Gemini API)")  
    print("   ./start_fullstack.sh")
    print("   • Real AI responses from Gemini 2.0 Flash")
    print("   • Subject to rate limits (50 requests/day free tier)")
    print("   • Requires valid GOOGLE_API_KEY")
    print("   • Runs on ports 8000 (backend) + 3000 (frontend)")
    print()
    
    print("4️⃣ Command Line Interface")
    print("   python main.py")
    print("   • Text-based interaction")
    print("   • Full agent capabilities")
    print("   • Interactive or single query modes")
    print()

    # Troubleshooting
    print("🔧 Troubleshooting:")
    print()
    
    if port_8000_status or port_8001_status or port_3000_status:
        print("⚠️  Port Conflicts Detected:")
        if port_8000_status:
            print("   • Kill full backend: lsof -ti:8000 | xargs kill -9")
        if port_8001_status:
            print("   • Kill demo backend: lsof -ti:8001 | xargs kill -9")
        if port_3000_status:
            print("   • Kill frontend: lsof -ti:3000 | xargs kill -9")
        print("   • Or use: pkill -f 'python.*server.py' && pkill -f 'npm start'")
        print()
    
    print("💡 Common Issues:")
    print("   • Rate limits hit? → Use demo mode (./start_demo.sh)")
    print("   • Port conflicts? → Kill existing processes first")
    print("   • API key issues? → Check config.py or use demo mode")
    print("   • Frontend not loading? → Check backend is running first")
    print()
    
    print("📚 Documentation:")
    print("   • README.md - Complete system documentation")
    print("   • frontend/README.md - Frontend-specific docs")
    print("   • http://localhost:8000/docs - API documentation (full mode)")
    print("   • http://localhost:8001/docs - API documentation (demo mode)")
    print()
    
    # Quick actions
    print("⚡ Quick Actions:")
    if not demo_status and not backend_status:
        print("   🐍 Start simple mode: ./start_simple.sh (recommended)")
        print("   🎭 Start demo mode: ./start_demo.sh (if Node.js compatible)")
    if demo_status:
        print("   🌐 Open app: http://localhost:3000 (demo backend running)")
    if backend_status:
        print("   🌐 Open app: http://localhost:3000 (full backend running)")
    
    print()
    print("🎯 Recommendation:")
    if not demo_status and not backend_status:
        print("   Start with simple mode for testing: ./start_simple.sh")
        print("   (Works with any Node.js version, no dependency issues)")
    elif demo_status:
        print("   Demo backend is running - great for unlimited testing!")
    elif backend_status:
        print("   Full backend is running - you have real AI responses!")
    
    print()
    print(f"📅 Status checked at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main() 