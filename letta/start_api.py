#!/usr/bin/env python3
"""
Startup script for Letta Agent API with ngrok support
"""

import os
import sys
import subprocess
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_ngrok_auth():
    """Check if ngrok is authenticated"""
    try:
        result = subprocess.run(['ngrok', 'config', 'check'], 
                              capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Ngrok not authenticated. Please run: ngrok config add-authtoken YOUR_TOKEN")
            print("   Get your token from: https://dashboard.ngrok.com/get-started/your-authtoken")
            return False
        return True
    except FileNotFoundError:
        print("❌ Ngrok not found. Please install ngrok first:")
        print("   brew install ngrok/ngrok/ngrok")
        return False

def start_with_ngrok():
    """Start the API with ngrok tunneling"""
    print("🚀 Starting Letta Agent API with ngrok...")
    
    # Check ngrok authentication
    if not check_ngrok_auth():
        return
    
    # Check for API key
    if not os.getenv("LETTA_API_KEY"):
        print("❌ LETTA_API_KEY not found in environment variables")
        print("   Make sure your .env file contains: LETTA_API_KEY=your-key-here")
        return
    
    # Start the API server
    try:
        from api import start_server
        print("✅ Starting server with ngrok tunnel...")
        start_server(use_ngrok=True)
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

def start_local():
    """Start the API locally without ngrok"""
    print("🚀 Starting Letta Agent API locally...")
    
    # Check for API key
    if not os.getenv("LETTA_API_KEY"):
        print("❌ LETTA_API_KEY not found in environment variables")
        print("   Make sure your .env file contains: LETTA_API_KEY=your-key-here")
        return
    
    # Start the API server
    try:
        from api import start_server
        print("✅ Starting server locally...")
        print("📡 API Documentation: http://localhost:8000/docs")
        print("🔗 API Base URL: http://localhost:8000")
        start_server(use_ngrok=False)
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

def main():
    """Main function"""
    if len(sys.argv) > 1 and sys.argv[1] in ["--ngrok", "-n"]:
        start_with_ngrok()
    else:
        print("💡 Usage:")
        print("   python start_api.py          # Start locally")
        print("   python start_api.py --ngrok  # Start with ngrok tunnel")
        print()
        start_local()

if __name__ == "__main__":
    main()
