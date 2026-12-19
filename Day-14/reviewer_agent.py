from openai import OpenAI
from dotenv import load_dotenv
import os
import asyncio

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

def review(
    task,
    code
):

    prompt = f"""
You are a Reviewer Agent.

Review the following solution.

Task:
{task}

Solution:
{code}

Check:

1. Correctness
2. Python syntax
3. Logic
4. Missing issues
5. Possible improvements

Return a concise review.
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