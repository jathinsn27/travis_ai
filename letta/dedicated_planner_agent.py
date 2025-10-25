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
        """Initialize the planner agent."""
        self.client = Letta(token=os.getenv("LETTA_API_KEY"))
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
        Generate a group trip itinerary.
        
        The planner reads shared blocks and creates a balanced recommendation.
        
        Args:
            trip_context: Trip planning context
                {
                    "group_size": 4,
                    "duration": "7-10 days",
                    "budget_per_person": "50-100k",
                    "season": "next month"
                }
        
        Returns:
            Dict with success status and recommendation
        """
        if not self.planner_agent_id:
            return {
                "success": False,
                "error": "Planner agent not created"
            }
        
        print("\n" + "=" * 70)
        print("🎯 PLANNER AGENT: Generating Group Trip Itinerary")
        print("=" * 70)
        
        try:
            # Read shared blocks to inform the plan
            group_prefs = self.get_block_value("group_trip_preferences")
            group_constraints = self.get_block_value("group_constraints")
            
            # Create coordination prompt
            coord_prompt = f"""
You are a group trip coordinator. Read the shared preferences and constraints 
below, then generate a comprehensive, balanced itinerary that satisfies all 
participants.

SHARED GROUP PREFERENCES:
{group_prefs}

GROUP CONSTRAINTS & CONFLICTS:
{group_constraints}

TRIP CONTEXT:
{json.dumps(trip_context, indent=2)}

TASK:
Generate a detailed group trip itinerary that:
1. Addresses all individual preferences
2. Resolves conflicts with compromises
3. Includes activities for different adventure levels
4. Addresses dietary restrictions (2 vegetarian, 2 non-veg)
5. Balances budget across different spending preferences
6. Provides day-by-day schedule
7. Suggests specific locations/restaurants/activities

Format the response as a clear, structured itinerary that all 4 travelers 
can agree on.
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
            print("\n✅ Planner generated itinerary!")
            print("📝 Updating group_itinerary_draft in shared memory...")
            
            self.client.agents.blocks.modify(
                agent_id=self.planner_agent_id,
                block_label="group_itinerary_draft",
                value=f"""
FINAL GROUP TRIP ITINERARY
Generated by: Planner Agent
Generated at: [LIVE UPDATE]

{recommendation}
"""
            )
            
            print("✅ Itinerary shared with all agents!")
            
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
