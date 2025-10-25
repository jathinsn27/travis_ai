# 🚀 Travis AI - Persona Integration Guide

Complete guide for integrating the 4 persona system with Slack messaging and shared memory blocks for group trip planning.

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     SLACK MESSAGES                          │
│    User sends message → Slack Bot receives → Agent processes │
└────────────────────────────────┬────────────────────────────┘
                                 │
                ┌────────────────┴────────────────┐
                ▼                                  ▼
        ┌─────────────────┐           ┌─────────────────┐
        │  INDIVIDUAL     │           │   SHARED GROUP  │
        │  PERSONA AGENT  │           │  MEMORY BLOCKS  │
        ├─────────────────┤           ├─────────────────┤
        │ Base Blocks:    │           │ Preferences     │
        │ • food_pref     │──┐   ┌──→ │ Constraints     │
        │ • adventure     │  │   │    │ Destinations    │
        │ • travel_style  │  │   │    │ Itinerary       │
        ├─────────────────┤  │   │    └─────────────────┘
        │ Dynamic Blocks: │  │   │
        │ • preferences   │  ├──►│◄─── SYNC POINT
        │ • constraints   │  │   │
        │ • interests     │  │   │
        └─────────────────┘  │   │
                             └───┘
                                 │
                    ┌────────────┴────────────┐
                    ▼                         ▼
        ┌──────────────────────┐  ┌──────────────────────┐
        │   COORDINATED GROUP  │  │  TRIP RECOMMENDATION │
        │   TRIP PLANNING      │  │  (AI Generated)      │
        │                      │  │                      │
        │ • Balanced itinerary │  │ • All preferences    │
        │ • Compromise options │  │   considered         │
        │ • Budget optimized   │  │ • Feasible options   │
        └──────────────────────┘  └──────────────────────┘
```

## 📋 Setup Steps

### 1. Create Personas with Shared Memory

```bash
cd /Users/omkarpodey/travis_ai/letta
python create_personas_with_shared_memory.py
```

**What this does:**
- Creates 4 Letta agents (Omkar, Siva, Tanmay, Jathin)
- Each agent gets 6 hardcoded base memory blocks
- Creates 4 shared memory blocks (accessible by all agents)
- Attaches shared blocks to all agents

**Output:**
```
✅ Created shared block: group_trip_preferences
   Block ID: block-xxx...

✅ Created shared block: group_constraints
   Block ID: block-yyy...

✅ OMKAR Agent Setup Complete!
   Agent ID: agent-111...
   Base Memory Blocks: 6
   Shared Memory Blocks: 4
```

### 2. Test Individual Agent Setup

```python
from persona_mapper import PersonaMapper

mapper = PersonaMapper()

# Get an agent for a user
agent_id = mapper.get_agent_id("U09NJC2TVQW")  # Omkar
print(f"Omkar's agent ID: {agent_id}")

# Get memory blocks
blocks = mapper.get_agent_memory_blocks("U09NJC2TVQW")
for block in blocks:
    print(f"  • {block['label']}: {block['value'][:50]}...")
```

## 🔄 Memory Block Types

### Base Memory Blocks (Hardcoded - Read-Write)

Each persona has 6 base blocks with fixed initial values:

| Label | Purpose | Example Value |
|-------|---------|---|
| `human` | Persona identity | "Name: Omkar. Slack ID: U09NJC2TVQW..." |
| `persona` | Personality & approach | "I am an adventurous person..." |
| `food_preference` | Diet preferences | "Vegetarian. Indian cuisine..." |
| `adventure_interests` | Activity preferences | "Trekking, hiking, rock climbing..." |
| `travel_style` | Accommodation/transport | "Budget-friendly eco-lodges..." |
| `trip_biases` | Destination preferences | "Mountains, high-altitude..." |

### Dynamic Memory Blocks (Created on First Message)

These blocks get updated from Slack conversations:

| Label | Purpose | Updated By |
|-------|---------|---|
| `user_preferences_refined` | Refined preferences from chat | Slack messages |
| `conversation_notes` | Key discussion points | Slack messages |
| `travel_constraints` | Budget, dates, constraints | Slack messages |
| `destination_interests` | Specific locations mentioned | Slack messages |

### Shared Memory Blocks (Group Coordination)

Accessible by ALL agents for group trip planning:

| Label | Purpose | Accessible To |
|-------|---------|---|
| `group_trip_preferences` | Combined group preferences | All 4 agents |
| `group_constraints` | Hard constraints & compromises | All 4 agents |
| `group_destinations_analysis` | Destination evaluation | All 4 agents |
| `group_itinerary_draft` | Final trip itinerary | All 4 agents |

## 💬 Integration with Slack

### Option A: Use with Existing Slack Bot

```python
# In your Slack handler (simple_api.py or slack integration)
from slack_dynamic_persona_integration import handle_slack_message_with_updates

@app.message(".*")
def handle_message(ack, say, message):
    ack()
    
    slack_user_id = message['user']
    user_message = message['text']
    
    # Process with persona system
    result = handle_slack_message_with_updates(slack_user_id, user_message)
    
    if result['success']:
        # Agent responds with persona
        say(f"🎭 {result['persona']}: {result['response']}")
        
        if result['memory_updated']:
            say("✅ Your preferences have been updated!")
    else:
        say(f"❌ Error: {result['error']}")
```

### Option B: Standalone Test

```bash
cd /Users/omkarpodey/travis_ai/letta
python slack_dynamic_persona_integration.py
```

This runs a demo that:
1. Sends test messages for all 4 personas
2. Updates their dynamic memory blocks
3. Syncs to shared group memory
4. Generates a group trip recommendation

## 📊 Workflow Example

### Scenario: Planning a group trip

**Step 1: Individual User Messages**

```
[Omkar in Slack]
"Hey! I'm thinking a mountain trek in Himalayas. 
 Budget ~50k, vegetarian, want challenging terrain."

[System]
✅ Omkar's persona agent receives message
✅ Updates: user_preferences_refined block
✅ Syncs to shared: group_trip_preferences block
```

**Step 2: Memory Blocks Update**

```
OMKAR'S BLOCKS:
├── BASE (hardcoded)
│   ├── persona: "Adventure seeker..."
│   ├── food_preference: "Vegetarian..."
│   └── adventure_interests: "Trekking..."
│
├── DYNAMIC (updated from Slack)
│   ├── user_preferences_refined: "Himalayan trek, budget 50k, vegetarian needed..."
│   ├── travel_constraints: "Duration: flexible, Season: next month..."
│   └── destination_interests: "High altitude, monsoon trekking..."
│
└── SHARED (synced with group)
    └── group_trip_preferences: "[OMKAR] Hiking, vegetarian, budget-conscious..."
```

**Step 3: All Users Provide Input**

Similar messages from Siva, Tanmay, and Jathin update their respective agents and shared memory.

**Step 4: Group Trip Coordination**

```python
from slack_dynamic_persona_integration import DynamicPersonaIntegration

integration = DynamicPersonaIntegration()

# When ready, coordinate the trip
trip_result = integration.handle_group_trip_planning({
    "duration": "7-10 days",
    "budget_per_person": "50-100k",
    "season": "next month",
    "group_size": 4
})

if trip_result['success']:
    print(f"✅ Trip coordinated for {trip_result['participants']} people")
    print(trip_result['recommendation'])
    
    # This gets written to group_itinerary_draft
    # All agents can now see it
```

## 🎯 Key Integration Points

### 1. Slack Message Handler

**Location:** `slack_dynamic_persona_integration.py`

**Function:** `handle_slack_message_with_updates(slack_user_id, message)`

**What it does:**
```
1. Validate user (check if Slack ID registered)
2. Ensure dynamic blocks exist
3. Send message to user's persona agent
4. Extract agent response
5. UPDATE dynamic blocks based on message
6. SYNC individual preferences to shared group blocks
7. Return response to Slack
```

### 2. Dynamic Block Updates

**Triggered by:** Each Slack message from a user

**What gets updated:**
- `user_preferences_refined` - parsed preferences from message
- `travel_constraints` - budget, dates, etc.
- `destination_interests` - specific places mentioned

**How it works:**
```python
# Agent automatically extracts structure from natural language
message = "Budget is 50k, want beaches in Goa next month"

# Gets parsed into:
travel_constraints: "Budget: 50k, Duration: 1 month, Season: next month"
destination_interests: "Beaches, Goa"
```

### 3. Shared Memory Sync

**Triggered by:** After each dynamic block update

**What happens:**
```python
# Format: {Persona Name} - {Slack ID}
# ===============================================
# OMKAR - U09NJC2TVQW
# ===============================================
# 
# Base Preferences:
# - Food: Vegetarian...
# - Adventure: Trekking...
# 
# Refined from Conversations:
# [Dynamic blocks content]

# Updated simultaneously on all 4 agents' shared_block
```

### 4. Group Trip Planning

**Triggered by:** Manual call or command

```python
# AI reads all shared memory blocks
# Considers all preferences, constraints, budgets
# Generates coordinated itinerary
# Updates group_itinerary_draft for all agents

result = integration.handle_group_trip_planning({
    "group_size": 4,
    "duration": "7-10 days",
    "budget_per_person": "50-100k",
    "season": "next month"
})
```

## 🔌 Integration with Your API

### Option A: Modify `simple_api.py`

```python
from slack_dynamic_persona_integration import handle_slack_message_with_updates

@app.route('/slack/events', methods=['POST'])
def handle_slack_events():
    data = request.json
    
    if data['type'] == 'message':
        slack_user_id = data['user']
        message_text = data['text']
        
        # Process with persona system
        result = handle_slack_message_with_updates(
            slack_user_id, 
            message_text
        )
        
        return jsonify(result)
    
    return jsonify({})
```

### Option B: Create new endpoint

```python
# letta/api_with_personas.py

from flask import Flask, request, jsonify
from slack_dynamic_persona_integration import handle_slack_message_with_updates

app = Flask(__name__)

@app.route('/chat/<slack_user_id>', methods=['POST'])
def chat_with_persona(slack_user_id):
    """
    Send a message to a persona agent
    
    Automatically:
    - Updates dynamic memory blocks
    - Syncs to shared group memory
    - Returns personalized response
    """
    data = request.json
    message = data.get('message')
    
    result = handle_slack_message_with_updates(slack_user_id, message)
    
    return jsonify(result)

@app.route('/trip-plan', methods=['POST'])
def plan_group_trip():
    """Coordinate and generate group trip itinerary"""
    from slack_dynamic_persona_integration import DynamicPersonaIntegration
    
    integration = DynamicPersonaIntegration()
    trip_context = request.json
    
    result = integration.handle_group_trip_planning(trip_context)
    
    return jsonify(result)

@app.route('/status/<slack_user_id>', methods=['GET'])
def get_persona_status(slack_user_id):
    """Get complete memory status for a user"""
    from slack_dynamic_persona_integration import DynamicPersonaIntegration
    
    integration = DynamicPersonaIntegration()
    integration.print_user_memory_status(slack_user_id)
    
    return jsonify({"status": "See console output"})
```

## 📈 Memory Block Size Considerations

Based on [Letta memory blocks documentation](https://docs.letta.com/guides/agents/memory-blocks):

| Block Type | Limit | Purpose |
|-----------|-------|---------|
| Base blocks | 5000 chars | Core preferences (usually ~500 chars) |
| Dynamic blocks | 5000 chars | Keeps last ~5000 chars of conversation |
| Shared blocks | 8000 chars | All preferences + refined + coordination |

**Strategy:** Keep rotating older content, maintain recent preferences

## 🧪 Testing

### Test 1: Persona Creation

```bash
python create_personas_with_shared_memory.py
# ✅ Should create 4 agents + 4 shared blocks
```

### Test 2: Dynamic Updates

```bash
python slack_dynamic_persona_integration.py
# ✅ Should update memory blocks from test messages
# ✅ Should sync to shared memory
# ✅ Should generate group trip recommendation
```

### Test 3: Individual Agent Query

```python
from persona_mapper import PersonaMapper

mapper = PersonaMapper()
mapper.print_all_personas()

# ✅ Should show all 4 personas
# ✅ Should show agent IDs if created
```

## 📞 Troubleshooting

### Issue: "Agent ID not found"
```
Solution: Run create_personas_with_shared_memory.py first
```

### Issue: "Dynamic blocks not updating"
```
Solution: Ensure ensure_dynamic_blocks_exist() is called
         Check agent_id is valid before updating
```

### Issue: "Shared memory not syncing"
```
Solution: Verify all agents have the shared blocks attached
         Check block_ids match across agents
```

## 🎯 Next Steps

1. ✅ Run `create_personas_with_shared_memory.py` - SETUP
2. ✅ Test with `slack_dynamic_persona_integration.py` - VERIFY
3. 🔄 Integrate into your Slack bot - DEPLOYMENT
4. 📊 Monitor memory updates in real-time - OPERATIONS
5. 🎉 Generate group trip recommendations - AUTOMATION

## 📚 Related Documentation

- [Letta Memory Blocks](https://docs.letta.com/guides/agents/memory-blocks)
- [Letta Multi-User (Identities)](https://docs.letta.com/guides/agents/multi-user)
- [Memory Block Best Practices](#) (Coming soon)
