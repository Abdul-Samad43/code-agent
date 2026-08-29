from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    messages:Annotated[list, add_messages]
    code : str
    test_result : str
    error : str
    iteration : str
    human_approved : bool
    task : str