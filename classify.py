import os
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

# 1. The "form" the AI must fill in
class TicketInfo(BaseModel):
    category: Literal["billing", "technical", "account", "complaint", "other"] = Field(
        description="What kind of ticket this is"
    )
    urgency: Literal["low", "medium", "high"]
    summary: str = Field(description="One-sentence summary of the problem")

# 2. The model, set up to return that form
model = init_chat_model(os.environ["MODEL_NAME"], model_provider="google_genai")
classifier = model.with_structured_output(TicketInfo)

# 3. The instructions, with a blank to fill in
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a support ticket triage assistant. Read the customer message and fill in the fields."),
    ("human", "{ticket}"),
])

# 4. Connect the pieces with a pipe
chain = prompt | classifier

tickets = [
    "I was charged twice for my subscription this month, please refund one payment.",
    "The app crashes every time I open the reports page. Our whole team is blocked!",
    "How do I change the email address on my account?",
    "Your support team ignored me for a week. This is unacceptable.",
]

for t in tickets:
    result = chain.invoke({"ticket": t})
    print("TICKET:", t)
    print("RESULT:", result)
    print()