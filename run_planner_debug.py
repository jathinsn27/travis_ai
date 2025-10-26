#!/usr/bin/env python3
import os, sys
from pathlib import Path
from dotenv import dotenv_values

project_root = Path("/Users/omkarpodey/travis_ai")
sys.path.insert(0, str(project_root / "letta"))

env_vars = dotenv_values(project_root / ".env")
for key, value in env_vars.items():
    os.environ[key] = str(value)

from dedicated_planner_agent import DedicatedPlannerAgent

print("\n🚀 Real Execution with Debug Info\n")

planner = DedicatedPlannerAgent()
planner.create_planner_agent()

trip_context = {
    "group_size": 4,
    "duration": "7-10 days",
    "budget_per_person": "50-100k",
    "season": "next month",
    "notion_page_id": "2976afec10f180d8b6dbc60359bddbf0",
    "slack_channel": "#new-channel"
}

result = planner.plan_group_trip(trip_context)

if result.get('success'):
    print("\n📊 PLANNING COMPLETED")
    
    exec_results = result.get('execution_results', [])
    successful = [r for r in exec_results if r.get('status') == 'success']
    failed = [r for r in exec_results if r.get('status') == 'error']
    
    print(f"\n   Total MCP Calls: {len(exec_results)}")
    print(f"   ✅ Successful: {len(successful)}")
    print(f"   ❌ Failed: {len(failed)}")
    
    if failed:
        print(f"\n⚠️  TOOL EXECUTIONS FAILED:\n")
    
    for i, r in enumerate(exec_results, 1):
        status_icon = "✅" if r.get('status') == 'success' else "❌"
        print(f"   {status_icon} [{i}] {r.get('action')}: {r.get('status')}")
        if r.get('error'):
            print(f"       └─ Error: {r.get('error')}")
else:
    print(f"\n❌ Planning failed: {result.get('error')}")

planner.cleanup()

