
import asyncio
import os

from pathlib import Path
from dotenv import load_dotenv

# ==========================================
# Import Project Modules
# ==========================================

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
from openai import OpenAI


# ==========================================
# Load Environment Variables
# ==========================================

load_dotenv()

# Read configuration
LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")
MODEL = os.getenv("LLM_MODEL")

# Create one shared LLM client
llm_client = OpenAI(
    base_url=LLM_BASE_URL,
    api_key=LLM_API_KEY
)


# ==========================================
# Main Application
# ==========================================

async def main():

    # Initialize memory database
    create_database()

    client = await connect()

    try:

        # Discover MCP tools
        tools = await discover_tools(client)

        print("\nAvailable Tools")
        print("----------------")

        for tool in tools:
            print(tool.name)

        # Get user input
        user_request = input("\nUser: ").strip()

        if not user_request:
            print("Please enter a valid request.")
            return

        # Run AI Agent
        state = await run_agent_loop(
            user_request,
            planner,
            execute_action,
            format_answer,
            tools,
            client
        )

        # Display final answer
        print("\nFinal Answer:")
        print("---------------")
        print(state["final_answer"])

    finally:

        await disconnect(client)


# ==========================================
# Entry Point
# ==========================================

if __name__ == "__main__":
    asyncio.run(main())
