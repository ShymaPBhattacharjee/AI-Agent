
from state import (
    create_state,
    add_task,
    add_action,
    record_observation,
    add_result,
    complete_task,
    next_step,
    can_continue,
    finish
)

from task_planner import decompose_task

from memory import save_memory, search_semantic_memories

from state import add_memory

def parse_decision(decision):
    task = None
    tool = None

    for line in decision.splitlines():
        line = line.strip()

        if line.upper().startswith("TASK:"):
            task = line.split(":", 1)[1].strip()

        elif line.upper().startswith("TOOL:"):
            tool = line.split(":", 1)[1].strip()

    return task, tool


async def run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    client
):

    # Step 1: Create initial state
    state = create_state(user_request)
    
    memories = search_semantic_memories(
        user_request,
        top_k =3,
        threshold = 0
    )
    
    for memory in memories:
        add_memory(
            state,
            memory
        )

    # Step 2: Decompose user request into tasks
    planned_tasks = decompose_task(user_request)

    print("\nTask Plan")
    print("----------------")

    if not planned_tasks:
        raise ValueError(
            "Task decomposition returned no tasks. "
            "Check task_planner.py."
        )

    # Step 3: Store tasks in state
    for task in planned_tasks:
        add_task(state, task)

    for item in state["tasks"]:
        print("-", item)

    # Step 4: Start agent loop
    while can_continue(state):

        print(
            f"\n--- Step {state['current_step'] + 1} ---"
        )

        # Ask planner for next action
        decision = planner(state, tools)

        print("Planner Decision:", decision)

        # Step 5: Check whether all tasks are completed
        if decision.strip().upper() == "FINISH":

            answer = format_answer(state)

            finish(state, answer)

            break

        # Step 6: Extract task and tool
        task, tool = parse_decision(decision)

        if not task or not tool:

            add_result(
                state,
                "Invalid planner decision"
            )

            next_step(state)
            continue

        # Step 7: Store current task
        state["current_task"] = task

        # Step 8: Execute selected tool
        observation = await execute_action(
            tool,
            state,
            client
        )

        observation = str(observation)

        print("Observation:", observation)

        # Step 9: Update state
        add_action(state, tool)

        record_observation(
            state,
            tool,
            observation
        )

        add_result(state, observation)

        # Step 10: Mark task complete or record failure
        if not observation.lower().startswith("error"):

            complete_task(state, task)

        else:

            add_result(
                state,
                "The previous action failed. "
                "The planner must reconsider the task."
            )

        # Step 11: Move to next iteration
        next_step(state)

    # Step 12: Generate final answer if loop ends
    if not state["finished"]:

        answer = format_answer(state)
        finish(state, answer)
        
        save_memory(
            user_request,
            answer
        )

    return state
