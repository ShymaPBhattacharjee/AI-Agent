
from state import (
    create_state,
    add_task,
    add_action,
    record_observation,
    add_result,
    complete_task,
    next_step,
    can_continue,
    finish,
    add_memory
)

from task_planner import decompose_task

from memory import (
    save_memory,
    search_semantic_memories,
    save_semantic_memory
)

from memory_extractor import extract_memory


# ==========================================
# Memory Persistence
# ==========================================

def store_conversation_memory(user_request, answer):

    # Save conversation
    save_memory(
        user_request,
        answer
    )

    # Extract useful long-term information
    fact = extract_memory(
        user_request,
        answer
    )

    if fact and fact.strip().upper() != "NONE":

        save_semantic_memory(fact)

        print("\nMemory saved successfully!")

    else:

        print("\nNo new long-term memory to save.")


# ==========================================
# Parse Planner Decision
# ==========================================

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


# ==========================================
# Main Agent Loop
# ==========================================

async def run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    client
):

    # --------------------------------------
    # Step 1: Create Initial State
    # --------------------------------------

    state = create_state(user_request)

    # --------------------------------------
    # Step 2: Retrieve Relevant Memories
    # --------------------------------------

    memories = search_semantic_memories(
        user_request,
        top_k=3,
        threshold=0
    )

    print("\nRetrieved Memories")
    print("------------------")

    for memory in memories:

        add_memory(
            state,
            memory
        )

    if not memories:
        print("No relevant memories found.")

    # --------------------------------------
    # Step 3: Decompose User Request
    # --------------------------------------

    planned_tasks = decompose_task(user_request)

    print("\nTask Plan")
    print("----------------")

    # --------------------------------------
    # Step 4: Handle Memory-Only Requests
    # --------------------------------------

    if not planned_tasks:

        print("No external tools required.")

        print("\nGenerating answer using conversation context and memories...")

        answer = format_answer(state)

        finish(
            state,
            answer
        )

        # Save conversation and extract useful memory
        store_conversation_memory(
            user_request,
            answer
        )

        return state

    # --------------------------------------
    # Step 5: Store Planned Tasks
    # --------------------------------------

    for task in planned_tasks:

        add_task(
            state,
            task
        )

    for item in state["tasks"]:
        print("-", item)

    # --------------------------------------
    # Step 6: Start Agent Execution Loop
    # --------------------------------------

    while can_continue(state):

        print(
            f"\n--- Step {state['current_step'] + 1} ---"
        )

        # Ask planner for the next action
        decision = planner(
            state,
            tools
        )

        print("Planner Decision:", decision)

        # ----------------------------------
        # Step 7: Check Whether Agent Finished
        # ----------------------------------

        if decision.strip().upper() == "FINISH":

            answer = format_answer(state)

            finish(
                state,
                answer
            )

            store_conversation_memory(
                user_request,
                answer
            )

            break

        # ----------------------------------
        # Step 8: Parse Planner Decision
        # ----------------------------------

        task, tool = parse_decision(decision)

        if not task or not tool:

            add_result(
                state,
                "Invalid planner decision. "
                "The planner must provide TASK and TOOL."
            )

            next_step(state)

            continue

        # ----------------------------------
        # Step 9: Store Current Task
        # ----------------------------------

        state["current_task"] = task

        # ----------------------------------
        # Step 10: Execute MCP Tool
        # ----------------------------------

        observation = await execute_action(
            tool,
            state,
            client
        )

        observation = str(observation)

        print("Observation:", observation)

        # ----------------------------------
        # Step 11: Update Agent State
        # ----------------------------------

        add_action(
            state,
            tool
        )

        record_observation(
            state,
            tool,
            observation
        )

        add_result(
            state,
            observation
        )

        # ----------------------------------
        # Step 12: Complete Task
        # ----------------------------------

        if not observation.lower().startswith("error"):

            complete_task(
                state,
                task
            )

        else:

            add_result(
                state,
                "The previous action failed. "
                "The planner must reconsider the task."
            )

        # ----------------------------------
        # Step 13: Move to Next Step
        # ----------------------------------

        next_step(state)

    # --------------------------------------
    # Step 14: Generate Final Answer
    # --------------------------------------

    if not state["finished"]:

        answer = format_answer(state)

        finish(
            state,
            answer
        )

        store_conversation_memory(
            user_request,
            answer
        )

    return state
