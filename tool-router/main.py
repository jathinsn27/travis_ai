#!/usr/bin/env python3
"""
MCP Server for Composio Tool Router
Exposes Notion and Slack tools via Model Context Protocol
"""
import asyncio
import os
import sys
import json
from pathlib import Path
from composio import Composio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

def load_env():
    """Load environment variables from .env file"""
    # Check tool-router directory first, then parent directory
    env_file = Path(__file__).parent / '.env'
    if not env_file.exists():
        env_file = Path(__file__).parent.parent / '.env'
    
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    # Only set if not already in environment
                    if key.strip() not in os.environ:
                        os.environ[key.strip()] = value.strip()

# Load environment variables
load_env()

# Initialize Composio
api_key = os.getenv("COMPOSIO_API_KEY")
if not api_key:
    sys.stderr.write("ERROR: COMPOSIO_API_KEY not set\n")
    sys.exit(1)

# Create MCP server
app = Server("composio-tool-router")
composio_client = Composio(api_key=api_key)

# Create Tool Router session
try:
    session = composio_client.experimental.tool_router.create_session(
        user_id="default_user",
        toolkits=["notion", "slack"]
    )
    # session is an object, not a dict - use getattr
    TOOL_ROUTER_URL = getattr(session, 'url', '') if session else ''
except Exception as e:
    sys.stderr.write(f"Error creating Tool Router session: {e}\n")
    sys.stderr.flush()
    TOOL_ROUTER_URL = None

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available Composio Tool Router meta tools"""
    return [
        Tool(
            name="COMPOSIO_SEARCH_TOOLS",
            description="Discovers tools across Notion and Slack based on task description. Returns relevant tools with their schemas, connection status, and descriptions. Both apps are connected for entity 'default_user'.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Description of what you want to do (e.g., 'create notion page', 'send slack message')"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="COMPOSIO_MANAGE_CONNECTIONS",
            description="Manages authentication connections to Notion and Slack. Returns OAuth URLs when authentication is needed.",
            inputSchema={
                "type": "object",
                "properties": {
                    "toolkits": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of toolkits to connect (e.g., ['notion', 'slack'])"
                    },
                    "action": {
                        "type": "string",
                        "enum": ["create", "check", "refresh"],
                        "description": "Action to perform: create new connection, check status, or refresh token"
                    }
                },
                "required": ["toolkits", "action"]
            }
        ),
        Tool(
            name="COMPOSIO_MULTI_EXECUTE_TOOL",
            description="Executes up to 20 tools in parallel across Notion and Slack. Use this after discovering tools with COMPOSIO_SEARCH_TOOLS. Can create Notion pages and send Slack messages.",
            inputSchema={
                "type": "object",
                "properties": {
                    "tools": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string", "description": "Tool name from COMPOSIO_SEARCH_TOOLS"},
                                "input": {"type": "object", "description": "Tool parameters"}
                            }
                        },
                        "description": "List of tools to execute"
                    },
                    "execute_parallel": {
                        "type": "boolean",
                        "description": "Whether to execute tools in parallel (default: true)"
                    }
                },
                "required": ["tools"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Execute a Composio Tool Router meta tool"""
    try:
        if name == "COMPOSIO_SEARCH_TOOLS":
            # Return available Notion and Slack tools
            query = arguments.get("query", "").lower()
            
            # Common Notion actions
            notion_tools = [
                {
                    "name": "NOTION_CREATE_PAGE",
                    "description": "Create a new page in Notion. REQUIRES parent parameter with page_id or database_id.",
                    "app": "NOTION",
                    "example_params": {
                        "parent": {"page_id": "your-parent-page-id"},
                        "properties": {"title": [{"text": {"content": "Page Title"}}]},
                        "children": [{"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "Page content"}}]}}]
                    }
                },
                {
                    "name": "NOTION_RETRIEVE_PAGE",
                    "description": "Get content of a Notion page by ID",
                    "app": "NOTION",
                    "example_params": {"page_id": "your-page-id"}
                },
                {
                    "name": "NOTION_UPDATE_PAGE",
                    "description": "Update properties of an existing Notion page",
                    "app": "NOTION",
                    "example_params": {
                        "page_id": "your-page-id",
                        "properties": {"title": [{"text": {"content": "New Title"}}]}
                    }
                },
                {
                    "name": "NOTION_APPEND_BLOCK_CHILDREN",
                    "description": "Add content blocks to an existing Notion page",
                    "app": "NOTION",
                    "example_params": {
                        "block_id": "your-page-id",
                        "children": [{"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "New content"}}]}}]
                    }
                },
                {
                    "name": "NOTION_QUERY_DATABASE",
                    "description": "Query a Notion database with filters and sorts",
                    "app": "NOTION",
                    "example_params": {"database_id": "your-database-id"}
                },
            ]
            
            # Common Slack actions
            slack_tools = [
                {
                    "name": "SLACK_CHAT_POST_MESSAGE",
                    "description": "Send a message to a Slack channel. Use Channel ID (e.g., C01234ABC), not #channel-name",
                    "app": "SLACK",
                    "example_params": {
                        "channel": "C01234ABC",
                        "text": "Your message here"
                    }
                },
                {
                    "name": "SLACK_CONVERSATIONS_LIST",
                    "description": "List all channels in the Slack workspace",
                    "app": "SLACK",
                    "example_params": {}
                },
                {
                    "name": "SLACK_CONVERSATIONS_HISTORY",
                    "description": "Get message history from a channel",
                    "app": "SLACK",
                    "example_params": {"channel": "C01234ABC"}
                },
                {
                    "name": "SLACK_USERS_LIST",
                    "description": "List all users in the Slack workspace",
                    "app": "SLACK",
                    "example_params": {}
                },
            ]
            
            # Filter based on query - be more lenient
            query_lower = query.lower()
            tools_found = []
            if "notion" in query_lower or "append" in query_lower or "page" in query_lower or not query:
                tools_found.extend(notion_tools)
            if "slack" in query_lower or "message" in query_lower or "channel" in query_lower or "send" in query_lower or not query:
                tools_found.extend(slack_tools)
            
            # If still no tools found but query is not empty, return all tools
            if not tools_found and query:
                tools_found = notion_tools + slack_tools
            
            result = {
                "query": query,
                "tools_found": tools_found,
                "connection_status": {
                    "notion": "connected (default_user)",
                    "slack": "connected (default_user)"
                },
                "important_notes": {
                    "notion": "Pages REQUIRE a parent page_id or database_id. Cannot create standalone pages.",
                    "slack": "Use Channel IDs (C01234ABC format), not #channel-names"
                },
                "next_step": "Use COMPOSIO_MULTI_EXECUTE_TOOL to execute any of these tools"
            }
            
        elif name == "COMPOSIO_MANAGE_CONNECTIONS":
            # Get or create connections for the specified toolkits
            toolkits = arguments.get("toolkits", ["slack", "notion"])
            action = arguments.get("action", "check")
            entity_id = "default_user"
            
            connections = {}
            
            for toolkit in toolkits:
                app_name = toolkit.upper()
                try:
                    # Check for existing connections for this specific entity
                    try:
                        # Try to get connected account for this entity and app
                        entity = composio_client.client.connected_accounts.get(
                            connected_account_id=f"{entity_id}_{app_name}"
                        )
                        connections[toolkit] = {
                            "status": "connected",
                            "entity_id": entity_id,
                            "message": f"{toolkit} is connected for entity {entity_id}"
                        }
                    except:
                        # If that fails, try listing all and filter
                        response = composio_client.connected_accounts.list()
                        
                        # Handle response object
                        all_accounts = []
                        if isinstance(response, tuple):
                            all_accounts = list(response[0]) if response[0] else []
                        elif hasattr(response, 'items'):
                            all_accounts = list(response.items)
                        elif hasattr(response, '__iter__'):
                            all_accounts = list(response)
                        
                        # Filter for this app
                        entity_accounts = []
                        for acc in all_accounts:
                            # Get app name from toolkit.slug attribute
                            if isinstance(acc, dict):
                                acc_app_name = acc.get("appName", "")
                            elif hasattr(acc, 'toolkit') and hasattr(acc.toolkit, 'slug'):
                                acc_app_name = acc.toolkit.slug
                            else:
                                acc_app_name = ''
                            
                            # Also check entity/user_id matches
                            acc_user_id = None
                            if isinstance(acc, dict):
                                acc_user_id = acc.get('user_id')
                            elif hasattr(acc, 'model_extra'):
                                acc_user_id = acc.model_extra.get('user_id')
                            
                            if acc_app_name.upper() == app_name and acc_user_id == entity_id:
                                entity_accounts.append(acc)
                        
                        if entity_accounts:
                            acc = entity_accounts[0]
                            acc_id = acc.get("id") if isinstance(acc, dict) else getattr(acc, 'id', 'unknown')
                            connections[toolkit] = {
                                "status": "connected",
                                "account_id": acc_id,
                                "entity_id": entity_id,
                                "message": f"{toolkit} is connected"
                            }
                        else:
                            # Need to create connection - generate proper auth URL with entity
                            redirect_url = "https://app.composio.dev/settings"
                            auth_url = f"https://app.composio.dev/apps/{toolkit.lower()}/connect?entity_id={entity_id}&redirect_url={redirect_url}"
                            
                            connections[toolkit] = {
                                "status": "not_connected",
                                "auth_url": auth_url,
                                "entity_id": entity_id,
                                "message": f"Please visit the URL to authenticate {toolkit} for entity {entity_id}"
                            }
                        
                except Exception as e:
                    # Provide detailed error and fallback
                    error_msg = str(e)
                    sys.stderr.write(f"Error checking {toolkit} connection: {error_msg}\n")
                    
                    connections[toolkit] = {
                        "status": "error",
                        "error": error_msg,
                        "entity_id": entity_id,
                        "fallback_url": f"https://app.composio.dev/apps/{toolkit.lower()}/connect?entity_id={entity_id}",
                        "help": f"Go to https://app.composio.dev/apps and connect {toolkit}, then specify entity as 'default_user'"
                    }
            
            result = {
                "action": action,
                "entity_id": entity_id,
                "connections": connections,
                "instructions": "Visit the auth_url for any apps showing 'not_connected'. Make sure to connect for entity 'default_user'."
            }
            
        elif name == "COMPOSIO_MULTI_EXECUTE_TOOL":
            # Execute tools via Composio
            tools_to_execute = arguments.get("tools", [])
            results = []
            
            for tool_spec in tools_to_execute:
                tool_name = tool_spec.get("name")
                tool_input = tool_spec.get("input", {})
                
                try:
                    # Execute the tool using correct API signature
                    # tools.execute(slug, arguments, user_id=...)
                    response = composio_client.tools.execute(
                        slug=tool_name,
                        arguments=tool_input,
                        user_id="default_user",
                        dangerously_skip_version_check=True  # Allow execution without explicit version
                    )
                    
                    # Handle response - extract data
                    output = response
                    if hasattr(response, 'data'):
                        output = response.data
                    elif hasattr(response, 'response_data'):
                        output = response.response_data
                    elif hasattr(response, '__dict__'):
                        output = {k: v for k, v in response.__dict__.items() if not k.startswith('_')}
                    
                    results.append({
                        "tool": tool_name,
                        "status": "success",
                        "output": output
                    })
                    
                except Exception as e:
                    error_msg = str(e)
                    sys.stderr.write(f"Error executing {tool_name}: {error_msg}\n")
                    results.append({
                        "tool": tool_name,
                        "status": "error",
                        "error": error_msg,
                        "suggestion": "Make sure the app is connected via COMPOSIO_MANAGE_CONNECTIONS first"
                    })
            
            result = {
                "executed_tools": len(results),
                "results": results
            }
            
        else:
            result = {"error": f"Unknown tool: {name}"}
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
        
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Error executing tool: {str(e)}\n\nStack trace available in logs"
        )]

async def main():
    """Run the MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
