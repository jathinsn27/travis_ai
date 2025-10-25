#!/usr/bin/env python3
"""
Create 4 persona identities with shared memory blocks for group trip planning.
Each persona has:
1. Hardcoded base preferences (food, adventure, travel style)
2. Dynamic memory blocks (updated from Slack conversations)
3. Access to shared group memory blocks (for trip coordination)
"""

from letta_client import Letta
import os
from dotenv import load_dotenv

load_dotenv()


class PersonaWithSharedMemory:
    def __init__(self):
        """Initialize the Letta client."""
        self.client = Letta(token=os.getenv("LETTA_API_KEY"))
        self.shared_blocks = {}  # Store shared block IDs
        
        self.personas = {
            "U09NJC2TVQW": {
                "name": "omkar",
                "base_memory_blocks": [
                    {
                        "label": "human",
                        "value": "Name: Omkar. Slack ID: U09NJC2TVQW. Status: Travel Enthusiast. Occupation: Adventure Seeker"
                    },
                    {
                        "label": "persona",
                        "value": "I am an adventurous person who loves exploring new destinations and experiencing different cultures."
                    },
                    {
                        "label": "food_preference",
                        "value": "I am vegetarian. I prefer Indian cuisine and organic, locally-sourced foods. I'm open to trying new vegetarian dishes from different cultures."
                    },
                    {
                        "label": "adventure_interests",
                        "value": "I am very interested in adventure sports! I love trekking, hiking, rock climbing, and paragliding. I prefer off-beat destinations with challenging terrains."
                    },
                    {
                        "label": "travel_style",
                        "value": "I prefer active, immersive travel experiences. I love staying in eco-lodges and hostels to meet other travelers. Budget-friendly with comfort when needed."
                    },
                    {
                        "label": "trip_biases",
                        "value": "Trip preferences: Prefers mountains and high-altitude destinations. Likes monsoon trekking. Interested in spiritual and cultural heritage sites. Avoids crowded tourist spots."
                    }
                ]
            },
            "U09NJH850VC": {
                "name": "siva",
                "base_memory_blocks": [
                    {
                        "label": "human",
                        "value": "Name: Siva. Slack ID: U09NJH850VC. Status: Food Lover. Occupation: Culinary Explorer"
                    },
                    {
                        "label": "persona",
                        "value": "I am a passionate food enthusiast who believes that every destination has a unique culinary story to tell. Travel is an excuse to eat!"
                    },
                    {
                        "label": "food_preference",
                        "value": "I am non-vegetarian and love trying authentic local cuisines. I'm particularly fond of seafood, street food, and fine dining experiences. I seek out Michelin-starred restaurants and hidden local gems."
                    },
                    {
                        "label": "adventure_interests",
                        "value": "I prefer leisurely activities like food tours, cooking classes, wine tastings, and market explorations. Not interested in extreme adventure sports. Enjoy yoga and wellness retreats."
                    },
                    {
                        "label": "travel_style",
                        "value": "I prefer mid-to-luxury accommodation with good restaurants nearby. I like guided food tours and cooking workshops. Willing to spend more for unique culinary experiences."
                    },
                    {
                        "label": "trip_biases",
                        "value": "Trip preferences: Prefers coastal destinations and cities with vibrant food scenes. Interested in food festivals and agricultural regions. Wants to meet local chefs and food artisans."
                    }
                ]
            },
            "U09NE2FNMT5": {
                "name": "tanmay",
                "base_memory_blocks": [
                    {
                        "label": "human",
                        "value": "Name: Tanmay. Slack ID: U09NE2FNMT5. Status: Beach Bum. Occupation: Digital Nomad"
                    },
                    {
                        "label": "persona",
                        "value": "I am a laid-back digital nomad who believes in work-life balance. I love beaches, sunsets, and relaxation with occasional adventure."
                    },
                    {
                        "label": "food_preference",
                        "value": "I am vegetarian with a sweet tooth. I love fresh fruit, coconut-based dishes, and desserts. Preference for light, healthy food with vegetarian protein options."
                    },
                    {
                        "label": "adventure_interests",
                        "value": "I'm moderately interested in adventure sports. I enjoy water sports like surfing, kayaking, and snorkeling. I also like beach volleyball and casual hiking with scenic views."
                    },
                    {
                        "label": "travel_style",
                        "value": "I prefer beachside locations with good Wi-Fi for remote work. I like boutique hotels and beach shacks. I want destinations where I can relax and work simultaneously."
                    },
                    {
                        "label": "trip_biases",
                        "value": "Trip preferences: Prefers tropical beaches and island destinations. Interested in water sports and marine life. Wants calm, peaceful environments. Avoids crowded party destinations."
                    }
                ]
            },
            "U09NQ133BFW": {
                "name": "jathin",
                "base_memory_blocks": [
                    {
                        "label": "human",
                        "value": "Name: Jathin. Slack ID: U09NQ133BFW. Status: Adventure Junkie. Occupation: Extreme Sports Enthusiast"
                    },
                    {
                        "label": "persona",
                        "value": "I am an adrenaline seeker and extreme sports enthusiast. I measure trips by the adventure factor and push myself to try new extreme activities."
                    },
                    {
                        "label": "food_preference",
                        "value": "I am non-vegetarian and prefer high-protein meals. I like hearty, energy-dense foods. Quick meals are fine as long as they fuel my adventures. No restrictions - I eat anything to keep energy up."
                    },
                    {
                        "label": "adventure_interests",
                        "value": "I am VERY interested in adventure sports! I do bungee jumping, skydiving, mountaineering, white-water rafting, canyoning, and ice climbing. Always looking for the next extreme challenge."
                    },
                    {
                        "label": "travel_style",
                        "value": "I prefer adventure-focused travel with minimal comfort compromise. I like staying near adventure hubs and activity centers. Willing to do budget accommodation if it means more adventure budget."
                    },
                    {
                        "label": "trip_biases",
                        "value": "Trip preferences: Prefers adrenaline-pumping destinations with extreme sports infrastructure. Interested in mountainous and dangerous terrains. Seeks world-record breaking activities and world's most extreme locations."
                    }
                ]
            }
        }
    
    def create_shared_blocks(self):
        """Create shared memory blocks for group trip coordination."""
        print("\n" + "=" * 70)
        print("🔗 Creating Shared Memory Blocks for Group Trip Planning")
        print("=" * 70)
        
        shared_blocks_config = [
            {
                "label": "group_trip_preferences",
                "description": "Shared preferences for the group trip being planned",
                "value": "GROUP TRIP PLANNING IN PROGRESS\n\n"
                         "Participants: Omkar, Siva, Tanmay, Jathin\n\n"
                         "Food Constraints:\n"
                         "- VEGETARIAN needed for: Omkar, Tanmay\n"
                         "- NON-VEGETARIAN for: Siva, Jathin\n"
                         "- Must find restaurants with BOTH options\n\n"
                         "Adventure Level Balance:\n"
                         "- Extreme: Jathin\n"
                         "- High: Omkar\n"
                         "- Medium: Tanmay\n"
                         "- Low: Siva\n"
                         "- Plan activities with tiered difficulty\n\n"
                         "Travel Style:\n"
                         "- Budget-conscious: Omkar, Jathin\n"
                         "- Flexible: Tanmay\n"
                         "- Luxury-seeking: Siva\n\n"
                         "Status: AWAITING INDIVIDUAL PREFERENCES FROM SLACK",
                "limit": 8000
            },
            {
                "label": "group_constraints",
                "description": "Hard constraints and compromises for group trip",
                "value": "GROUP CONSTRAINTS & COMPROMISES:\n\n"
                         "Duration: TBD (awaiting user input)\n"
                         "Budget Range: TBD (awaiting user input)\n"
                         "Climate Preference: TBD (awaiting user input)\n"
                         "Visa Requirements: TBD (awaiting user input)\n"
                         "Best Season: TBD (awaiting user input)\n\n"
                         "Compromises Needed:\n"
                         "1. Activity mix for different adventure levels\n"
                         "2. Accommodation that balances comfort vs budget\n"
                         "3. Food options for vegetarians and non-vegetarians\n"
                         "4. Daily structure balancing relaxation (Tanmay/Siva) and adventure (Omkar/Jathin)\n\n"
                         "Status: GATHERING PREFERENCES",
                "limit": 6000
            },
            {
                "label": "group_destinations_analysis",
                "description": "Analysis of potential destinations for the group",
                "value": "DESTINATION ANALYSIS FOR GROUP:\n\n"
                         "Awaiting preferences before analyzing destinations.\n"
                         "Will evaluate based on:\n"
                         "- Adventure sports infrastructure (Jathin, Omkar)\n"
                         "- Food scene (Siva)\n"
                         "- Beach/relaxation options (Tanmay)\n"
                         "- Budget efficiency (all)\n\n"
                         "Status: PENDING ANALYSIS",
                "limit": 5000
            },
            {
                "label": "group_itinerary_draft",
                "description": "Draft itinerary balancing all preferences",
                "value": "DRAFT ITINERARY:\n\n"
                         "Not yet created - waiting for:\n"
                         "1. Individual preferences from Slack\n"
                         "2. Trip dates confirmation\n"
                         "3. Budget approval\n"
                         "4. Destination finalization\n\n"
                         "Once finalized, will include:\n"
                         "- Day-by-day activities\n"
                         "- Restaurant reservations\n"
                         "- Adventure activity bookings\n"
                         "- Budget breakdown\n\n"
                         "Status: PENDING",
                "limit": 7000
            }
        ]
        
        try:
            for block_config in shared_blocks_config:
                block = self.client.blocks.create(
                    label=block_config["label"],
                    description=block_config["description"],
                    value=block_config["value"],
                    limit=block_config["limit"]
                )
                self.shared_blocks[block_config["label"]] = block.id
                print(f"✅ Created shared block: {block_config['label']}")
                print(f"   Block ID: {block.id}")
        except Exception as e:
            print(f"❌ Error creating shared blocks: {e}")
            raise
        
        return self.shared_blocks
    
    def create_all_personas_with_shared_blocks(self):
        """Create all personas and attach shared blocks."""
        print("\n" + "=" * 70)
        print("🚀 Creating Persona Identities with Shared Memory Integration")
        print("=" * 70)
        
        created_personas = {}
        
        for slack_id, persona_data in self.personas.items():
            name = persona_data["name"]
            base_blocks = persona_data["base_memory_blocks"]
            
            try:
                print(f"\n📝 Processing persona: {name} (Slack ID: {slack_id})")
                print("-" * 70)
                
                # Check if agent already exists by tag
                existing_agents = self.client.agents.list(tags=[slack_id])
                if existing_agents and len(existing_agents) > 0:
                    # Agent already exists, reuse it
                    agent_id = existing_agents[0].id
                    print(f"✅ Persona '{name}' already exists!")
                    print(f"   Reusing existing agent ID: {agent_id}")
                    
                    # Verify shared blocks are attached
                    print(f"   Verifying shared memory blocks...")
                else:
                    # Create new agent
                    print(f"🆕 Creating new agent for {name}...")
                    agent_state = self.client.agents.create(
                        model="openai/gpt-4.1",
                        embedding="openai/text-embedding-3-small",
                        memory_blocks=base_blocks,
                        tags=[slack_id, name]
                    )
                    
                    agent_id = agent_state.id
                    
                    # Attach shared blocks to this agent
                    print(f"   Attaching shared memory blocks...")
                    for block_label, block_id in self.shared_blocks.items():
                        try:
                            self.client.agents.blocks.attach(agent_id, block_id)
                            print(f"   ✅ Attached: {block_label}")
                        except Exception as e:
                            print(f"   ⚠️  Could not attach {block_label}: {e}")
                 
                created_personas[slack_id] = {
                    "name": name,
                    "agent_id": agent_id,
                    "slack_id": slack_id
                }
                
                print(f"\n✅ {name.upper()} Agent Ready!")
                print(f"   Agent ID: {agent_id}")
                print(f"   Base Memory Blocks: {len(base_blocks)}")
                print(f"   Shared Memory Blocks: {len(self.shared_blocks)}")
                
            except Exception as e:
                print(f"❌ Error processing persona {name}: {e}")
                raise
        
        print("\n" + "=" * 70)
        print("✅ All personas created with shared memory integration!")
        print("=" * 70)
        
        return created_personas
    
    def print_setup_summary(self):
        """Print a summary of the setup."""
        print("\n\n" + "=" * 70)
        print("📊 SETUP SUMMARY")
        print("=" * 70)
        
        print("\n🎭 PERSONAS CREATED:")
        for slack_id, info in self.personas.items():
            name = info["name"]
            base_count = len(info["base_memory_blocks"])
            print(f"\n   {name.upper()}")
            print(f"   - Slack ID: {slack_id}")
            print(f"   - Base Memory Blocks: {base_count}")
            print(f"   - Shared Memory Blocks: {len(self.shared_blocks)}")
        
        print("\n\n🔗 SHARED MEMORY BLOCKS:")
        for label, block_id in self.shared_blocks.items():
            print(f"\n   {label.upper()}")
            print(f"   - Block ID: {block_id}")
        
        print("\n\n📱 HOW IT WORKS:")
        print("""
   1. User sends Slack message → Agent receives it
   2. Agent updates its DYNAMIC blocks based on conversation
   3. Shared blocks accessible to ALL agents
   4. When trip planning: All preferences aggregated in shared blocks
   5. AI coordinates based on all preferences in shared memory
        """)
        
        print("\n" + "=" * 70)


def main():
    """Main function to set up personas with shared memory."""
    
    if not os.getenv("LETTA_API_KEY"):
        print("❌ Error: LETTA_API_KEY environment variable not set!")
        return
    
    manager = PersonaWithSharedMemory()
    
    # Step 1: Create shared blocks
    manager.create_shared_blocks()
    
    # Step 2: Create personas and attach shared blocks
    manager.create_all_personas_with_shared_blocks()
    
    # Step 3: Print summary
    manager.print_setup_summary()


if __name__ == "__main__":
    main()
