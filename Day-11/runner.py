
import asyncio
import os

from dotenv import load_dotenv

from mcp_client import (
    connect,
    disconnect,
    discover_tools
)

from planner import planner
from executor import execute_action
from loop import run_agent_loop

from memory import create_database
from answer import format_answer


# Load environment variables
load_dotenv()

# Validate configuration
if not os.getenv("LLM_API_KEY"):
    raise ValueError("LLM_API_KEY is missing. Check your .env file.")

if not os.getenv("LLM_MODEL"):
    raise ValueError("LLM_MODEL is missing. Check your .env file.")


async def main():

    # Initialize memory database
    create_database()

    client = await connect()

    try:

        tools = await discover_tools(client)

        print("\nAvailable Tools")
        print("----------------")

        for tool in tools:
            print(tool.name)

        user_request = input("\nUser: ")

        state = await run_agent_loop(
            user_request,
            planner,
            execute_action,
            format_answer,
            tools,
            client
        )

        print("\nFinal Answer:")
        print("---------------")
        print(state["final_answer"])

    finally:
        await disconnect(client)


if __name__ == "__main__":
    asyncio.run(main())
