#!/usr/bin/env python3
"""
Simple API with single /conversation endpoint
Handles both Slack authentication and Letta agent conversations
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import json
import os
import re
from dotenv import load_dotenv
from letta.create_agent import LettaAgentManager
from slack_sdk import WebClient

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Simple Letta Agent API",
    description="Single endpoint for Slack auth and Letta conversations",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent manager and Slack client
agent_manager = None
slack_client = None
AGENT_ID = "agent-2ed1f26b-6de6-4d1a-8466-b89e12482f71"

# Simple greeting patterns to filter out (more restrictive)
SIMPLE_GREETINGS = [
    r'^hi\s*$', r'^hey\s*$', r'^hiya\s*$',
    r'^good\s+(morning|afternoon|evening)\s*$',
    r'^what\'?s\s+up\s*$', r'^how\s+are\s+you\s*$',
    r'^thanks?\s*$', r'^thank\s+you\s*$',
    r'^ok\s*$', r'^okay\s*$', r'^sure\s*$',
    r'^yes\s*$', r'^no\s*$', r'^yep\s*$', r'^nope\s*$'
]

def is_simple_greeting(message: str) -> bool:
    """Check if message is a simple greeting that should be filtered out"""
    if not message or len(message.strip()) < 1:
        return True
    
    message_lower = message.lower().strip()
    
    # Check against simple greeting patterns (removed "hello" from filtering)
    for pattern in SIMPLE_GREETINGS:
        if re.match(pattern, message_lower):
            return True
    
    # Only filter out very short single-word responses
    words = message_lower.split()
    if len(words) == 1 and len(message_lower) < 3:
        return True
    
    return False

def log_request_info(request_type: str, user: str = None, message: str = None, should_process: bool = True):
    """Enhanced logging for requests"""
    if request_type == "slack_challenge":
        print(f"🔐 Slack URL verification challenge received")
    elif request_type == "slack_message":
        if should_process:
            print(f"📨 Slack message from {user}: {message[:50]}{'...' if len(message) > 50 else ''}")
        else:
            print(f"📨 Slack message from {user}: '{message}' (filtered out - simple greeting)")
    elif request_type == "direct_conversation":
        if should_process:
            print(f"💬 Direct conversation: {message[:50]}{'...' if len(message) > 50 else ''}")
        else:
            print(f"💬 Direct conversation: '{message}' (filtered out - simple greeting)")
    elif request_type == "slack_app_mention":
        print(f"📢 Slack app mention from {user}")
    else:
        print(f"📨 Received {request_type} event")

def post_slack_message(channel: str, text: str, thread_ts: str = None):
    """Post a message to Slack channel"""
    global slack_client
    
    if not slack_client:
        print("⚠️  Slack client not available, cannot post message")
        return False
    
    try:
        response = slack_client.chat_postMessage(
            channel=channel,
            text=text,
            thread_ts=thread_ts  # optional: keeps reply in a thread
        )
        
        if response["ok"]:
            print(f"✅ Posted message to Slack channel {channel}")
            return True
        else:
            print(f"❌ Failed to post message to Slack: {response.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error posting message to Slack: {e}")
        return False

@app.on_event("startup")
async def startup_event():
    """Initialize the agent manager and Slack client on startup"""
    global agent_manager, slack_client
    try:
        # Initialize Letta agent manager
        agent_manager = LettaAgentManager()
        agent_manager.agent_id = AGENT_ID
        print("✅ Agent manager initialized successfully")
        print(f"✅ Using agent: {AGENT_ID}")
        
        # Initialize Slack client
        slack_token = os.getenv("SLACK_BOT_TOKEN")
        if slack_token:
            slack_client = WebClient(token=slack_token)
            print("✅ Slack client initialized successfully")
        else:
            print("⚠️  SLACK_BOT_TOKEN not found in environment variables")
            print("   Slack message posting will be disabled")
    except Exception as e:
        print(f"❌ Error initializing services: {e}")
        raise

@app.post("/conversation")
async def conversation(request: Request):
    """
    Single endpoint that handles:
    1. Slack URL verification challenge
    2. Slack message events
    3. Direct conversation requests
    """
    try:
        # Get the request body
        body = await request.json()
        
        print(f"🔍 DEBUG: Received request")
        print(f"   Request type: {body.get('type', 'unknown')}")
        print(f"   Full body: {json.dumps(body, indent=2)}")
        
        # Handle Slack URL verification challenge
        if body.get("type") == "url_verification":
            challenge = body.get("challenge")
            if challenge:
                log_request_info("slack_challenge")
                return {"challenge": challenge}
            else:
                raise HTTPException(status_code=400, detail="Missing challenge parameter")
        
        # Handle Slack event callbacks
        elif body.get("type") == "event_callback":
            event = body.get("event", {})
            event_type = event.get("type")
            
            print(f"🔍 DEBUG: Processing Slack event_callback")
            print(f"   Event type: {event_type}")
            print(f"   Event data: {json.dumps(event, indent=2)}")
            
            # Handle message events
            if event_type == "message":
                print(f"🔍 DEBUG: Processing message event")
                print(f"   Bot ID: {event.get('bot_id', 'None')}")
                print(f"   User: {event.get('user', 'None')}")
                print(f"   Channel: {event.get('channel', 'None')}")
                print(f"   Text: {event.get('text', 'None')}")
                print(f"   Subtype: {event.get('subtype', 'None')}")
                
                # Skip if it's from a bot
                if event.get("bot_id"):
                    print(f"🔍 DEBUG: Skipping message from bot: {event.get('bot_id')}")
                    return {"status": "skipped", "reason": "bot_message"}
                
                # Skip if it's a message subtype (like channel_join, etc.)
                if event.get("subtype"):
                    print(f"🔍 DEBUG: Skipping message with subtype: {event.get('subtype')}")
                    return {"status": "skipped", "reason": f"subtype_{event.get('subtype')}"}
                
                message_text = event.get("text", "")
                user = event.get("user", "")
                
                if message_text:
                    print(f"🔍 DEBUG: Processing message text: '{message_text}'")
                    
                    # Check if it's a simple greeting to filter out
                    if is_simple_greeting(message_text):
                        print(f"🔍 DEBUG: Message filtered as simple greeting")
                        log_request_info("slack_message", user, message_text, should_process=False)
                        return {"status": "filtered", "reason": "simple_greeting"}
                    
                    # Log the message and process it
                    print(f"🔍 DEBUG: Message passed filtering, sending to Letta agent")
                    log_request_info("slack_message", user, message_text, should_process=True)
                    
                    # Send to Letta agent
                    if agent_manager:
                        print(f"🔍 DEBUG: Sending to Letta agent...")
                        response = agent_manager.send_message(message_text)
                        
                        # Extract the assistant response
                        assistant_message = None
                        for msg in response.messages:
                            if msg.message_type == "assistant_message":
                                assistant_message = msg.content
                                break
                        
                        if assistant_message:
                            print(f"🤖 Letta response: {assistant_message[:100]}{'...' if len(assistant_message) > 100 else ''}")
                            
                            # Post the response back to Slack
                            channel = event.get("channel")
                            thread_ts = event.get("ts")  # Use the original message timestamp for threading
                            
                            post_success = False
                            if channel:
                                print(f"🔍 DEBUG: Posting response to Slack channel {channel}")
                                post_success = post_slack_message(channel, assistant_message, thread_ts)
                                if post_success:
                                    print(f"✅ Response posted to Slack successfully")
                                else:
                                    print(f"❌ Failed to post response to Slack")
                            else:
                                print(f"⚠️  No channel found in event, cannot post to Slack")
                            
                            return {
                                "status": "processed",
                                "response": assistant_message,
                                "agent_id": AGENT_ID,
                                "event_type": "message",
                                "posted_to_slack": post_success if channel else False
                            }
                        else:
                            print(f"🔍 DEBUG: No assistant message found in response")
                            return {"status": "no_response", "reason": "no_assistant_message"}
                    else:
                        print(f"🔍 DEBUG: Agent manager not available")
                        return {"status": "error", "reason": "agent_manager_not_available"}
                else:
                    print(f"🔍 DEBUG: No message text found")
                    return {"status": "skipped", "reason": "no_message_text"}
            
            # Handle app mentions
            elif event_type == "app_mention":
                user = event.get("user", "")
                message_text = event.get("text", "")
                
                print(f"🔍 DEBUG: Processing app_mention from user: {user}")
                print(f"🔍 DEBUG: App mention text: '{message_text}'")
                
                # Extract the actual message text (remove @bot mentions)
                # The text might be like "<@U09NE6B45GT> this is it"
                # We want to extract "this is it"
                import re
                # Remove @user mentions from the text
                clean_text = re.sub(r'<@[A-Z0-9]+>', '', message_text).strip()
                
                print(f"🔍 DEBUG: Cleaned text: '{clean_text}'")
                
                if clean_text:
                    # Check if it's a simple greeting to filter out
                    if is_simple_greeting(clean_text):
                        print(f"🔍 DEBUG: App mention filtered as simple greeting")
                        log_request_info("slack_app_mention", user, clean_text, should_process=False)
                        return {"status": "filtered", "reason": "simple_greeting"}
                    
                    # Log the message and process it
                    print(f"🔍 DEBUG: App mention passed filtering, sending to Letta agent")
                    log_request_info("slack_app_mention", user, clean_text, should_process=True)
                    
                    # Send to Letta agent
                    if agent_manager:
                        print(f"🔍 DEBUG: Sending app mention to Letta agent...")
                        response = agent_manager.send_message(clean_text)
                        
                        # Extract the assistant response
                        assistant_message = None
                        for msg in response.messages:
                            if msg.message_type == "assistant_message":
                                assistant_message = msg.content
                                break
                        
                        if assistant_message:
                            print(f"🤖 Letta response: {assistant_message[:100]}{'...' if len(assistant_message) > 100 else ''}")
                            
                            # Post the response back to Slack
                            channel = event.get("channel")
                            thread_ts = event.get("ts")  # Use the original message timestamp for threading
                            
                            if channel:
                                print(f"🔍 DEBUG: Posting response to Slack channel {channel}")
                                post_success = post_slack_message(channel, assistant_message, thread_ts)
                                if post_success:
                                    print(f"✅ Response posted to Slack successfully")
                                else:
                                    print(f"❌ Failed to post response to Slack")
                            else:
                                print(f"⚠️  No channel found in event, cannot post to Slack")
                            
                            return {
                                "status": "processed",
                                "response": assistant_message,
                                "agent_id": AGENT_ID,
                                "event_type": "app_mention",
                                "posted_to_slack": post_success if channel else False
                            }
                        else:
                            print(f"🔍 DEBUG: No assistant message found in response")
                            return {"status": "no_response", "reason": "no_assistant_message"}
                    else:
                        print(f"🔍 DEBUG: Agent manager not available")
                        return {"status": "error", "reason": "agent_manager_not_available"}
                else:
                    print(f"🔍 DEBUG: No text found in app mention")
                    return {"status": "skipped", "reason": "no_text_in_mention"}
            
            else:
                print(f"🔍 DEBUG: Unknown event type: {event_type}")
                log_request_info(f"slack_{event_type}")
                return {"status": "received", "event_type": event_type}
        
        # Handle direct conversation requests (non-Slack)
        else:
            # Check if it's a direct conversation request
            message = body.get("message")
            if message:
                # Check if it's a simple greeting to filter out
                if is_simple_greeting(message):
                    log_request_info("direct_conversation", message=message, should_process=False)
                    return {
                        "status": "filtered",
                        "reason": "simple_greeting",
                        "message": "Simple greetings are filtered out. Please ask a specific question."
                    }
                
                # Log the message and process it
                log_request_info("direct_conversation", message=message, should_process=True)
                
                # Send to Letta agent
                if agent_manager:
                    response = agent_manager.send_message(message)
                    
                    # Extract the assistant response
                    assistant_message = None
                    reasoning = None
                    for msg in response.messages:
                        if msg.message_type == "assistant_message":
                            assistant_message = msg.content
                        elif msg.message_type == "reasoning_message":
                            reasoning = msg.reasoning
                    
                    if assistant_message:
                        print(f"🤖 Letta response: {assistant_message[:100]}{'...' if len(assistant_message) > 100 else ''}")
                        return {
                            "agent_id": AGENT_ID,
                            "response": assistant_message,
                            "reasoning": reasoning,
                            "message_type": "assistant_message"
                        }
            
            # If no message provided, return error
            raise HTTPException(status_code=400, detail="No message provided")
    
    except Exception as e:
        print(f"❌ Error in conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Simple Letta Agent API",
        "version": "1.0.0",
        "agent_id": AGENT_ID,
        "endpoint": "POST /conversation",
        "description": "Single endpoint for Slack auth and Letta conversations"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Simple Letta Agent API is running",
        "agent_id": AGENT_ID
    }

def start_server(host: str = "0.0.0.0", port: int = 8000, use_ngrok: bool = False):
    """Start the FastAPI server with optional ngrok tunneling"""
    if use_ngrok:
        from pyngrok import ngrok
        try:
            # Use the static domain from environment variable
            ngrok_domain = os.getenv("NGROK_DOMAIN")
            if ngrok_domain:
                ngrok_tunnel = ngrok.connect(port, domain=ngrok_domain)
                print(f"🌐 Ngrok tunnel created with static domain: {ngrok_tunnel.public_url}")
            else:
                print("⚠️  NGROK_DOMAIN not set, using random domain")
                ngrok_tunnel = ngrok.connect(port)
                print(f"🌐 Ngrok tunnel created: {ngrok_tunnel.public_url}")
        except Exception as e:
            print(f"⚠️  Could not use static domain, falling back: {e}")
            ngrok_tunnel = ngrok.connect(port)
            print(f"🌐 Ngrok tunnel created: {ngrok_tunnel.public_url}")
        
        print(f"📡 API Documentation: {ngrok_tunnel.public_url}/docs")
        print(f"🔗 API Base URL: {ngrok_tunnel.public_url}")
        print(f"🔗 Conversation Endpoint: {ngrok_tunnel.public_url}/conversation")
        print(f"🔗 Slack Events URL: {ngrok_tunnel.public_url}/conversation")
    
    # Start the server
    uvicorn.run(
        "simple_api:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    import sys
    
    use_ngrok = "--ngrok" in sys.argv or "-n" in sys.argv
    
    if use_ngrok:
        print("🚀 Starting Simple Letta Agent API with ngrok...")
    else:
        print("🚀 Starting Simple Letta Agent API locally...")
        print("💡 Add --ngrok flag to enable ngrok tunneling")
    
    start_server(use_ngrok=use_ngrok)
