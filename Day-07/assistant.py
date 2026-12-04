
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path
import os

from planner import choose_tool

from tools import (
    get_current_time,
    roll_dice,
    generate_password
)

# Load configuration
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

# Initialize Groq client
client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY")
)

MODEL = os.getenv("LLM_MODEL")


def generate_response(user_input, tool_result=None):

    # If a tool was executed, use its result
    if tool_result is not None:

        prompt = f"""
The user asked:
{user_input}

The tool returned:
{tool_result}

Answer the user naturally using the tool result.
Do not invent additional information.
"""

    # If no tool was executed, answer directly
    else:

        prompt = user_input

    response = client.chat.completions.create(

        model=MODEL,

        messages=[
            {
                "role": "system",
                "content": "You are a helpful AI assistant. Answer clearly and accurately."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0,
        max_completion_tokens=300
    )

    return response.choices[0].message.content


def execute_tool(tool):

    if tool == "get_current_time":
        return get_current_time()

    elif tool == "roll_dice":
        return roll_dice()

    elif tool == "generate_password":
        return generate_password()

    return None


print("=" * 45)
print("           My AI Assistant")
print("=" * 45)

while True:

    user_input = input("\nYou : ").strip()

    if not user_input:
        continue

    if user_input.lower() == "quit":
        print("\nAI : Goodbye! Have a great day.")
        break

    try:

        # Step 1: Planner selects a tool
        tool = choose_tool(user_input)

        print(f"\n[Planner selected: {tool}]")

        # Step 2: Execute selected tool
        result = execute_tool(tool)

        if result is not None:
            print(f"[Tool Result: {result}]")

        # Step 3: Generate final response
        answer = generate_response(user_input, result)

        print("\nAI :", answer)

    except Exception as e:

        print("\nError:", str(e))
