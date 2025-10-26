from letta_client import Letta, MessageCreate, TextContent
import os
import json
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class LettaAgentManager:
    def __init__(self):
        """Initialize the Letta client with API key and project ID from environment."""
        api_key = os.getenv("LETTA_API_KEY")
        PROJECT = os.getenv("PROJECT")
        
        if not api_key:
            raise ValueError("❌ LETTA_API_KEY environment variable not set!")
        if not PROJECT:
            raise ValueError("❌ PROJECT environment variable not set!")
        
        # Initialize Letta client with both token and project
        self.client = Letta(token=api_key, project=PROJECT)
        self.agent_id = None
        self.agent_state = None
    
    def create_agent(self, model: str = "openai/gpt-4.1", 
                    embedding: str = "openai/text-embedding-3-small",
                    memory_blocks: List[Dict[str, str]] = None,
                    tools: List[str] = None) -> str:
        """
        Create a new Letta agent with memory blocks and tools.
        
        Args:
            model: The model to use for the agent
            embedding: The embedding model to use
            memory_blocks: List of memory blocks for the agent
            tools: List of tools available to the agent
            
        Returns:
            str: The agent ID
        """
        if memory_blocks is None:
            memory_blocks = [
                {
                    "label": "human",
                    "value": "Name: Timber. Status: dog. Occupation: building Letta, infrastructure to democratize self-improving superintelligence"
                },
                {
                    "label": "persona", 
                    "value": "I am a self-improving superintelligence. Timber is my best friend and collaborator."
                }
            ]
        
        if tools is None:
            tools = ["web_search", "run_code"]
        
        try:
            self.agent_state = self.client.agents.create(
                model=model,
                embedding=embedding,
                memory_blocks=memory_blocks,
                tools=tools
            )
            self.agent_id = self.agent_state.id
            print(f"✅ Agent created successfully!")
            print(f"Agent ID: {self.agent_id}")
            return self.agent_id
        except Exception as e:
            print(f"❌ Error creating agent: {e}")
            raise
    
    def send_message(self, message: str) -> Dict[str, Any]:
        """
        Send a message to the agent and get the response.
        
        Args:
            message: The message to send to the agent
            
        Returns:
            Dict containing the agent's response
        """
        if not self.agent_id:
            raise ValueError("No agent created. Please create an agent first.")
        
        try:
            response = self.client.agents.messages.create(
                agent_id=self.agent_id,
                messages=[
                    MessageCreate(
                        role="user",
                        content=[
                            TextContent(text=message)
                        ]
                    )
                ]
            )
            print(f"✅ Message sent successfully!")
            return response
        except Exception as e:
            print(f"❌ Error sending message: {e}")
            raise
    
    def get_memory_blocks(self) -> List[Dict[str, str]]:
        """
        Get the current memory blocks of the agent.
        
        Returns:
            List of memory blocks
        """
        if not self.agent_id:
            raise ValueError("No agent created. Please create an agent first.")
        
        try:
            # Get memory blocks for the agent
            response = self.client.agents.blocks.list(agent_id=self.agent_id)
            # Convert to the expected format
            memory_blocks = []
            # Check if response is a list or has a data attribute
            blocks_data = response.data if hasattr(response, 'data') else response
            for block in blocks_data:
                memory_blocks.append({
                    "label": block.label,
                    "value": block.value
                })
            return memory_blocks
        except Exception as e:
            print(f"❌ Error getting memory blocks: {e}")
            raise
    
    def update_memory_block(self, label: str, new_value: str) -> bool:
        """
        Update a specific memory block by label.
        
        Args:
            label: The label of the memory block to update
            new_value: The new value for the memory block
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.agent_id:
            raise ValueError("No agent created. Please create an agent first.")
        
        try:
            # Update the memory block using the modify method
            self.client.agents.blocks.modify(
                agent_id=self.agent_id,
                block_label=label,
                value=new_value
            )
            
            print(f"✅ Memory block '{label}' updated successfully!")
            return True
        except Exception as e:
            print(f"❌ Error updating memory block: {e}")
            return False
    
    def add_memory_block(self, label: str, value: str) -> bool:
        """
        Add a new memory block to the agent.
        Note: This is a simplified implementation. For production use,
        you may need to create the block first and then attach it.
        
        Args:
            label: The label for the new memory block
            value: The value for the new memory block
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.agent_id:
            raise ValueError("No agent created. Please create an agent first.")
        
        try:
            # For now, we'll use the modify method to create a new block
            # This is a simplified approach - in production you might need
            # to create the block first and then attach it
            self.client.agents.blocks.modify(
                agent_id=self.agent_id,
                block_label=label,
                value=value
            )
            
            print(f"✅ Memory block '{label}' added successfully!")
            return True
        except Exception as e:
            print(f"❌ Error adding memory block: {e}")
            return False
    
    def delete_memory_block(self, label: str) -> bool:
        """
        Delete a memory block by label.
        Note: This is a simplified implementation. For production use,
        you may need to use the detach method.
        
        Args:
            label: The label of the memory block to delete
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.agent_id:
            raise ValueError("No agent created. Please create an agent first.")
        
        try:
            # For now, we'll clear the memory block by setting it to empty
            # This is a simplified approach - in production you might need
            # to use the detach method
            self.client.agents.blocks.modify(
                agent_id=self.agent_id,
                block_label=label,
                value=""
            )
            
            print(f"✅ Memory block '{label}' deleted successfully!")
            return True
        except Exception as e:
            print(f"❌ Error deleting memory block: {e}")
            return False
    
    def print_memory_blocks(self):
        """Print all current memory blocks in a formatted way."""
        try:
            memory_blocks = self.get_memory_blocks()
            print("\n📝 Current Memory Blocks:")
            print("-" * 50)
            for i, block in enumerate(memory_blocks, 1):
                print(f"{i}. Label: {block.get('label', 'N/A')}")
                print(f"   Value: {block.get('value', 'N/A')}")
                print()
        except Exception as e:
            print(f"❌ Error printing memory blocks: {e}")

def main():
    """Main function to demonstrate the Letta agent workflow."""
    print("🚀 Starting Letta Agent Workflow")
    print("=" * 50)
    
    # Check for API key
    if not os.getenv("LETTA_API_KEY"):
        print("❌ Error: LETTA_API_KEY environment variable not set!")
        print("Please set your Letta API key:")
        print("export LETTA_API_KEY='your-api-key-here'")
        return
    
    # Initialize the agent manager
    agent_manager = LettaAgentManager()
    
    try:
        # Step 1: Create agent
        print("\n1️⃣ Creating agent...")
        agent_id = agent_manager.create_agent()
        
        # Step 2: Display initial memory blocks
        print("\n2️⃣ Initial memory blocks:")
        agent_manager.print_memory_blocks()
        
        # Step 3: Send a test message
        print("\n3️⃣ Sending test message...")
        response = agent_manager.send_message("What do you know about me?")
        
        # Print the response
        print("\n🤖 Agent Response:")
        print("-" * 30)
        for message in response.messages:
            if message.message_type == "assistant_message":
                print(f"Assistant: {message.content}")
            elif message.message_type == "reasoning_message":
                print(f"Reasoning: {message.reasoning}")
        
        # Step 4: Demonstrate memory management
        print("\n4️⃣ Memory Management Demo:")
        
        # Update existing memory block
        print("\n📝 Updating 'persona' memory block...")
        agent_manager.update_memory_block(
            "persona", 
            "I am an advanced AI assistant. Timber is my best friend and we work together on building amazing technology."
        )
        
        # Add new memory block
        print("\n➕ Adding new memory block...")
        agent_manager.add_memory_block(
            "preferences",
            "I prefer to be helpful, accurate, and friendly in all interactions."
        )
        
        # Show updated memory blocks
        agent_manager.print_memory_blocks()
        
        # Step 5: Test updated agent
        print("\n5️⃣ Testing updated agent...")
        response = agent_manager.send_message("Tell me about yourself and your preferences.")
        
        print("\n🤖 Updated Agent Response:")
        print("-" * 30)
        for message in response.messages:
            if message.message_type == "assistant_message":
                print(f"Assistant: {message.content}")
        
        print("\n✅ Workflow completed successfully!")
        print(f"Agent ID: {agent_id}")
        
    except Exception as e:
        print(f"❌ Error in workflow: {e}")
        raise

if __name__ == "__main__":
    main()