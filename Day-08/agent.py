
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


def generate_response(user_request, tool_result):

    # Extract actual text from MCP response
    result_text = "\n".join(
        content.text
        for content in tool_result.content
        if content.type == "text"
    )

    prompt = f"""
The user asked: {user_request}

The tool returned: {result_text}

You are a helpful AI assistant.

Instructions:
1. Answer the user's original question directly.
2. Use the tool result as the factual source.
3. Convert raw output into a natural conversational response.
4. Never ask for clarification if the tool result already answers the question.
5. Do not mention internal tools or processing.
6. Keep the response concise.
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


    prompt = """ 
The user asked: {user_request}

The tool returned: {tool_result}

Respond directly to the user in a natural, conversational way.

Use the tool result as the factual source.
Transform raw tool output into a human-friendly answer.
Do not simply copy raw values when a natural sentence would be better.
Do not add information that is not needed to answer the request.
Do not mention tools, internal processing, planning, or reasoning.
Keep the response concise.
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
    return response.choices[0].message.content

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

        # Tep 5: Execute selected MCP tool
        tool_result = await execute_tool(
            mcp,
            tool_name
        )

        print("\nTool Result:")

        for content in tool_result.content:
            if content.type == "text":
                print(content.text)

        # Step 6: Generate a natural language response

        final_answer = generate_response(user_request, tool_result)

        print()
        print(final_answer)

    finally:
        await disconnect(mcp)


if __name__ == "__main__":
    asyncio.run(main())
