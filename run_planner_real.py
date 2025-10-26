#!/usr/bin/env python3
"""Run planner agent with real Notion/Slack execution"""

import os
import sys
from pathlib import Path
from dotenv import dotenv_values

project_root = Path("/Users/omkarpodey/travis_ai")
sys.path.insert(0, str(project_root / "letta"))

# Load env
env_vars = dotenv_values(project_root / ".env")
for key, value in env_vars.items():
    os.environ[key] = str(value)

print("\n" + "="*70)
print("🚀 REAL EXECUTION: Planner → Notion + Slack (NO MOCKS)")
print("="*70)

from dedicated_planner_agent import DedicatedPlannerAgent

print("\n🔌 Initializing planner with MCP tool-router...")
try:
    planner = DedicatedPlannerAgent()
    print("✅ Planner ready with MCP!")
except Exception as e:
    print(f"❌ MCP initialization failed: {e}")
    sys.exit(1)

print("\n🤖 Creating planner agent in Letta...")
planner.create_planner_agent()
print(f"✅ Agent ID: {planner.planner_agent_id}")

trip_context = {
    "group_size": 4,
    "duration": "7-10 days",
    "budget_per_person": "50-100k",
    "season": "next month",
    "notion_page_id": "2976afec10f180d8b6dbc60359bddbf0",
    "slack_channel": "C04H0L4FB"  # #new-channel
}

print("\n" + "="*70)
print("🎯 EXECUTING - REAL DATA")
print("="*70)

result = planner.plan_group_trip(trip_context)

print("\n" + "="*70)
print("📊 FINAL RESULTS")
print("="*70)

if result.get('success'):
    exec_results = result.get('execution_results', [])
    print(f"\n✅ SUCCESS! Executed {len(exec_results)} MCP calls\n")
    
    for i, r in enumerate(exec_results, 1):
        icon = "✅" if r.get('status') == 'success' else "❌"
        print(f"   {icon} [{i}] {r.get('action')}: {r.get('status')}")
    
    notion_count = len([r for r in exec_results if 'append' in r.get('action', '')])
    slack_count = len([r for r in exec_results if 'slack' in r.get('action', '')])
    
    print(f"\n🎉 COMPLETE!")
    print(f"   ✅ {notion_count} chunks written to Notion")
    print(f"   ✅ {slack_count} message(s) sent to Slack #new-channel")
    print(f"\n📄 Notion page: https://www.notion.so/2976afec10f180d8b6dbc60359bddbf0")
else:
    print(f"\n❌ Failed: {result.get('error')}")

planner.cleanup()
print("\n✅ Done!")

