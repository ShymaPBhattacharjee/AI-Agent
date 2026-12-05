
import asyncio
from openai import OpenAI
from dotenv import load_dotenv
import os

# Load Configuration
load_dotenv()

# Create AI Client
llm_client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY")
)

MODEL = os.getenv("LLM_MODEL")

from mcp_client import (
    connect,
    disconnect,
    discover_tools,
    execute_tool
)


# Step 1: Build Tool Descriptions
def build_tool_descriptions(tools):

    descriptions = ""

    for tool in tools:

        descriptions += f"""
Tool: {tool.name}
Description: {tool.description}
----------------------------------
"""

    return descriptions


# Step 2: Planner
def planner(user_request, tools):

    tool_descriptions = build_tool_descriptions(tools)

    prompt = f"""
You are an AI planner.

Available tools:
{tool_descriptions}

Instructions:
1. Select the best tool for the user's request.
2. Reply ONLY with the tool name.
3. Do not explain.
4. Do not return anything other than an available tool name.

User Request: {user_request}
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

    tool_name = response.choices[0].message.content

    return tool_name.strip()


# Step 3: Main Agent
async def main():

    mcp = await connect()

    try:

        # Discover MCP Tools
        tools = await discover_tools(mcp)

        print("\nAvailable Tools")
        print("----------------")

        for tool in tools:
            print(tool.name)

        # Get User Input
        user_request = input("\nUser: ")

        # Planner selects the tool
        tool_name = planner(user_request, tools)

        print("\nPlanner Selected:", tool_name)

        # Execute selected MCP tool
        result = await execute_tool(
            mcp,
            tool_name
        )

        print("\nTool Result:")

        for content in result.content:
            if content.type == "text":
                print(content.text)

    finally:
        await disconnect(mcp)


if __name__ == "__main__":
    asyncio.run(main())
