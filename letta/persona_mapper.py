#!/usr/bin/env python3
"""
Persona Mapper - Maps Slack User IDs to Letta Agent IDs and provides helper functions.
This utility provides quick lookup and retrieval of personas created for each Slack user.
"""

from typing import Dict, Optional, List
from dataclasses import dataclass
import json
import os
from dotenv import load_dotenv
from letta_client import Letta

# Load environment variables
load_dotenv()

@dataclass
class PersonaInfo:
    """Data class to store persona information."""
    slack_id: str
    name: str
    agent_id: str
    food_preference: str
    adventure_interests: str
    travel_style: str
    trip_biases: str


class PersonaMapper:
    """Maps Slack user IDs to Letta agent personas."""
    
    # Hardcoded mapping of Slack IDs to persona names and information
    PERSONA_MAPPING = {
        "U09NJC2TVQW": {
            "name": "omkar",
            "food_preference": "Vegetarian - Indian cuisine and organic foods",
            "adventure_interests": "Trekking, hiking, rock climbing, paragliding - loves adventure sports",
            "travel_style": "Active, immersive, budget-friendly with eco-lodges",
            "trip_biases": "Mountains, high-altitude, monsoon trekking, spiritual sites"
        },
        "U09NJH850VC": {
            "name": "siva",
            "food_preference": "Non-vegetarian - loves seafood, street food, fine dining",
            "adventure_interests": "Food tours, cooking classes, wine tastings, wellness retreats",
            "travel_style": "Mid-to-luxury accommodation, guided tours, culinary experiences",
            "trip_biases": "Coastal destinations, food festivals, agricultural regions"
        },
        "U09NE2FNMT5": {
            "name": "tanmay",
            "food_preference": "Vegetarian - loves fresh fruit, coconut, desserts",
            "adventure_interests": "Water sports (surfing, kayaking, snorkeling), beach volleyball",
            "travel_style": "Beachside with Wi-Fi, boutique hotels, work-life balance",
            "trip_biases": "Tropical beaches, island destinations, water sports, calm environments"
        },
        "U09NQ133BFW": {
            "name": "jathin",
            "food_preference": "Non-vegetarian - high-protein, hearty, energy-dense meals",
            "adventure_interests": "Bungee jumping, skydiving, mountaineering, extreme sports",
            "travel_style": "Adventure-focused, minimal comfort compromise, budget-aware",
            "trip_biases": "Extreme sports destinations, mountainous terrains, world records"
        }
    }
    
    def __init__(self):
        """Initialize the Persona Mapper with API key and project ID."""
        api_key = os.getenv("LETTA_API_KEY")
        PROJECT = os.getenv("PROJECT")
        
        if not api_key:
            raise ValueError("❌ LETTA_API_KEY environment variable not set!")
        if not PROJECT:
            raise ValueError("❌ PROJECT environment variable not set!")
        
        # Initialize Letta client with both token and project
        self.client = Letta(token=api_key, project=PROJECT)
        self.agent_cache: Dict[str, str] = {}  # Cache slack_id -> agent_id mapping
    
    def get_persona_info(self, slack_id: str) -> Optional[Dict]:
        """
        Get persona information for a given Slack user ID.
        
        Args:
            slack_id: The Slack user ID
            
        Returns:
            Dict with persona information or None if not found
        """
        return self.PERSONA_MAPPING.get(slack_id)
    
    def get_persona_name(self, slack_id: str) -> Optional[str]:
        """Get the persona name for a given Slack user ID."""
        info = self.get_persona_info(slack_id)
        return info["name"] if info else None
    
    def get_agent_id(self, slack_id: str) -> Optional[str]:
        """
        Get the Letta agent ID for a given Slack user ID.
        Uses cache to avoid repeated API calls.
        
        Args:
            slack_id: The Slack user ID
            
        Returns:
            The agent ID or None if not found
        """
        # Check cache first
        if slack_id in self.agent_cache:
            return self.agent_cache[slack_id]
        
        # Query Letta API for agents with this Slack ID tag
        try:
            agents = self.client.agents.list(tags=[slack_id])
            if agents and len(agents) > 0:
                agent_id = agents[0].id
                self.agent_cache[slack_id] = agent_id
                return agent_id
        except Exception as e:
            print(f"Error getting agent ID for {slack_id}: {e}")
        
        return None
    
    def get_agent_by_slack_id(self, slack_id: str):
        """
        Get the actual Letta agent object for a given Slack user ID.
        
        Args:
            slack_id: The Slack user ID
            
        Returns:
            The agent object or None if not found
        """
        agent_id = self.get_agent_id(slack_id)
        if agent_id:
            try:
                return self.client.agents.get(agent_id=agent_id)
            except Exception as e:
                print(f"Error getting agent: {e}")
        return None
    
    def get_agent_memory_blocks(self, slack_id: str) -> Optional[List[Dict]]:
        """
        Get memory blocks for a persona by Slack user ID.
        
        Args:
            slack_id: The Slack user ID
            
        Returns:
            List of memory blocks or None if not found
        """
        agent_id = self.get_agent_id(slack_id)
        if not agent_id:
            return None
        
        try:
            blocks_response = self.client.agents.blocks.list(agent_id=agent_id)
            blocks_data = blocks_response.data if hasattr(blocks_response, 'data') else blocks_response
            
            memory_blocks = []
            for block in blocks_data:
                memory_blocks.append({
                    "label": block.label,
                    "value": block.value
                })
            return memory_blocks
        except Exception as e:
            print(f"Error getting memory blocks: {e}")
            return None
    
    def get_all_personas(self) -> Dict[str, Dict]:
        """Get all available personas."""
        return self.PERSONA_MAPPING.copy()
    
    def print_all_personas(self):
        """Print all personas in a formatted way."""
        print("\n" + "=" * 80)
        print("📋 ALL PERSONAS")
        print("=" * 80)
        
        for slack_id, info in self.PERSONA_MAPPING.items():
            print(f"\n🎭 {info['name'].upper()}")
            print(f"   Slack ID: {slack_id}")
            print(f"   🍽️  Food: {info['food_preference']}")
            print(f"   🏃 Adventure: {info['adventure_interests']}")
            print(f"   ✈️  Style: {info['travel_style']}")
            print(f"   🗺️  Trip Biases: {info['trip_biases']}")
            
            # Try to get agent ID
            agent_id = self.get_agent_id(slack_id)
            if agent_id:
                print(f"   ✅ Agent ID: {agent_id}")
            else:
                print(f"   ⚠️  Agent ID: Not created yet")
        
        print("\n" + "=" * 80)
    
    def is_valid_slack_id(self, slack_id: str) -> bool:
        """Check if a Slack ID is registered in our personas."""
        return slack_id in self.PERSONA_MAPPING
    
    def get_personas_by_food_preference(self, preference: str) -> List[str]:
        """
        Get all persona names with a specific food preference.
        
        Args:
            preference: Search term (e.g., 'vegetarian', 'non-vegetarian')
            
        Returns:
            List of persona names matching the preference
        """
        matching = []
        for slack_id, info in self.PERSONA_MAPPING.items():
            if preference.lower() in info['food_preference'].lower():
                matching.append(info['name'])
        return matching
    
    def get_personas_by_adventure_level(self, level: str) -> List[str]:
        """
        Get personas by adventure interest level.
        
        Args:
            level: 'high', 'medium', 'low'
            
        Returns:
            List of matching persona names
        """
        level_keywords = {
            'high': ['VERY interested', 'adrenaline', 'extreme', 'adventure sports'],
            'medium': ['moderately', 'occasional', 'leisurely'],
            'low': ['Not interested', 'prefer', 'enjoy']
        }
        
        matching = []
        keywords = level_keywords.get(level.lower(), [])
        
        for slack_id, info in self.PERSONA_MAPPING.items():
            if any(keyword.lower() in info['adventure_interests'].lower() for keyword in keywords):
                matching.append(info['name'])
        
        return matching


def demo():
    """Demo function to show how to use PersonaMapper."""
    mapper = PersonaMapper()
    
    print("\n🎯 PersonaMapper Demo")
    print("=" * 80)
    
    # Print all personas
    mapper.print_all_personas()
    
    # Get specific persona info
    print("\n\n📌 Getting specific persona info:")
    slack_id = "U09NJC2TVQW"
    info = mapper.get_persona_info(slack_id)
    if info:
        print(f"\nPersona: {info['name']}")
        print(f"Food preference: {info['food_preference']}")
        print(f"Adventure interests: {info['adventure_interests']}")
    
    # Find vegetarians
    print("\n\n🥗 Finding vegetarians:")
    vegetarians = mapper.get_personas_by_food_preference('vegetarian')
    print(f"Vegetarians: {', '.join(vegetarians)}")
    
    # Find high-adventure personas
    print("\n\n🪂 Finding high-adventure personas:")
    high_adventure = mapper.get_personas_by_adventure_level('high')
    print(f"High-adventure personas: {', '.join(high_adventure)}")


if __name__ == "__main__":
    demo()
