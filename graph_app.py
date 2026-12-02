import os
from typing import Literal, TypedDict
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, START, END

load_dotenv()

# ---------- Sample FAQ (made-up, edit it as you like) ----------
FAQ = """
- Duplicate charge: Duplicate payments are refunded within 5-7 business days after we verify the payment.
- Change email: Go to Settings > Profile > Email, enter the new address, and confirm using the link we send to it.
- Password reset: Click 'Forgot password' on the login page and follow the link sent to your email.
- App crash: Clear the browser cache and update the app. If it still crashes, send us a screenshot.
- Support hours: Monday to Saturday, 9am to 6pm IST.
"""

# ---------- The AI "forms" ----------
class TicketInfo(BaseModel):
    category: Literal["billing", "technical", "account", "complaint", "other"]
    urgency: Literal["low", "medium", "high"]
    summary: str = Field(description="One-sentence summary of the problem")

class Draft(BaseModel):
    confident: bool = Field(description="True only if the FAQ clearly answers this ticket")
    reply: str = Field(description="A polite, short reply to the customer")

# ---------- Models and chains (from Step 2) ----------
model = init_chat_model(os.environ["MODEL_NAME"], model_provider="google_genai")

classify_chain = ChatPromptTemplate.from_messages([
    ("system", "You are a support ticket triage assistant. Fill in the fields."),
    ("human", "{ticket}"),
]) | model.with_structured_output(TicketInfo)

draft_chain = ChatPromptTemplate.from_messages([
    ("system", "You are a polite support agent. Answer ONLY using this FAQ. "
               "Set confident to true ONLY if the customer's message clearly and specifically "
               "matches one FAQ entry. If the message is vague, lacks details, or could mean "
               "several things, set confident to false and use the reply to ask a short "
               "clarifying question. Use only the FAQ lines that apply, and do not add "
               "unrelated information.\n\nFAQ:\n{faq}"),
    ("human", "{ticket}"),
]) | model.with_structured_output(Draft)

# ---------- LangGraph part 1: the STATE ----------
# The shared form that travels from step to step
class TicketState(TypedDict):
    ticket: str
    category: str
    urgency: str
    summary: str
    reply: str
    confident: bool
    status: str

# ---------- LangGraph part 2: the NODES (each step is a function) ----------
def classify(state: TicketState):
    info = classify_chain.invoke({"ticket": state["ticket"]})
    return {"category": info.category, "urgency": info.urgency, "summary": info.summary}

def draft_reply(state: TicketState):
    d = draft_chain.invoke({"ticket": state["ticket"], "faq": FAQ})
    return {"reply": d.reply, "confident": d.confident}

def send(state: TicketState):
    return {"status": "AUTO-REPLIED"}

def escalate(state: TicketState):
    return {"status": "ESCALATED TO HUMAN (draft reply attached for review)"}

# ---------- LangGraph part 3: the DECISION ----------
def route(state: TicketState):
    if state["category"] == "complaint" or state["urgency"] == "high" or not state["confident"]:
        return "escalate"
    return "send"

# ---------- LangGraph part 4: draw the flowchart ----------
graph = StateGraph(TicketState)
graph.add_node("classify", classify)
graph.add_node("draft_reply", draft_reply)
graph.add_node("send", send)
graph.add_node("escalate", escalate)

graph.add_edge(START, "classify")
graph.add_edge("classify", "draft_reply")
graph.add_conditional_edges("draft_reply", route, {"send": "send", "escalate": "escalate"})
graph.add_edge("send", END)
graph.add_edge("escalate", END)

app = graph.compile()