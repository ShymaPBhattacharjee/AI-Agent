from reasearh_agent import research
from coding_agent import write_code
from reviewer_agent import review

def run_manager(task):
    
    print("\n Manager -> Research Agent")
    research_result = research(task)
    
    print("\n Manager -> Coding Agent")
    coding_result = write_code(task, research_result)
    
    print("\n Manager -> Review Agent")
    review_result = review(task, coding_result)
    
    return {
        "research": research_result,
        "code": coding_result,
        "review": review_result
    }
    
    