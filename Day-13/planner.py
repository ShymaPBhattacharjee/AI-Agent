import json

from openai import OpenAI
from dotenv import load_dotenv
import os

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

def build_tool_descriptions(tools):

    descriptions = ""

    for tool in tools:

        descriptions += f"""
Tool:
{tool.name}

Description:
{tool.description}

Schema:
{tool.schema}

----------------------------
"""
    # print("Planner Descriptions: "+ descriptions)
    return descriptions

def planner(state, tools):

    # print("Planner State: ", state)
    # print("Planner Tools: ", tools)

    tool_descriptions = build_tool_descriptions(tools)

    prompt = f"""
You are an AI Planner.

Your job is to decide ONLY the next action.

User Request:
{state["user_request"]}

Completed Actions:
{state["actions"]}

Previous Observations:
{state["observations"]}

Available Tools:
{tool_descriptions}

Rules:

1. Choose only ONE next action.
2. Never repeat an action that has already been completed.
3. Use the observations to decide what is still required.
4. If the user's request has been completely satisfied, return FINISH.
5. Return ONLY valid JSON.
6. Do not explain your answer.

Use exactly this format:
{{
    "tool": "tool_name",
    "arguments": {{
        "argument_name": "argument_value"
    }}
}}

For finish:
{{
    "tool": "FINISH",
    "arguments": {{}}
}}

Next Action:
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

    result = (response.choices[0].message.content.strip())
    return json.loads(result)

