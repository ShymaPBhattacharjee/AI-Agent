
import os
from dotenv import load_dotenv
from openai import OpenAI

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


def format_answer(state):

    prompt = f"""
The user asked:
{state["user_request"]}

Relevant Previoius Memories:
{state["memories"]}

Tasks:
{state["tasks"]}

Actions:
{state["actions"]}

Observations:
{state["observations"]}

Intermediate Results:
{state["results"]}

Give the user a natural and concise answer.

Use relevant previous memories when they help answer the user's questions

Do not mention:
- planner
- agent loop
- MCP
- internal state
- tools
- internal reasoning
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

