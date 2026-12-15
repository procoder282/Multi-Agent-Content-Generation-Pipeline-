import time ## to calculate how long the LLM takes to generate a response.
from app.llm import get_llm #Selects the language model and temperature

# Passes agent name, instructions and input
def call_llm(agent:str,system:str,user:str,temperature = 0.3):
    llm = get_llm(temperature)
    start  = time.perf_counter()
    resp = llm.invoke([("system", system), ("human", user)])
    latency = time.perf_counter() - start
    usage = getattr(resp, "usage_metadata", None) or {}
    metric = {
        "agent": agent,
        "latency_s": round(latency, 2),
        "input_tokens": usage.get("input_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
        "total_tokens": usage.get("total_tokens", 0),
    }
    return resp.content, metric