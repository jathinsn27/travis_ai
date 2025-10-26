#!/usr/bin/env python3
"""
Advanced Slack Persona Integration with Dynamic Memory Updates.

This module handles:
1. Processing Slack messages per user persona
2. Updating DYNAMIC memory blocks from conversations
3. Syncing individual preferences to SHARED group memory blocks
4. Coordinating group trip planning
"""

from typing import Optional, Dict, Any, List
from persona_mapper import PersonaMapper
from update_shared_memory import UpdateSharedMemory
from letta_client import Letta, MessageCreate, TextContent
import os
from dotenv import load_dotenv
import json

load_dotenv()


class DynamicPersonaIntegration:
    """Simple integration: send message to agent and append to shared_conversations."""
    
    def __init__(self):
        """Initialize the integration with API key and project ID."""
        api_key = os.getenv("LETTA_API_KEY")
        PROJECT = os.getenv("PROJECT")
        
        if not api_key:
            raise ValueError("❌ LETTA_API_KEY environment variable not set!")
        if not PROJECT:
            raise ValueError("❌ PROJECT environment variable not set!")
        
        self.mapper = PersonaMapper()
        # Initialize Letta client with both token and project
        self.client = Letta(token=api_key, project=PROJECT)
    
    def extract_response_text(self, response) -> str:
        """Extract text from Letta response."""
        for message in response.messages:
            if message.message_type == "assistant_message":
                return message.content
        return ""
    
    def print_user_memory_status(self, slack_user_id: str):
        """Print a user's memory blocks."""
        persona_name = self.mapper.get_persona_name(slack_user_id)
        agent_id = self.mapper.get_agent_id(slack_user_id)
        
        if not agent_id:
            print(f"❌ User {slack_user_id} not found")
            return
        
        print(f"\n{'=' * 70}")
        print(f"📝 MEMORY BLOCKS FOR {persona_name.upper()}")
        print(f"{'=' * 70}")
        
        try:
            blocks = self.client.agents.blocks.list(agent_id=agent_id)
            # Handle both list and object responses
            blocks_list = blocks.data if hasattr(blocks, 'data') else blocks
            
            print(f"\n🏗️  AGENT BLOCKS:")
            for block in blocks_list:
                print(f"   • {block.label}: {block.value[:60]}...")
            
        except Exception as e:
            print(f"❌ Error retrieving blocks: {e}")
        
        print(f"\n{'=' * 70}")


def handle_slack_message_with_updates(slack_user_id: str, message: str) -> Dict[str, Any]:
    """
    Main handler for Slack messages with shared conversation appending.
    
    This function:
    1. Validates user persona
    2. Sends message to agent
    3. Appends to shared_conversations block (using memory_insert tool)
    
    Workflow:
    - User sends Slack message
    - Agent processes and responds
    - Message is appended to shared_conversations using memory_insert
    - All agents can see the conversation in shared memory
    
    Args:
        slack_user_id: The Slack user ID
        message: The message text
        
    Returns:
        Dict with response data
    """
    integration = DynamicPersonaIntegration()
    updater = UpdateSharedMemory()
    
    try:
        # Validate user
        if not integration.mapper.is_valid_slack_id(slack_user_id):
            return {
                "success": False,
                "error": "USER_NOT_REGISTERED",
                "message": f"User {slack_user_id} not registered"
            }
        
        persona_name = integration.mapper.get_persona_name(slack_user_id)
        agent_id = integration.mapper.get_agent_id(slack_user_id)
        
        print(f"\n📱 Processing Slack message from {persona_name}")
        print(f"   Message: {message[:80]}...")
        
        # Send message to agent
        response = integration.client.agents.messages.create(
            agent_id=agent_id,
            messages=[
                MessageCreate(
                    role="user",
                    content=[TextContent(text=message)]
                )
            ]
        )
        
        response_text = integration.extract_response_text(response)
        
        # Append message to shared_conversations block using memory_insert tool
        print(f"\n🔗 Appending to shared conversation history...")
        append_result = updater.append_to_shared_conversations(
            agent_id=agent_id,
            persona_name=persona_name,
            message_text=message
        )
        
        if append_result["success"]:
            print(f"✅ Message added to shared_conversations")
        else:
            print(f"⚠️  Could not append to shared_conversations: {append_result.get('error')}")
        
        return {
            "success": True,
            "persona": persona_name,
            "response": response_text,
            "shared_conversation_updated": append_result["success"]
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": "PROCESSING_ERROR",
            "message": str(e)
        }


def demo():
    """Demo showing the simplified system."""
    print("\n🎯 SIMPLIFIED PERSONA INTEGRATION DEMO")
    print("=" * 70)
    
    integration = DynamicPersonaIntegration()
    
    # Demo messages from each user
    demo_messages = {
        "U09NJC2TVQW": "I'm thinking of a trip next month. I want to do some serious trekking in the Himalayas, maybe 10-15 days. Budget is around 50k. Vegetarian please!",
        "U09NJH850VC": "Hey! For a group trip, I'd love to visit somewhere with amazing food scene. Maybe 7 days? Can spend up to 100k per person.",
        "U09NE2FNMT5": "I want a beach destination with good internet for remote work. 5-7 days, budget flexible. Water sports interested!",
        "U09NQ133BFW": "Count me in for adventure! Preferably something extreme like mountaineering or rock climbing. 10 days, 60k budget."
    }
    
    # Process messages
    print("\n\n📨 PROCESSING SLACK MESSAGES:")
    print("-" * 70)
    for slack_id, msg in demo_messages.items():
        result = handle_slack_message_with_updates(slack_id, msg)
        if result['success']:
            print(f"✅ {result['persona']}: Message processed")
    
    # Show memory status for each user
    print("\n\n📊 MEMORY STATUS FOR ALL USERS:")
    print("-" * 70)
    for slack_id in demo_messages.keys():
        integration.print_user_memory_status(slack_id)
    
    print("\n✨ All messages appended to shared_conversations!")
    print("   Planner agent will read all blocks and generate balanced itinerary.")


if __name__ == "__main__":
    demo()
