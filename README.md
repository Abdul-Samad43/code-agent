# ⚡ Code Agent

An autonomous AI agent that writes, tests, and self-heals Python code — with human approval before saving.

Built with LangGraph · Google Gemini · Streamlit

---

## ✨ Features

| | Feature | Description |
|---|---|---|
| 🧠 | Code Generation | Converts natural language into executable Python |
| 🧪 | Automatic Testing | Runs code in an isolated subprocess |
| 🔧 | Self-Healing | Detects errors and fixes them automatically (max 3 tries) |
| 👤 | Human-in-the-Loop | Requires approval before saving any code |
| 🖥️ | Clean UI | Streamlit interface with syntax highlighting |

---

## 🔧 Self-Healing Proof

The agent detected a `NameError` and fixed the code automatically in the next iteration.

![Self Healing Proof](Self healing proof.PNG)

| | Detail |
|---|---|
| 📥 Input | `print(undefined_variable)` |
| ❌ Error | `NameError: name 'undefined_variable' is not defined` |
| ✅ Fixed | Agent rewrote the function correctly |
| 🔁 Iteration | 1 → 2 |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| 🕸️ Agent Framework | LangGraph |
| 🤖 LLM | Google Gemini 3.6 Flash |
| 🔗 LLM Integration | LangChain |
| 🖥️ Frontend | Streamlit |
| ⚙️ Code Execution | Python subprocess |

---

## 📁 Project Structure

```
code-agent/
├── app/
│   ├── state.py          # Agent state
│   ├── tools.py          # Code execution tool
│   ├── nodes.py          # Agent nodes
│   ├── graph.py          # LangGraph workflow
│   └── main.py           # Terminal entry point
├── streamlit_app.py      # Streamlit UI
├── requirements.txt
└── .env
```

---

## 🚀 Getting Started

```bash
# 1. Clone the repository
git clone https://github.com/Abdul-Samad43/code-agent.git
cd code-agent

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your Gemini API key
echo GOOGLE_API_KEY=your_key_here > .env

# 5. Run the app
streamlit run streamlit_app.py
```

---

## 🔄 How It Works

```
📝  User Task
        │
        ▼
🧠  generate_code     ──►  LLM writes Python code
        │
        ▼
🧪  test_code         ──►  Code runs in subprocess
        │
   ┌────┴────┐
   │ Error?  │
   └────┬────┘
        │
   YES  ├──►  🔧 fix_code  ──►  🔁 test_code  (max 3 tries)
        │
   NO   └──►  👤 human_approval
                    │
          ┌─────────┴─────────┐
          │                   │
       ✅ Approved         ❌ Rejected
          │                   │
    💾 Save to            🗑️ Discard
    outputs/output.py
```

---

## 💡 Example Tasks

```
Write a Python function that checks if a number is prime
Write a function to reverse a string
Write a function that finds the factorial of a number
Write a sorting algorithm using bubble sort
```

---

<div align="center">
Built by Abdul Samad
</div>
