from brain import build_graph
from langfuse import get_client
from langfuse.langchain import CallbackHandler
from langgraph.types import Command

# Initialize graph
graph = build_graph()

# LangGraph configuration
config = {
    "configurable": {"thread_id": "4"},
    "callbacks": [CallbackHandler()],
}

while True:
    user = input("You: ")

    if user.lower() in {"exit", "quit"}:
        get_client().flush()
        break

    # Invoke the graph
    result = graph.invoke(
        {"messages": [("user", user)]},
        config
    )

    # Handle interruptions (Human-in-the-loop)
    while "__interrupt__" in result:
        draft = result["__interrupt__"][0].value

        print("\n--- Email draft ---")
        print("To:", draft["to"])
        print("Subject:", draft["subject"])
        print(draft["body"])
        print("-------------------")

        choice = input("Send? (y/n): ")
        decision = "send" if choice.lower() == "y" else "cancel"

        result = graph.invoke(
            Command(resume=decision),
            config
        )

    # Display AI response
    print("AI:", result["messages"][-1].content)