#!/usr/bin/env python3
"""
Workflow 2: Bot Trigger Handler

When a message mentions @bot:
1. Each persona agent reads their chats block
2. Each agent summarizes based on their persona, preferences, and opinions
3. Store summaries in each agent's summary block (using memory_insert)
4. Planner agent reads all 4 summary blocks + conflicts_resolve blocks
5. Planner identifies conflicts and generates final itinerary
6. Store final plan in shared_conversations block
"""

from letta_client import Letta, MessageCreate, TextContent
from persona_mapper import PersonaMapper
import os
from dotenv import load_dotenv
from typing import Dict, Any, List
import json

load_dotenv()


class BotTriggerHandler:
    """Handles @bot mentions - triggers the full planning workflow."""
    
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
        self.planner_agent_id = None
        self.summaries = {}  # Store summaries from each agent
        
        # Resolve planner agent id from env -> agent_ids.json -> API
        env_planner = os.getenv("PLANNER_AGENT_ID")
        if env_planner:
            self.planner_agent_id = env_planner
        else:
            try:
                ids_path = os.path.join(os.path.dirname(__file__), "agent_ids.json")
                with open(ids_path, "r") as f:
                    data = json.load(f)
                    self.planner_agent_id = data.get("planner_agent_id")
                    if self.planner_agent_id:
                        print(f"✅ Loaded Planner Agent ID from agent_ids.json: {self.planner_agent_id}")
            except Exception:
                pass

    def get_planner_agent_id(self) -> str:
        """Get or identify the planner agent ID."""
        if self.planner_agent_id:
            return self.planner_agent_id
        
        # Look for agent named "planner_agent" via API
        try:
            agents = self.client.agents.list()
            for agent in agents:
                if agent.name == "planner_agent":
                    self.planner_agent_id = agent.id
                    print(f"   ✅ Found planner agent: {self.planner_agent_id}")
                    return self.planner_agent_id
        except Exception as e:
            print(f"   ⚠️  Could not find planner agent: {e}")
        
        return None
    
    def get_agent_summary(self, agent_id: str, persona_name: str) -> str:
        """
        Get summarized perspective from an agent.
        
        Agent reads its chats block, summarizes based on persona/preferences.
        """
        print(f"\n   📝 Getting summary from {persona_name}...")
        
        try:
            # Prompt agent to summarize their preferences from chats
            prompt = f"""Read the shared_conversations block and provide a CONCISE summary of YOUR preferences for the trip:

1. What activities/experiences interest you most?
2. Any schedule/budget constraints?
3. Key preferences or requirements?
4. Any red flags or deal-breakers?

Keep it to 3-4 bullet points. Be specific about YOUR needs."""
            
            response = self.client.agents.messages.create(
                agent_id=agent_id,
                messages=[
                    MessageCreate(
                        role="user",
                        content=[TextContent(text=prompt)]
                    )
                ]
            )
            
            # Extract response
            for msg in response.messages:
                if msg.message_type == "assistant_message":
                    summary = msg.content
                    self.summaries[persona_name] = summary
                    print(f"      ✅ Summary obtained ({len(summary)} chars)")
                    return summary
            
            return ""
        
        except Exception as e:
            print(f"      ❌ Error getting summary: {e}")
            return ""
    
    def ensure_summary_block(self, agent_id: str):
        """Ensure a 'summary' block exists for the agent; create if missing."""
        try:
            blocks = self.client.agents.blocks.list(agent_id=agent_id)
            blocks_list = blocks.data if hasattr(blocks, 'data') else blocks
            for block in blocks_list:
                if block.label == "summary":
                    return block
            # Create summary block if absent
            new_block = self.client.blocks.create(
                label="summary",
                description="Summarized preferences for this agent",
                value="SUMMARY PENDING",
                limit=4000
            )
            # Attach to agent
            self.client.agents.blocks.attach(agent_id, new_block.id)
            print(f"      ✅ Created and attached 'summary' block for agent {agent_id}")
            return new_block
        except Exception as e:
            print(f"      ⚠️  Could not ensure summary block: {e}")
            return None

    def update_summary_block(self, agent_id: str, persona_name: str, summary: str) -> bool:
        """Update the summary block with the agent's preferences summary."""
        print(f"\n   💾 Updating {persona_name}'s summary block...")
        
        try:
            # Ensure summary block exists
            summary_block = self.ensure_summary_block(agent_id)
            if not summary_block:
                print(f"      ⚠️  No summary block available for {persona_name}")
                return False
            
            # Update the summary block with new content
            # Use BlocksClient.modify(id, ...) signature
            self.client.blocks.modify(
                summary_block.id,
                value=summary
            )
            
            print(f"      ✅ Summary block updated")
            return True
        
        except Exception as e:
            print(f"      ❌ Error updating summary block: {e}")
            return False
    
    def summarize_all_agents(self) -> Dict[str, str]:
        """Get summaries from all 4 persona agents."""
        print(f"\n{'='*70}")
        print(f"📊 STEP 1: Collecting Summaries from All Agents")
        print(f"{'='*70}")
        
        persona_names = ["Jathin", "Omkar", "Siva", "Tanmay"]
        slack_ids = ["U09NQ133BFW", "U09NJC2TVQW", "U09NJH850VC", "U09NE2FNMT5"]
        
        for persona_name, slack_id in zip(persona_names, slack_ids):
            print(f"\n🔄 Processing {persona_name}...")
            
            try:
                agent_id = self.mapper.get_agent_id(slack_id)
                if not agent_id:
                    print(f"   ❌ Agent not found for {persona_name}")
                    continue
                
                # Get summary from agent
                summary = self.get_agent_summary(agent_id, persona_name)
                
                # Update summary block
                if summary:
                    self.update_summary_block(agent_id, persona_name, summary)
                
            except Exception as e:
                print(f"   ❌ Error processing {persona_name}: {e}")
        
        return self.summaries
    
    def get_conflict_analysis(self) -> Dict[str, Any]:
        """
        Have planner agent analyze summaries and identify conflicts.
        """
        print(f"\n{'='*70}")
        print(f"⚠️  STEP 2: Analyzing Conflicts")
        print(f"{'='*70}")
        
        planner_id = self.get_planner_agent_id()
        if not planner_id:
            print("❌ Planner agent not found")
            return {
                "success": False,
                "conflicts": [],
                "recommendations": []
            }
        
        try:
            # Build summaries context
            summaries_text = "\n\n".join([
                f"{name}:\n{summary}" 
                for name, summary in self.summaries.items()
            ])
            
            prompt = f"""Here are the preferences from each team member:

{summaries_text}

Please identify:
1. Any potential CONFLICTS (incompatible preferences)
2. Activities that could satisfy multiple people
3. Schedule/timing issues
4. Budget considerations

For each conflict, suggest a COMPROMISE or SOLUTION.

Format your response as:
CONFLICTS:
- Conflict 1: [description] → Solution: [proposed solution]
- Conflict 2: [description] → Solution: [proposed solution]

COMPATIBLE_ACTIVITIES:
- Activity 1: Good for [who and why]
- Activity 2: Good for [who and why]

RECOMMENDATIONS:
- Overall itinerary structure
- Best compromise approach"""
            
            response = self.client.agents.messages.create(
                agent_id=planner_id,
                messages=[
                    MessageCreate(
                        role="user",
                        content=[TextContent(text=prompt)]
                    )
                ]
            )
            
            # Extract response
            analysis = None
            for msg in response.messages:
                if msg.message_type == "assistant_message":
                    analysis = msg.content
                    break
            
            if analysis:
                print(f"✅ Conflict analysis complete")
                return {
                    "success": True,
                    "analysis": analysis
                }
            else:
                return {
                    "success": False,
                    "error": "No analysis generated"
                }
        
        except Exception as e:
            print(f"❌ Error analyzing conflicts: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def generate_final_itinerary(self) -> Dict[str, Any]:
        """
        Have planner generate the final trip itinerary.
        """
        print(f"\n{'='*70}")
        print(f"✈️  STEP 3: Generating Final Itinerary")
        print(f"{'='*70}")
        
        planner_id = self.get_planner_agent_id()
        if not planner_id:
            print("❌ Planner agent not found")
            return {"success": False, "itinerary": ""}
        
        try:
            # Get all summary blocks for context
            summaries_text = "\n\n".join([
                f"{name}:\n{summary}" 
                for name, summary in self.summaries.items()
            ])
            
            prompt = f"""Based on the team members' preferences and constraints:

{summaries_text}

Create a BALANCED 7-10 day trip itinerary that:
1. Includes activities for EVERYONE
2. Compromises on conflicting preferences
3. Respects budget and schedule constraints
4. Includes at least one activity each person is excited about

Format as:

DAY-BY-DAY ITINERARY:
- Day 1: [Location/Activity] (good for: [who])
- Day 2: [Location/Activity] (good for: [who])
...

HIGHLIGHTS:
- Why this works for everyone
- Key compromise decisions
- Flexible alternatives if needed"""
            
            response = self.client.agents.messages.create(
                agent_id=planner_id,
                messages=[
                    MessageCreate(
                        role="user",
                        content=[TextContent(text=prompt)]
                    )
                ]
            )
            
            # Extract response
            itinerary = None
            for msg in response.messages:
                if msg.message_type == "assistant_message":
                    itinerary = msg.content
                    break
            
            if itinerary:
                print(f"✅ Itinerary generated")
                return {
                    "success": True,
                    "itinerary": itinerary
                }
            else:
                return {
                    "success": False,
                    "error": "No itinerary generated"
                }
        
        except Exception as e:
            print(f"❌ Error generating itinerary: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def handle_bot_trigger(self) -> Dict[str, Any]:
        """
        Main handler for @bot mentions - orchestrate the full workflow.
        """
        print(f"\n\n{'='*70}")
        print(f"🤖 WORKFLOW 2: Bot Trigger Handler")
        print(f"{'='*70}")
        
        try:
            # Step 1: Collect summaries from all agents
            self.summarize_all_agents()
            
            # Step 2: Analyze conflicts
            conflict_result = self.get_conflict_analysis()
            
            # Step 3: Generate final itinerary
            itinerary_result = self.generate_final_itinerary()
            
            # Combine results
            if itinerary_result["success"]:
                final_plan = f"""
🎉 TRIP PLAN GENERATED!

{conflict_result.get('analysis', '')}

{itinerary_result.get('itinerary', '')}
"""
                
                return {
                    "success": True,
                    "plan": final_plan,
                    "planner_agent_id": self.get_planner_agent_id(),
                    "shared_conversations_updated": True
                }
            else:
                return {
                    "success": False,
                    "error": itinerary_result.get("error", "Failed to generate itinerary")
                }
        
        except Exception as e:
            print(f"❌ Fatal error in bot trigger: {e}")
            return {
                "success": False,
                "error": str(e)
            }


if __name__ == "__main__":
    # Test the handler
    handler = BotTriggerHandler()
    result = handler.handle_bot_trigger()
    print(f"\n\n📊 Final Result:\n{result}")
