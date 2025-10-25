#!/usr/bin/env python3
"""
Simple test script for the Letta Agent API
"""

import requests
import json

def test_api(base_url="http://localhost:8000"):
    """Test the API endpoints"""
    print("🧪 Testing Letta Agent API")
    print("=" * 40)
    
    # Test 1: Health check
    print("\n1️⃣ Testing health check...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")
    
    # Test 2: Slack URL verification
    print("\n2️⃣ Testing Slack URL verification...")
    try:
        challenge_data = {
            "type": "url_verification",
            "challenge": "test_challenge_12345"
        }
        response = requests.post(
            f"{base_url}/conversation",
            json=challenge_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("challenge") == "test_challenge_12345":
                print("✅ Slack URL verification working")
            else:
                print(f"❌ URL verification failed: {data}")
        else:
            print(f"❌ URL verification failed: {response.status_code}")
    except Exception as e:
        print(f"❌ URL verification error: {e}")
    
    # Test 3: Direct conversation
    print("\n3️⃣ Testing direct conversation...")
    try:
        conversation_data = {
            "message": "Hello! Can you help me with Python programming?"
        }
        response = requests.post(
            f"{base_url}/conversation",
            json=conversation_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            if "response" in data:
                print("✅ Direct conversation working")
                print(f"   Response: {data['response'][:100]}...")
            else:
                print(f"❌ Direct conversation failed: {data}")
        else:
            print(f"❌ Direct conversation failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Direct conversation error: {e}")
    
    # Test 4: Simple greeting filtering
    print("\n4️⃣ Testing simple greeting filtering...")
    try:
        greeting_data = {
            "message": "hi"
        }
        response = requests.post(
            f"{base_url}/conversation",
            json=greeting_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "filtered":
                print("✅ Simple greeting correctly filtered")
            else:
                print(f"❌ Simple greeting should have been filtered: {data}")
        else:
            print(f"❌ Simple greeting test failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Simple greeting test error: {e}")
    
    print("\n🎉 API testing completed!")

def main():
    """Main function"""
    import sys
    
    if len(sys.argv) > 1:
        base_url = sys.argv[1]
    else:
        base_url = "http://localhost:8000"
    
    test_api(base_url)

if __name__ == "__main__":
    main()
