import os
from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "gemini")


def get_llm():
    if PROVIDER == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(
            model="qwen2.5:7b",
            base_url="http://10.1.2.205:11435",
            temperature=0,
        )
    from langchain_google_genai import ChatGoogleGenerativeAI
    return ChatGoogleGenerativeAI(
        model="gemini-3.8-flash",
        google_api_key=os.environ["GEMINI_API_KEY"],
        timeout=30,
        max_retries=2,
    )