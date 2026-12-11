
import asyncio

from mcp_client import (
    connect,
    disconnect,
    discover_tools
)

from task_planner import decompose_task

from planner import planner

from executor import execute_action

from answer import format_answer

from loop import run_agent_loop


async def main():

    client = await connect()

    try:

        # Discover MCP tools
        tools = await discover_tools(client)

        print("\nAvailable MCP Tools")

        print("-" * 30)

        for tool in tools:

            print(
                f"- {tool.name}: {tool.description}"
            )

        # Get user request
        user_request = input(
            "\nUser: "
        ).strip()

        if not user_request:

            print(
                "\nPlease enter a valid request."
            )

            return

        # Decompose user request
        print("\n[Task Planner] Breaking down request...")

        tasks = decompose_task(
            user_request
        )

        print("\nGenerated Tasks")

        print("-" * 30)

        for index, task in enumerate(tasks, start=1):

            print(
                f"{index}. {task}"
            )

        # Start agent loop
        state = await run_agent_loop(

            user_request,

            planner,

            execute_action,

            format_answer,

            tools,

            client,

            initial_tasks=tasks

        )

        # Display final answer
        print("\n" + "=" * 50)

        print("FINAL ANSWER")

        print("=" * 50)

        print(
            state["final_answer"]
        )

        # Execution summary
        print("\nExecution Summary")

        print("-" * 30)

        for item in state["tasks"]:

            print(
                f"{item['status'].upper()}: {item['task']}"
            )

        print(
            f"\nTotal Steps: {state['current_step']}"
        )

    finally:

        await disconnect(client)


if __name__ == "__main__":

    asyncio.run(main())
