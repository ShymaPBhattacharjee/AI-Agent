
import os
from dotenv import load_dotenv
from openai import OpenAI
from state import get_pending_tasks

load_dotenv()

LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")
MODEL = os.getenv("LLM_MODEL")

llm_client = OpenAI(
    base_url=LLM_BASE_URL,
    api_key=LLM_API_KEY
)


def build_tool_descriptions(tools):
    descriptions = ""

    for tool in tools:
        descriptions += f"""
Tool: {tool.name}
Description: {tool.description}
----------------------------
"""

    return descriptions


def planner(state, tools):

    tool_descriptions = build_tool_descriptions(tools)

    pending_tasks = get_pending_tasks(state)

    prompt = f"""
You are an AI task planner.

Your job is to select the next pending task
and the best tool to complete it.

User Request:
{state["user_request"]}

Relevant Previous Memories:
{state["memories"]}

Pending Tasks:
{pending_tasks}

Completed Actions:
{state["actions"]}

Observations:
{state["observations"]}

Intermediate Results:
{state["results"]}

Available Tools:
{tool_descriptions}

Rules:

1. Select only ONE pending task.
2. Copy the task EXACTLY from the pending task list.
3. Do not change the task wording.
4. Do not select a completed task.
5. Use previous observations and relevant memories.
6. Select the best available tool.
7. Consider previous observations and results.
8. If an action failed, reconsider the task.
9. If no pending tasks remain, return ONLY:
FINISH

10. Otherwise, return exactly two lines:

TASK: <exact pending task>
TOOL: <tool_name>

11. Do not explain anything.

12. IF the request can be answered directly using conversational memory, 
standard knowledge, or if tasks list is empty/NONE, respond ONLY with: FINISH

Next Decision:
"""

    response = llm_client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are an AI task planner."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0,
        max_completion_tokens=300
    )

    return response.choices[0].message.content.strip()

