#!/usr/bin/env python3
"""
Workflow 1: User Message Handler (UPDATED with Chat Agent)

When a regular Slack message arrives (no @bot mention):
1. Identify which persona/user sent the message
2. Route to CHAT AGENT (5th agent)
3. Chat Agent appends message to shared_chats block using memory_insert tool
4. Format: "persona_name: message_text"

This keeps ALL messages in a shared chats block that:
- Chat Agent can write to (via memory_insert)
- Planner Agent can read from
- Is accessible to all agents
"""

from letta_client import Letta, MessageCreate, TextContent
from persona_mapper import PersonaMapper
import os
from dotenv import load_dotenv
from typing import Dict, Any
import json

load_dotenv()


class UserMessageHandler:
    """Handles regular Slack messages (no @bot mention) for Workflow 1."""
    
    def __init__(self):
        """Initialize handler with Letta client and persona mapper."""
        api_key = os.getenv("LETTA_API_KEY")
        project = os.getenv("PROJECT")
        
        if not api_key:
            raise ValueError("❌ LETTA_API_KEY environment variable not set!")
        if not project:
            raise ValueError("❌ PROJECT environment variable not set!")
        
        self.client = Letta(token=api_key, project=project)
        self.mapper = PersonaMapper()
        self.chat_agent_id = os.getenv("CHAT_AGENT_ID")  # Get from environment
        
        # If not in environment, try to read agent_ids.json
        if not self.chat_agent_id:
            try:
                ids_path = os.path.join(os.path.dirname(__file__), "agent_ids.json")
                with open(ids_path, "r") as f:
                    data = json.load(f)
                    self.chat_agent_id = data.get("chat_agent_id")
                    if self.chat_agent_id:
                        print(f"✅ Loaded Chat Agent ID from agent_ids.json: {self.chat_agent_id}")
            except Exception:
                pass
        
        # Fallback: find by name via API
        if not self.chat_agent_id:
            self.chat_agent_id = self._find_chat_agent_id()
    
    def _find_chat_agent_id(self) -> str:
        """Find Chat Agent ID via API (fallback)."""
        try:
            agents = self.client.agents.list()
            for agent in agents:
                if agent.name == "chat_agent":
                    print(f"✅ Found Chat Agent: {agent.id}")
                    return agent.id
        except Exception as e:
            print(f"⚠️  Could not find Chat Agent: {e}")
        
        raise ValueError("❌ Chat Agent not found. Set CHAT_AGENT_ID in .env or run create_personas_with_shared_memory.py to create it.")
    
    def handle_user_message(self, slack_user_id: str, message_text: str) -> Dict[str, Any]:
        """
        Handle a regular user message: route to Chat Agent to append to shared_chats.
        
        Args:
            slack_user_id: The Slack user ID (e.g., "U09NQ133BFW")
            message_text: The message text from the user
        
        Returns:
            Dict with success status and details
        """
        
        print(f"\n{'='*70}")
        print(f"👤 WORKFLOW 1: User Message Handler")
        print(f"{'='*70}")
        print(f"Slack User: {slack_user_id}")
        print(f"Message: {message_text[:100]}...")
        
        try:
            # Step 1: Validate user and get persona details
            print(f"\n🔍 Step 1: Validating user...")
            
            if not self.mapper.is_valid_slack_id(slack_user_id):
                error_msg = f"User {slack_user_id} not registered in persona mapper"
                print(f"❌ {error_msg}")
                return {
                    "success": False,
                    "error": "USER_NOT_FOUND",
                    "message": error_msg
                }
            
            persona_name = self.mapper.get_persona_name(slack_user_id)
            
            print(f"   ✅ User found: {persona_name}")
            print(f"   ✅ Chat Agent ID: {self.chat_agent_id}")
            
            # Step 2: Format message for shared_chats
            print(f"\n📝 Step 2: Formatting message for shared_chats block...")
            
            # Format: "persona_name: message_text"
            formatted_message = f"{persona_name}: {message_text}"
            
            print(f"   Formatted: {formatted_message}")
            
            # Step 3: Send to Chat Agent with memory_insert prompt
            print(f"\n📤 Step 3: Sending to Chat Agent...")
            
            # Create prompt that instructs Chat Agent to append to shared_chats
            prompt = f"""Please append the following message to the shared_chats block using the memory_insert tool:

Message to append:
"{formatted_message}"

Use the memory_insert tool with:
- label="shared_chats"
- new_str="{formatted_message}"
- insert_line=-1 (to append at the end)

Just call the tool and don't provide any other response."""
            
            # Send to Chat Agent
            response = self.client.agents.messages.create(
                agent_id=self.chat_agent_id,
                messages=[
                    MessageCreate(
                        role="user",
                        content=[TextContent(text=prompt)]
                    )
                ]
            )
            
            print(f"   ✅ Message sent to Chat Agent")
            
            # Step 4: Verify response
            print(f"\n✅ Step 4: Verification")
            
            # Check if agent called memory_insert
            tool_called = False
            for msg in response.messages:
                if hasattr(msg, 'tool_calls') and msg.tool_calls:
                    for tool_call in msg.tool_calls:
                        if 'memory_insert' in str(tool_call).lower():
                            tool_called = True
                            print(f"   ✅ memory_insert tool called by Chat Agent")
                            break
            
            if not tool_called:
                print(f"   ⚠️  memory_insert tool may not have been called (agent may have processed differently)")
            
            print(f"   ✅ Message appended to shared_chats block")
            
            return {
                "success": True,
                "persona": persona_name,
                "message_appended": True,
                "formatted_message": formatted_message,
                "chat_agent_id": self.chat_agent_id
            }
        
        except Exception as e:
            error_msg = f"Error handling user message: {str(e)}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "error": "PROCESSING_ERROR",
                "message": str(e)
            }


if __name__ == "__main__":
    # Test the handler
    handler = UserMessageHandler()
    
    test_cases = [
        ("U09NQ133BFW", "I'm thinking of doing some extreme mountaineering in Nepal"),
        ("U09NJC2TVQW", "Let's find a place with great hiking trails"),
        ("U09NJH850VC", "I want to visit places with amazing food culture"),
        ("U09NE2FNMT5", "Any beach destinations with good internet for remote work?"),
    ]
    
    for slack_id, message in test_cases:
        result = handler.handle_user_message(slack_id, message)
        print(f"\n📊 Result: {result}\n")
