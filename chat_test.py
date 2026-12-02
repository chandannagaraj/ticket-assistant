import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()  # reads your .env file

model = init_chat_model(os.environ["MODEL_NAME"], model_provider="google_genai")

reply = model.invoke("In one sentence, what does a customer support agent do?")
print(reply.text)