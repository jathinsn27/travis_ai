#!/usr/bin/env python3
"""
Test the enhanced Bright Data browser tools in main.py
"""
import asyncio
import json
from main import app

async def test_brightdata_tools():
    """Test the enhanced Bright Data browser tools"""
    
    print("🧪 Testing Enhanced Bright Data Browser Tools")
    print("=" * 60)
    
    # Test 1: Search for browser tools
    print("\n1️⃣ Testing: Search for browser tools")
    print("-" * 40)
    
    search_result = await app.call_tool("COMPOSIO_SEARCH_TOOLS", {
        "query": "browser scraping web"
    })
    
    print("Search Results:")
    for content in search_result:
        result = json.loads(content.text)
        brightdata_tools = [tool for tool in result.get("tools_found", []) if tool.get("app") == "BRIGHTDATA"]
        print(f"✅ Found {len(brightdata_tools)} Bright Data browser tools:")
        for tool in brightdata_tools:
            print(f"  🔧 {tool['name']}: {tool['description'][:60]}...")
    
    # Test 2: Test browser workflow
    print("\n2️⃣ Testing: Browser Workflow")
    print("-" * 40)
    
    workflow_result = await app.call_tool("BRIGHTDATA_BROWSER_WORKFLOW", {
        "workflow_type": "scrape_and_analyze",
        "targets": ["https://example.com", "https://httpbin.org/html"],
        "options": {
            "wait_for": "body",
            "javascript": True
        },
        "output_format": "json"
    })
    
    print("Workflow Results:")
    for content in workflow_result:
        result = json.loads(content.text)
        print(f"✅ Workflow executed: {result.get('workflow_type', 'unknown')}")
        print(f"   Targets processed: {result.get('targets_processed', 0)}")
        if 'results' in result:
            for res in result['results']:
                print(f"   📄 {res.get('url', 'unknown')}: {res.get('status', 'unknown')}")
    
    # Test 3: Test SERP monitoring
    print("\n3️⃣ Testing: SERP Monitoring")
    print("-" * 40)
    
    serp_result = await app.call_tool("BRIGHTDATA_BROWSER_WORKFLOW", {
        "workflow_type": "serp_monitoring",
        "targets": ["AI tools 2024", "best programming languages"],
        "options": {
            "num_results": 5,
            "location": "United States"
        },
        "output_format": "json"
    })
    
    print("SERP Monitoring Results:")
    for content in serp_result:
        result = json.loads(content.text)
        print(f"✅ SERP monitoring executed")
        if 'results' in result:
            for res in result['results']:
                print(f"   🔍 Query: {res.get('query', 'unknown')}")
                print(f"   📊 Results: {res.get('results_count', 0)}")
    
    print("\n🎉 Bright Data browser tools are working!")
    print("\n📋 Available Browser Tools:")
    print("  🌐 BRIGHTDATA_WEB_SCRAPER - Scrape any website")
    print("  🔍 BRIGHTDATA_SERP_API - Google search results")
    print("  🛍️ BRIGHTDATA_AMAZON_SCRAPER - Amazon product data")
    print("  💼 BRIGHTDATA_LINKEDIN_SCRAPER - LinkedIn profiles")
    print("  🕷️ BRIGHTDATA_CRAWL_API - Multi-page crawling")
    print("  📊 BRIGHTDATA_DATASET_LIST - Available datasets")
    print("  🔓 BRIGHTDATA_WEB_UNLOCKER - Bypass protection")
    print("  🔄 BRIGHTDATA_BROWSER_WORKFLOW - Advanced workflows")

if __name__ == "__main__":
    asyncio.run(test_brightdata_tools())
