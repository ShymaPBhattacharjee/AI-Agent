from openai import OpenAI
from dotenv import load_dotenv
import os
import asyncio

from planner import planner
from executor import execute_action
from loop import run_agent_loop

from mcp_manager import (
    create_tool_registry,
    close_servers
)

servers = [
    "time-mcp-server/server.py",
    # "weather-mcp-server/server.py"
    "http://127.0.0.1:8000/mcp"
]

# Load environment variables first
load_dotenv()

# Read configuration
LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")
MODEL = os.getenv("LLM_MODEL")

# Validate configuration
if not LLM_API_KEY:
    raise ValueError("LLM_API_KEY is missing. Check your .env file.")

if not MODEL:
    raise ValueError("LLM_MODEL is missing. Check your .env file.")

# Create one shared LLM client
llm_client = OpenAI(
    base_url=LLM_BASE_URL,
    api_key=LLM_API_KEY
)



def format_answer(state):

    prompt = f"""
The user asked:

{state["user_request"]}

Actions performed:

{state["actions"]}

Observations:

{state["observations"]}

Answer the user naturally.

Do not mention internal planning.
Do not mention state.
Do not mention tools.
"""

    response = llm_client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0,
        max_completion_tokens=300
    )

    return response.choices[0].message.content.strip()


async def main():
    
    clients, tool_registry = (
    await create_tool_registry(servers)
    )
    
    # print("tool_registry:", tool_registry)

    # Build the tool list from the registry
    tools =  [
        entry["tool"]
        for entry in tool_registry.values()
    ]

    # client = await connect()

    try:

        # tools = await discover_tools(client)

        print("\nAvailable Tools")
        print("----------------")

        for tool in tools:
            print(tool.name)

        user_request = input("\nUser: ")

        #  Then pass 
        state = await run_agent_loop(
                user_request,
                planner,
                execute_action,
                format_answer,
                tools,
                tool_registry
            )

        print("\nFinal Answer:")
        print("---------------")
        print(state["final_answer"])

    finally:
        await close_servers(clients)


if __name__ == "__main__":
    asyncio.run(main())
