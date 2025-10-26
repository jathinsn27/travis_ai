#!/usr/bin/env python3
"""Test Composio connections"""
import os
import sys
from pathlib import Path

# Load .env
env_file = Path(__file__).parent / '.env'
if env_file.exists():
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

from composio import Composio

api_key = os.getenv("COMPOSIO_API_KEY")
if not api_key:
    print("❌ COMPOSIO_API_KEY not set")
    sys.exit(1)

composio = Composio(api_key=api_key)
response = composio.connected_accounts.list()

print("=" * 60)
print("CONNECTED ACCOUNTS")
print("=" * 60)

accounts = list(response.items) if hasattr(response, 'items') else []

for acc in accounts:
    app_name = acc.toolkit.slug if hasattr(acc, 'toolkit') else 'unknown'
    user_id = acc.model_extra.get('user_id') if hasattr(acc, 'model_extra') else 'unknown'
    
    print(f"\nApp: {app_name.upper()}")
    print(f"  ID: {acc.id}")
    print(f"  Status: {acc.status}")
    print(f"  Entity/User: {user_id}")

# Check for Slack, Notion, and BrightData with default_user
slack_accounts = [
    acc for acc in accounts
    if hasattr(acc, 'toolkit') and acc.toolkit.slug.upper() == 'SLACK'
    and hasattr(acc, 'model_extra') and acc.model_extra.get('user_id') == 'default_user'
]

notion_accounts = [
    acc for acc in accounts
    if hasattr(acc, 'toolkit') and acc.toolkit.slug.upper() == 'NOTION'
    and hasattr(acc, 'model_extra') and acc.model_extra.get('user_id') == 'default_user'
]

brightdata_accounts = [
    acc for acc in accounts
    if hasattr(acc, 'toolkit') and acc.toolkit.slug.upper() == 'BRIGHTDATA'
    and hasattr(acc, 'model_extra') and acc.model_extra.get('user_id') == 'default_user'
]

print("\n" + "=" * 60)
print("CONNECTION STATUS for default_user")
print("=" * 60)

if slack_accounts:
    print(f"✅ SLACK CONNECTED")
    print(f"   Account ID: {slack_accounts[0].id}")
else:
    print("❌ SLACK NOT CONNECTED")

if notion_accounts:
    print(f"✅ NOTION CONNECTED")
    print(f"   Account ID: {notion_accounts[0].id}")
else:
    print("❌ NOTION NOT CONNECTED")

if brightdata_accounts:
    print(f"✅ BRIGHTDATA CONNECTED")
    print(f"   Account ID: {brightdata_accounts[0].id}")
else:
    print("❌ BRIGHTDATA NOT CONNECTED")

print()
connected_count = len([x for x in [slack_accounts, notion_accounts, brightdata_accounts] if x])
if connected_count == 3:
    print("🎉 All three apps (Slack, Notion, BrightData) are ready!")
    print("You can now use all tools in Claude Desktop!")
elif connected_count > 0:
    print(f"✅ {connected_count}/3 apps connected and ready to use!")
else:
    print("⚠️  Connect apps at: https://app.composio.dev/apps")

