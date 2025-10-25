#!/usr/bin/env python3
"""
Authentication middleware for Slack challenge verification
This layer sits on top of the main API to handle Slack authentication
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastAPI app for authentication layer
auth_app = FastAPI(
    title="Slack Auth Middleware",
    description="Authentication layer for Slack challenge verification",
    version="1.0.0"
)

# Add CORS middleware
auth_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Main API URL (where requests are forwarded after auth)
MAIN_API_URL = "http://localhost:8000"

@auth_app.middleware("http")
async def auth_middleware(request: Request, call_next):
    """
    Middleware to handle Slack authentication challenges
    """
    try:
        # Get the request body
        body = await request.body()
        
        # Parse JSON if possible
        try:
            json_data = json.loads(body.decode()) if body else {}
        except:
            json_data = {}
        
        # Check if this is a Slack URL verification challenge
        if (request.url.path == "/slack/events" and 
            request.method == "POST" and 
            json_data.get("type") == "url_verification"):
            
            challenge = json_data.get("challenge")
            if challenge:
                print(f"🔐 Auth middleware: Handling Slack challenge: {challenge}")
                return JSONResponse(content={"challenge": challenge})
            else:
                print("❌ Auth middleware: Missing challenge parameter")
                raise HTTPException(status_code=400, detail="Missing challenge parameter")
        
        # For all other requests, forward to main API
        print(f"🔄 Auth middleware: Forwarding {request.method} {request.url.path} to main API")
        
        # Forward the request to main API
        import httpx
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Reconstruct the request for the main API
                main_url = f"{MAIN_API_URL}{request.url.path}"
                
                # Forward headers (remove host header to avoid conflicts)
                headers = dict(request.headers)
                headers.pop("host", None)
                
                # Forward the request
                response = await client.request(
                    method=request.method,
                    url=main_url,
                    headers=headers,
                    content=body,
                    params=request.query_params
                )
                
                # Return the response from main API
                return JSONResponse(
                    content=response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text,
                    status_code=response.status_code,
                    headers=dict(response.headers)
                )
        except Exception as forward_error:
            print(f"❌ Error forwarding to main API: {forward_error}")
            return JSONResponse(
                content={"error": "Failed to forward request to main API", "detail": str(forward_error)},
                status_code=502
            )
    
    except Exception as e:
        print(f"❌ Auth middleware error: {e}")
        return JSONResponse(
            content={"error": "Authentication middleware error", "detail": str(e)},
            status_code=500
        )

@auth_app.get("/")
async def auth_root():
    """Root endpoint for auth middleware"""
    return {
        "message": "Slack Auth Middleware",
        "version": "1.0.0",
        "status": "active",
        "main_api": MAIN_API_URL,
        "description": "This layer handles Slack authentication challenges before forwarding to main API"
    }

@auth_app.get("/health")
async def auth_health():
    """Health check for auth middleware"""
    return {
        "status": "healthy",
        "service": "auth_middleware",
        "main_api": MAIN_API_URL
    }

@auth_app.get("/slack/install")
async def auth_slack_install():
    """Slack install info from auth layer"""
    ngrok_domain = os.getenv("NGROK_DOMAIN", "localhost:8001")
    return {
        "message": "Slack app installation (via auth middleware)",
        "instructions": "Add this URL to your Slack app's Event Subscriptions",
        "static_domain": ngrok_domain,
        "events_url": f"https://{ngrok_domain}/slack/events",
        "install_url": f"https://{ngrok_domain}/slack/install",
        "note": "This request is handled by the authentication middleware"
    }

def start_auth_server(host: str = "0.0.0.0", port: int = 8001, use_ngrok: bool = False):
    """Start the authentication middleware server"""
    if use_ngrok:
        from pyngrok import ngrok
        try:
            # Use the same static domain for auth layer
            ngrok_domain = os.getenv("NGROK_DOMAIN")
            if ngrok_domain:
                ngrok_tunnel = ngrok.connect(port, domain=ngrok_domain)
                print(f"🔐 Auth middleware with static domain: {ngrok_tunnel.public_url}")
            else:
                print("⚠️  NGROK_DOMAIN not set, using random domain")
                ngrok_tunnel = ngrok.connect(port)
                print(f"🔐 Auth middleware: {ngrok_tunnel.public_url}")
        except Exception as e:
            print(f"⚠️  Could not use static domain for auth, falling back: {e}")
            ngrok_tunnel = ngrok.connect(port)
            print(f"🔐 Auth middleware: {ngrok_tunnel.public_url}")
        
        print(f"📡 Auth middleware docs: {ngrok_tunnel.public_url}/docs")
        print(f"🔗 Auth middleware URL: {ngrok_tunnel.public_url}")
        print(f"🔗 Slack Events (via auth): {ngrok_tunnel.public_url}/slack/events")
    
    # Start the auth server
    uvicorn.run(
        "auth_middleware:auth_app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    import sys
    
    use_ngrok = "--ngrok" in sys.argv or "-n" in sys.argv
    
    if use_ngrok:
        print("🔐 Starting Slack Auth Middleware with ngrok...")
    else:
        print("🔐 Starting Slack Auth Middleware locally...")
        print("💡 Add --ngrok flag to enable ngrok tunneling")
    
    start_auth_server(use_ngrok=use_ngrok)
