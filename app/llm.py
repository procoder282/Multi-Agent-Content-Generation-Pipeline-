import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

def get_llm(temperature: float = 0.3, model: str | None = None) -> ChatGroq:
    return ChatGroq(
        model=model or os.getenv("MODEL_NAME", "openai/gpt-oss-120b"),
        temperature=temperature,
        max_retries=0,   # we handle retries ourselves so they are measured
    )