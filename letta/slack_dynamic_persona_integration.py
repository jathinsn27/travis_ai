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
from letta_client import Letta, MessageCreate, TextContent
import os
from dotenv import load_dotenv
import json

load_dotenv()


class DynamicPersonaIntegration:
    """Advanced integration with dynamic memory block updates."""
    
    def __init__(self):
        """Initialize the integration."""
        self.mapper = PersonaMapper()
        self.client = Letta(token=os.getenv("LETTA_API_KEY"))
        
        # Dynamic block labels created for each persona
        self.dynamic_block_labels = [
            "user_preferences_refined",      # Refined preferences from Slack
            "conversation_notes",             # Key points from chats
            "travel_constraints",             # Budget, dates, constraints
            "destination_interests"           # Specific destinations mentioned
        ]
    
    def ensure_dynamic_blocks_exist(self, agent_id: str):
        """
        Ensure dynamic memory blocks exist for an agent.
        
        Args:
            agent_id: The Letta agent ID
        """
        try:
            existing_blocks = self.client.agents.blocks.list(agent_id=agent_id)
            # Handle both list and object responses
            blocks_list = existing_blocks.data if hasattr(existing_blocks, 'data') else existing_blocks
            existing_labels = {b.label for b in blocks_list}
            
            for label in self.dynamic_block_labels:
                if label not in existing_labels:
                    # Create the dynamic block
                    self.client.agents.blocks.modify(
                        agent_id=agent_id,
                        block_label=label,
                        value=f"[Dynamic block created - awaiting data from Slack conversations]\n\nBlock Purpose: {label.replace('_', ' ').title()}"
                    )
                    print(f"   ✅ Created dynamic block: {label}")
        except Exception as e:
            print(f"⚠️  Could not ensure dynamic blocks: {e}")
    
    def update_user_preferences_from_message(self, slack_user_id: str, message: str):
        """
        Extract and update user preferences from a Slack message.
        
        Args:
            slack_user_id: The Slack user ID
            message: The user's message
        """
        agent_id = self.mapper.get_agent_id(slack_user_id)
        if not agent_id:
            return
        
        try:
            # Send to agent to extract preferences
            response = self.client.agents.messages.create(
                agent_id=agent_id,
                messages=[
                    MessageCreate(
                        role="user",
                        content=[
                            TextContent(text=f"Based on this message, what are my refined trip preferences? "
                                          f"Message: {message}")
                        ]
                    )
                ]
            )
            
            # Extract the preferences from agent's response
            preferences_text = self.extract_response_text(response)
            
            # Update the dynamic block
            current_prefs = self._get_block_value(agent_id, "user_preferences_refined")
            updated_prefs = f"{current_prefs}\n\n---\nUPDATED FROM SLACK:\n{preferences_text}"
            
            self.client.agents.blocks.modify(
                agent_id=agent_id,
                block_label="user_preferences_refined",
                value=updated_prefs[-5000:]  # Keep last 5000 chars
            )
            
            print(f"✅ Updated preferences for {self.mapper.get_persona_name(slack_user_id)}")
            
        except Exception as e:
            print(f"⚠️  Could not update preferences: {e}")
    
    def extract_response_text(self, response) -> str:
        """Extract text from Letta response."""
        for message in response.messages:
            if message.message_type == "assistant_message":
                return message.content
        return ""
    
    def _get_block_value(self, agent_id: str, block_label: str) -> str:
        """Get current value of a block."""
        try:
            block = self.client.agents.blocks.retrieve(agent_id, block_label)
            return block.value
        except:
            return ""
    
    def sync_user_to_shared_memory(self, slack_user_id: str, shared_block_label: str):
        """
        Sync individual user preferences to a shared memory block.
        
        Args:
            slack_user_id: The Slack user ID
            shared_block_label: The label of the shared block to update
        """
        persona_name = self.mapper.get_persona_name(slack_user_id)
        persona_info = self.mapper.get_persona_info(slack_user_id)
        agent_id = self.mapper.get_agent_id(slack_user_id)
        
        if not agent_id:
            return
        
        try:
            # Get user's refined preferences
            user_prefs = self._get_block_value(agent_id, "user_preferences_refined")
            
            # Format for shared memory
            user_contribution = f"""
===============================================
{persona_name.upper()} - Slack ID: {slack_user_id}
===============================================

Base Preferences:
- Food: {persona_info['food_preference']}
- Adventure: {persona_info['adventure_interests']}
- Travel Style: {persona_info['travel_style']}
- Trip Biases: {persona_info['trip_biases']}

Refined from Conversations:
{user_prefs}

Last Updated: [LIVE UPDATE]
"""
            
            # Get existing shared block content
            shared_agents = self.client.agents.list()
            if shared_agents and len(shared_agents) > 0:
                # Update the first agent's shared block
                first_agent = shared_agents[0]
                try:
                    current_shared = self._get_block_value(first_agent.id, shared_block_label)
                    updated_shared = f"{current_shared}\n\n{user_contribution}"
                    
                    # Update shared block on all agents that have it
                    for agent in shared_agents:
                        try:
                            self.client.agents.blocks.modify(
                                agent_id=agent.id,
                                block_label=shared_block_label,
                                value=updated_shared[-8000:]  # Keep last 8000 chars
                            )
                        except:
                            pass
                    
                    print(f"✅ Synced {persona_name} to shared memory: {shared_block_label}")
                except Exception as e:
                    print(f"⚠️  Could not update shared block: {e}")
        
        except Exception as e:
            print(f"⚠️  Could not sync to shared memory: {e}")
    
    def handle_group_trip_planning(self, trip_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Coordinate group trip planning using all shared memory blocks.
        
        Args:
            trip_context: Dict with trip planning context
            
        Returns:
            Dict with trip planning response
        """
        try:
            # Get only our 4 persona agents by filtering with Slack IDs
            persona_ids = list(self.mapper.PERSONA_MAPPING.keys())
            agents = []
            for slack_id in persona_ids:
                agent_id = self.mapper.get_agent_id(slack_id)
                if agent_id:
                    # Retrieve agent info through the mapper
                    agent = type('Agent', (), {'id': agent_id})()
                    agents.append(agent)
             
            if not agents:
                return {
                    "success": False,
                    "error": "No agents found for trip planning"
                }
             
            # Create a coordination prompt
            coord_prompt = f"""
 Based on the group_trip_preferences and group_constraints shared memory blocks,
 please coordinate a group trip that balances all preferences:
 
 Trip Context:
 {json.dumps(trip_context, indent=2)}
 
 Consider:
 1. Food constraints (2 vegetarians, 2 non-vegetarians)
 2. Adventure level balance (Extreme, High, Medium, Low)
 3. Budget preferences (Luxury, Flexible, Budget-conscious)
 4. Activity preferences (Adventure sports, Relaxation, Food, Water sports)
 
 Generate a comprehensive trip recommendation.
             """
            
            # Send to first agent (they have shared block access)
            response = self.client.agents.messages.create(
                agent_id=agents[0].id,
                messages=[
                    MessageCreate(
                        role="user",
                        content=[TextContent(text=coord_prompt)]
                    )
                ]
            )
            
            trip_recommendation = self.extract_response_text(response)
            
            # Update the group_itinerary_draft shared block
            for agent in agents:
                try:
                    self.client.agents.blocks.modify(
                        agent_id=agent.id,
                        block_label="group_itinerary_draft",
                        value=f"GROUP TRIP RECOMMENDATION:\n\n{trip_recommendation}"
                    )
                except:
                    pass
            
            return {
                "success": True,
                "recommendation": trip_recommendation,
                "participants": len(agents)
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def print_user_memory_status(self, slack_user_id: str):
        """Print a user's complete memory status."""
        persona_name = self.mapper.get_persona_name(slack_user_id)
        agent_id = self.mapper.get_agent_id(slack_user_id)
        
        if not agent_id:
            print(f"❌ User {slack_user_id} not found")
            return
        
        print(f"\n{'=' * 70}")
        print(f"📝 MEMORY STATUS FOR {persona_name.upper()}")
        print(f"{'=' * 70}")
        
        try:
            blocks = self.client.agents.blocks.list(agent_id=agent_id)
            # Handle both list and object responses
            blocks_list = blocks.data if hasattr(blocks, 'data') else blocks
            
            # Separate base and dynamic blocks
            base_blocks = []
            dynamic_blocks = []
            shared_blocks = []
            
            for block in blocks_list:
                if block.label in self.dynamic_block_labels:
                    dynamic_blocks.append(block)
                elif block.label in ["human", "persona", "food_preference", "adventure_interests", "travel_style", "trip_biases"]:
                    base_blocks.append(block)
                else:
                    shared_blocks.append(block)
            
            print(f"\n🏗️  BASE BLOCKS ({len(base_blocks)}):")
            for block in base_blocks:
                print(f"   • {block.label}: {block.value[:60]}...")
            
            print(f"\n🔄 DYNAMIC BLOCKS ({len(dynamic_blocks)}):")
            for block in dynamic_blocks:
                print(f"   • {block.label}: {block.value[:60]}...")
            
            print(f"\n🔗 SHARED BLOCKS ({len(shared_blocks)}):")
            for block in shared_blocks:
                print(f"   • {block.label}")
            
        except Exception as e:
            print(f"❌ Error retrieving blocks: {e}")
        
        print(f"\n{'=' * 70}")


def handle_slack_message_with_updates(slack_user_id: str, message: str) -> Dict[str, Any]:
    """
    Main handler for Slack messages with dynamic memory updates.
    
    This function:
    1. Validates user persona
    2. Sends message to agent
    3. Updates dynamic memory blocks
    4. Syncs to shared group memory
    
    Args:
        slack_user_id: The Slack user ID
        message: The message text
        
    Returns:
        Dict with response data
    """
    integration = DynamicPersonaIntegration()
    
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
        
        # Ensure dynamic blocks exist
        integration.ensure_dynamic_blocks_exist(agent_id)
        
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
        
        # Update dynamic memory blocks
        integration.update_user_preferences_from_message(slack_user_id, message)
        
        # Sync to shared group memory
        integration.sync_user_to_shared_memory(slack_user_id, "group_trip_preferences")
        
        return {
            "success": True,
            "persona": persona_name,
            "response": response_text,
            "memory_updated": True
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": "PROCESSING_ERROR",
            "message": str(e)
        }


def demo():
    """Demo showing the full system."""
    print("\n🎯 DYNAMIC PERSONA INTEGRATION DEMO")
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
            print(f"✅ {result['persona']}: Message processed and memory updated")
    
    # Show memory status for each user
    print("\n\n📊 MEMORY STATUS FOR ALL USERS:")
    print("-" * 70)
    for slack_id in demo_messages.keys():
        integration.print_user_memory_status(slack_id)
    
    # Demonstrate group trip planning
    print("\n\n🎯 GROUP TRIP PLANNING:")
    print("-" * 70)
    print("✅ System ready for group trip planning!")
    print("\nTo generate a trip recommendation, call:")
    print("  integration.handle_group_trip_planning({")
    print("    'duration': '7-10 days',")
    print("    'budget_per_person': '50-100k',")
    print("    'season': 'next month',")
    print("    'group_size': 4")
    print("  })")
    print("\n✨ All 4 personas' preferences are synced to shared memory blocks.")
    print("   AI will read all preferences and generate balanced itinerary.")


if __name__ == "__main__":
    demo()
