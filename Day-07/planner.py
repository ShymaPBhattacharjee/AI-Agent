
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path
import os

# Load environment variables
load_dotenv()

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY")
)

MODEL = os.getenv("LLM_MODEL")


def choose_tool(user_request):

    planner_prompt = f"""
You are an AI planner.

Select exactly ONE option from the following:

get_current_time
roll_dice
generate_password
none

Rules:
- Current date or time questions -> get_current_time
- Dice rolling requests -> roll_dice
- Secure password requests -> generate_password
- Everything else -> none

Return ONLY the selected option.
Do not call tools.
Do not provide explanations.

User Request:
{user_request}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a text classification assistant. Never use function calling."
            },
            {
                "role": "user",
                "content": planner_prompt
            }
        ],
        temperature=0,
        max_completion_tokens=100
    )

    result = response.choices[0].message.content

    if not result:
        raise ValueError("Planner returned an empty response")

    result = result.strip().lower()

    valid_tools = {
        "get_current_time",
        "roll_dice",
        "generate_password",
        "none"
    }

    if result not in valid_tools:
        raise ValueError(f"Invalid tool selected by planner: {result}")

    return result
