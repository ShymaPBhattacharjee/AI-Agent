
import json

from config import llm_client, LLM_MODEL


def format_answer(state):

    prompt = f"""
You are a helpful AI assistant.

Your responsibility is to provide the final answer
to the user's original request.

USER REQUEST:

{state["user_request"]}

PLANNED TASKS:

{json.dumps(state["tasks"], indent=2, default=str)}

EXECUTED ACTIONS:

{json.dumps(state["actions"], indent=2, default=str)}

OBSERVATIONS:

{json.dumps(state["observations"], indent=2, default=str)}

INTERMEDIATE RESULTS:

{json.dumps(state["results"], indent=2, default=str)}

INSTRUCTIONS:

1. Answer the original user request completely.

2. Combine MCP tool outputs and LLM-generated
   intermediate responses.

3. Use your general knowledge to provide additional
   explanations where necessary.

4. Preserve the actual values returned by MCP tools.

5. Never invent tool execution results.

6. If a task failed, clearly mention that it could
   not be completed.

7. Do not expose internal implementation details.

8. Do not mention:
   - Planner
   - Agent loop
   - Internal state
   - Internal reasoning
   - MCP implementation
   - Tool execution architecture

9. Use a natural, concise and readable response.

10. Do not repeat the same information unnecessarily.

FINAL ANSWER:
"""

    response = llm_client.chat.completions.create(

        model=LLM_MODEL,

        messages=[

            {
                "role": "system",
                "content": (
                    "You are a helpful AI assistant "
                    "responsible for generating final answers."
                )
            },

            {
                "role": "user",
                "content": prompt
            }

        ],

        temperature=0,

        max_completion_tokens=1000

    )

    content = response.choices[0].message.content

    if not content:

        raise ValueError(
            "Final answer generation returned empty content."
        )

    return content.strip()
