from langgraph.graph import StateGraph, START, END
from app.state import AgentState
from app.nodes import generate_code, test_code, fix_code, human_approval
from langgraph.checkpoint.memory import MemorySaver


builder = StateGraph(AgentState)


# Nodes
builder.add_node("generate_code", generate_code)
builder.add_node("human_approval", human_approval)
builder.add_node("test_code", test_code)
builder.add_node("fix_code", fix_code)


# Initial flow
builder.add_edge(START, "generate_code")
builder.add_edge("generate_code", "human_approval")


# After human approval
def check_approval(state: AgentState):
    if state["human_approved"]:
        return "test_code"

    return "end"


builder.add_conditional_edges(
    "human_approval",
    check_approval,
    {
        "test_code": "test_code",
        "end": END,
    }
)


# After testing
def check_result(state: AgentState):
    print("=== CHECK RESULT ===")
    print("Error:", repr(state["error"]))
    print("Iteration:", state["iteration"])
    
    if not state["error"]:
        return "human_approval"
    if state["iteration"] >= 3:
        return "human_approval"
    return "fix_code"


builder.add_conditional_edges(
    "test_code",
    check_result,
    {
        "fix_code": "fix_code",
        "end": END,
    }
)


# Self-healing loop
builder.add_edge("fix_code", "test_code")


# Memory for HITL
memory = MemorySaver()

graph = builder.compile(checkpointer=memory)