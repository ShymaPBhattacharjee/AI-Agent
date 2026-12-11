
import asyncio

from config import llm_client, LLM_MODEL

from mcp_client import execute_tool


async def execute_llm_task(action, state):

    task = action["task"]

    prompt = f"""
You are an intelligent AI assistant.

Answer the following task:

{task}

Original user request:

{state["user_request"]}

Previous observations:

{state["observations"]}

Previous intermediate results:

{state["results"]}

Instructions:

1. Answer the current task directly.
2. Use previous results when relevant.
3. Do not invent results from MCP tools.
4. Use your general knowledge where appropriate.
5. Provide a clear and useful response.
"""

    def generate_response():

        return llm_client.chat.completions.create(

            model=LLM_MODEL,

            messages=[

                {
                    "role": "system",
                    "content": (
                        "You are a helpful and knowledgeable AI assistant."
                    )
                },

                {
                    "role": "user",
                    "content": prompt
                }

            ],

            temperature=0,

            max_completion_tokens=700

        )

    response = await asyncio.to_thread(
        generate_response
    )

    content = response.choices[0].message.content

    if not content:

        raise ValueError(
            "LLM returned an empty response."
        )

    return content.strip()


async def execute_action(action, state, client):

    action_type = action.get("type")

    try:

        if action_type == "tool":

            print(
                f"\n[Executor] Executing MCP tool: "
                f"{action['tool_name']}"
            )

            result = await execute_tool(

                client,

                action

            )

        elif action_type == "llm":

            print(
                "\n[Executor] Generating LLM response..."
            )

            result = await execute_llm_task(

                action,

                state

            )

        else:

            raise ValueError(
                f"Unsupported action type: {action_type}"
            )

        return {

            "success": True,

            "type": action_type,

            "output": result

        }

    except Exception as error:

        print(
            f"\n[Executor Error] {error}"
        )

        return {

            "success": False,

            "type": action_type,

            "output": None,

            "error": str(error)

        }
