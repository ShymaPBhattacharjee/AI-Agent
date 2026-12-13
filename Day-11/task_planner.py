
import os

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI


# ==========================================
# Load Environment Variables
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")


# ==========================================
# Configuration
# ==========================================

LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")
MODEL = os.getenv("LLM_MODEL")


if not LLM_API_KEY:
    raise ValueError("LLM_API_KEY is missing.")

if not MODEL:
    raise ValueError("LLM_MODEL is missing.")


# ==========================================
# Initialize LLM Client
# ==========================================

llm_client = OpenAI(
    base_url=LLM_BASE_URL,
    api_key=LLM_API_KEY
)


# ==========================================
# Task Decomposition
# ==========================================

def decompose_task(user_request):

    prompt = f"""
You are an AI task planner.

Break the user's request into smaller executable tasks.

Rules:

1. Create only necessary tasks.
2. Put tasks in execution order.
3. Each task should be a short action.
4. Return one task per line.
5. Do not number the tasks.
6. Do not explain anything.

IMPORTANT:

Return exactly NONE if the request can be answered
without executing an external tool.

Examples:

User: Hi
Output: NONE

User: What is my name?
Output: NONE

User: What am I studying now?
Output: NONE

User: Explain Newton's laws.
Output: NONE

User: What time is it?
Output:
Get the current time

User: Roll a dice.
Output:
Roll a dice

User: Generate a password.
Output:
Generate a password

User Request:
{user_request}

Task Plan:
"""

    response = llm_client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an AI task planner. "
                    "Follow the output format strictly."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0,
        max_completion_tokens=300
    )

    result = response.choices[0].message.content

    if not result:
        return []

    result = result.strip()

    # Handle requests that require no tools
    if result.upper() == "NONE":
        return []

    tasks = []

    for line in result.splitlines():

        line = line.strip()

        if not line:
            continue

        # Remove common list prefixes
        line = line.lstrip("-*0123456789. ").strip()

        if line and line.upper() != "NONE":
            tasks.append(line)

    return tasks
