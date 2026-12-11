
def create_state(user_request, max_steps=10):

    return {
        "user_request": user_request,
        "current_step": 0,
        "max_steps": max_steps,

        "tasks": [],
        "current_task": None,

        "actions": [],
        "observations": [],
        "results": [],

        "finished": False,
        "final_answer": None
    }


def add_task(state, task):

    state["tasks"].append({
        "task": task,
        "status": "pending"
    })


def complete_task(state, task):

    for item in state["tasks"]:

        if item["task"] == task:
            item["status"] = "completed"
            return


def fail_task(state, task, error):

    for item in state["tasks"]:

        if item["task"] == task:

            item["status"] = "failed"
            item["error"] = str(error)

            return


def add_action(state, action):

    state["actions"].append(action)


def record_observation(state, action, observation):

    state["observations"].append({

        "step": state["current_step"],

        "action": action,

        "observation": observation

    })


def add_result(state, result):

    state["results"].append(result)


def get_pending_tasks(state):

    return [

        item["task"]

        for item in state["tasks"]

        if item["status"] == "pending"

    ]


def all_tasks_completed(state):

    return (

        len(state["tasks"]) > 0

        and all(

            item["status"] == "completed"

            for item in state["tasks"]

        )

    )


def next_step(state):

    state["current_step"] += 1


def can_continue(state):

    return (

        not state["finished"]

        and state["current_step"] < state["max_steps"]

    )


def finish(state, answer):

    state["finished"] = True

    state["final_answer"] = answer
