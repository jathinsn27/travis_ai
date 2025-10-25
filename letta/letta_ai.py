from letta_client import Letta
import os
client = Letta(token=os.getenv("LETTA_API_KEY"))

response = client.agents.messages.create(
    agent_id=agent_state.id,
    messages=[
        {
            "role": "user",
            "content": "What do you know about me?"
        }
    ]
)
for message in response.messages:
    print(message)