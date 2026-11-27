# 🧠 Agentic Assistant (built step by step)

A personal AI assistant built with **LangGraph** and **LangChain**, one capability at a time.
This project follows a learning path: I started with a bare LLM, then added memory, then tools, one by one.

---

## ✨ Features

- 💬 Chat with an LLM (any provider, via `init_chat_model`)
- 🧵 Short-term memory per conversation thread (SQLite)
- 🗂️ Long-term memory about the user, shared across all threads
- 🌐 Web search tool (Tavily)
- ✉️ Email tool with **human-in-the-loop** approval before sending
- 📊 Tracing with Langfuse

---

## 🗺️ Learning path

### Step 1: The brain (LLM + graph)
A single LangGraph node calls the LLM.

```
START → assistant → END
```

- `init_chat_model` creates the LLM from a string like `openai:gpt-4o-mini`
- `MessagesState` holds the conversation messages
- The system prompt defines the assistant's role

At this stage the assistant has **no memory**: every message starts from zero.

### Step 2: Short-term memory (checkpointer)
A **checkpointer** saves the graph state after each run, identified by a `thread_id`.

- First with `MemorySaver` (in RAM, lost when the program closes)
- Then with `SqliteSaver` (saved to `memory.db`, survives restarts)

Same `thread_id` = same conversation. A different `thread_id` = a new conversation.

### Step 3: First tool (web search)
The LLM can now **decide** to call a tool. This creates the agent loop:

```
START → assistant → (tool needed?) ─ yes → tools → assistant
                                   └ no  → END
```

- `bind_tools` tells the LLM which tools exist
- `ToolNode` runs the requested tool
- `tools_condition` routes to `tools` or `END`

### Step 4: Long-term memory (store)
The checkpointer only remembers **one thread**. A **store** remembers facts about **the user** across all threads.

- A `save_memory` tool lets the LLM decide what is worth remembering
- Facts are saved in `store.db` (`SqliteStore`) under a namespace
- Before each reply, saved facts are added to the system prompt

| | Checkpointer | Store |
|---|---|---|
| Remembers | one conversation | the user |
| Scope | one thread | all threads |
| File | `memory.db` | `store.db` |

### Step 5: Human-in-the-loop (email tool)
The assistant can write and send emails, but **only after my approval**.

- `interrupt()` pauses the graph and shows the draft (to, subject, body)
- I answer `y` / `n`
- `Command(resume=...)` continues the graph from where it paused

If I cancel, I can ask for changes and the assistant writes a new draft.

### Observability: Langfuse
Each run is traced in Langfuse: LLM calls, tool calls, inputs, outputs, tokens and timing.

---

## 📁 Project structure

```
├── config.py         # settings: model, system prompt, memory namespace
├── brain.py          # LLM, graph, checkpointer and store
├── tools.py          # all tools (web search, memory, email)
├── main.py           # chat loop, approval prompt, /reset command
├── requirements.txt
├── .env              # API keys (not committed)
└── .gitignore
```

---

## 🚀 Setup

**1. Clone and install**
```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

**2. Create a `.env` file**
```
OPENAI_API_KEY=...
MODEL=openai:gpt-4o-mini

TAVILY_API_KEY=...

LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=https://cloud.langfuse.com

EMAIL_ADDRESS=your_email@gmail.com
EMAIL_APP_PASSWORD=your16charapppassword
```
> For Gmail, use an **App password** (requires 2-Step Verification), not your normal password.

**3. Run**
```bash
python main.py
```

---

## 💡 Usage

| Command | What it does |
|---|---|
| any message | chat with the assistant |
| `/reset` | delete the current thread's history |
| `exit` / `quit` | close the program |

Examples:
```
You: my name is Dhaval and I love cricket        → saved to long-term memory
You: what is the latest AI news today?           → uses web search
You: send an email to x@gmail.com for a meeting  → shows a draft, asks y/n
```

---

## 🛣️ Roadmap

- [ ] Semantic search for long-term memory (load only relevant facts)
- [ ] More tools, one at a time
- [ ] A simple UI with a real "Send" button

---

## 🧰 Tech stack

Python · LangGraph · LangChain · SQLite · Tavily · Langfuse · Gmail SMTP
