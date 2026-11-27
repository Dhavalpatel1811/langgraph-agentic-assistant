import os
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("MODEL", "openai:gpt-4o-mini")
SYSTEM_PROMPT = (
    "You are a helpful personal assistant. "
    "When the user shares an important fact about themselves "
    "(name, preferences, goals), save it with the save_memory tool."
)
MEMORY_NAMESPACE = ("memories", "dhaval")