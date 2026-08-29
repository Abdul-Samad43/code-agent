from dotenv import load_dotenv
load_dotenv()

from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import interrupt
from app.state import AgentState
from app.tools import execute_python


llm = ChatGoogleGenerativeAI(model="gemini-3.6-flash")


def get_text(response):
    if isinstance(response.content, list):
        for block in response.content:
            if isinstance(block, dict) and block.get("type") == "text":
                return block.get("text", "")
        return ""
    return response.content


def generate_code(state: AgentState) -> AgentState:
    task = state["task"]
    prompt = f"""
You are a Python code generator.
Write Python code to solve the user's task.
User task: {task}
Rules:
- Return only Python code.
- Do not use markdown code fences.
- Always call the function at the end with example inputs so output is visible.
- Make sure the code actually runs and produces output.
"""
    response = llm.invoke([HumanMessage(content=prompt)])
    return {
        **state,
        "code": get_text(response),
        "iteration": state["iteration"] + 1,
    }


def test_code(state: AgentState) -> AgentState:
    code = state["code"]
    result = execute_python.invoke(str(code))

    if "Traceback" in result or "Error" in result or "Exception" in result:
        return {
            **state,
            "test_result": "",
            "error": result,
        }

    return {
        **state,
        "test_result": result if result.strip() != "" else "Code ran successfully with no output.",
        "error": "",
    }


def fix_code(state: AgentState) -> AgentState:
    code = state["code"]
    error = state["error"]

    prompt = f"""
You are a Python debugging agent.
The code below failed during execution.
CODE:
{code}
ERROR:
{error}
Fix the code so that it executes successfully.
Rules:
- Return ONLY Python code.
- No markdown, no fences.
- Always call the function at the end with example inputs.
"""
    response = llm.invoke([HumanMessage(content=prompt)])
    return {
        **state,
        "code": get_text(response),
        "error": "",
        "test_result": "",
        "iteration": state["iteration"] + 1,
    }


def human_approval(state: AgentState) -> AgentState:
    approval = interrupt({
        "message": "Approve this generated code?",
        "code": state["code"]
    })
    return {
        **state,
        "human_approved": approval
    }


def reflect_code(state: AgentState) -> AgentState:
    prompt = f"""
Review this Python code:
{state["code"]}
Check: Is it correct? Is it executable? Does it solve the task?
Return a short review.
"""
    response = llm.invoke([HumanMessage(content=prompt)])
    return {
        **state,
        "test_result": get_text(response)
    }