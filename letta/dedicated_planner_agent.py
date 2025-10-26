#!/usr/bin/env python3
"""Complete DedicatedPlannerAgent with all features"""

from letta_client import Letta, MessageCreate, TextContent
from persona_mapper import PersonaMapper
from composio_mcp_client import MCPClient
import os, json, re, sys
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, Any, Optional, List

load_dotenv()

class DedicatedPlannerAgent:
    """Unified agent for group trip planning with MCP integration"""
    
    def __init__(self):
        api_key = os.getenv("LETTA_API_KEY")
        PROJECT = os.getenv("PROJECT")
        
        if not api_key or not PROJECT:
            raise ValueError("Missing LETTA_API_KEY or PROJECT")
        
        self.client = Letta(token=api_key, project=PROJECT)
        self.planner_agent_id = None
        self.mapper = PersonaMapper()
        self.summaries = {}
        
        tool_router_path = os.getenv("TOOL_ROUTER_PATH", "/Users/omkarpodey/travis_ai/tool-router/main.py")
        self.mcp_client = MCPClient(tool_router_path)
        self.mcp_client.start()
        print("✅ MCP client initialized")
    
    def get_agent_summary(self, agent_id: str, persona_name: str) -> str:
        """Get summarized perspective from an agent"""
        try:
            prompt = """Read the shared_conversations block and provide a CONCISE summary of YOUR preferences for the trip:
1. What activities/experiences interest you most?
2. Any schedule/budget constraints?
3. Key preferences or requirements?
4. Any red flags or deal-breakers?
Keep it to 3-4 bullet points."""
            
            response = self.client.agents.messages.create(
                agent_id=agent_id,
                messages=[MessageCreate(role="user", content=[TextContent(text=prompt)])]
            )
            
            for msg in response.messages:
                if msg.message_type == "assistant_message":
                    self.summaries[persona_name] = msg.content
                    return msg.content
            return ""
        except Exception as e:
            print(f"Error getting summary: {e}")
            return ""
    
    def summarize_all_agents(self) -> Dict[str, str]:
        """Get summaries from all 4 agents"""
        personas = [("Jathin", "U09NQ133BFW"), ("Omkar", "U09NJC2TVQW"), 
                   ("Siva", "U09NJH850VC"), ("Tanmay", "U09NE2FNMT5")]
        
        for name, slack_id in personas:
            agent_id = self.mapper.get_agent_id(slack_id)
            if agent_id:
                self.get_agent_summary(agent_id, name)
        
        return self.summaries
    
    def get_conflict_analysis(self) -> str:
        """Analyze conflicts between preferences"""
        planner_id = self.get_planner_agent_id()
        if not planner_id:
            return ""
        
        try:
            summaries_text = "\n\n".join([f"{name}:\n{summary}" for name, summary in self.summaries.items()])
            prompt = f"""Analyze preferences and identify:
1. CONFLICTS (incompatible preferences)
2. AGREEMENT areas
3. COMPROMISE recommendations

Preferences:
{summaries_text}"""
            
            response = self.client.agents.messages.create(
                agent_id=planner_id,
                messages=[MessageCreate(role="user", content=[TextContent(text=prompt)])]
            )
            
            for msg in response.messages:
                if msg.message_type == "assistant_message":
                    return msg.content
            return ""
        except Exception as e:
            return ""
    
    def generate_final_itinerary(self) -> str:
        """Generate beautiful emoji-rich itinerary"""
        planner_id = self.get_planner_agent_id()
        if not planner_id:
            return ""
        
        try:
            summaries_text = "\n\n".join([f"{name}:\n{summary}" for name, summary in self.summaries.items()])
            prompt = f"""Create BEAUTIFULLY FORMATTED 7-10 day trip with emojis!

FORMATTING:
- Use relevant emojis (🛫✈️🏔️🏖️🍽️🌅🎨 etc)
- Bold headers with ##
- Clear DAY-BY-DAY sections
- Bullet points with emojis
- Visually appealing

Preferences:
{summaries_text}

Generate: ## 🗺️ OVERVIEW, ## 🗓️ DAILY ITINERARY (Day 1-7), ## 💰 BUDGET, ## 🎯 HIGHLIGHTS"""
            
            response = self.client.agents.messages.create(
                agent_id=planner_id,
                messages=[MessageCreate(role="user", content=[TextContent(text=prompt)])]
            )
            
            for msg in response.messages:
                if msg.message_type == "assistant_message":
                    return msg.content
            return ""
        except Exception as e:
            return ""
    
    def get_planner_agent_id(self) -> str:
        """Get or create planner agent"""
        if self.planner_agent_id:
            return self.planner_agent_id
        
        try:
            agents = self.client.agents.list()
            for agent in agents:
                if "planner" in agent.name.lower():
                    self.planner_agent_id = agent.id
                    return agent.id
        except:
            pass
        
        return None
    
    def create_planner_agent(self) -> str:
        """Create planner agent if needed"""
        existing = self.get_planner_agent_id()
        if existing:
            return existing
        
        try:
            agent = self.client.agents.create(name="planner_agent", tags=["planner"], model="openai/gpt-4o-mini")
            self.planner_agent_id = agent.id
            print(f"✅ Created planner agent")
            return agent.id
        except:
            return None
    
    def execute_mcp_calls_from_response(self, response_text: str, notion_page_id: str, slack_channel: str) -> List[Dict]:
        """Execute MCP calls from response markers"""
        execution_results = []
        
        # Split itinerary into chunks
        lines = response_text.split('\n')
        chunks = []
        current_chunk = []
        
        for line in lines:
            current_chunk.append(line)
            chunk_text = '\n'.join(current_chunk)
            if len(chunk_text) > 500 and current_chunk:
                chunks.append('\n'.join(current_chunk[:-1]))
                current_chunk = [line]
        
        if current_chunk:
            chunks.append('\n'.join(current_chunk))
        
        print(f"\n📊 Split into {len(chunks)} chunks")
        
        # Append each chunk to Notion
        for chunk in chunks:
            if not chunk.strip():
                continue
            
            try:
                search_result = self.mcp_client.call_tool("COMPOSIO_SEARCH_TOOLS", {"query": "append notion"})
                tools = search_result.get("tools_found", [])
                tool_name = next((t.get("name") for t in tools if "APPEND" in t.get("name", "").upper()), None)
                
                if not tool_name:
                    tool_name = tools[0].get("name") if tools else None
                
                if tool_name:
                    result = self.mcp_client.call_tool("COMPOSIO_MULTI_EXECUTE_TOOL", {
                        "tools": [{
                            "name": tool_name,
                            "input": {
                                "block_id": notion_page_id,
                                "children": [{
                                    "object": "block",
                                    "type": "paragraph",
                                    "paragraph": {
                                        "rich_text": [{
                                            "text": {"content": chunk.strip()}
                                        }]
                                    }
                                }]
                            }
                        }]
                    })
                    
                    is_success = result.get('results', [{}])[0].get('output', {}).get('successful', False)
                    execution_results.append({
                        "action": "append_notion",
                        "status": "success" if is_success else "error",
                        "result": result
                    })
                    print(f"{'✅' if is_success else '❌'} Appended {len(chunk)} chars")
            except Exception as e:
                print(f"❌ Failed: {e}")
                execution_results.append({"action": "append_notion", "status": "error", "error": str(e)})
        
        # Send Slack message
        try:
            search_result = self.mcp_client.call_tool("COMPOSIO_SEARCH_TOOLS", {"query": "send slack"})
            tools = search_result.get("tools_found", [])
            tool_name = next((t.get("name") for t in tools if "POST" in t.get("name", "").upper()), None) or (tools[0].get("name") if tools else None)
            
            if tool_name:
                message = f"🎉 Trip itinerary ready!\n📄 View in Notion: https://www.notion.so/{notion_page_id}"
                result = self.mcp_client.call_tool("COMPOSIO_MULTI_EXECUTE_TOOL", {
                    "tools": [{
                        "name": tool_name,
                        "input": {"channel": slack_channel, "text": message}
                    }]
                })
                
                is_success = result.get('results', [{}])[0].get('output', {}).get('successful', False)
                execution_results.append({"action": "send_slack", "status": "success" if is_success else "error"})
                print(f"{'✅' if is_success else '❌'} Slack message sent")
        except Exception as e:
            print(f"❌ Slack failed: {e}")
            execution_results.append({"action": "send_slack", "status": "error", "error": str(e)})
        
        return execution_results
    
    def plan_group_trip(self, trip_context: Dict[str, Any]) -> Dict[str, Any]:
        """Main planning pipeline"""
        try:
            print("\n" + "="*70)
            print("🎯 GROUP TRIP PLANNING WITH MCP")
            print("="*70)
            
            self.summarize_all_agents()
            conflict = self.get_conflict_analysis()
            itinerary = self.generate_final_itinerary()
            
            if not itinerary:
                return {"success": False, "error": "Failed to generate itinerary"}
            
            notion_page_id = trip_context.get("notion_page_id", "2976afec10f180d8b6dbc60359bddbf0")
            slack_channel = trip_context.get("slack_channel", "#new-channel")
            
            execution_results = self.execute_mcp_calls_from_response(itinerary, notion_page_id, slack_channel)
            
            return {
                "success": True,
                "itinerary": itinerary,
                "execution_results": execution_results,
                "notion_page_id": notion_page_id
            }
        except Exception as e:
            print(f"❌ Error: {e}")
            return {"success": False, "error": str(e)}
    
    def cleanup(self):
        """Clean shutdown"""
        if self.mcp_client:
            self.mcp_client.close()

if __name__ == "__main__":
    pass
