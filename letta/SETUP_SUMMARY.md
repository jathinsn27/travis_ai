# 🎭 Travis AI - Persona System Setup Summary

## ✅ What Was Created

A complete multi-agent system for group trip planning with 4 distinct personas, each with their own Letta agent, hardcoded preferences, dynamic memory updates from Slack, and shared group coordination memory.

---

## 📦 Core Components

### 1. **create_personas_with_shared_memory.py** (SETUP)
**Purpose:** Initialize the entire persona system

**What it does:**
- Creates 4 Letta agents (one per persona)
- Initializes 6 hardcoded memory blocks per persona
- Creates 4 shared memory blocks for group coordination
- Attaches shared blocks to all agents

**Run once to setup:**
```bash
python create_personas_with_shared_memory.py
```

### 2. **slack_dynamic_persona_integration.py** (MAIN)
**Purpose:** Handle Slack messages and update memory dynamically

**Key features:**
- Receives messages from Slack users
- Routes to correct persona agent
- Extracts preferences from natural language
- Updates dynamic memory blocks
- Syncs to shared group memory
- Generates group trip recommendations

**Usage:**
```python
from slack_dynamic_persona_integration import handle_slack_message_with_updates

result = handle_slack_message_with_updates(slack_user_id, message)
```

### 3. **persona_mapper.py** (UTILITY)
**Purpose:** Map Slack user IDs to persona agents

**Functions:**
- `get_persona_info()` - Get persona details
- `get_agent_id()` - Get Letta agent ID for user
- `get_agent_memory_blocks()` - Get all memory blocks
- `get_personas_by_food_preference()` - Query personas
- `get_personas_by_adventure_level()` - Filter personas

**Usage:**
```python
from persona_mapper import PersonaMapper

mapper = PersonaMapper()
info = mapper.get_persona_info("U09NJC2TVQW")
agent_id = mapper.get_agent_id("U09NJC2TVQW")
```

---

## 👥 The 4 Personas

### 🏔️ Omkar (U09NJC2TVQW)
- **Type:** Adventure Seeker
- **Food:** 🥗 Vegetarian
- **Adventure Level:** 🪂🪂🪂 HIGH
- **Travel Style:** Budget-friendly, eco-lodges
- **Best For:** Mountain treks, high-altitude destinations
- **Letta Agent:** Specialized in adventure planning

### 🍽️ Siva (U09NJH850VC)
- **Type:** Culinary Explorer
- **Food:** 🍖 Non-Vegetarian
- **Adventure Level:** 🪂 LOW
- **Travel Style:** Mid-to-luxury, food-focused
- **Best For:** Coastal destinations, food festivals
- **Letta Agent:** Specialized in culinary experiences

### 🏖️ Tanmay (U09NE2FNMT5)
- **Type:** Digital Nomad
- **Food:** 🥗 Vegetarian (with sweet tooth)
- **Adventure Level:** 🪂🪂 MEDIUM
- **Travel Style:** Beach locations with Wi-Fi
- **Best For:** Island destinations, water sports
- **Letta Agent:** Specialized in work-life balance trips

### 🪂 Jathin (U09NQ133BFW)
- **Type:** Extreme Sports Enthusiast
- **Food:** 🍖 Non-Vegetarian
- **Adventure Level:** 🪂🪂🪂🪂 EXTREME
- **Travel Style:** Adventure hubs, minimal comfort
- **Best For:** Extreme sports destinations
- **Letta Agent:** Specialized in adrenaline experiences

---

## 🧠 Memory Block Architecture

### Three-Tier System

```
TIER 1: BASE BLOCKS (Hardcoded, Immutable)
├── human               → "Name: Omkar. Slack ID: U09NJC2TVQW..."
├── persona            → "I am an adventurous person..."
├── food_preference    → "Vegetarian. Loves Indian cuisine..."
├── adventure_interests → "Trekking, climbing, paragliding..."
├── travel_style       → "Budget-friendly eco-lodges..."
└── trip_biases        → "Mountains, spiritual sites..."

TIER 2: DYNAMIC BLOCKS (Updated from Slack)
├── user_preferences_refined    → Extracted from messages
├── conversation_notes          → Discussion key points
├── travel_constraints          → Budget, dates, season
└── destination_interests       → Specific locations

TIER 3: SHARED BLOCKS (Group Coordination)
├── group_trip_preferences      → All personas' combined prefs
├── group_constraints           → Hard constraints & compromises
├── group_destinations_analysis → Evaluated options
└── group_itinerary_draft       → Final AI-generated itinerary
```

### How It Works

**When user sends Slack message:**
1. Message reaches agent
2. Agent has access to BASE blocks (personality context)
3. Agent processes message
4. System extracts preferences → Updates DYNAMIC blocks
5. Dynamic blocks synced → Updates SHARED blocks
6. All 4 agents now see updated preferences

**When planning group trip:**
1. AI reads all SHARED blocks
2. Considers all 4 personas
3. Balances contradictions (veg/non-veg, budget, adventure level)
4. Generates coordinated itinerary
5. Writes to group_itinerary_draft (visible to all)

---

## 🔄 Data Flow

```
SLACK MESSAGE
    ↓
[User: U09NJC2TVQW | "I want mountains, 50k budget"]
    ↓
persona_mapper (validate & route)
    ↓
Omkar's AGENT
├── Reads BASE blocks (context: vegetarian, adventurous)
├── Processes message with this context
└── Returns response
    ↓
slack_dynamic_persona_integration (update memory)
├── Extracts: destination_interests="mountains"
├── Extracts: travel_constraints="budget: 50k"
└── Updates DYNAMIC blocks
    ↓
sync_to_shared_memory (broadcast to group)
├── Formats: "OMKAR: Vegetarian, mountains, 50k budget"
├── Appends to group_trip_preferences
└── All 4 agents' shared blocks updated
    ↓
SHARED MEMORY NOW CONTAINS
All 4 personas' preferences in one place
```

---

## 🚀 Quick Start

### 1. Setup (First Time Only)
```bash
cd /Users/omkarpodey/travis_ai/letta
python create_personas_with_shared_memory.py
```
✅ Creates agents + shared blocks

### 2. Test
```bash
python slack_dynamic_persona_integration.py
```
✅ Demonstrates full workflow

### 3. Use in Your Code
```python
# Option A: Simple message handling
from slack_dynamic_persona_integration import handle_slack_message_with_updates

result = handle_slack_message_with_updates("U09NJC2TVQW", "Want mountain trek, 50k budget")

# Option B: Advanced control
from slack_dynamic_persona_integration import DynamicPersonaIntegration

integration = DynamicPersonaIntegration()
integration.ensure_dynamic_blocks_exist(agent_id)
integration.update_user_preferences_from_message(slack_user_id, message)
integration.sync_user_to_shared_memory(slack_user_id, "group_trip_preferences")

# Option C: Trip planning
result = integration.handle_group_trip_planning({
    "duration": "7 days",
    "budget_per_person": "50-100k",
    "group_size": 4
})
print(result['recommendation'])
```

---

## 📁 File Organization

```
letta/
├── 🚀 SETUP & INITIALIZATION
│   └── create_personas_with_shared_memory.py
│
├── 🎯 MAIN INTEGRATION
│   ├── slack_dynamic_persona_integration.py     # Primary handler
│   └── persona_mapper.py                         # Utility functions
│
├── 📚 DOCUMENTATION
│   ├── QUICKSTART.md          ← Start here (5 min read)
│   ├── SETUP_SUMMARY.md       ← You are here
│   ├── INTEGRATION_GUIDE.md   ← Deep dive
│   └── PERSONAS_README.md     ← Persona details
│
└── 🔧 LEGACY/OTHER
    ├── create_agent.py        (original agent creation)
    ├── api.py                 (API endpoints)
    └── example_usage.py       (example code)
```

---

## 🎯 Key Concepts

### Concept 1: Base Preferences (Hardcoded)
- Set once at agent creation
- Represent persona's core traits
- Never automatically modified
- Provide context for all interactions

### Concept 2: Dynamic Preferences (From Slack)
- Created on first Slack message
- Updated from conversation
- Specific to current trip planning
- Complementary to base preferences

### Concept 3: Shared Preferences (Group Sync)
- Visible to all 4 agents
- Updated after each Slack message
- Enable group coordination
- Feed into trip planning algorithm

### Concept 4: Memory Block Limits
- Base blocks: ~5000 chars (static)
- Dynamic blocks: ~5000 chars (rotating)
- Shared blocks: ~8000 chars (aggregate)
- Strategy: Keep recent, archive old

---

## 💡 Usage Examples

### Example 1: Get Persona Details
```python
from persona_mapper import PersonaMapper

mapper = PersonaMapper()
info = mapper.get_persona_info("U09NJC2TVQW")

print(info['name'])              # omkar
print(info['food_preference'])   # Vegetarian...
print(info['adventure_interests']) # Trekking...
```

### Example 2: Process Slack Message
```python
from slack_dynamic_persona_integration import handle_slack_message_with_updates

# Omkar sends a message
result = handle_slack_message_with_updates(
    slack_user_id="U09NJC2TVQW",
    message="I'm interested in a 7-day trek in the Himalayas. Budget is 50k per person. Vegetarian meals essential."
)

print(result['persona'])         # omkar
print(result['response'])        # Agent response...
print(result['memory_updated'])  # True
```

### Example 3: Check Memory Status
```python
from slack_dynamic_persona_integration import DynamicPersonaIntegration

integration = DynamicPersonaIntegration()

# View all memory blocks for a user
integration.print_user_memory_status("U09NJC2TVQW")

# Output:
# 🏗️  BASE BLOCKS (6)
# 🔄 DYNAMIC BLOCKS (4)
# 🔗 SHARED BLOCKS (4)
```

### Example 4: Plan a Group Trip
```python
from slack_dynamic_persona_integration import DynamicPersonaIntegration

integration = DynamicPersonaIntegration()

# All 4 users have sent messages and updated preferences
# Now generate coordinated recommendation

result = integration.handle_group_trip_planning({
    "duration": "7 days",
    "budget_per_person": "50-100k",
    "season": "November",
    "group_size": 4
})

if result['success']:
    print(result['recommendation'])
    # Outputs balanced itinerary considering:
    # - 2 vegetarians, 2 non-vegetarians
    # - Adventure levels: extreme, high, medium, low
    # - Budget preferences: all different
```

---

## 🔌 Integration Points

### With Slack Bot
```python
# In your Slack handler
from slack_dynamic_persona_integration import handle_slack_message_with_updates

@app.message(".*")
def handle_message(ack, say, message):
    ack()
    slack_user_id = message['user']
    text = message['text']
    
    result = handle_slack_message_with_updates(slack_user_id, text)
    
    if result['success']:
        say(f"🎭 {result['persona']}: {result['response']}")
        if result['memory_updated']:
            say("✅ Your preferences updated!")
```

### With Web API
```python
# In your Flask/FastAPI app
from flask import Flask, request, jsonify
from slack_dynamic_persona_integration import handle_slack_message_with_updates

@app.route('/chat/<slack_user_id>', methods=['POST'])
def chat(slack_user_id):
    message = request.json.get('message')
    result = handle_slack_message_with_updates(slack_user_id, message)
    return jsonify(result)

@app.route('/trip-plan', methods=['POST'])
def plan_trip():
    from slack_dynamic_persona_integration import DynamicPersonaIntegration
    integration = DynamicPersonaIntegration()
    context = request.json
    result = integration.handle_group_trip_planning(context)
    return jsonify(result)
```

---

## 🧪 Testing Checklist

- [ ] Run `create_personas_with_shared_memory.py` → Check for 4 agents + 4 shared blocks
- [ ] Run `slack_dynamic_persona_integration.py` → Check demo workflow
- [ ] Use `PersonaMapper` to query personas
- [ ] Send test message and verify memory updates
- [ ] Check shared blocks were synced
- [ ] Generate group trip recommendation
- [ ] Verify all 4 personas appear in outputs

---

## 🆘 Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| "Agent ID not found" | Agents not created | Run `create_personas_with_shared_memory.py` |
| "Dynamic blocks not created" | First message handler issue | Check `ensure_dynamic_blocks_exist()` called |
| "Shared memory not syncing" | Block attachment failed | Verify `blocks.attach()` in setup |
| "Import error" | Wrong directory | `cd letta/` before running |
| "API key error" | LETTA_API_KEY not set | `export LETTA_API_KEY='...'` |

---

## 📊 System Stats

- **Personas:** 4
- **Base Memory Blocks per Agent:** 6 (human, persona, food, adventure, travel, biases)
- **Dynamic Memory Blocks per Agent:** 4 (preferences, notes, constraints, interests)
- **Shared Memory Blocks:** 4 (preferences, constraints, analysis, itinerary)
- **Total Agents:** 4
- **Total Shared Blocks:** 4 (accessed by all 4 agents)

---

## 🎓 Learning Path

1. **Start:** Read `QUICKSTART.md` (5 min)
2. **Setup:** Run `create_personas_with_shared_memory.py` (2 min)
3. **Test:** Run `slack_dynamic_persona_integration.py` (1 min)
4. **Deep Dive:** Read `INTEGRATION_GUIDE.md` (15 min)
5. **Reference:** Check `PERSONAS_README.md` for details (10 min)
6. **Deploy:** Integrate into your Slack bot (varies)

---

## ✨ What Makes This Special

✅ **Persistent Personas** - Each person has consistent character across sessions  
✅ **Dynamic Learning** - Preferences refined from conversations  
✅ **Group Coordination** - Shared memory enables compromise finding  
✅ **AI-Powered** - LLM understands context and coordinates  
✅ **Scalable** - Easy to add more personas or shared workflows  

---

**Ready to use?** Start here:
```bash
python create_personas_with_shared_memory.py
```

Then test:
```bash
python slack_dynamic_persona_integration.py
```

Done! 🚀
