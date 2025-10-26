#!/usr/bin/env python3
"""
Slack Integration API with Two Workflows:

Workflow 1: Regular Messages (no @bot mention)
- Append message to user's chats block using memory_insert
- Format: "persona_name: message_text"

Workflow 2: Bot Mentions (@bot in message)
- Each agent summarizes their preferences from chats block
- Store summaries in summary blocks
- Planner analyzes conflicts and generates final itinerary
- Post final plan to Slack
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import json
import os
import re
import sys
from dotenv import load_dotenv
from slack_sdk import WebClient

# Load environment variables
load_dotenv()

# Add letta folder to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'letta'))

# Import workflow handlers
try:
    from user_message_handler import UserMessageHandler
    from dedicated_planner_agent import DedicatedPlannerAgent
except ImportError as e:
    print(f"⚠️  Workflow handler imports may fail: {e}")

# Initialize FastAPI app
app = FastAPI(
    title="Letta Agent Slack Integration API",
    description="Handles user messages and bot triggers for group trip planning",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Slack client
slack_client = None

# Message deduplication (track processed messages)
processed_messages = set()

# Bot user ID (from environment or hardcoded)
BOT_USER_ID = os.getenv("SLACK_BOT_USER_ID", "U09NE6B45GT")

# Simple greeting patterns to filter out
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
    
    # Check against simple greeting patterns
    for pattern in SIMPLE_GREETINGS:
        if re.match(pattern, message_lower):
            return True
    
    # Only filter out very short single-word responses
    words = message_lower.split()
    if len(words) == 1 and len(message_lower) < 3:
        return True
    
    return False

def extract_location_from_message(message_text: str) -> str:
    """Extract destination/location from @bot message.
    
    Examples:
    - "@bot plan a trip to goa" → "goa"
    - "@bot i want to visit bali" → "bali"
    - "@bot plan for himalayas" → "himalayas"
    - "@bot start planning" → "" (no location)
    """
    try:
        # Remove @bot mention first
        clean_text = re.sub(r'<@[A-Z0-9]+>|\s*@bot\s*', '', message_text, flags=re.IGNORECASE).strip()
        
        # Common location keywords and patterns
        location_keywords = [
            r'to\s+(\w+)',          # "to goa" → goa
            r'in\s+(\w+)',          # "in bali" → bali
            r'for\s+(\w+)',         # "for himalayas" → himalayas
            r'visit\s+(\w+)',       # "visit delhi" → delhi
            r'trip\s+to\s+(\w+)',   # "trip to goa" → goa
        ]
        
        for pattern in location_keywords:
            match = re.search(pattern, clean_text, re.IGNORECASE)
            if match:
                location = match.group(1).strip()
                # Filter out common verbs/words that aren't locations
                exclude = ['a', 'the', 'me', 'you', 'him', 'her', 'us', 'them']
                if location.lower() not in exclude and len(location) > 2:
                    return location.lower()
        
        return ""  # No location found
    except Exception as e:
        print(f"⚠️  Error extracting location: {e}")
        return ""

def has_bot_mention(text: str) -> bool:
    """Check if message mentions the bot (@bot or <@BOT_USER_ID>)"""
    if not text:
        return False
    return f"<@{BOT_USER_ID}>" in text or "@bot" in text.lower()

def create_message_id(user: str, text: str, ts: str) -> str:
    """Create unique ID for a message to prevent duplicates"""
    return f"{user}:{text}:{ts}"

def is_duplicate_message(user: str, text: str, ts: str) -> bool:
    """Check if we've already processed this message"""
    msg_id = create_message_id(user, text, ts)
    if msg_id in processed_messages:
        return True
    processed_messages.add(msg_id)
    return False

def log_request_info(request_type: str, user: str = None, message: str = None, should_process: bool = True):
    """Enhanced logging for requests"""
    if request_type == "slack_challenge":
        print(f"🔐 Slack URL verification challenge received")
    elif request_type == "slack_message":
        if should_process:
            print(f"📨 Slack message from {user}: {message[:80]}{'...' if len(message) > 80 else ''}")
        else:
            print(f"📨 Slack message from {user}: '{message}' (filtered - simple greeting)")
    elif request_type == "slack_app_mention":
        if should_process:
            print(f"📢 Slack app mention from {user}: {message[:80]}{'...' if len(message) > 80 else ''}")
        else:
            print(f"📢 Slack app mention from {user}: '{message}' (filtered - simple greeting)")
    elif request_type == "bot_trigger":
        print(f"🤖 Bot trigger from {user}: {message[:80]}{'...' if len(message) > 80 else ''}")
    else:
        print(f"📨 Received {request_type} event")

@app.on_event("startup")
async def startup_event():
    """Initialize Slack client on startup"""
    global slack_client
    try:
        # Initialize Slack client
        slack_token = os.getenv("SLACK_BOT_TOKEN")
        if slack_token:
            slack_client = WebClient(token=slack_token)
            print("✅ Slack client initialized successfully")
        else:
            print("⚠️  SLACK_BOT_TOKEN not found in environment variables")
    except Exception as e:
        print(f"❌ Error initializing services: {e}")
        raise

@app.post("/conversation")
async def conversation(request: Request):
    """
    Single endpoint that handles:
    1. Slack URL verification challenge
    2. Slack message events (ROUTE to Workflow 1 or 2 based on @bot mention)
    3. Slack app mention events (ROUTE to Workflow 2)
    
    Routing Logic:
    - If @bot mention: Trigger Workflow 2 (bot trigger → summary → conflict analysis → itinerary)
    - Else: Trigger Workflow 1 (append to user's chats block)
    """
    try:
        # Get the request body
        body = await request.json()
        
        # Handle Slack URL verification challenge
        if body.get("type") == "url_verification":
            challenge = body.get("challenge")
            if challenge:
                log_request_info("slack_challenge")
                print(f"✅ Slack URL verification successful")
                return {"challenge": challenge}
            else:
                raise HTTPException(status_code=400, detail="Missing challenge parameter")
        
        # Handle Slack event callbacks
        elif body.get("type") == "event_callback":
            event = body.get("event", {})
            event_type = event.get("type")
            
            # Handle message events
            if event_type == "message":
                # Skip if it's from a bot
                if event.get("bot_id"):
                    print(f"⏭️  Skipping message from bot")
                    return {"status": "skipped", "reason": "bot_message"}
                
                # Skip if it's a message subtype (like channel_join, etc.)
                if event.get("subtype"):
                    print(f"⏭️  Skipping message with subtype: {event.get('subtype')}")
                    return {"status": "skipped", "reason": f"subtype_{event.get('subtype')}"}
                
                message_text = event.get("text", "")
                user = event.get("user", "")
                ts = event.get("ts", "")
                channel = event.get("channel", "")
                
                if not message_text:
                    return {"status": "skipped", "reason": "no_message_text"}
                
                # Check for duplicate message
                if is_duplicate_message(user, message_text, ts):
                    print(f"⏭️  Duplicate message detected - skipping")
                    return {"status": "skipped", "reason": "duplicate_message"}
                
                # Check if it's a simple greeting to filter out
                if is_simple_greeting(message_text):
                    print(f"📨 Message filtered as simple greeting: '{message_text}'")
                    log_request_info("slack_message", user, message_text, should_process=False)
                    return {"status": "filtered", "reason": "simple_greeting"}
                
                # ═══════════════════════════════════════════════════════════
                # ROUTING: Check for @bot mention to decide which workflow
                # ═══════════════════════════════════════════════════════════
                
                if has_bot_mention(message_text):
                    # ✅ WORKFLOW 2: Bot Trigger (generates trip plan)
                    print(f"\n🤖 BOT MENTION DETECTED - Triggering Workflow 2")
                    log_request_info("bot_trigger", user, message_text)
                    
                    try:
                        # Extract location if mentioned in the message
                        location = extract_location_from_message(message_text)
                        if location:
                            print(f"   📍 Location detected: {location}")
                        
                        handler = DedicatedPlannerAgent()
                        handler.create_planner_agent()
                        result = handler.plan_group_trip({
                            "notion_page_id": "2976afec10f180d8b6dbc60359bddbf0",
                            "slack_channel": channel,
                            "location_constraint": location  # ← Pass extracted location
                        })
                        result = {
                            "success": result.get("success", False),
                            "plan": result.get("itinerary", "No itinerary generated"),
                            "execution_results": result.get("execution_results", [])
                        }
                        handler.cleanup()
                        
                        if result["success"]:
                            # Post Notion link to Slack as fallback (in case MCP fails)
                            # DedicatedPlannerAgent tries to post via MCP, but we handle it here too
                            if slack_client and result.get("notion_page_id"):
                                try:
                                    notion_page_id = result.get("notion_page_id")
                                    slack_client.chat_postMessage(
                                        channel=channel,
                                        text=f"🎉 Trip itinerary ready!\n📄 View in Notion: https://www.notion.so/{notion_page_id}",
                                        thread_ts=ts
                                    )
                                    print(f"✅ Notion link posted to Slack")
                                except Exception as e:
                                    print(f"⚠️  Could not post Notion link to Slack: {e}")
                            
                            return {
                                "status": "bot_trigger_processed",
                                "workflow": "planner",
                                "notion_page_id": result.get("notion_page_id"),
                                "execution_results": result.get("execution_results", [])
                            }
                        else:
                            return {
                                "status": "error",
                                "workflow": "planner",
                                "error": result.get("error")
                            }
                    
                    except Exception as e:
                        print(f"❌ Error in bot trigger workflow: {e}")
                        return {
                            "status": "error",
                            "workflow": "planner",
                            "error": str(e)
                        }
                
                else:
                    # ✅ WORKFLOW 1: User Message (append to chats)
                    print(f"\n👤 REGULAR MESSAGE - Triggering Workflow 1")
                    log_request_info("slack_message", user, message_text, should_process=True)
                    
                    try:
                        handler = UserMessageHandler()
                        result = handler.handle_user_message(user, message_text)
                        
                        if result["success"]:
                            return {
                                "status": "user_message_processed",
                                "workflow": "user",
                                "persona": result.get("persona"),
                                "message_appended": True
                            }
                        else:
                            return {
                                "status": "error",
                                "workflow": "user",
                                "error": result.get("error")
                            }
                    
                    except Exception as e:
                        print(f"❌ Error in user workflow: {e}")
                        return {
                            "status": "error",
                            "workflow": "user",
                            "error": str(e)
                        }
            
            # Handle app mentions (always treat as bot trigger)
            elif event_type == "app_mention":
                user = event.get("user", "")
                message_text = event.get("text", "")
                ts = event.get("ts", "")
                channel = event.get("channel", "")
                
                if not message_text:
                    return {"status": "skipped", "reason": "no_text_in_mention"}
                
                # Check for duplicate message
                if is_duplicate_message(user, message_text, ts):
                    print(f"⏭️  Duplicate app mention detected - skipping")
                    return {"status": "skipped", "reason": "duplicate_message"}
                
                # Extract the actual message text (remove @bot mentions)
                clean_text = re.sub(r'<@[A-Z0-9]+>', '', message_text).strip()
                
                if not clean_text:
                    return {"status": "skipped", "reason": "empty_after_cleaning"}
                
                # Check if it's a simple greeting to filter out
                if is_simple_greeting(clean_text):
                    print(f"📢 App mention filtered as simple greeting: '{clean_text}'")
                    log_request_info("slack_app_mention", user, clean_text, should_process=False)
                    return {"status": "filtered", "reason": "simple_greeting"}
                
                # App mentions always trigger Workflow 2
                print(f"\n🤖 APP MENTION = BOT TRIGGER - Triggering Workflow 2")
                log_request_info("bot_trigger", user, clean_text)
                
                try:
                    # Extract location if mentioned in the message
                    location = extract_location_from_message(message_text)
                    if location:
                        print(f"   📍 Location detected: {location}")
                    
                    handler = DedicatedPlannerAgent()
                    handler.create_planner_agent()
                    result = handler.plan_group_trip({
                        "notion_page_id": "2976afec10f180d8b6dbc60359bddbf0",
                        "slack_channel": channel,
                        "location_constraint": location  # ← Pass extracted location
                    })
                    result = {
                        "success": result.get("success", False),
                        "plan": result.get("itinerary", "No itinerary generated"),
                        "execution_results": result.get("execution_results", [])
                    }
                    handler.cleanup()
                    
                    if result["success"]:
                        # Post Notion link to Slack as fallback (in case MCP fails)
                        # DedicatedPlannerAgent tries to post via MCP, but we handle it here too
                        if slack_client and result.get("notion_page_id"):
                            try:
                                notion_page_id = result.get("notion_page_id")
                                slack_client.chat_postMessage(
                                    channel=channel,
                                    text=f"🎉 Trip itinerary ready!\n📄 View in Notion: https://www.notion.so/{notion_page_id}",
                                    thread_ts=ts
                                )
                                print(f"✅ Notion link posted to Slack")
                            except Exception as e:
                                print(f"⚠️  Could not post Notion link to Slack: {e}")
                        
                        return {
                            "status": "bot_trigger_processed",
                            "workflow": "planner",
                            "event_type": "app_mention"
                        }
                    else:
                        return {
                            "status": "error",
                            "workflow": "planner",
                            "error": result.get("error")
                        }
                
                except Exception as e:
                    print(f"❌ Error in app mention handler: {e}")
                    return {
                        "status": "error",
                        "workflow": "planner",
                        "error": str(e)
                    }
            
            else:
                print(f"⏭️  Unknown event type: {event_type}")
                return {"status": "received", "event_type": event_type}
        
        else:
            raise HTTPException(status_code=400, detail="Invalid request type")
    
    except Exception as e:
        print(f"❌ Error in conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Letta Agent Slack Integration API",
        "version": "2.0.0",
        "endpoint": "POST /conversation",
        "description": "Handles Slack messages with two workflows: user messages and bot triggers"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Letta Slack Integration API is running"
    }

def start_server(use_ngrok=False):
    """Start the FastAPI server with optional ngrok tunneling"""
    port = 8000
    
    if use_ngrok:
        try:
            from pyngrok import ngrok
            print("🚀 Starting Letta Agent API with ngrok...")
            
            ngrok_domain = os.getenv("NGROK_DOMAIN", "subadjacent-aboundingly-siena.ngrok-free.dev")
            ngrok_tunnel = ngrok.connect(port, domain=ngrok_domain)
            
            print(f"🌐 Ngrok tunnel created: {ngrok_tunnel}")
            print(f"📡 API Documentation: {ngrok_tunnel}/docs")
            print(f"🔗 API Base URL: {ngrok_tunnel}")
            print(f"🔗 Conversation Endpoint: {ngrok_tunnel}/conversation")
            print(f"🔗 Slack Events URL: {ngrok_tunnel}/conversation")
        except Exception as e:
            print(f"⚠️  Could not use ngrok: {e}")
    else:
        print("🚀 Starting Letta Agent Slack Integration API locally...")
        print(f"📡 API Documentation: http://localhost:{port}/docs")
        print(f"🔗 Conversation Endpoint: http://localhost:{port}/conversation")
    
    uvicorn.run(app, host="0.0.0.0", port=port)

if __name__ == "__main__":
    import sys
    
    use_ngrok = "--ngrok" in sys.argv
    start_server(use_ngrok=use_ngrok)
