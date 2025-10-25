# 🎭 Travis AI - Trip Planning Personas

This document describes the 4 persona identities created for the Travis AI trip planning system. Each persona has unique preferences for food, adventure activities, travel style, and trip destinations.

## 📋 Quick Reference

| Slack User ID | Name | Status | Food | Adventure Level | Travel Style |
|---|---|---|---|---|---|
| U09NJC2TVQW | **Omkar** | Adventure Seeker | 🥗 Vegetarian | 🪂🪂🪂 High | Budget-Active |
| U09NJH850VC | **Siva** | Culinary Explorer | 🍖 Non-Veg | 🪂 Low | Luxury-Culinary |
| U09NE2FNMT5 | **Tanmay** | Digital Nomad | 🥗 Vegetarian | 🪂🪂 Medium | Relaxed-Beach |
| U09NQ133BFW | **Jathin** | Extreme Sports | 🍖 Non-Veg | 🪂🪂🪂🪂 Extreme | Adventure-Focused |

---

## 🎭 Detailed Persona Profiles

### 1. 🏔️ **Omkar** (U09NJC2TVQW)
**Status:** Adventure Seeker | **Personality:** Adventurous & Exploratory

#### Preferences
- **🍽️ Food Preference:** Vegetarian
  - Loves Indian cuisine and organic, locally-sourced foods
  - Open to trying new vegetarian dishes from different cultures
  
- **🏃 Adventure Interests:** HIGH
  - Loves trekking, hiking, rock climbing, and paragliding
  - Prefers off-beat destinations with challenging terrains
  - Very interested in adventure sports
  
- **✈️ Travel Style:** Active & Immersive
  - Prefers staying in eco-lodges and hostels to meet other travelers
  - Budget-friendly with comfort when needed
  
- **🗺️ Trip Biases:**
  - Prefers mountains and high-altitude destinations
  - Interested in monsoon trekking and spiritual/cultural heritage sites
  - Avoids crowded tourist spots
  - Best for: Himalayan treks, hill stations, spiritual destinations

**Best Trip Destinations:** Nepal, Himalayas, Western Ghats, Sikkim, Ladakh

---

### 2. 🍽️ **Siva** (U09NJH850VC)
**Status:** Culinary Explorer | **Personality:** Foodie & Leisure-Seeking

#### Preferences
- **🍽️ Food Preference:** Non-Vegetarian
  - Loves trying authentic local cuisines
  - Particularly fond of seafood, street food, and fine dining
  - Seeks out Michelin-starred restaurants and hidden local gems
  
- **🏃 Adventure Interests:** LOW
  - Prefers leisurely activities like food tours and cooking classes
  - Interested in wine tastings and market explorations
  - Enjoys yoga and wellness retreats
  - NOT interested in extreme adventure sports
  
- **✈️ Travel Style:** Luxury & Culinary-Focused
  - Prefers mid-to-luxury accommodation with good restaurants nearby
  - Likes guided food tours and cooking workshops
  - Willing to spend more for unique culinary experiences
  
- **🗺️ Trip Biases:**
  - Prefers coastal destinations and cities with vibrant food scenes
  - Interested in food festivals and agricultural regions
  - Wants to meet local chefs and food artisans
  - Best for: Culinary tourism, food festivals, agricultural tours

**Best Trip Destinations:** Goa, Kerala, Bangkok, Tokyo, Italy, France

---

### 3. 🏖️ **Tanmay** (U09NE2FNMT5)
**Status:** Digital Nomad | **Personality:** Laid-back & Work-Focused

#### Preferences
- **🍽️ Food Preference:** Vegetarian with Sweet Tooth
  - Loves fresh fruit, coconut-based dishes, and desserts
  - Prefers light, healthy food with vegetarian protein options
  
- **🏃 Adventure Interests:** MEDIUM
  - Enjoys water sports like surfing, kayaking, and snorkeling
  - Likes beach volleyball and casual hiking with scenic views
  - Wants occasional adventure mixed with relaxation
  
- **✈️ Travel Style:** Beachside with Work-Life Balance
  - Prefers beachside locations with good Wi-Fi for remote work
  - Likes boutique hotels and beach shacks
  - Wants destinations where they can relax and work simultaneously
  
- **🗺️ Trip Biases:**
  - Prefers tropical beaches and island destinations
  - Interested in water sports and marine life
  - Wants calm, peaceful environments
  - Avoids crowded party destinations
  - Best for: Digital nomad hubs, tropical islands, beach retreats

**Best Trip Destinations:** Bali, Maldives, Goa, Andaman, Lakshadweep, Thailand

---

### 4. 🪂 **Jathin** (U09NQ133BFW)
**Status:** Extreme Sports Enthusiast | **Personality:** Adrenaline Junkie

#### Preferences
- **🍽️ Food Preference:** Non-Vegetarian
  - Prefers high-protein meals and hearty, energy-dense foods
  - Quick meals are fine as long as they fuel adventures
  - No dietary restrictions - eats anything to keep energy up
  
- **🏃 Adventure Interests:** EXTREME
  - VERY interested in adventure sports!
  - Does bungee jumping, skydiving, mountaineering, white-water rafting
  - Also enjoys canyoning and ice climbing
  - Always looking for the next extreme challenge
  
- **✈️ Travel Style:** Adventure-Focused
  - Prefers adventure-focused travel with minimal comfort compromise
  - Likes staying near adventure hubs and activity centers
  - Willing to do budget accommodation if it means more adventure budget
  
- **🗺️ Trip Biases:**
  - Prefers adrenaline-pumping destinations with extreme sports infrastructure
  - Interested in mountainous and dangerous terrains
  - Seeks world-record breaking activities and world's most extreme locations
  - Best for: Extreme sports destinations, adventure sports capitals

**Best Trip Destinations:** Interlaken (Switzerland), Queenstown (NZ), Nepal, Iceland, Colorado (USA)

---

## 🚀 Usage Guide

### Creating Personas

To create all 4 personas in Letta:

```bash
cd /Users/omkarpodey/travis_ai/letta
python create_personas.py
```

This will:
1. Create 4 Letta agents (one per persona)
2. Initialize each with their specific memory blocks
3. Tag each agent with the Slack user ID and persona name
4. Display the agent IDs for future reference

### Using the Persona Mapper

The `persona_mapper.py` provides a utility to look up personas by Slack ID:

```python
from persona_mapper import PersonaMapper

mapper = PersonaMapper()

# Get persona info by Slack ID
info = mapper.get_persona_info("U09NJC2TVQW")
print(info["name"])  # Output: omkar

# Get the Letta agent ID for a persona
agent_id = mapper.get_agent_id("U09NJC2TVQW")

# Get agent object
agent = mapper.get_agent_by_slack_id("U09NJC2TVQW")

# Get memory blocks for a persona
memory_blocks = mapper.get_agent_memory_blocks("U09NJC2TVQW")

# Check if a Slack ID is registered
if mapper.is_valid_slack_id("U09NJC2TVQW"):
    print("Valid persona!")

# Find personas by criteria
vegetarians = mapper.get_personas_by_food_preference("vegetarian")
# Output: ['omkar', 'tanmay']

high_adventure = mapper.get_personas_by_adventure_level("high")
# Output: ['omkar', 'jathin']

# Print all personas
mapper.print_all_personas()
```

### Integration with Slack Integration

When a Slack user sends a message to Travis AI:

```python
from persona_mapper import PersonaMapper

mapper = PersonaMapper()

def handle_slack_message(slack_user_id, message):
    # Get the persona agent for this user
    agent = mapper.get_agent_by_slack_id(slack_user_id)
    
    if agent:
        # Get persona info for context
        persona_info = mapper.get_persona_info(slack_user_id)
        print(f"Handling request for {persona_info['name']}")
        
        # Send message to agent (will use their memory blocks)
        # ...
    else:
        print(f"No persona found for {slack_user_id}")
```

---

## 📝 Memory Blocks Reference

Each persona agent has the following memory blocks:

1. **human** - Identifies the person and their role
2. **persona** - General personality and approach to travel
3. **food_preference** - Dietary preferences and food interests
4. **adventure_interests** - Types of activities they enjoy
5. **travel_style** - Accommodation and travel preferences
6. **trip_biases** - Specific destination preferences and constraints

These memory blocks are used by the LLM to make trip recommendations and personalize responses.

---

## 🔍 Complementary Features

### Combine Personas for Group Trips
The system can handle group trips where different personas need to find compromises:
- 2 vegetarians (Omkar, Tanmay) + 2 non-vegetarians (Siva, Jathin)
- Adventure levels vary (Extreme to Low) - need to find middle ground
- Mix of budget and luxury travelers

### Update Preferences
If a persona's preferences change, update the memory blocks:

```python
manager = PersonaManager()
agent_id = mapper.get_agent_id("U09NJC2TVQW")

# Update a specific memory block
client.agents.blocks.modify(
    agent_id=agent_id,
    block_label="food_preference",
    value="New preference text..."
)
```

---

## 📊 Persona Statistics

- **Total Personas:** 4
- **Vegetarians:** 2 (Omkar, Tanmay)
- **Non-Vegetarians:** 2 (Siva, Jathin)
- **High Adventure:** 2 (Omkar, Jathin)
- **Low Adventure:** 1 (Siva)
- **Medium Adventure:** 1 (Tanmay)
- **Budget Travelers:** 2 (Omkar, Jathin)
- **Luxury Travelers:** 1 (Siva)
- **Balanced Travelers:** 1 (Tanmay)

---

## 🎯 Next Steps

1. **Run `create_personas.py`** to set up all agents in Letta
2. **Test with Slack Integration** - verify personas work with Slack messages
3. **Customize** - modify memory blocks based on actual user preferences
4. **Monitor** - track which trip recommendations work best for each persona

---

## 📞 Support

For issues or questions:
- Check the Letta documentation: https://docs.letta.com
- Review the `create_agent.py` for agent management examples
- Use `persona_mapper.py` for persona lookups
