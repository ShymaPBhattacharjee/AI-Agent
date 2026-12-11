
from config import llm_client, LLM_MODEL


def decompose_task(user_request):

    prompt = f"""
You are an expert AI task planner.

Break the user's request into smaller,
independent tasks.

Rules:

1. Identify every requirement in the request.
2. Create only necessary tasks.
3. Maintain the original execution order.
4. Each task must represent one clear action.
5. Separate MCP-related actions from general
   knowledge and explanation tasks.
6. Do not invent additional tasks.
7. Return one task per line.
8. Do not number the tasks.
9. Do not explain anything.
10. Never return an empty response.

User Request:

{user_request}

Tasks:
"""

    response = llm_client.chat.completions.create(

        model=LLM_MODEL,

        messages=[

            {
                "role": "system",
                "content": (
                    "You are an expert AI task decomposition system."
                )
            },

            {
                "role": "user",
                "content": prompt
            }

        ],

        temperature=0,

        max_completion_tokens=500

    )

    result = response.choices[0].message.content

    if not result or not result.strip():

        return [user_request]

    tasks = []

    for line in result.splitlines():

        line = line.strip()

        if not line:
            continue

        # Remove common numbering and bullet formats
        line = line.lstrip("-*• ").strip()

        if line and line[0].isdigit():

            import re

            line = re.sub(
                r"^\d+[\.\)]\s*",
                "",
                line
            )

        if line:
            tasks.append(line)

    # Avoid excessive task generation
    tasks = tasks[:8]

    if not tasks:
        return [user_request]

    return tasks
