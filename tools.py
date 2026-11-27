import uuid

from langchain_tavily import TavilySearch
from langchain_core.tools import tool
from langgraph.config import get_store

from config import MEMORY_NAMESPACE

import os
import smtplib
from email.message import EmailMessage
from langgraph.types import interrupt

# Initialize Tavily Search
web_search = TavilySearch(max_results=3)


@tool
def save_memory(fact: str) -> str:
    """Save an important long-term fact about the user."""

    store = get_store()
    memory_id = str(uuid.uuid4())

    store.put(
        MEMORY_NAMESPACE,
        memory_id,
        {"fact": fact}
    )

    return f"Saved: {fact}"

@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email. The user must approve the draft before it is sent."""
    decision = interrupt({"to": to, "subject": subject, "body": body})

    if decision != "send":
        return "User cancelled the email."

    msg = EmailMessage()
    msg["From"] = os.getenv("EMAIL_ADDRESS")
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(os.getenv("EMAIL_ADDRESS"), os.getenv("EMAIL_APP_PASSWORD"))
            server.send_message(msg)
    except Exception as e:
        return f"Failed to send email: {e}"

# Available tools
TOOLS = [web_search, save_memory, send_email]