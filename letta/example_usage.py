#!/usr/bin/env python3
"""
Simple example of using the LettaAgentManager class.
This demonstrates the basic workflow of creating an agent, 
sending messages, and managing memory blocks.
"""

from create_agent import LettaAgentManager
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def simple_example():
    """Simple example of using the Letta agent."""
    
    # Check for API key
    if not os.getenv("LETTA_API_KEY"):
        print("❌ Please set your LETTA_API_KEY environment variable")
        print("export LETTA_API_KEY='your-api-key-here'")
        return
    
    # Create agent manager
    agent_manager = LettaAgentManager()
    
    try:
        # Create agent
        print("Creating agent...")
        agent_id = agent_manager.create_agent()
        
        # Send a message
        print("\nSending message...")
        response = agent_manager.send_message("Hello! What's your name?")
        
        # Print response
        for message in response.messages:
            if message.message_type == "assistant_message":
                print(f"Agent: {message.content}")
        
        # Update memory
        print("\nUpdating memory...")
        agent_manager.update_memory_block("persona", "I am a helpful AI assistant.")
        
        # Send another message
        print("\nSending follow-up message...")
        response = agent_manager.send_message("Tell me about yourself.")
        
        for message in response.messages:
            if message.message_type == "assistant_message":
                print(f"Agent: {message.content}")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    simple_example()
