#!/usr/bin/env python3
"""
Create 4 persona identities with Letta using proper Identity system.

NEW ARCHITECTURE (WITH CHAT AGENT):
- 4 Persona Agents (jathin, omkar, siva, tanmay):
  - UNIQUE blocks: basic_info, persona, summary, conflicts_resolve
  - SHARED blocks: shared_conversations
  
- CHAT AGENT (5th agent):
  - Reads user messages from Workflow 1
  - Appends to shared_chats block using memory_insert tool
  - Formats: "persona_name: message_text"
  - Only writes to shared_chats (via memory_insert)
  
- PLANNER AGENT (6th agent):
  - Reads all 4 agents' blocks (basic_info, persona, summary, conflicts_resolve)
  - Reads shared_chats block (all user messages)
  - Reads shared_conversations block
  - Generates comprehensive balanced itinerary

SHARED BLOCKS (accessible by all):
  - shared_chats: All user messages (written by Chat Agent)
  - shared_conversations: Agent discussions and planning

Reference: 
- https://docs.letta.com/guides/agents/multi-user
- https://docs.letta.com/guides/agents/memory-blocks
- https://docs.letta.com/guides/agents/base-tools
"""

from letta_client import Letta
import os
from dotenv import load_dotenv
import json

load_dotenv()


class PersonaWithSharedMemory:
    def __init__(self):
        """Initialize the Letta client with API key and project ID."""
        api_key = os.getenv("LETTA_API_KEY")
        project = os.getenv("PROJECT")
        
        if not api_key:
            raise ValueError("❌ LETTA_API_KEY environment variable not set!")
        if not project:
            raise ValueError("❌ PROJECT environment variable not set!")
        
        # Initialize Letta client with both token and project
        self.client = Letta(token=api_key, project=project)
        self.shared_conversations_block = None
        self.shared_chats_block = None  # NEW: Shared chats block for Chat Agent
        self.identities = {}  # Store created identities
        self.agents = {}  # Store created agents
        self.chat_agent_id = None  # NEW: Store Chat Agent ID
        self.planner_agent_id = None # NEW: Store Planner Agent ID
        
        # Define the 4 personas with their configurations
        self.persona_configs = {
            "jathin": {
                "identifier_key": "jathin_user",
                "name": "Jathin",
                "identity_type": "user",
                "slack_id": "U09NQ133BFW",
                "basic_info": "Name: Jathin. Status: Adventure Junkie. Occupation: Extreme Sports Enthusiast. Slack ID: U09NQ133BFW.",
                "persona": "I am an adrenaline seeker and extreme sports enthusiast. I measure trips by the adventure factor. I do bungee jumping, skydiving, mountaineering, white-water rafting, canyoning, and ice climbing.",
            },
            "omkar": {
                "identifier_key": "omkar_user",
                "name": "Omkar",
                "identity_type": "user",
                "slack_id": "U09NJC2TVQW",
                "basic_info": "Name: Omkar. Status: Travel Enthusiast. Occupation: Adventure Seeker. Slack ID: U09NJC2TVQW.",
                "persona": "I am an adventurous person who loves exploring new destinations. I am very interested in adventure sports! I love trekking, hiking, rock climbing, and paragliding.",
            },
            "siva": {
                "identifier_key": "siva_user",
                "name": "Siva",
                "identity_type": "user",
                "slack_id": "U09NJH850VC",
                "basic_info": "Name: Siva. Status: Food Lover. Occupation: Culinary Explorer. Slack ID: U09NJH850VC.",
                "persona": "I am a passionate food enthusiast who believes that every destination has a unique culinary story to tell. I seek out Michelin-starred restaurants and hidden local gems.",
            },
            "tanmay": {
                "identifier_key": "tanmay_user",
                "name": "Tanmay",
                "identity_type": "user",
                "slack_id": "U09NE2FNMT5",
                "basic_info": "Name: Tanmay. Status: Beach Bum. Occupation: Digital Nomad. Slack ID: U09NE2FNMT5.",
                "persona": "I am a laid-back digital nomad who believes in work-life balance. I love beaches, sunsets, and relaxation with occasional adventure.",
            }
        }

    def create_shared_conversations_block(self):
        """Create ONLY the shared_conversations block accessible to all agents."""
        print("\n" + "=" * 70)
        print("📌 Creating SHARED Conversations Block")
        print("=" * 70)
        
        try:
            # Create the shared conversations block
            self.shared_conversations_block = self.client.blocks.create(
                label="shared_conversations",
                description="Shared conversation history - messages appended via memory_insert tool from all agents",
                value="SHARED CONVERSATION HISTORY\n\n"
                      "This block stores the conversation flow from all team members.\n"
                      "Messages are appended here as agents process them using memory_insert tool.\n"
                      "────────────────────────────────────────────\n",
                limit=15000
            )
            
            print(f"✅ Shared conversations block created!")
            print(f"   Label: shared_conversations")
            print(f"   Block ID: {self.shared_conversations_block.id}")
            print(f"   Limit: 15000 characters")
            
        except Exception as e:
            print(f"❌ Error creating shared conversations block: {e}")
            raise
        
    def create_shared_chats_block(self):
        """Create the shared_chats block where Chat Agent appends all user messages."""
        print("\n" + "=" * 70)
        print("📌 Creating SHARED Chats Block (for Chat Agent)")
        print("=" * 70)
        
        try:
            # Create the shared chats block
            self.shared_chats_block = self.client.blocks.create(
                label="shared_chats",
                description="Shared chats block - all user messages appended by Chat Agent using memory_insert tool",
                value="SHARED CHAT HISTORY\n\n"
                      "This block stores all user messages from the Slack channel.\n"
                      "Messages are appended here by the Chat Agent using memory_insert tool.\n"
                      "Format: persona_name: message_text\n"
                      "────────────────────────────────────────────\n",
                limit=20000  # Larger limit since all messages go here
            )
            
            print(f"✅ Shared chats block created!")
            print(f"   Label: shared_chats")
            print(f"   Block ID: {self.shared_chats_block.id}")
            print(f"   Limit: 20000 characters")
            
        except Exception as e:
            print(f"❌ Error creating shared chats block: {e}")
            raise

    def create_identities_and_agents(self):
        """Create 4 identities with their own agents and unique memory blocks."""
        print("\n" + "=" * 70)
        print("🎭 Creating 4 Identities with Agents")
        print("=" * 70)
        
        for persona_key, persona_config in self.persona_configs.items():
            try:
                print(f"\n📝 Processing: {persona_key.upper()}")
                print("-" * 70)
                
                # ==========================================
                # STEP 1: Create Identity
                # ==========================================
                print(f"🆔 Creating Identity for {persona_config['name']}...")
                
                identity = self.client.identities.create(
                    identifier_key=persona_config["identifier_key"],
                    name=persona_config["name"],
                    identity_type=persona_config["identity_type"]
                )
                
                self.identities[persona_key] = identity
                print(f"   ✅ Identity ID: {identity.id}")
                print(f"   ✅ Identifier Key: {identity.identifier_key}")
                
                # ==========================================
                # STEP 2: Create Unique Memory Blocks for this agent
                # ==========================================
                print(f"📚 Creating unique memory blocks for {persona_config['name']}'s agent...")
                
                unique_blocks = [
                    {
                        "label": "basic_info",
                        "description": "Basic information about the user",
                        "value": persona_config["basic_info"],
                        "limit": 2000
                    },
                    {
                        "label": "persona",
                        "description": "The user's persona and personality traits",
                        "value": persona_config["persona"],
                        "limit": 3000
                    },
                    {
                        "label": "summary",
                        "description": "Summarized perspective of this user based on their chats, persona, and preferences",
                        "value": f"SUMMARY PENDING\n\nThis block will be populated when @bot is mentioned.\n{persona_config['name']}'s perspective will be summarized based on their persona, preferences, and stated opinions.",
                        "limit": 4000
                    }
                ]
                
                # ==========================================
                # STEP 3: Create Agent with unique blocks + shared block attachment
                # ==========================================
                print(f"🤖 Creating Agent for {persona_config['name']}...")
                
                agent_state = self.client.agents.create(
                    name=persona_config['name'].lower(),  # Agent name is the identity name
                    memory_blocks=unique_blocks,
                    model="openai/gpt-4o-mini",
                    embedding="openai/text-embedding-3-small",
                    identity_ids=[identity.id],
                    tools=["memory_insert"]  # Enable memory_insert base tool for shared memory updates
                )
                
                self.agents[persona_key] = agent_state
                print(f"   ✅ Agent ID: {agent_state.id}")
                print(f"   ✅ Unique Memory Blocks: {len(unique_blocks)}")
                
                # ==========================================
                # STEP 4: Attach shared memory block to this agent
                # ==========================================
                print(f"🔗 Attaching SHARED memory blocks to {persona_config['name']}'s agent...")
                
                try:
                    self.client.agents.blocks.attach(
                        agent_state.id,
                        self.shared_conversations_block.id
                    )
                    print(f"   ✅ Shared block attached: shared_conversations")
                except Exception as e:
                    print(f"   ⚠️  Could not attach shared_conversations block: {e}")
                
                # Also attach shared_chats block so agent can read user messages
                try:
                    self.client.agents.blocks.attach(
                        agent_state.id,
                        self.shared_chats_block.id
                    )
                    print(f"   ✅ Shared block attached: shared_chats")
                except Exception as e:
                    print(f"   ⚠️  Could not attach shared_chats block: {e}")
                
                # ==========================================
                # SUMMARY for this persona
                # ==========================================
                print(f"\n✅ {persona_config['name'].upper()} Setup Complete!")
                print(f"   Identity ID: {identity.id}")
                print(f"   Agent ID: {agent_state.id}")
                print(f"   Unique Blocks: basic_info, persona, summary")
                print(f"   Shared Blocks: shared_conversations, shared_chats")
                
            except Exception as e:
                print(f"❌ Error processing {persona_key}: {e}")
                raise
        
        print("\n" + "=" * 70)
        print("✅ All 4 Identities and Agents created successfully!")
        print("=" * 70)

    def create_chat_agent(self):
        """Create the Chat Agent that handles all user messages."""
        print("\n" + "=" * 70)
        print("🤖 Creating CHAT AGENT (5th agent)")
        print("=" * 70)
        
        try:
            print(f"\n📝 Creating Chat Agent...")
            
            # Chat Agent has no unique blocks, only reads shared blocks
            chat_agent = self.client.agents.create(
                name="chat_agent",  # Special agent for handling messages
                model="openai/gpt-4o-mini",
                embedding="openai/text-embedding-3-small",
                tools=["memory_insert"]  # Enable memory_insert to append to shared_chats
            )
            
            self.chat_agent_id = chat_agent.id
            print(f"   ✅ Chat Agent ID: {self.chat_agent_id}")
            print(f"   ✅ Role: Appends all user messages to shared_chats block")
            
            # Attach shared_chats block
            print(f"\n🔗 Attaching shared_chats block to Chat Agent...")
            try:
                self.client.agents.blocks.attach(
                    self.chat_agent_id,
                    self.shared_chats_block.id
                )
                print(f"   ✅ Attached: shared_chats")
            except Exception as e:
                print(f"   ⚠️  Could not attach shared_chats: {e}")
            
            # Attach shared_conversations block
            print(f"\n🔗 Attaching shared_conversations block to Chat Agent...")
            try:
                self.client.agents.blocks.attach(
                    self.chat_agent_id,
                    self.shared_conversations_block.id
                )
                print(f"   ✅ Attached: shared_conversations")
            except Exception as e:
                print(f"   ⚠️  Could not attach shared_conversations: {e}")
            
            print(f"\n✅ Chat Agent Setup Complete!")
            print(f"   Agent ID: {self.chat_agent_id}")
            print(f"   Purpose: Append user messages to shared_chats block")
            print(f"   Shared Blocks: shared_chats, shared_conversations")
            
            # Persist IDs after chat agent creation
            self._write_ids_file()
            
        except Exception as e:
            print(f"❌ Error creating Chat Agent: {e}")
            raise
    
    def _write_ids_file(self):
        """Persist Chat/Planner/Persona agent IDs for other components to read."""
        try:
            ids = {
                "chat_agent_id": self.chat_agent_id,
                "planner_agent_id": getattr(self, "planner_agent_id", None),
                "persona_agents": {k: (v.id if v else None) for k, v in self.agents.items()}
            }
            ids_path = os.path.join(os.path.dirname(__file__), "agent_ids.json")
            with open(ids_path, "w") as f:
                json.dump(ids, f, indent=2)
            print(f"📝 Agent IDs written to {ids_path}")
        except Exception as e:
            print(f"⚠️  Could not write agent_ids.json: {e}")

    def create_planner_agent(self):
        """Create the Planner Agent that generates the final itinerary."""
        print("\n" + "=" * 70)
        print("🎯 Creating PLANNER AGENT (6th agent)")
        print("=" * 70)
        
        try:
            print(f"\n📝 Creating Planner Agent...")
            
            # Planner Agent reads all summaries and generates final plan
            planner_agent = self.client.agents.create(
                name="planner_agent",  # Special agent for planning
                model="openai/gpt-4o-mini",
                embedding="openai/text-embedding-3-small",
                tools=["memory_insert"]  # Enable memory_insert to update shared_conversations
            )
            
            self.planner_agent_id = planner_agent.id
            print(f"   ✅ Planner Agent ID: {self.planner_agent_id}")
            print(f"   ✅ Role: Reads all summaries, identifies conflicts, generates itinerary")
            
            # NOTE: We DON'T attach persona agent blocks here because:
            # - Each persona agent already has their blocks
            # - Planner will read them through bot_trigger_handler logic
            # - Letta doesn't allow duplicate block attachments
            
            # Attach ONLY the shared blocks to Planner
            print(f"\n🔗 Attaching SHARED blocks to Planner Agent...")
            
            # Attach shared_chats block (has all user messages)
            print(f"\n   Attaching shared_chats block...")
            try:
                self.client.agents.blocks.attach(
                    self.planner_agent_id,
                    self.shared_chats_block.id
                )
                print(f"   ✅ Attached: shared_chats (all user messages)")
            except Exception as e:
                print(f"   ⚠️  Could not attach shared_chats: {e}")
            
            # Attach shared_conversations block (where planner writes final plan)
            print(f"\n   Attaching shared_conversations block...")
            try:
                self.client.agents.blocks.attach(
                    self.planner_agent_id,
                    self.shared_conversations_block.id
                )
                print(f"   ✅ Attached: shared_conversations (final itinerary)")
            except Exception as e:
                print(f"   ⚠️  Could not attach shared_conversations: {e}")
            
            print(f"\n✅ Planner Agent Setup Complete!")
            print(f"   Agent ID: {self.planner_agent_id}")
            print(f"   Purpose: Read summaries from persona agents + shared_chats, generate final itinerary")
            print(f"   Note: Planner reads persona summaries via bot_trigger_handler routing")
            print(f"   Attached Blocks: shared_chats, shared_conversations")
            
            # Persist IDs after planner creation
            self._write_ids_file()
            
        except Exception as e:
            print(f"❌ Error creating Planner Agent: {e}")
            raise
    
    def print_setup_summary(self):
        """Print a comprehensive summary of the setup."""
        print("\n\n" + "=" * 70)
        print("📊 COMPLETE SETUP SUMMARY")
        print("=" * 70)
        
        print("\n👥 IDENTITIES & AGENTS CREATED:")
        print("-" * 70)
        
        for persona_key, persona_config in self.persona_configs.items():
            identity = self.identities.get(persona_key)
            agent = self.agents.get(persona_key)
            
            print(f"\n{persona_config['name'].upper()}")
            print(f"├─ Identity:")
            print(f"│  ├─ ID: {identity.id if identity else 'N/A'}")
            print(f"│  └─ Identifier Key: {identity.identifier_key if identity else 'N/A'}")
            print(f"├─ Agent:")
            print(f"│  ├─ ID: {agent.id if agent else 'N/A'}")
            print(f"│  ├─ Model: openai/gpt-4o-mini")
            print(f"│  └─ Embedding: openai/text-embedding-3-small")
            print(f"└─ Memory Configuration:")
            print(f"   ├─ UNIQUE Blocks:")
            print(f"   │  ├─ basic_info (2000 chars)")
            print(f"   │  ├─ persona (3000 chars)")
            print(f"   │  └─ summary (4000 chars)")
            print(f"   └─ SHARED Blocks:")
            print(f"      ├─ shared_conversations (15000 chars)")
            print(f"      └─ shared_chats (20000 chars)")
        
        print("\n" + "-" * 70)
        print("\n🔗 SHARED MEMORY BLOCK:")
        print(f"   Label: shared_conversations")
        print(f"   Block ID: {self.shared_conversations_block.id if self.shared_conversations_block else 'N/A'}")
        print(f"   Accessible By: ALL 4 AGENTS (Jathin, Omkar, Siva, Tanmay)")
        
        print("\n" + "-" * 70)
        print("\n📱 CHAT AGENT (5th Agent):")
        print(f"   Agent ID: {self.chat_agent_id if self.chat_agent_id else 'N/A'}")
        print(f"   Purpose: Appends user messages to shared_chats block")
        print(f"   Shared Blocks:")
        print(f"      ├─ shared_chats (20000 chars) - ALL USER MESSAGES")
        print(f"      └─ shared_conversations (15000 chars) - DISCUSSIONS")
        
        print("\n" + "-" * 70)
        print("\n🎯 PLANNER AGENT (6th Agent):")
        print(f"   Agent ID: {self.planner_agent_id if self.planner_agent_id else 'N/A'}")
        print(f"   Purpose: Reads all summaries + shared_chats, generates final itinerary")
        print(f"   Attached Blocks: shared_chats, shared_conversations")
        
        print("\n" + "-" * 70)
        print("\n🚀 NEXT STEPS - Add to .env file:")
        print("="*70)
        print(f"\n# Copy these to your .env file:\n")
        print(f"CHAT_AGENT_ID={self.chat_agent_id if self.chat_agent_id else 'agent-xxxxx'}")
        print(f"PLANNER_AGENT_ID={self.planner_agent_id if self.planner_agent_id else 'agent-yyyyy'}")
        print(f"\n# Or export as environment variables:")
        print(f"export CHAT_AGENT_ID={self.chat_agent_id if self.chat_agent_id else 'agent-xxxxx'}")
        print(f"export PLANNER_AGENT_ID={self.planner_agent_id if self.planner_agent_id else 'agent-yyyyy'}")
        
        print("\n" + "="*70)
        print("✅ SETUP COMPLETE! You can now run:")
        print("   uv run python simple_api.py --ngrok")
        print("="*70)
        
        print("\n" + "-" * 70)
        print("\n📱 HOW IT WORKS:")
        print("""
   1. Slack message arrives → matched to a Slack User ID
   2. Slack User ID → matched to Identity (e.g., U09NQ133BFW → jathin_user)
   3. Workflow 1 (No @bot):
      - Chat Agent appends message to shared_chats block
   4. Workflow 2 (@bot mentioned):
      - Each persona agent summarizes their preferences
      - Planner reads all summaries + shared_chats
      - Planner generates final itinerary in shared_conversations
   5. All agents can see updates to shared_conversations instantly
   6. Each agent maintains its own context via unique blocks
        """)
        
        print("\n" + "=" * 70)


def main():
    """Main function to set up personas with identities and shared memory."""
    
    if not os.getenv("LETTA_API_KEY"):
        print("❌ Error: LETTA_API_KEY environment variable not set!")
        return
    
    if not os.getenv("PROJECT"):
        print("❌ Error: PROJECT environment variable not set!")
        return
    
    manager = PersonaWithSharedMemory()
    
    # Step 1: Create the shared memory block
    manager.create_shared_conversations_block()
    manager.create_shared_chats_block() # Added this line
    
    # Step 2: Create 4 identities with their agents
    manager.create_identities_and_agents()
    
    # Step 3: Create Chat Agent
    manager.create_chat_agent()

    # Step 4: Create Planner Agent
    manager.create_planner_agent()
    
    # Step 5: Print comprehensive summary
    manager.print_setup_summary()


if __name__ == "__main__":
    main()
