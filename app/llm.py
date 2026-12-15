import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

def get_llm(temperature: float = 0.3) -> ChatGroq:
    return ChatGroq(
        model = os.getenv("MODEL_NAME","llama-3.3-70b-versatile"),
        temperature = temperature,
    )
