# AI Agent with Tools & Automation (Codomax Module 05)

A working **AI Agent** built with **Python**, **Streamlit**, and the **Google Gemini API** (`google-genai`) demonstrating function/tool calling, state and memory management, and safe automated execution.

## Agent Architecture Loop
`Understand Task` → `Decide Action` → `Use Tool` → `Process Result` → `Respond`

## Features & Tools
- **Function / Tool Calling** via the official `google-genai` SDK (`gemini-3.5-flash-lite`)
- **Safe Calculator (`calculate`)** using Python AST parsing (avoids unsafe raw `eval`)
- **Date & Time Tool (`get_current_datetime`)** for live timestamp queries
- **Persistent Task Memory (`add_task`, `list_tasks`)** stored in Streamlit session state
- **Tool Execution Log** showing every tool call and result for transparency

## Safety & Limitations
- Uses AST-based expression validation to prevent arbitrary code execution
- Explicit system instructions to prevent fabricated tool outputs
- Session-scoped memory resets cleanly when **Reset Agent Memory** is clicked

## Run Locally
```bash
pip install -r requirements.txt
set GEMINI_API_KEY=your_api_key_here
streamlit run app.py
```
