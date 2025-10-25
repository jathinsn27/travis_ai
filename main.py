#!/usr/bin/env python3
"""
Main entry point for Travis AI - Letta Agent with Slack Integration
"""

import sys
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    """Main function to start the API"""
    print("🚀 Starting Travis AI - Letta Agent with Slack Integration")
    print("=" * 60)
    
    # Check for required environment variables
    required_vars = ["LETTA_API_KEY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("   Please add them to your .env file")
        return 1
    
    # Check for optional Slack token
    if not os.getenv("SLACK_BOT_TOKEN"):
        print("⚠️  SLACK_BOT_TOKEN not found - Slack posting will be disabled")
        print("   Add SLACK_BOT_TOKEN to .env file to enable Slack responses")
    else:
        print("✅ SLACK_BOT_TOKEN found - Slack posting enabled")
    
    # Start the API
    try:
        from simple_api import start_server
        
        use_ngrok = "--ngrok" in sys.argv
        start_server(use_ngrok=use_ngrok)
        
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
        return 0
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
