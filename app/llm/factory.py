import os
from typing import Optional
from langchain_core.language_models import BaseChatModel
from app.config.settings import settings

def get_llm(provider: Optional[str] = None, model_name: Optional[str] = None, temperature: float = 0.2) -> BaseChatModel:
    provider = (provider or settings.DEFAULT_LLM_PROVIDER).lower()

    if provider == "gemini":
        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set.")
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model=model_name or "gemini-2.0-flash-lite",
            google_api_key=api_key,
            temperature=temperature,
            max_retries=3
        )

    elif provider == "cerebras":
        api_key = settings.CEREBRAS_API_KEY or os.getenv("CEREBRAS_API_KEY")
        if not api_key:
            raise ValueError("CEREBRAS_API_KEY is not set.")
        from langchain_openai import ChatOpenAI
        target_model = model_name or "gemma-4-31b"
        return ChatOpenAI(
            model_name=target_model,
            openai_api_key=api_key,
            openai_api_base="https://api.cerebras.ai/v1",
            temperature=temperature
        )

    elif provider == "groq":
        api_key = settings.GROQ_API_KEY or os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY is not set.")
        from langchain_openai import ChatOpenAI
        target_model = model_name or "llama-3.3-70b-versatile"
        return ChatOpenAI(model_name=target_model, openai_api_key=api_key, openai_api_base="https://api.groq.com/openai/v1", temperature=temperature)

    elif provider == "openai":
        api_key = settings.OPENAI_API_KEY or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is not set.")
        from langchain_openai import ChatOpenAI
        target_model = model_name or "gpt-4o-mini"
        return ChatOpenAI(model_name=target_model, openai_api_key=api_key, temperature=temperature)

    elif provider == "openrouter":
        api_key = settings.OPENROUTER_API_KEY or os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY is not set.")
        from langchain_openai import ChatOpenAI
        target_model = model_name or "meta-llama/llama-3-70b-instruct"
        return ChatOpenAI(model_name=target_model, openai_api_key=api_key, openai_api_base="https://openrouter.ai/api/v1", temperature=temperature)

    elif provider == "ollama":
        from langchain_community.chat_models import ChatOllama
        target_model = model_name or "llama3"
        return ChatOllama(model=target_model, base_url=settings.OLLAMA_BASE_URL, temperature=temperature)

    else:
        # Default to groq if provider is unrecognised
        api_key = settings.GROQ_API_KEY or os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY is not set.")
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model_name="llama-3.3-70b-versatile", openai_api_key=api_key, openai_api_base="https://api.groq.com/openai/v1", temperature=temperature)
