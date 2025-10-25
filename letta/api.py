#!/usr/bin/env python3
"""
FastAPI application for Letta Agent API
Provides REST endpoints to interact with Letta agents
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn
from pyngrok import ngrok
import os
import json
from dotenv import load_dotenv
from letta.create_agent import LettaAgentManager

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Letta Agent API",
    description="API for interacting with Letta AI agents",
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

# Global agent manager instance
agent_manager = None
# Use your existing agent ID
persistent_agent_id = "agent-2ed1f26b-6de6-4d1a-8466-b89e12482f71"

# Pydantic models for request/response
class MessageRequest(BaseModel):
    message: str
    agent_id: Optional[str] = None

class MessageResponse(BaseModel):
    agent_id: str
    response: str
    reasoning: Optional[str] = None
    message_type: str

class AgentCreateRequest(BaseModel):
    model: Optional[str] = "openai/gpt-4.1"
    embedding: Optional[str] = "openai/text-embedding-3-small"
    memory_blocks: Optional[List[Dict[str, str]]] = None
    tools: Optional[List[str]] = None

class AgentCreateResponse(BaseModel):
    agent_id: str
    status: str
    message: str

class MemoryBlockRequest(BaseModel):
    label: str
    value: str

class MemoryBlockResponse(BaseModel):
    label: str
    value: str

class MemoryBlocksResponse(BaseModel):
    agent_id: str
    memory_blocks: List[MemoryBlockResponse]

# Slack-specific models
class SlackEvent(BaseModel):
    type: str
    challenge: Optional[str] = None
    event: Optional[Dict[str, Any]] = None
    team_id: Optional[str] = None
    api_app_id: Optional[str] = None
    token: Optional[str] = None
    authed_users: Optional[List[str]] = None
    authed_teams: Optional[List[str]] = None
    event_id: Optional[str] = None
    event_time: Optional[int] = None

class SlackMessageEvent(BaseModel):
    type: str
    channel: str
    user: str
    text: str
    ts: str
    thread_ts: Optional[str] = None

@app.on_event("startup")
async def startup_event():
    """Initialize the agent manager and use existing agent"""
    global agent_manager
    try:
        agent_manager = LettaAgentManager()
        
        print("✅ Agent manager initialized successfully")
        print(f"✅ Using existing agent: {persistent_agent_id}")
    except Exception as e:
        print(f"❌ Error initializing agent manager: {e}")
        raise

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Letta Agent API",
        "version": "1.0.0",
        "agent_id": persistent_agent_id,
        "endpoints": {
            "conversation": "POST /conversation",
            "send_message": "POST /agents/{agent_id}/messages",
            "get_memory_blocks": "GET /agents/{agent_id}/memory",
            "update_memory_block": "PUT /agents/{agent_id}/memory/{label}",
            "add_memory_block": "POST /agents/{agent_id}/memory",
            "delete_memory_block": "DELETE /agents/{agent_id}/memory/{label}",
            "slack_events": "POST /slack/events",
            "slack_install": "GET /slack/install"
        }
    }

@app.post("/conversation", response_model=MessageResponse)
async def conversation(request: MessageRequest):
    """Simple conversation endpoint - just send a message and get a response"""
    try:
        if not agent_manager:
            raise HTTPException(status_code=500, detail="Agent manager not initialized")
        
        # Always use the existing agent ID
        agent_manager.agent_id = persistent_agent_id
        
        print(f"📤 Sending message to agent: {persistent_agent_id}")
        response = agent_manager.send_message(request.message)
        
        # Extract the assistant message and reasoning
        assistant_message = None
        reasoning = None
        message_type = "assistant_message"
        
        for message in response.messages:
            if message.message_type == "assistant_message":
                assistant_message = message.content
            elif message.message_type == "reasoning_message":
                reasoning = message.reasoning
        
        print(f"📥 Received response from agent: {persistent_agent_id}")
        return MessageResponse(
            agent_id=persistent_agent_id,
            response=assistant_message or "No response received",
            reasoning=reasoning,
            message_type=message_type
        )
    except Exception as e:
        print(f"❌ Error in conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agents", response_model=AgentCreateResponse)
async def create_agent(request: AgentCreateRequest):
    """Create a new Letta agent"""
    try:
        if not agent_manager:
            raise HTTPException(status_code=500, detail="Agent manager not initialized")
        
        agent_id = agent_manager.create_agent(
            model=request.model,
            embedding=request.embedding,
            memory_blocks=request.memory_blocks,
            tools=request.tools
        )
        
        return AgentCreateResponse(
            agent_id=agent_id,
            status="success",
            message="Agent created successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agents/{agent_id}/messages", response_model=MessageResponse)
async def send_message(agent_id: str, request: MessageRequest):
    """Send a message to an agent"""
    try:
        if not agent_manager:
            raise HTTPException(status_code=500, detail="Agent manager not initialized")
        
        # Set the agent ID if not already set
        if not agent_manager.agent_id:
            agent_manager.agent_id = agent_id
        
        response = agent_manager.send_message(request.message)
        
        # Extract the assistant message and reasoning
        assistant_message = None
        reasoning = None
        message_type = "assistant_message"
        
        for message in response.messages:
            if message.message_type == "assistant_message":
                assistant_message = message.content
            elif message.message_type == "reasoning_message":
                reasoning = message.reasoning
        
        return MessageResponse(
            agent_id=agent_id,
            response=assistant_message or "No response received",
            reasoning=reasoning,
            message_type=message_type
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/agents/{agent_id}/memory", response_model=MemoryBlocksResponse)
async def get_memory_blocks(agent_id: str):
    """Get all memory blocks for an agent"""
    try:
        if not agent_manager:
            raise HTTPException(status_code=500, detail="Agent manager not initialized")
        
        # Set the agent ID if not already set
        if not agent_manager.agent_id:
            agent_manager.agent_id = agent_id
        
        memory_blocks = agent_manager.get_memory_blocks()
        
        return MemoryBlocksResponse(
            agent_id=agent_id,
            memory_blocks=[
                MemoryBlockResponse(label=block["label"], value=block["value"])
                for block in memory_blocks
            ]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/agents/{agent_id}/memory/{label}")
async def update_memory_block(agent_id: str, label: str, request: MemoryBlockRequest):
    """Update a specific memory block"""
    try:
        if not agent_manager:
            raise HTTPException(status_code=500, detail="Agent manager not initialized")
        
        # Set the agent ID if not already set
        if not agent_manager.agent_id:
            agent_manager.agent_id = agent_id
        
        success = agent_manager.update_memory_block(label, request.value)
        
        if success:
            return {"status": "success", "message": f"Memory block '{label}' updated successfully"}
        else:
            raise HTTPException(status_code=400, detail=f"Failed to update memory block '{label}'")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agents/{agent_id}/memory")
async def add_memory_block(agent_id: str, request: MemoryBlockRequest):
    """Add a new memory block to an agent"""
    try:
        if not agent_manager:
            raise HTTPException(status_code=500, detail="Agent manager not initialized")
        
        # Set the agent ID if not already set
        if not agent_manager.agent_id:
            agent_manager.agent_id = agent_id
        
        success = agent_manager.add_memory_block(request.label, request.value)
        
        if success:
            return {"status": "success", "message": f"Memory block '{request.label}' added successfully"}
        else:
            raise HTTPException(status_code=400, detail=f"Failed to add memory block '{request.label}'")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/agents/{agent_id}/memory/{label}")
async def delete_memory_block(agent_id: str, label: str):
    """Delete a memory block from an agent"""
    try:
        if not agent_manager:
            raise HTTPException(status_code=500, detail="Agent manager not initialized")
        
        # Set the agent ID if not already set
        if not agent_manager.agent_id:
            agent_manager.agent_id = agent_id
        
        success = agent_manager.delete_memory_block(label)
        
        if success:
            return {"status": "success", "message": f"Memory block '{label}' deleted successfully"}
        else:
            raise HTTPException(status_code=400, detail=f"Failed to delete memory block '{label}'")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Letta Agent API is running"}

# Slack Integration Endpoints
@app.post("/slack/events")
async def slack_events(request: Request):
    """
    Handle Slack events including URL verification
    Based on: https://docs.slack.dev/reference/events/url_verification/
    """
    try:
        # Parse the request body
        body = await request.json()
        
        # Handle URL verification challenge
        if body.get("type") == "url_verification":
            challenge = body.get("challenge")
            if challenge:
                print(f"✅ Slack URL verification challenge received: {challenge}")
                return {"challenge": challenge}
            else:
                raise HTTPException(status_code=400, detail="Missing challenge parameter")
        
        # Handle other Slack events
        elif body.get("type") == "event_callback":
            event = body.get("event", {})
            event_type = event.get("type")
            
            print(f"📨 Received Slack event: {event_type}")
            
            # Handle message events
            if event_type == "message" and not event.get("bot_id"):
                # Process the message with Letta agent
                message_text = event.get("text", "")
                channel = event.get("channel", "")
                user = event.get("user", "")
                
                if message_text:
                    print(f"💬 Processing message from {user}: {message_text}")
                    
                    # Send to Letta agent
                    if agent_manager:
                        agent_manager.agent_id = persistent_agent_id
                        response = agent_manager.send_message(message_text)
                        
                        # Extract the assistant response
                        assistant_message = None
                        for msg in response.messages:
                            if msg.message_type == "assistant_message":
                                assistant_message = msg.content
                                break
                        
                        if assistant_message:
                            print(f"🤖 Letta response: {assistant_message}")
                            # Here you would typically send the response back to Slack
                            # For now, we'll just log it
                            return {"status": "processed", "response": assistant_message}
            
            return {"status": "received"}
        
        else:
            print(f"📋 Unknown Slack event type: {body.get('type')}")
            return {"status": "ignored"}
            
    except Exception as e:
        print(f"❌ Error processing Slack event: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/slack/install")
async def slack_install():
    """Slack app installation endpoint"""
    ngrok_domain = os.getenv("NGROK_DOMAIN", "localhost:8000")
    return {
        "message": "Slack app installation",
        "instructions": "Add this URL to your Slack app's Event Subscriptions",
        "static_domain": ngrok_domain,
        "events_url": f"https://{ngrok_domain}/slack/events",
        "install_url": f"https://{ngrok_domain}/slack/install"
    }

def start_server(host: str = "0.0.0.0", port: int = 8000, use_ngrok: bool = False):
    """Start the FastAPI server with optional ngrok tunneling"""
    if use_ngrok:
        # Set up ngrok tunnel with static domain
        try:
            # Try to use the static domain first
            ngrok_domain = os.getenv("NGROK_DOMAIN")
            if ngrok_domain:
                ngrok_tunnel = ngrok.connect(port, domain=ngrok_domain)
                print(f"🌐 Ngrok tunnel created with static domain: {ngrok_tunnel.public_url}")
            else:
                print("⚠️  NGROK_DOMAIN not set, using random domain")
                ngrok_tunnel = ngrok.connect(port)
                print(f"🌐 Ngrok tunnel created: {ngrok_tunnel.public_url}")
        except Exception as e:
            print(f"⚠️  Could not use static domain, falling back to random domain: {e}")
            # Fallback to random domain if static domain fails
            ngrok_tunnel = ngrok.connect(port)
            print(f"🌐 Ngrok tunnel created: {ngrok_tunnel.public_url}")
        
        print(f"📡 API Documentation: {ngrok_tunnel.public_url}/docs")
        print(f"🔗 API Base URL: {ngrok_tunnel.public_url}")
        print(f"🔗 Slack Events URL: {ngrok_tunnel.public_url}/slack/events")
        print(f"🔗 Slack Install URL: {ngrok_tunnel.public_url}/slack/install")
    
    # Start the server
    uvicorn.run(
        "api:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    import sys
    
    # Check command line arguments
    use_ngrok = "--ngrok" in sys.argv or "-n" in sys.argv
    
    if use_ngrok:
        print("🚀 Starting Letta Agent API with ngrok...")
    else:
        print("🚀 Starting Letta Agent API...")
        print("💡 Add --ngrok flag to enable ngrok tunneling")
    
    start_server(use_ngrok=use_ngrok)
