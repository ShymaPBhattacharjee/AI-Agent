
import json

from config import llm_client, LLM_MODEL

from state import get_pending_tasks


def build_tool_descriptions(tools):

    descriptions = []

    for tool in tools:

        schema = getattr(tool, "input_schema", {})

        descriptions.append({

            "name": tool.name,

            "description": tool.description or "",

            "input_schema": schema

        })

    return json.dumps(
        descriptions,
        indent=2,
        default=str
    )


def parse_planner_response(content):

    if not content:
        raise ValueError("Planner returned an empty response.")

    content = content.strip()

    # Handle accidental Markdown code fences
    if content.startswith("```"):

        content = content.replace("```json", "", 1)

        content = content.replace("```", "").strip()

    # Extract JSON object if additional text exists
    start = content.find("{")
    end = content.rfind("}")

    if start == -1 or end == -1:

        raise ValueError(
            "Planner did not return valid JSON."
        )

    return json.loads(content[start:end + 1])


def planner(state, tools):

    pending_tasks = get_pending_tasks(state)

    if not pending_tasks:

        return {
            "type": "finish"
        }

    tool_descriptions = build_tool_descriptions(tools)

    prompt = f"""
You are an intelligent AI task execution planner.

Your responsibility is to select the next pending task
and determine how to execute it.

USER REQUEST:

{state["user_request"]}

PENDING TASKS:

{json.dumps(pending_tasks, indent=2)}

COMPLETED ACTIONS:

{json.dumps(state["actions"], indent=2, default=str)}

PREVIOUS OBSERVATIONS:

{json.dumps(state["observations"], indent=2, default=str)}

INTERMEDIATE RESULTS:

{json.dumps(state["results"], indent=2, default=str)}

AVAILABLE MCP TOOLS:

{tool_descriptions}

EXECUTION RULES:

1. Select exactly ONE pending task.

2. Copy its task wording exactly.

3. Use type "tool" when an available MCP tool
   can perform the task.

4. Use type "llm" when the task requires:
   general knowledge, explanations, calculations,
   or an answer that does not require an MCP tool.

5. Never invent an MCP tool.

6. When selecting a tool, provide its exact name.

7. Provide arguments matching the tool's input schema.

8. Do not select completed or failed tasks.

9. Consider previous observations and results.

10. If an MCP tool failed previously, do not blindly
    repeat the same failed action.

11. If no pending tasks remain, return type "finish".

OUTPUT FORMAT:

Return ONLY valid JSON.

For an MCP tool:

{{
    "type": "tool",
    "task": "exact pending task",
    "tool_name": "tool_name",
    "arguments": {{}}
}}

For an LLM response:

{{
    "type": "llm",
    "task": "exact pending task",
    "tool_name": null,
    "arguments": {{}}
}}

When finished:

{{
    "type": "finish"
}}
"""

    try:

        response = llm_client.chat.completions.create(

            model=LLM_MODEL,

            messages=[

                {
                    "role": "system",
                    "content": (
                        "You are an intelligent AI execution planner. "
                        "Return only valid JSON."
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

        content = response.choices[0].message.content

        decision = parse_planner_response(content)

        action_type = decision.get("type")

        if action_type == "finish":

            return {
                "type": "finish"
            }

        if action_type not in ("tool", "llm"):

            raise ValueError(
                f"Invalid planner action type: {action_type}"
            )

        task = decision.get("task")

        # Validate selected task
        if task not in pending_tasks:

            task = pending_tasks[0]

        decision["task"] = task

        if action_type == "llm":

            decision["tool_name"] = None

            decision["arguments"] = {}

            return decision

        # Validate selected MCP tool
        tool_names = [

            tool.name

            for tool in tools

        ]

        tool_name = decision.get("tool_name")

        if tool_name not in tool_names:

            # Graceful fallback to LLM
            return {

                "type": "llm",

                "task": task,

                "tool_name": None,

                "arguments": {}

            }

        arguments = decision.get("arguments")

        if not isinstance(arguments, dict):

            arguments = {}

        decision["arguments"] = arguments

        return decision

    except Exception as error:

        print(
            f"\n[Planner Error] {error}"
        )

        # Safe fallback: answer using the LLM
        return {

            "type": "llm",

            "task": pending_tasks[0],

            "tool_name": None,

            "arguments": {}

        }
