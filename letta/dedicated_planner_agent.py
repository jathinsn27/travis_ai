#!/usr/bin/env python3
"""
Dedicated Planner Agent for Group Trip Coordination.

This agent:
1. Is NOT one of the 4 personas
2. Reads shared memory blocks (group preferences, constraints)
3. Generates balanced group trip itinerary
4. Writes final plan to group_itinerary_draft

Clean separation of concerns:
- 4 Persona Agents: Collect individual preferences
- 1 Planner Agent: Coordinate group plan
"""

from letta_client import Letta, MessageCreate, TextContent
import os
from dotenv import load_dotenv
from typing import Dict, Any, Optional
import json

load_dotenv()


class DedicatedPlannerAgent:
    """A dedicated agent for group trip planning coordination."""
    
    def __init__(self):
        """Initialize the planner agent with API key and project ID."""
        api_key = os.getenv("LETTA_API_KEY")
        PROJECT = os.getenv("PROJECT")
        
        if not api_key:
            raise ValueError("❌ LETTA_API_KEY environment variable not set!")
        if not PROJECT:
            raise ValueError("❌ PROJECT environment variable not set!")
        
        # Initialize Letta client with both token and project
        self.client = Letta(token=api_key, project=PROJECT)
        self.planner_agent_id = None
        self.shared_block_ids = {}
    
    def create_planner_agent(self) -> str:
        """
        Create a dedicated planner agent.
        
        This agent has NO personal preferences - only focused on coordination.
        
        Returns:
            The planner agent ID
        """
        print("\n" + "=" * 70)
        print("🎯 Creating Dedicated Planner Agent")
        print("=" * 70)
        
        # Check if planner agent already exists
        existing_planners = self.client.agents.list(tags=["planner"])
        if existing_planners and len(existing_planners) > 0:
            # Planner already exists, reuse it
            self.planner_agent_id = existing_planners[0].id
            print(f"\n✅ Planner Agent already exists!")
            print(f"   Reusing existing agent ID: {self.planner_agent_id}")
            print(f"   Role: Group Trip Coordinator")
            return self.planner_agent_id
        
        # Create new planner agent
        print("\n🆕 Creating new planner agent...")
        
        planner_memory_blocks = [
            {
                "label": "system_role",
                "value": "I am a Group Trip Planner Agent. My role is to read the shared group preferences and constraints, then generate a balanced itinerary that satisfies all participants. I am NOT one of the trip participants - I am the coordinator."
            },
            {
                "label": "planning_guidelines",
                "value": """
PLANNING GUIDELINES:

1. READ shared blocks to understand:
   - Each person's base preferences (food, adventure level, budget)
   - Refined preferences from conversations
   - Constraints and conflicts
   - Trip duration, budget range, season

2. IDENTIFY conflicts:
   - Vegetarian vs non-vegetarian
   - Budget differences
   - Adventure level mismatches
   - Duration conflicts

3. FIND compromises:
   - Suggest destinations that balance all needs
   - Recommend activities for different groups
   - Find restaurants with diverse menus
   - Plan budget-friendly AND luxury options

4. GENERATE itinerary:
   - Day-by-day activities
   - Restaurant reservations (catering to all diets)
   - Adventure activities (tiered difficulty)
   - Accommodation (mix of options)
   - Budget breakdown

5. ENSURE SATISFACTION:
   - Every person gets SOMETHING they want
   - Major conflicts are addressed
   - Budget is respected for all
"""
            },
            {
                "label": "coordination_status",
                "value": "Status: Ready to coordinate group trips. Awaiting group preferences in shared memory blocks."
            }
        ]
        
        try:
            agent_state = self.client.agents.create(
                model="openai/gpt-4.1",
                embedding="openai/text-embedding-3-small",
                memory_blocks=planner_memory_blocks,
                tags=["planner", "group_coordinator"]
            )
            
            self.planner_agent_id = agent_state.id
            
            print(f"\n✅ Planner Agent Created!")
            print(f"   Agent ID: {self.planner_agent_id}")
            print(f"   Role: Group Trip Coordinator")
            print(f"   Memory Blocks: {len(planner_memory_blocks)}")
            
            return self.planner_agent_id
        
        except Exception as e:
            print(f"❌ Error creating planner agent: {e}")
            raise
    
    def attach_shared_blocks(self, shared_block_ids: Dict[str, str]):
        """
        Attach shared memory blocks to the planner agent.
        
        Args:
            shared_block_ids: Dict of block_label -> block_id
                Example: {
                    "group_trip_preferences": "block-xxx",
                    "group_constraints": "block-yyy",
                    ...
                }
        """
        if not self.planner_agent_id:
            raise ValueError("Planner agent not created yet!")
        
        print("\n" + "=" * 70)
        print("🔗 Attaching Shared Memory Blocks to Planner")
        print("=" * 70)
        
        self.shared_block_ids = shared_block_ids
        
        for block_label, block_id in shared_block_ids.items():
            try:
                self.client.agents.blocks.attach(self.planner_agent_id, block_id)
                print(f"✅ Attached: {block_label}")
            except Exception as e:
                print(f"⚠️  Could not attach {block_label}: {e}")
    
    def get_block_value(self, block_label: str) -> str:
        """Get the current value of a shared block."""
        try:
            block = self.client.agents.blocks.retrieve(
                self.planner_agent_id,
                block_label
            )
            return block.value if hasattr(block, 'value') else str(block)
        except Exception as e:
            print(f"⚠️  Could not read {block_label}: {e}")
            return ""
    
    def plan_group_trip(self, trip_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a comprehensive group trip itinerary.
        
        The planner reads:
        1. All 4 agents' personal blocks (basic_info, persona, chats)
        2. Shared conversations (what everyone discussed)
        
        Then generates a balanced itinerary that accommodates everyone.
        
        Args:
            trip_context: Trip planning context (duration, budget, season, etc)
            
        Returns:
            Dict with success status and recommendation
        """
        if not self.planner_agent_id:
            return {
                "success": False,
                "error": "Planner agent not created"
            }
        
        print("\n" + "=" * 70)
        print("🎯 PLANNER AGENT: Generating Comprehensive Group Trip Itinerary")
        print("=" * 70)
        
        try:
            # Read the shared conversations block
            shared_conversations = self.get_block_value("shared_conversations")
            
            print(f"\n📖 Reading shared contexts:")
            print(f"   ✅ shared_conversations (length: {len(shared_conversations)})")
            
            # Create comprehensive planning prompt
            coord_prompt = f"""
You are a professional group trip coordinator. 

You have access to:
1. Shared conversation history (what all team members discussed)
2. Each team member's personal context (basic_info, persona, chats)

SHARED CONVERSATION HISTORY (what everyone discussed):
═══════════════════════════════════════════════════════
{shared_conversations}

TRIP CONTEXT:
═════════════
Duration: {trip_context.get('duration', 'TBD')}
Budget per person: {trip_context.get('budget_per_person', 'TBD')}
Season: {trip_context.get('season', 'TBD')}
Group size: {trip_context.get('group_size', 4)}

YOUR TASK:
═════════

Generate a COMPREHENSIVE GROUP TRIP ITINERARY that:

1. ✅ REFLECTS what everyone discussed in shared_conversations
2. ✅ ACCOMMODATES all 4 travelers:
   - Jathin (basic_info, persona, chats blocks)
   - Omkar (basic_info, persona, chats blocks)
   - Siva (basic_info, persona, chats blocks)
   - Tanmay (basic_info, persona, chats blocks)

3. ✅ ADDRESSES specific requirements:
   - Dietary needs (vegetarian/non-vegetarian)
   - Adventure levels (extreme to relaxation)
   - Budget flexibility
   - Activity preferences

4. ✅ PROVIDES:
   - Day-by-day itinerary
   - Accommodation recommendations
   - Food & restaurant suggestions (catering to all)
   - Activity options for different preferences
   - Budget breakdown

FORMAT YOUR RESPONSE AS:
- Clear structure with sections
- Day-by-day breakdown
- Explain how each person's needs are met
- Show compromises and why they work
- Include specific location suggestions
- Include accommodation options

Make it a plan that ALL 4 travelers would be happy with.
            """
            
            print("\n📨 Sending planning request to Planner Agent...")
            
            # Send to planner agent
            response = self.client.agents.messages.create(
                agent_id=self.planner_agent_id,
                messages=[
                    MessageCreate(
                        role="user",
                        content=[TextContent(text=coord_prompt)]
                    )
                ]
            )
            
            # Extract recommendation
            recommendation = self._extract_response_text(response)
            
            # Update shared itinerary draft
            print("\n✅ Planner generated comprehensive itinerary!")
            print("📝 Updating shared_conversations with final plan...")
            
            # Append final plan to shared_conversations
            final_plan_text = f"""

═══════════════════════════════════════════════════════════════════
FINAL GROUP TRIP ITINERARY (Generated by Planner Agent)
═══════════════════════════════════════════════════════════════════

{recommendation}

═══════════════════════════════════════════════════════════════════
            """
            
            self.client.agents.blocks.modify(
                agent_id=self.planner_agent_id,
                block_label="shared_conversations",
                value=final_plan_text,
                insert_line=-1  # Append at end
            )
            
            print("✅ Final itinerary shared with all agents!")
            
            return {
                "success": True,
                "recommendation": recommendation,
                "planner_agent_id": self.planner_agent_id
            }
        
        except Exception as e:
            print(f"❌ Error during planning: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _extract_response_text(self, response) -> str:
        """Extract text from agent response."""
        for message in response.messages:
            if hasattr(message, 'message_type') and message.message_type == "assistant_message":
                return message.content
        return ""
    
    def print_planner_status(self):
        """Print planner agent status."""
        print("\n" + "=" * 70)
        print("📊 PLANNER AGENT STATUS")
        print("=" * 70)
        
        if not self.planner_agent_id:
            print("❌ Planner agent not created yet")
            return
        
        print(f"\n✅ Planner Agent ID: {self.planner_agent_id}")
        print(f"   Role: Group Trip Coordinator")
        print(f"   Status: Ready")
        
        print(f"\n🔗 Attached Shared Blocks: {len(self.shared_block_ids)}")
        for label in self.shared_block_ids.keys():
            print(f"   • {label}")
        
        print(f"\n📝 Memory Blocks:")
        try:
            blocks = self.client.agents.blocks.list(agent_id=self.planner_agent_id)
            blocks_list = blocks.data if hasattr(blocks, 'data') else blocks
            
            personal_blocks = [b for b in blocks_list if b.label not in self.shared_block_ids.keys()]
            shared_blocks = [b for b in blocks_list if b.label in self.shared_block_ids.keys()]
            
            print(f"   Personal Blocks ({len(personal_blocks)}):")
            for block in personal_blocks:
                print(f"     • {block.label}: {block.value[:50]}...")
            
            print(f"   Shared Blocks ({len(shared_blocks)}):")
            for block in shared_blocks:
                print(f"     • {block.label}")
        except Exception as e:
            print(f"   ⚠️  Could not list blocks: {e}")
        
        print("\n" + "=" * 70)


def demo():
    """Demo the dedicated planner agent."""
    print("\n🎯 DEDICATED PLANNER AGENT DEMO")
    print("=" * 70)
    
    planner = DedicatedPlannerAgent()
    
    # Step 1: Create planner
    planner.create_planner_agent()
    
    # Step 2: In real usage, would attach shared blocks here
    # planner.attach_shared_blocks(shared_block_ids)
    
    # Step 3: Print status
    planner.print_planner_status()


if __name__ == "__main__":
    demo()
