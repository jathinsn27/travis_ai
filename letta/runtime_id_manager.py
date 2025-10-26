#!/usr/bin/env python3
"""
Runtime ID Manager

Manages persisting and retrieving agent IDs at runtime to avoid creating duplicate agents.
Updates runtime_ids.json whenever agents are created or destroyed.
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any


class RuntimeIDManager:
    """Manages runtime agent IDs persistence."""
    
    def __init__(self, runtime_ids_path: Optional[str] = None):
        """Initialize the manager with path to runtime_ids.json."""
        if runtime_ids_path is None:
            # Default to letta folder
            runtime_ids_path = os.path.join(
                os.path.dirname(__file__), 
                "runtime_ids.json"
            )
        
        self.runtime_ids_path = runtime_ids_path
        self.data = self._load_runtime_ids()
    
    def _load_runtime_ids(self) -> Dict[str, Any]:
        """Load runtime IDs from file."""
        try:
            if os.path.exists(self.runtime_ids_path):
                with open(self.runtime_ids_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"⚠️  Error loading runtime_ids.json: {e}")
        
        # Return default structure if file doesn't exist
        return {
            "chat_agent_id": None,
            "planner_agent_id": None,
            "persona_agents": {},
            "last_updated": None
        }
    
    def _save_runtime_ids(self):
        """Persist runtime IDs to file."""
        try:
            self.data["last_updated"] = datetime.now().isoformat()
            with open(self.runtime_ids_path, 'w') as f:
                json.dump(self.data, f, indent=2)
            print(f"✅ Runtime IDs saved to {self.runtime_ids_path}")
        except Exception as e:
            print(f"❌ Error saving runtime_ids.json: {e}")
    
    def get_planner_agent_id(self) -> Optional[str]:
        """Get the stored planner agent ID."""
        return self.data.get("planner_agent_id")
    
    def set_planner_agent_id(self, agent_id: str):
        """Set and persist the planner agent ID."""
        self.data["planner_agent_id"] = agent_id
        self._save_runtime_ids()
        print(f"🔧 Planner agent ID updated: {agent_id}")
    
    def get_chat_agent_id(self) -> Optional[str]:
        """Get the stored chat agent ID."""
        return self.data.get("chat_agent_id")
    
    def set_chat_agent_id(self, agent_id: str):
        """Set and persist the chat agent ID."""
        self.data["chat_agent_id"] = agent_id
        self._save_runtime_ids()
        print(f"🔧 Chat agent ID updated: {agent_id}")
    
    def get_persona_agent_id(self, persona_key: str) -> Optional[str]:
        """Get a persona agent ID."""
        persona_agents = self.data.get("persona_agents", {})
        return persona_agents.get(persona_key)
    
    def get_all_persona_agents(self) -> Dict[str, str]:
        """Get all persona agent IDs."""
        return self.data.get("persona_agents", {})
    
    def set_persona_agent_id(self, persona_key: str, agent_id: str):
        """Set and persist a persona agent ID."""
        if "persona_agents" not in self.data:
            self.data["persona_agents"] = {}
        
        self.data["persona_agents"][persona_key] = agent_id
        self._save_runtime_ids()
        print(f"🔧 Persona agent ID updated: {persona_key} → {agent_id}")
    
    def clear_planner_agent_id(self):
        """Clear the planner agent ID (when creating new one)."""
        self.data["planner_agent_id"] = None
        self._save_runtime_ids()
        print(f"🔧 Planner agent ID cleared")
    
    def print_status(self):
        """Print current runtime IDs status."""
        print("\n" + "="*70)
        print("📊 RUNTIME ID STATUS")
        print("="*70)
        print(f"Chat Agent: {self.data.get('chat_agent_id', 'NOT SET')}")
        print(f"Planner Agent: {self.data.get('planner_agent_id', 'NOT SET')}")
        print(f"\nPersona Agents:")
        for persona, agent_id in self.data.get("persona_agents", {}).items():
            print(f"  {persona}: {agent_id}")
        print(f"\nLast Updated: {self.data.get('last_updated', 'NEVER')}")
        print("="*70 + "\n")


if __name__ == "__main__":
    # Test the manager
    manager = RuntimeIDManager()
    manager.print_status()
