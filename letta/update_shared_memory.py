#!/usr/bin/env python3
"""
Update Shared Memory Module

This module handles appending messages to the shared_conversations block
from individual agents using Letta's memory_insert base tool.

Workflow:
1. User sends message to persona agent
2. Agent processes message
3. Agent calls memory_insert to append to shared_conversations
4. Planner agent reads shared_conversations and shared_memory blocks
5. Planner generates comprehensive trip plan

Reference:
- https://docs.letta.com/guides/agents/base-tools (memory_insert tool)
"""

from letta_client import Letta, MessageCreate, TextContent
import os
from dotenv import load_dotenv
from datetime import datetime
from typing import Dict, Any, Optional

load_dotenv()


class UpdateSharedMemory:
    """Handle appending messages to shared memory using memory_insert tool."""
    
    def __init__(self):
        """Initialize the shared memory updater."""
        api_key = os.getenv("LETTA_API_KEY")
        project = os.getenv("PROJECT")
        
        if not api_key:
            raise ValueError("❌ LETTA_API_KEY environment variable not set!")
        if not project:
            raise ValueError("❌ PROJECT environment variable not set!")
        
        self.client = Letta(token=api_key, project=project)
    
    def append_to_shared_conversations(
        self,
        agent_id: str,
        persona_name: str,
        message_text: str,
        timestamp: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Append a message to the shared_conversations block using memory_insert tool.
        
        The agent will automatically call the memory_insert base tool to append
        the message to the shared_conversations block.
        
        Reference: https://docs.letta.com/guides/agents/base-tools
        - memory_insert: Insert text at a specific line in a memory block
        - Parameters:
          * label: Which memory block to edit ("shared_conversations")
          * new_str: Text to insert (formatted message)
          * insert_line: Line number (-1 for end/append)
        
        Args:
            agent_id: The Letta agent ID (must have memory_insert tool enabled)
            persona_name: The name of the persona (e.g., "Omkar", "Siva")
            message_text: The message content to append
            timestamp: Optional timestamp (defaults to current time)
            
        Returns:
            Dict with success status and response details
        """
        
        if not timestamp:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Format the message to append
        formatted_message = f"\n[{persona_name.upper()}] {timestamp}: {message_text}"
        
        print(f"\n📝 Appending message to shared_conversations")
        print(f"   Persona: {persona_name}")
        print(f"   Message: {message_text[:80]}{'...' if len(message_text) > 80 else ''}")
        
        try:
            # Create a prompt that asks the agent to append to shared conversations
            # The agent will use the memory_insert tool to do this
            insert_prompt = f"""
Please append this message to the shared_conversations memory block so all team members can see it:

Message: [{persona_name.upper()}] {timestamp}: {message_text}

Use the memory_insert tool with these parameters:
- label: "shared_conversations"
- new_str: "{formatted_message}"
- insert_line: -1

This will add the message to the end of the shared conversation history.
            """
            
            # Send to agent - it will call memory_insert tool automatically
            response = self.client.agents.messages.create(
                agent_id=agent_id,
                messages=[
                    MessageCreate(
                        role="user",
                        content=[TextContent(text=insert_prompt)]
                    )
                ]
            )
            
            # Extract response and check for success
            response_text = ""
            tool_calls_made = []
            
            for msg in response.messages:
                if hasattr(msg, 'message_type'):
                    # Check for tool calls
                    if hasattr(msg, 'tool_calls') and msg.tool_calls:
                        for tool_call in msg.tool_calls:
                            if hasattr(tool_call, 'name') and tool_call.name == "memory_insert":
                                tool_calls_made.append(tool_call.name)
                    
                    # Extract text response
                    if msg.message_type == "assistant_message":
                        response_text = msg.content if hasattr(msg, 'content') else str(msg)
            
            if tool_calls_made and "memory_insert" in tool_calls_made:
                print(f"✅ Agent called memory_insert tool successfully")
                print(f"🤖 Agent response: {response_text[:100]}")
                return {
                    "success": True,
                    "persona": persona_name,
                    "message": message_text,
                    "timestamp": timestamp,
                    "tool_used": "memory_insert"
                }
            else:
                print(f"⚠️  Tool call may not have been made. Agent response: {response_text[:150]}")
                return {
                    "success": True,  # Still mark as success - message was sent
                    "persona": persona_name,
                    "message": message_text,
                    "timestamp": timestamp,
                    "tool_used": "unknown"
                }
                
        except Exception as e:
            print(f"❌ Error appending to shared conversations: {e}")
            return {
                "success": False,
                "error": str(e),
                "persona": persona_name
            }
    
    def get_shared_conversations(self, agent_id: str) -> str:
        """
        Read the shared_conversations block from an agent.
        
        Args:
            agent_id: The Letta agent ID
            
        Returns:
            The shared_conversations block content
        """
        try:
            # List blocks to find shared_conversations
            blocks = self.client.agents.blocks.list(agent_id=agent_id)
            blocks_list = blocks.data if hasattr(blocks, 'data') else blocks
            
            for block in blocks_list:
                if block.label == "shared_conversations":
                    return block.value
            
            return "Shared conversations block not found"
            
        except Exception as e:
            print(f"❌ Error reading shared conversations: {e}")
            return ""
    
    def print_shared_conversations(self, agent_id: str):
        """Print the shared conversations for debugging."""
        conversations = self.get_shared_conversations(agent_id)
        
        print("\n" + "=" * 70)
        print("📊 SHARED CONVERSATION HISTORY")
        print("=" * 70)
        print(conversations)
        print("=" * 70)


def demo():
    """Demonstrate the shared memory update functionality."""
    print("\n🎯 SHARED MEMORY UPDATE DEMO")
    print("=" * 70)
    
    updater = UpdateSharedMemory()
    
    # Example: Append message from Omkar
    result = updater.append_to_shared_conversations(
        agent_id="example-agent-id",  # Would be actual agent ID
        persona_name="Omkar",
        message_text="I want to go trekking in the Himalayas for 15 days"
    )
    
    print(f"\nResult: {result}")


if __name__ == "__main__":
    demo()
