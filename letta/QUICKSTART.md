# 🚀 Travis AI - Quick Start Guide

Get the 4-persona trip planning system up and running in minutes.

## 📋 What You're Getting

A sophisticated system where:
- **4 personas** (Omkar, Siva, Tanmay, Jathin) each have personalized Letta agents
- **Hardcoded preferences** - Each persona has base trip preferences baked in
- **Dynamic memory** - Preferences get updated from Slack conversations
- **Shared memory** - All agents can access group trip planning data
- **AI coordination** - System generates balanced group trip recommendations

## ✅ Prerequisites

```bash
# 1. Have LETTA_API_KEY set
export LETTA_API_KEY='your-key-here'

# 2. Have Python packages installed
pip install letta-client python-dotenv
```

## 🎯 Setup (5 minutes)

### Step 1: Create Personas with Shared Memory

```bash
cd /Users/omkarpodey/travis_ai/letta
python create_personas_with_shared_memory.py
```

**Expected output:**
```
✅ Created shared block: group_trip_preferences
✅ Created shared block: group_constraints
...
✅ All personas created with shared memory integration!
```

**What it does:**
- Creates 4 Letta agents (one per person)
- Each gets 6 hardcoded memory blocks (food, adventure, travel style, etc.)
- Creates 4 shared memory blocks for group coordination
- Attaches shared blocks to all agents

### Step 2: Test the System

```bash
python slack_dynamic_persona_integration.py
```

**Expected output:**
```
✅ Processing Slack message from omkar
✅ Updated preferences for omkar
✅ Synced omkar to shared memory: group_trip_preferences
✅ Trip planned for 4 participants
```

This demonstrates:
1. Agents receiving Slack messages
2. Dynamic memory blocks updating
3. Syncing to shared memory
4. Group trip coordination

## 🔧 Usage Patterns

### Pattern 1: Check a Persona

```python
from persona_mapper import PersonaMapper

mapper = PersonaMapper()

# Get persona info
info = mapper.get_persona_info("U09NJC2TVQW")  # Omkar
print(f"Name: {info['name']}")
print(f"Food: {info['food_preference']}")
print(f"Adventure: {info['adventure_interests']}")
```

### Pattern 2: Send Message to Persona (Updates Memory)

```python
from slack_dynamic_persona_integration import handle_slack_message_with_updates

# User sends Slack message
result = handle_slack_message_with_updates(
    slack_user_id="U09NJC2TVQW",
    message="I want to trek in the Himalayas, budget 50k"
)

if result['success']:
    print(f"Response: {result['response']}")
    print(f"Memory updated: {result['memory_updated']}")
```

**What happens automatically:**
1. ✅ Message sent to Omkar's agent
2. ✅ Dynamic blocks updated with preferences
3. ✅ Preferences synced to shared group memory
4. ✅ All agents now see the updated group preferences

### Pattern 3: Plan Group Trip

```python
from slack_dynamic_persona_integration import DynamicPersonaIntegration

integration = DynamicPersonaIntegration()

# Trigger group trip planning
result = integration.handle_group_trip_planning({
    "group_size": 4,
    "duration": "7-10 days",
    "budget_per_person": "50-100k",
    "season": "next month"
})

if result['success']:
    print(result['recommendation'])
    # ✅ All agents get updated with the itinerary
```

### Pattern 4: Check Memory Status

```python
from slack_dynamic_persona_integration import DynamicPersonaIntegration

integration = DynamicPersonaIntegration()

# See all memory blocks for a user
integration.print_user_memory_status("U09NJC2TVQW")
```

**Output shows:**
- 🏗️ BASE BLOCKS (hardcoded preferences)
- 🔄 DYNAMIC BLOCKS (updated from Slack)
- 🔗 SHARED BLOCKS (group coordination)

## 📁 File Structure

```
letta/
├── create_personas_with_shared_memory.py    # SETUP: Create agents + shared blocks
├── slack_dynamic_persona_integration.py     # MAIN: Handle messages + update memory
├── persona_mapper.py                        # UTILITY: Map Slack IDs to agents
│
├── QUICKSTART.md                            # 👈 YOU ARE HERE
├── INTEGRATION_GUIDE.md                     # DEEP DIVE: Architecture & integration
├── PERSONAS_README.md                       # REFERENCE: Persona descriptions
```

## 🎭 The 4 Personas

| Name | Slack ID | Food | Adventure | Travel Style | Best For |
|------|----------|------|-----------|---|---|
| **Omkar** | U09NJC2TVQW | 🥗 Veg | 🪂🪂🪂 High | Budget-Active | Mountains, treks |
| **Siva** | U09NJH850VC | 🍖 Non-Veg | 🪂 Low | Luxury-Culinary | Food tours, coasts |
| **Tanmay** | U09NE2FNMT5 | 🥗 Veg | 🪂🪂 Medium | Relaxed-Beach | Digital nomad hubs |
| **Jathin** | U09NQ133BFW | 🍖 Non-Veg | 🪂🪂🪂🪂 Extreme | Adventure-Focused | Extreme sports |

## 🔄 Memory Block Types

### Base Blocks (Hardcoded, Per Persona)
```
├── human               → Identity info
├── persona            → Personality
├── food_preference    → Diet (Veg/Non-Veg)
├── adventure_interests → Activity preferences
├── travel_style       → Accommodation style
└── trip_biases        → Destination preferences
```

### Dynamic Blocks (Updated from Slack, Per Persona)
```
├── user_preferences_refined    → Extracted from messages
├── conversation_notes          → Key discussion points
├── travel_constraints          → Budget, dates
└── destination_interests       → Mentioned locations
```

### Shared Blocks (All Agents Access)
```
├── group_trip_preferences      → Combined preferences
├── group_constraints           → Hard constraints
├── group_destinations_analysis → Evaluated options
└── group_itinerary_draft       → Final itinerary
```

## 🚀 Integration with Slack Bot

### Option A: Quick Integration (5 lines)

```python
# In your Slack handler
from slack_dynamic_persona_integration import handle_slack_message_with_updates

@app.message(".*")
def handle_message(ack, say, message):
    ack()
    result = handle_slack_message_with_updates(
        message['user'], 
        message['text']
    )
    if result['success']:
        say(result['response'])
```

### Option B: More Control

```python
from slack_dynamic_persona_integration import DynamicPersonaIntegration

integration = DynamicPersonaIntegration()

# 1. Check if user is registered
if integration.mapper.is_valid_slack_id(slack_user_id):
    # 2. Get persona info
    persona_name = integration.mapper.get_persona_name(slack_user_id)
    
    # 3. Ensure dynamic blocks exist
    agent_id = integration.mapper.get_agent_id(slack_user_id)
    integration.ensure_dynamic_blocks_exist(agent_id)
    
    # 4. Update preferences from message
    integration.update_user_preferences_from_message(slack_user_id, message)
    
    # 5. Sync to shared memory
    integration.sync_user_to_shared_memory(slack_user_id, "group_trip_preferences")
```

## 🧪 Common Tasks

### Task 1: Get All Personas

```python
from persona_mapper import PersonaMapper
mapper = PersonaMapper()
mapper.print_all_personas()
```

### Task 2: Find Vegetarians

```python
mapper = PersonaMapper()
vegetarians = mapper.get_personas_by_food_preference("vegetarian")
print(f"Vegetarians: {vegetarians}")  # Output: ['omkar', 'tanmay']
```

### Task 3: Find High-Adventure Personas

```python
high_adventure = mapper.get_personas_by_adventure_level("high")
print(f"Adventure seekers: {high_adventure}")  # Output: ['omkar', 'jathin']
```

### Task 4: Coordinate a Trip

```python
integration = DynamicPersonaIntegration()

# All agents have updated their preferences via Slack messages
# Now coordinate the trip:
result = integration.handle_group_trip_planning({
    "duration": "7 days",
    "budget_per_person": "50-100k",
    "season": "November",
    "group_size": 4
})

print(result['recommendation'])
# Outputs a balanced itinerary considering all preferences!
```

## 📊 Workflow Example

**Scenario: Planning a group trip**

```
1. User sends Slack message
   "I want mountains with adventure sports. Budget 60k, vegetarian"
   
2. handle_slack_message_with_updates() is called
   ✅ Validates user persona
   ✅ Sends to agent (uses base preferences)
   ✅ Extracts preferences from message
   ✅ Updates dynamic_blocks (travel_constraints, destination_interests)
   ✅ Syncs to shared_blocks (all agents see it)
   ✅ Returns personalized response
   
3. Dynamic memory updated
   Base:    "Vegetarian, adventure sports interested"
   Dynamic: "+ Mountain preference, 60k budget"
   Shared:  "OMKAR: Vegetarian, mountains, 60k"
   
4. All 4 users provide input (same process)
   Shared blocks now contain: All 4 preferences + constraints + budgets
   
5. When ready, call handle_group_trip_planning()
   ✅ AI reads all shared memory blocks
   ✅ Considers all 4 personas
   ✅ Generates balanced recommendation
   ✅ Updates group_itinerary_draft (visible to all)
```

## 🔗 More Info

- **Deep dive architecture** → See `INTEGRATION_GUIDE.md`
- **Persona details** → See `PERSONAS_README.md`
- **Letta memory blocks** → [Letta docs](https://docs.letta.com/guides/agents/memory-blocks)

## 📞 Troubleshooting

| Problem | Solution |
|---------|----------|
| "Agent ID not found" | Run `create_personas_with_shared_memory.py` first |
| "Dynamic blocks not updating" | Check `ensure_dynamic_blocks_exist()` is called |
| "Shared memory not syncing" | Verify all agents have shared blocks attached |
| "Import error: persona_mapper" | Make sure you're in `/letta/` directory |

## 🎯 Next Steps

1. ✅ **Setup** → Run `create_personas_with_shared_memory.py`
2. ✅ **Test** → Run `slack_dynamic_persona_integration.py`
3. 🔄 **Integrate** → Add handler to your Slack bot
4. 📊 **Monitor** → Check memory updates in real-time
5. 🎉 **Deploy** → Generate group trip recommendations!

---

**Ready to go?** Run this now:

```bash
cd /Users/omkarpodey/travis_ai/letta
python create_personas_with_shared_memory.py
```

Then test it:

```bash
python slack_dynamic_persona_integration.py
```

That's it! 🚀
