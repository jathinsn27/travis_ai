#!/usr/bin/env python3
"""
Composio MCP Client - Minimal JSON-RPC client for tool-router MCP
Handles subprocess communication with tool-router MCP server
"""

import subprocess
import json
import uuid
import os
import time
import logging
from typing import Dict, Any, Optional, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MCPClient:
    """Minimal MCP client for tool-router communication"""
    
    def __init__(self, tool_router_path: str, timeout: int = 10):
        """
        Initialize MCP client
        
        Args:
            tool_router_path: Path to tool-router main.py
            timeout: Timeout for subprocess communication
        """
        self.tool_router_path = tool_router_path
        self.timeout = timeout
        self.process = None
        self.initialized = False
        
    def start(self):
        """Spawn tool-router as subprocess"""
        if self.process and self.process.poll() is None:
            logger.info("✅ Tool-router already running")
            return
        
        try:
            import sys
            env = os.environ.copy()
            
            # Use the same Python executable that uv is using
            python_exe = sys.executable
            
            self.process = subprocess.Popen(
                [python_exe, self.tool_router_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                env=env
            )
            
            # Wait for tool-router to initialize
            time.sleep(1)
            
            poll_result = self.process.poll()
            if poll_result is None:
                logger.info(f"✅ Tool-router subprocess started (PID: {self.process.pid})")
                
                # Send MCP initialize message
                try:
                    init_request = {
                        "jsonrpc": "2.0",
                        "id": "init",
                        "method": "initialize",
                        "params": {
                            "protocolVersion": "2024-11-05",
                            "capabilities": {},
                            "clientInfo": {
                                "name": "composio-mcp-client",
                                "version": "1.0.0"
                            }
                        }
                    }
                    self.process.stdin.write(json.dumps(init_request) + "\n")
                    self.process.stdin.flush()
                    
                    # Read initialization response
                    init_response_line = self.process.stdout.readline()
                    if init_response_line:
                        logger.debug(f"📥 Init response: {init_response_line[:100]}")
                    
                    self.initialized = True
                    logger.info(f"✅ MCP initialized successfully")
                except Exception as e:
                    logger.warning(f"⚠️  MCP initialization: {e}")
                    self.initialized = True  # Continue anyway
            else:
                # Process died, check stderr
                _, stderr = self.process.communicate(timeout=1)
                logger.error(f"Tool-router failed to start. Exit code: {poll_result}")
                logger.error(f"stderr: {stderr}")
                raise RuntimeError(f"Tool-router failed to start (exit {poll_result}): {stderr}")
                
        except Exception as e:
            logger.error(f"❌ Failed to start tool-router: {e}")
            raise
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call a tool via MCP protocol
        
        Args:
            tool_name: Name of the MCP tool (e.g., "COMPOSIO_SEARCH_TOOLS")
            arguments: Tool arguments
            
        Returns:
            Tool response as dict
        """
        if not self.initialized:
            raise RuntimeError("MCP client not initialized. Call start() first.")
        
        if not self.process or self.process.poll() is not None:
            logger.warning("Tool-router subprocess died, restarting...")
            self.start()
        
        # Build JSON-RPC 2.0 request
        request_id = str(uuid.uuid4())
        request = {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        
        try:
            # Send request
            self.process.stdin.write(json.dumps(request) + "\n")
            self.process.stdin.flush()
            
            # Read response (may be multiple lines for streaming)
            response_line = self.process.stdout.readline()
            if not response_line:
                raise RuntimeError("No response from tool-router")
            
            response = json.loads(response_line)
            
            # Check for MCP error
            if response.get("error"):
                error_msg = response['error'].get('message', 'Unknown error')
                logger.error(f"MCP error response: {json.dumps(response['error'])}")
                raise RuntimeError(f"MCP error: {error_msg}")
            
            # Extract result from response
            result = response.get("result", {})
            
            # MCP returns result as a dict with 'content' and 'isError' keys
            if isinstance(result, dict):
                # If we have content array, extract and parse it
                if "content" in result and isinstance(result.get("content"), list):
                    content_array = result["content"]
                    if len(content_array) > 0:
                        content_obj = content_array[0]
                        
                        # Extract text from content object
                        text_content = None
                        if isinstance(content_obj, dict) and "text" in content_obj:
                            text_content = content_obj["text"]
                        elif hasattr(content_obj, 'text'):
                            text_content = content_obj.text
                        
                        if text_content:
                            try:
                                # Try to parse as JSON
                                return json.loads(text_content)
                            except (json.JSONDecodeError, TypeError):
                                # Not JSON, return as is
                                return {"text": text_content}
                
                # If no content wrapper, try to use result directly
                if "tools_found" in result or "query" in result or any(k not in ["content", "isError"] for k in result.keys()):
                    return result
            
            # If result is a list, try to extract text from first element
            if isinstance(result, list) and len(result) > 0:
                content_obj = result[0]
                
                # Extract text from content object
                text_content = None
                if isinstance(content_obj, dict) and "text" in content_obj:
                    text_content = content_obj["text"]
                elif hasattr(content_obj, 'text'):
                    text_content = content_obj.text
                
                if text_content:
                    try:
                        return json.loads(text_content)
                    except:
                        return {"text": text_content}
            
            return result
        
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON response: {e}")
            raise RuntimeError(f"Invalid JSON response from tool-router: {e}")
        except Exception as e:
            logger.error(f"MCP call failed: {e}")
            raise
    
    def search_tools(self, query: str) -> List[Dict[str, Any]]:
        """Search for tools matching query"""
        result = self.call_tool(
            "COMPOSIO_SEARCH_TOOLS",
            {"query": query}
        )
        # Handle both direct dict and nested response
        if isinstance(result, dict):
            return result.get("tools_found", [])
        return []
    
    def execute_tool(self, tool_name: str, tool_input: Dict) -> Dict:
        """Execute a single tool"""
        result = self.call_tool(
            "COMPOSIO_MULTI_EXECUTE_TOOL",
            {"tools": [{"name": tool_name, "input": tool_input}]}
        )
        return result
    
    def health_check(self) -> bool:
        """Check if subprocess is alive"""
        if not self.process:
            return False
        return self.process.poll() is None
    
    def close(self):
        """Clean shutdown of subprocess"""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
                logger.info("✅ Tool-router subprocess closed")
            except subprocess.TimeoutExpired:
                self.process.kill()
                logger.warning("⚠️  Tool-router subprocess forcefully killed")
            except Exception as e:
                logger.error(f"Error closing subprocess: {e}")
    
    def __del__(self):
        """Cleanup on object destruction"""
        self.close()
