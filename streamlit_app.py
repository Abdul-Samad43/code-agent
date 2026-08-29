import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from langgraph.types import Command

from app.graph import graph


# ─────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Code Agent",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ─────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────

if "stage" not in st.session_state:
    st.session_state.stage = "input"

if "graph_config" not in st.session_state:
    st.session_state.graph_config = None

if "approved" not in st.session_state:
    st.session_state.approved = None


# ─────────────────────────────────────────────────────────────
# STYLES
# ─────────────────────────────────────────────────────────────

st.markdown("""
<style>

.stApp {
    background-color: #0a0a0f;
    color: #e2e8f0;
}

#MainMenu, footer, header {
    visibility: hidden;
}

.block-container {
    padding: 2rem 3rem;
    max-width: 1100px;
}

.section-label {
    font-size: 11px;
    font-weight: 600;
    color: #64748b;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.stTextArea textarea {
    background-color: #0f0f1a !important;
    border: 1px solid #1e1e2e !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

.stButton > button {
    border-radius: 8px !important;
    font-weight: 500 !important;
}

.approve-btn button {
    background: #166534 !important;
    color: white !important;
    border: 1px solid #22c55e !important;
}

.reject-btn button {
    background: #7f1d1d !important;
    color: white !important;
    border: 1px solid #ef4444 !important;
}

.info-card {
    background: #0f0f1a;
    border: 1px solid #1e1e2e;
    border-radius: 10px;
    padding: 16px 20px;
}

</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# TOP BAR
# ─────────────────────────────────────────────────────────────

st.markdown("""
<div style="
display:flex;
justify-content:space-between;
align-items:center;
padding-bottom:20px;
border-bottom:1px solid #1e1e2e;
margin-bottom:35px;
">

<div>
    <div style="font-size:20px;font-weight:600;color:#f1f5f9;">
        ⚡ Code Agent
    </div>

    <div style="font-size:12px;color:#64748b;margin-top:4px;">
        LangGraph · Gemini · Self-Healing · HITL
    </div>
</div>

<div style="
font-size:11px;
padding:5px 12px;
border-radius:20px;
background:#1e1e2e;
color:#22c55e;
">
● Live
</div>

</div>
""", unsafe_allow_html=True)


# ============================================================
# STAGE 1 — NEW TASK
# ============================================================

if st.session_state.stage == "input":

    st.markdown(
        '<div class="section-label">New Task</div>',
        unsafe_allow_html=True
    )

    st.markdown("### Describe what you want the agent to build.")

    task = st.text_area(
        "task",
        label_visibility="collapsed",
        placeholder="Example: Write a Python function that divides 10 by 0",
        height=120
    )

    if st.button("Generate Code →", use_container_width=True):

        if not task.strip():

            st.error("Please enter a task.")

        else:

            initial_state = {
                "messages": [],
                "code": "",
                "test_result": "",
                "error": "",
                "iteration": 0,
                "human_approved": False,
                "task": task
            }

            # Unique thread for this task
            st.session_state.graph_config = {
                "configurable": {
                    "thread_id": str(hash(task))
                }
            }

            with st.spinner("Agent is generating and testing..."):

                graph.invoke(
                    initial_state,
                    config=st.session_state.graph_config
                )

            st.session_state.stage = "review"

            st.rerun()


# ============================================================
# STAGE 2 — REVIEW
# ============================================================

elif st.session_state.stage == "review":

    # Get current paused graph state
    current_state = graph.get_state(
        st.session_state.graph_config
    )

    values = current_state.values

    # ─────────────────────────────────────────────
    # TASK
    # ─────────────────────────────────────────────

    st.markdown(
        '<div class="section-label">Task</div>',
        unsafe_allow_html=True
    )

    st.info(values.get("task", ""))

    # ─────────────────────────────────────────────
    # ITERATION
    # ─────────────────────────────────────────────

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Iterations",
            values.get("iteration", 0)
        )

    with col2:

        if values.get("error"):

            st.error("Failed")

        else:

            st.success("Passed")

    st.divider()

    # ─────────────────────────────────────────────
    # GENERATED CODE
    # ─────────────────────────────────────────────

    st.markdown(
        '<div class="section-label">Generated Code</div>',
        unsafe_allow_html=True
    )

    st.code(
        values.get("code", ""),
        language="python"
    )

    # ─────────────────────────────────────────────
    # TEST RESULT
    # ─────────────────────────────────────────────

    st.markdown(
        '<div class="section-label">Test Output</div>',
        unsafe_allow_html=True
    )

    test_result = values.get("test_result", "")

    if test_result:

        st.code(
            test_result,
            language="text"
        )

    else:

        st.info("No test output.")

    # ─────────────────────────────────────────────
    # ERROR
    # ─────────────────────────────────────────────

    if values.get("error"):

        st.markdown(
            '<div class="section-label">Error</div>',
            unsafe_allow_html=True
        )

        st.code(
            values["error"],
            language="text"
        )

    st.divider()

    # ─────────────────────────────────────────────
    # APPROVAL
    # ─────────────────────────────────────────────

    st.markdown(
        '<div class="section-label">Review Decision</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Review the generated code and test result, "
        "then approve or reject."
    )

    col_yes, col_no = st.columns(2)

    # APPROVE
    with col_yes:

        st.markdown(
            '<div class="approve-btn">',
            unsafe_allow_html=True
        )

        approve = st.button(
            "✓ Approve & Save",
            use_container_width=True
        )

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

    # REJECT
    with col_no:

        st.markdown(
            '<div class="reject-btn">',
            unsafe_allow_html=True
        )

        reject = st.button(
            "✕ Reject",
            use_container_width=True
        )

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

    # ─────────────────────────────────────────────
    # APPROVE ACTION
    # ─────────────────────────────────────────────

    if approve:

        with st.spinner("Approving..."):

            graph.invoke(
                Command(
                    resume={
                        "approved": True
                    }
                ),
                config=st.session_state.graph_config
            )

        st.session_state.approved = True
        st.session_state.stage = "done"

        st.rerun()

    # ─────────────────────────────────────────────
    # REJECT ACTION
    # ─────────────────────────────────────────────

    if reject:

        with st.spinner("Rejecting..."):

            graph.invoke(
                Command(
                    resume={
                        "approved": False
                    }
                ),
                config=st.session_state.graph_config
            )

        st.session_state.approved = False
        st.session_state.stage = "done"

        st.rerun()


# ============================================================
# STAGE 3 — DONE
# ============================================================

elif st.session_state.stage == "done":

    current_state = graph.get_state(
        st.session_state.graph_config
    )

    values = current_state.values

    # ─────────────────────────────────────────────
    # APPROVED
    # ─────────────────────────────────────────────

    if st.session_state.approved:

        st.success("✓ Code Approved!")

        st.write(
            "The generated code has been approved successfully."
        )

        st.markdown(
            '<div class="section-label">Final Code</div>',
            unsafe_allow_html=True
        )

        st.code(
            values.get("code", ""),
            language="python"
        )

        st.download_button(
            label="Download output.py",
            data=values.get("code", ""),
            file_name="output.py",
            mime="text/plain"
        )

    # ─────────────────────────────────────────────
    # REJECTED
    # ─────────────────────────────────────────────

    else:

        st.error("✕ Code Rejected")

        st.write(
            "The generated code was rejected."
        )

    st.divider()

    if st.button("← New Task"):

        st.session_state.stage = "input"
        st.session_state.approved = None
        st.session_state.graph_config = None

        st.rerun()


# ─────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────

st.markdown(
    """
    <div style="
        text-align:center;
        margin-top:50px;
        color:#334155;
        font-size:12px;
    ">
        Built by Abdul Samad
    </div>
    """,
    unsafe_allow_html=True
)