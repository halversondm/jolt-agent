# --- 1. Imports ---
import logging
import asyncio
import json

from google.genai import types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from dotenv import load_dotenv

from jolt_agent import agent

APP_NAME = "jolt_spec_agent_app"
USER_ID = "1234"
SESSION_ID = "session1234"

# --- 1. Setup Logging ---
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(name)s - %(message)s'
)

# Session and Runner
session_service = InMemorySessionService()
runner = Runner(agent=agent.root_agent, app_name=APP_NAME, session_service=session_service)

# Agent Interaction
async def call_agent(query):
    content = types.Content(role='user', parts=[types.Part(text=query)])
    events = runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content)

    async for event in events:
        logging.debug(f"DEBUG EVENT: {event}")
        if event.is_final_response() and event.content:
            final_answer = event.content.parts[0].text.strip()
            logging.debug("🟢 FINAL ANSWER\n%s\n", final_answer)

    current_session = await session_service.get_session(app_name=APP_NAME,
                                                        user_id=USER_ID,
                                                        session_id=SESSION_ID)
    stored_output = current_session.state.get(agent.root_agent.output_key)

    # Pretty print if the stored output looks like JSON (likely from output_schema)
    logging.debug(f"--- Session State ['{agent.root_agent.output_key}']: ", end="")
    try:
        # Attempt to parse and pretty print if it's JSON
        parsed_output = json.loads(stored_output)
        logging.debug(json.dumps(parsed_output, indent=2))
    except (json.JSONDecodeError, json.TypeError):
        # Otherwise, print as string
        logging.debug(stored_output)
    logging.debug("-" * 30)

# --- 7. Run Interactions ---
async def main():
    # Create separate sessions for clarity, though not strictly necessary if context is managed
    logging.debug("--- Creating Session ---")
    await session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID)

    logging.debug("--- Testing Agent ---")
    await call_agent("""{
           "input_data":{
    "rating": {
        "primary": {
            "value": 3
        },
        "quality": {
            "value": 3
        }
    }
},
"output_data": {
    "Rating" : 3,
    "SecondaryRatings" : {
        "quality" : {
            "Id" : "quality",
            "Value" : 3,
            "Range" : 5
        }
    },
    "Range" : 5
}
}""")

# --- Run the Agent ---
# Note: In Colab, you can directly use 'await' at the top level.
# If running this code as a standalone Python script, you'll need to use asyncio.run() or manage the event loop.
if __name__ == "__main__":
    load_dotenv()
    asyncio.run(main())