import ast
import operator
from datetime import datetime
import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="AI Agent with Tools & Automation", page_icon="🤖", layout="centered")
st.title("🤖 AI Agent with Tools & Automation")
st.caption("Loop: Understand Task → Decide Action → Use Tool → Process Result → Respond | Codomax Module 05")

# Load API key securely
api_key = st.secrets.get("GEMINI_API_KEY") if "GEMINI_API_KEY" in st.secrets else os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("GEMINI_API_KEY not found. Add it to Streamlit Secrets or your environment variables.")
    st.stop()

client = genai.Client(api_key=api_key)
MODEL_NAME = "gemini-3.5-flash-lite"

# Session state for agent memory, tasks, and action trace
if "messages" not in st.session_state:
    st.session_state.messages = []
if "tasks" not in st.session_state:
    st.session_state.tasks = []
if "tool_logs" not in st.session_state:
    st.session_state.tool_logs = []

# Safe math evaluator (avoids unsafe raw eval)
_ALLOWED_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}

def _safe_eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPS:
        return _ALLOWED_OPS[type(node.op)](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPS:
        return _ALLOWED_OPS[type(node.op)](_safe_eval(node.operand))
    raise ValueError("Unsupported mathematical expression.")

# --- Agent Tools ---
def calculate(expression: str) -> str:
    """Safely evaluate a basic arithmetic expression (e.g., '(250 * 4) + 120')."""
    try:
        tree = ast.parse(expression, mode="eval")
        result = _safe_eval(tree.body)
        st.session_state.tool_logs.append(f"calculate('{expression}') → {result}")
        return str(result)
    except Exception as e:
        st.session_state.tool_logs.append(f"calculate('{expression}') → Error: {e}")
        return f"Calculation error: {e}"

def get_current_datetime() -> str:
    """Return the current date and time."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.session_state.tool_logs.append(f"get_current_datetime() → {now}")
    return now

def add_task(task: str) -> str:
    """Save a task or reminder into the agent's session memory."""
    st.session_state.tasks.append(task)
    st.session_state.tool_logs.append(f"add_task('{task}') → Saved")
    return f"Task added: '{task}'. Total tasks: {len(st.session_state.tasks)}."

def list_tasks() -> str:
    """List all tasks currently stored in the agent's session memory."""
    st.session_state.tool_logs.append(f"list_tasks() → {len(st.session_state.tasks)} task(s)")
    if not st.session_state.tasks:
        return "No tasks saved yet."
    return "\n".join(f"{i+1}. {t}" for i, t in enumerate(st.session_state.tasks))

# Sidebar: Agent Memory & Controls
with st.sidebar:
    st.header("🧠 Agent State & Memory")
    st.write(f"**Model:** `{MODEL_NAME}`")
    st.write("**Available Tools:** `calculate`, `get_current_datetime`, `add_task`, `list_tasks`")

    st.divider()
    st.subheader("Saved Tasks")
    if st.session_state.tasks:
        for i, t in enumerate(st.session_state.tasks, 1):
            st.write(f"{i}. {t}")
    else:
        st.caption("No tasks stored yet.")

    if st.button("Reset Agent Memory"):
        st.session_state.messages = []
        st.session_state.tasks = []
        st.session_state.tool_logs = []
        st.rerun()

# Render chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Ask the agent to calculate, check time, or manage tasks..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    st.session_state.tool_logs = []

    system_instruction = (
        "You are a helpful AI Agent with access to tools: calculate, get_current_datetime, "
        "add_task, and list_tasks. Decide when to invoke tools for multi-step requests, "
        "process their results carefully, and respond clearly. Never fabricate tool results."
    )

    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        tools=[calculate, get_current_datetime, add_task, list_tasks],
        temperature=0.2,
    )

    with st.chat_message("assistant"):
        try:
            with st.spinner("Planning action and running tools..."):
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=prompt,
                    config=config,
                )
            answer = response.text or "No response generated."
            st.markdown(answer)

            if st.session_state.tool_logs:
                with st.expander("🔍 View Agent Tool Execution Log"):
                    for log in st.session_state.tool_logs:
                        st.code(log)

            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as e:
            st.error(f"Agent Error: {e}")
