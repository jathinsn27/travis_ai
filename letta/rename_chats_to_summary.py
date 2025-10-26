#!/usr/bin/env python3
"""
Rename 'chats' block to 'summary' and delete 'chats' block for each agent.

This script:
1. Gets all 4 agents (Jathin, Omkar, Siva, Tanmay)
2. For each agent:
   - Read the 'chats' block value
   - Modify 'summary' block to contain the chats content
   - Delete 'chats' block

Note: This is a ONE-TIME operation. Run only once.
"""

from letta_client import Letta
import os
from dotenv import load_dotenv

load_dotenv()

class RenameChatsToSummary:
    def __init__(self):
        """Initialize Letta client."""
        api_key = os.getenv("LETTA_API_KEY")
        project = os.getenv("PROJECT")
        
        if not api_key:
            raise ValueError("❌ LETTA_API_KEY environment variable not set!")
        if not project:
            raise ValueError("❌ PROJECT environment variable not set!")
        
        self.client = Letta(token=api_key, project=project)
        
        # Agent IDs for each persona (get these from running create_personas_with_shared_memory.py)
        self.agents = {
            "jathin": None,  # Will be filled via identity lookup
            "omkar": None,
            "siva": None,
            "tanmay": None
        }
    
    def get_agent_ids_from_identities(self):
        """Retrieve agent IDs by looking up identities."""
        print("\n" + "=" * 70)
        print("🔍 Looking up agent IDs from identities...")
        print("=" * 70)
        
        identity_keys = {
            "jathin": "jathin_user",
            "omkar": "omkar_user",
            "siva": "siva_user",
            "tanmay": "tanmay_user"
        }
        
        try:
            for persona_name, identifier_key in identity_keys.items():
                # Get identity by identifier key
                identities = self.client.identities.list()
                for identity in identities:
                    if identity.identifier_key == identifier_key:
                        # Now get agents for this identity
                        agents_list = self.client.agents.list()
                        for agent in agents_list:
                            if agent.identity_ids and identity.id in agent.identity_ids:
                                self.agents[persona_name] = agent.id
                                print(f"✅ {persona_name}: {agent.id}")
                                break
                        break
        except Exception as e:
            print(f"❌ Error retrieving agent IDs: {e}")
            raise
    
    def process_agent(self, agent_name: str, agent_id: str):
        """Process a single agent: copy chats→summary, delete chats."""
        print(f"\n{'='*70}")
        print(f"📝 Processing {agent_name.upper()}")
        print(f"{'='*70}")
        
        try:
            # Get all blocks for this agent
            print(f"🔍 Reading blocks...")
            blocks = self.client.agents.blocks.list(agent_id=agent_id)
            blocks_list = blocks.data if hasattr(blocks, 'data') else blocks
            
            chats_block = None
            summary_block = None
            
            for block in blocks_list:
                if block.label == "chats":
                    chats_block = block
                    print(f"   ✅ Found 'chats' block: {block.id}")
                elif block.label == "summary":
                    summary_block = block
                    print(f"   ✅ Found 'summary' block: {block.id}")
            
            if not chats_block:
                print(f"⚠️  No 'chats' block found for {agent_name}")
                return False
            
            if not summary_block:
                print(f"⚠️  No 'summary' block found for {agent_name}")
                return False
            
            # Step 1: Update 'summary' block with content from 'chats'
            print(f"\n📝 Updating 'summary' block...")
            self.client.agents.blocks.modify(
                block_id=summary_block.id,
                value=chats_block.value
            )
            print(f"   ✅ 'summary' block updated with content from 'chats'")
            
            # Step 2: Delete 'chats' block
            print(f"\n🗑️  Deleting 'chats' block...")
            self.client.agents.blocks.delete(block_id=chats_block.id)
            print(f"   ✅ 'chats' block deleted")
            
            print(f"\n✅ {agent_name.upper()} processing complete!")
            return True
            
        except Exception as e:
            print(f"❌ Error processing {agent_name}: {e}")
            return False
    
    def run(self):
        """Run the complete rename operation."""
        print("\n\n" + "=" * 70)
        print("⚠️  IMPORTANT: This script renames 'chats' → 'summary' (ONE-TIME only)")
        print("=" * 70)
        
        # Step 1: Get agent IDs from identities
        self.get_agent_ids_from_identities()
        
        # Step 2: Process each agent
        results = {}
        for agent_name, agent_id in self.agents.items():
            if agent_id:
                results[agent_name] = self.process_agent(agent_name, agent_id)
            else:
                print(f"⚠️  Skipping {agent_name} - agent ID not found")
                results[agent_name] = False
        
        # Step 3: Print summary
        print("\n\n" + "=" * 70)
        print("📊 OPERATION SUMMARY")
        print("=" * 70)
        for agent_name, success in results.items():
            status = "✅ SUCCESS" if success else "❌ FAILED"
            print(f"{agent_name.upper()}: {status}")
        
        all_success = all(results.values())
        if all_success:
            print("\n✨ All agents processed successfully!")
            print("   'chats' blocks have been renamed to 'summary' and deleted.")
        else:
            print("\n⚠️  Some agents failed to process. Please check logs above.")
        
        return all_success


if __name__ == "__main__":
    try:
        renamer = RenameChatsToSummary()
        renamer.run()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        exit(1)
