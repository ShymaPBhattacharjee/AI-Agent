from openai import OpenAI
from dotenv import load_dotenv
import os

from reasearh_agent import research
from coding_agent import write_code
from reviewer_agent import review

from state import create_state

MAX_REVISIONS = 3

# Load environment variables first
load_dotenv()

# Read configuration
LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")
MODEL = os.getenv("LLM_MODEL")

# Validate configuration
if not LLM_API_KEY:
    raise ValueError("LLM_API_KEY is missing. Check your .env file.")

if not MODEL:
    raise ValueError("LLM_MODEL is missing. Check your .env file.")

# Create one shared LLM client
llm_client = OpenAI(
    base_url=LLM_BASE_URL,
    api_key=LLM_API_KEY
)

def choose_worker(state):

    prompt = f"""
You are the Manager Agent in a multi-agent system.

Your ONLY responsibility is to decide which worker should execute NEXT
based on the current state.

ORIGINAL TASK:
{state["task"]}

CURRENT STATE:

Research:
{state["research"]}

Code:
{state["code"]}

Review:
{state["review"]}

Execution History:
{state["history"]}

Revision Counts:
{state["revision_count"]}

Maximum Revisions:
{MAX_REVISIONS}

AVAILABLE ACTIONS:

research
coding
review
finish

DECISION RULES:

Follow these rules EXACTLY and in this order:

1. Choose Research if research  needed and has not been completed

2. Choose oding if research is completed and code is not available

3. If review.status is "needed_revision",choose coding so that the code can be revised

4. If code exists and there is no review, choose review.

5. If the previous review requested revision and new code has been generated, choose review again.

6. If the latest review status is "approved", choose fiish.

7. If the maximum revision count has been reached, choose finish.

IMPORTANT:
- Never select research when Research is already available.
- Never select coding when Code is already available.
- Never select review when Review is already available.
- Never select finish if Research, Code, or Review is empty.
- Do not consider the contents of the fields when deciding whether
  they are complete. Only check whether they are empty or non-empty.
- The Execution History is informational only. The current state has
  higher priority.

OUTPUT FORMAT:

Return EXACTLY ONE word.

Valid outputs are:

research
coding
review
finish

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

    result = (
    response
    .choices[0]
    .message
    .content
    .strip()
    .lower()
)
    return result

def run_manager(task):
    
    state = create_state(task)
    
    while True:
        worker = choose_worker(state)
        print(f"\n Manager selected: {worker}")
        
        if worker == "research":
        
            state["research"] = research(
                state["task"]
            )
        
            state["history"].append(
                "research"
            )
        
        elif worker == "coding":
            if ( state["review"] and state["revision_count"] >= MAX_REVISIONS ):
                print("Maximum revisions reached.")
                break
            feedback = ""
            if state["review"]:
                feedback = state["review"].get("feedback", "")
                
            state["revision_count"] += 1
            
            state["code"] = write_code(
                state["task"],
                state["research"],
                feedback
            )
        
            state["history"].append(
                "coding"
            )
        
        elif worker == "review":
        
            state["review"] = review(
                state["task"],
                state["code"]
            )
        
            state["history"].append(
                "review"
            )
        
        elif worker == "finish":
        
            break
        
        else:
        
            raise ValueError(
                f"Unknown worker: {worker}"
            )
        
    return state
    
    