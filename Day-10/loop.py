
from state import (
    create_state,
    add_task,
    add_action,
    complete_task,
    fail_task,
    record_observation,
    add_result,
    get_pending_tasks,
    next_step,
    can_continue,
    finish
)


async def run_agent_loop(

    user_request,

    planner,

    executor,

    answer_generator,

    tools,

    client,

    initial_tasks=None

):

    state = create_state(user_request)

    # Initialize tasks
    tasks = initial_tasks or [user_request]

    for task in tasks:

        add_task(
            state,
            task
        )

    print("\n" + "=" * 50)

    print("AGENT EXECUTION STARTED")

    print("=" * 50)

    print("\nPlanned Tasks:")

    for index, task in enumerate(tasks, start=1):

        print(f"{index}. {task}")

    # Agent execution loop
    while can_continue(state):

        pending_tasks = get_pending_tasks(state)

        if not pending_tasks:

            break

        print(
            f"\n[Agent] Step "
            f"{state['current_step'] + 1}"
        )

        # 1. Ask planner for the next action
        action = planner(

            state,

            tools

        )

        if action.get("type") == "finish":

            break

        task = action["task"]

        state["current_task"] = task

        print(
            f"[Planner] Task: {task}"
        )

        print(
            f"[Planner] Action type: {action['type']}"
        )

        # 2. Record action
        add_action(
            state,
            action
        )

        # 3. Execute action
        result = await executor(

            action,

            state,

            client

        )

        # 4. Record observation and result
        observation = {

            "task": task,

            "success": result["success"],

            "output": result.get("output"),

            "error": result.get("error")

        }

        record_observation(

            state,

            action,

            observation

        )

        add_result(
            state,
            observation
        )

        # 5. Update task status
        if result["success"]:

            complete_task(
                state,
                task
            )

            print(
                "[Agent] Task completed successfully."
            )

        else:

            fail_task(

                state,

                task,

                result.get("error", "Unknown error")

            )

            print(
                "[Agent] Task failed."
            )

        # 6. Move to next step
        next_step(state)

        print("-" * 50)

    # Generate final answer
    print("\n[Agent] Generating final answer...")

    try:

        answer = answer_generator(state)

    except Exception as error:

        print(
            f"[Answer Error] {error}"
        )

        answer = (
            "I could not generate the final response. "
            "Please check the LLM connection and try again."
        )

    finish(

        state,

        answer

    )

    print("\n[Agent] Execution finished.")

    return state
