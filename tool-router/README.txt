🎉 COMPOSIO TOOL ROUTER - QUICK START
======================================

STATUS: ✅ FULLY CONFIGURED & WORKING!

🆕 LATEST: Tool discovery FIXED! Notion tools now show up correctly.

WHAT'S CONNECTED
----------------
✅ Slack      - Entity: default_user (ID: ca_5N9XGkMpAnnP)
✅ Notion     - Entity: default_user (ID: ca_fByOW5p5abZ6)
✅ BrightData - Entity: default_user (ID: ca_-5GPVfH_OB5a)

QUICK START (3 STEPS)
---------------------

1. VERIFY CONNECTIONS
   cd /Users/tanmay/Documents/calhacks/tool-router
   source venv/bin/activate
   export COMPOSIO_CACHE_DIR=/Users/tanmay/Documents/calhacks/tool-router/.cache
   python test_connection.py

   Should show: 🎉 All three apps (Slack, Notion, BrightData) are ready!

2. RESTART CLAUDE DESKTOP
   - Quit completely (Cmd+Q)
   - Reopen from Applications
   
   Your Claude Desktop config should have:
   ~/.Library/Application Support/Claude/claude_desktop_config.json
   
   {
     "mcpServers": {
       "composio-tool-router": {
         "command": "/Users/tanmay/Documents/calhacks/tool-router/venv/bin/python",
         "args": ["/Users/tanmay/Documents/calhacks/tool-router/main.py"],
         "env": {
           "COMPOSIO_API_KEY": "your_key_here",
           "COMPOSIO_CACHE_DIR": "/Users/tanmay/Documents/calhacks/tool-router/.cache"
         }
       }
     }
   }

3. TEST IN CLAUDE
   Try: "Check my Slack, Notion, and BrightData connections"
   Then: "List my Slack channels"
   Then: "Scrape https://example.com"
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

🌐 Scrape with BrightData:
   "Scrape https://example.com and show me the content"

🔄 Combined Workflow:
   "Search Google for 'AI news' using BrightData, create a 
    Notion page with the results as a child of 
    2976afec-10f1-80d8-b6db-c60359bddbf0, and send 
    'News summary created' to Slack channel C01234ABC"

FILES IN THIS PROJECT
---------------------
main.py                - MCP server (the core integration)
test_connection.py     - Test all 3 app connections
COMPLETE_GUIDE.txt     - Detailed usage guide
BRIGHTDATA_GUIDE.txt   - BrightData examples & use cases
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
All three apps (Slack, Notion, BrightData) are connected!
Complete automation workflow:
- Scrape data with BrightData
- Store in Notion
- Notify team on Slack

Just restart Claude Desktop and start automating!

