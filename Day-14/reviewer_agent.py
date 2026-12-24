
import json
import re

from openai import OpenAI
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Read configuration
LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")
MODEL = os.getenv("LLM_MODEL")

# Validate configuration
if not LLM_API_KEY:
    raise ValueError("LLM_API_KEY is missing.")

if not MODEL:
    raise ValueError("LLM_MODEL is missing.")

# Create LLM client
llm_client = OpenAI(
    base_url=LLM_BASE_URL,
    api_key=LLM_API_KEY
)


def review(task, code):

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

Return ONLY valid JSON.

Use exactly this format:

{{
    "status": "approved",
    "feedback": "The solution is correct"
}}

OR

{{
    "status": "needs_revision",
    "feedback": "Explain what needs to be changed."
}}

Use "approved" only when the solution is acceptable.

Use "needs_revision" only when the solution requires correction.
"""

    response = llm_client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    # Extract response
    result = response.choices[0].message.content

    # Debugging
    print("\nReviewer Raw Response:")
    print(repr(result))

    if not result:
        raise ValueError("Reviewer returned an empty response.")

    result = result.strip()

    # Remove Markdown code fences
    result = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        result,
        flags=re.IGNORECASE
    )

    # Parse JSON
    try:
        review_result = json.loads(result)
    except json.JSONDecodeError:
        raise ValueError(
            f"Invalid JSON returned by Reviewer:\n{result}"
        )

    # Validate response
    if review_result.get("status") not in [
        "approved",
        "needs_revision"
    ]:
        raise ValueError(
            f"Invalid review status: {review_result.get('status')}"
        )

    if not isinstance(review_result.get("feedback"), str):
        raise ValueError("Invalid review feedback.")

    return review_result
