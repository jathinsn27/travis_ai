🎉 COMPOSIO TOOL ROUTER - QUICK START
======================================

STATUS: ✅ FULLY CONFIGURED & WORKING!

WHAT'S CONNECTED
----------------
✅ Slack      - Entity: default_user
✅ Notion     - Entity: default_user

QUICK START (3 STEPS)
---------------------

1. VERIFY CONNECTIONS
   cd /Users/omkarpodey/travis_ai/tool-router
   python test_connection.py

   Should show: 🎉 All two apps (Slack, Notion) are ready!

2. RESTART CLAUDE DESKTOP
   - Quit completely (Cmd+Q)
   - Reopen from Applications
   
   Your Claude Desktop config should have:
   ~/.Library/Application Support/Claude/claude_desktop_config.json
   
   {
     "mcpServers": {
       "composio-tool-router": {
         "command": "/path/to/python",
         "args": ["/path/to/main.py"],
         "env": {
           "COMPOSIO_API_KEY": "your_key_here",
           "COMPOSIO_CACHE_DIR": "/path/to/.cache"
         }
       }
     }
   }

3. TEST IN CLAUDE
   Try: "Check my Slack and Notion connections"
   Then: "List my Slack channels"
   Then: "Create a Notion page called 'Test'"

EXAMPLE WORKFLOWS
-----------------

📝 Create Notion Page:
   IMPORTANT: Notion pages need a parent ID!
   
   Step 1: "Show me all pages in my Notion workspace"
   Step 2: "Create a Notion page called 'Meeting Notes' 
            as a child of page [ID-from-step-1]"

📨 Send Slack Message:
   "Send 'Hello!' to Slack channel C01234ABC"
   (Use Channel ID, not #name - ask Claude to list channels first)

🔄 Combined Workflow:
   "Create a Notion page called 'Team Updates'
    as a child of [parent-page-id], then send 
    'Page created' to Slack channel C01234ABC"

FILES IN THIS PROJECT
---------------------
main.py                - MCP server (the core integration)
test_connection.py     - Test all app connections
COMPLETE_GUIDE.txt     - Detailed usage guide
NOTION_GUIDE.txt       - Notion-specific guide
YOUR_NOTION_PAGE.txt   - Your specific Notion page setup
AUTHENTICATION.txt     - Auth troubleshooting
README.txt             - This file

TROUBLESHOOTING
---------------
Check connections: python test_connection.py
Check logs: tail -f ~/Library/Logs/Claude/mcp*.log
Reconnect: https://app.composio.dev/apps

MORE INFO
---------
See COMPLETE_GUIDE.txt for:
- Detailed examples
- All available actions
- Tips & best practices
- Full troubleshooting guide

🚀 YOU'RE READY TO GO!
----------------------
All apps (Slack, Notion) are connected!
Complete automation workflow:
- Create and update Notion pages
- Send Slack notifications
- Automate team workflows

Just restart Claude Desktop and start automating!

