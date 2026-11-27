from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from config import MODEL, SYSTEM_PROMPT
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.prebuilt import ToolNode, tools_condition
from tools import TOOLS
from langgraph.config import get_store
from langgraph.store.sqlite import SqliteStore
from config import MEMORY_NAMESPACE

llm = init_chat_model(MODEL).bind_tools(TOOLS)

def assistant(state: MessagesState):
    memories = get_store().search(MEMORY_NAMESPACE, limit=100)
    facts = "\n".join(f"- {m.value['fact']}" for m in memories)
    system = f"{SYSTEM_PROMPT}\n\nWhat you know about the user:\n{facts or 'Nothing yet.'}"

    messages = [SystemMessage(system)] + state["messages"]
    return {"messages": [llm.invoke(messages)]}

def build_graph():
    g = StateGraph(MessagesState)
    g.add_node("assistant", assistant)
    g.add_node("tools", ToolNode(TOOLS))

    g.add_edge(START, "assistant")
    g.add_conditional_edges("assistant", tools_condition)
    g.add_edge("tools", "assistant")

    conn = sqlite3.connect("memory.db", check_same_thread=False)

    store_conn = sqlite3.connect("store.db", check_same_thread=False, isolation_level=None)
    store = SqliteStore(store_conn)
    store.setup()

    return g.compile(checkpointer=SqliteSaver(conn), store=store)