"""LLM providers the user can pick on the setup screen."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from langchain_core.language_models import BaseChatModel


@dataclass
class Provider:
    key: str
    label: str
    key_hint: str
    key_url: str
    models: List[str] = field(default_factory=list)


PROVIDERS = {
    "groq": Provider("groq", "Groq", "gsk_…", "https://console.groq.com/keys",
                     ["llama-3.3-70b-versatile", "openai/gpt-oss-120b",
                      "moonshotai/kimi-k2-instruct", "llama-3.1-8b-instant"]),
    "openai": Provider("openai", "OpenAI", "sk-…", "https://platform.openai.com/api-keys",
                       ["gpt-4.1-mini", "gpt-4.1", "gpt-4o-mini", "gpt-4o"]),
    "anthropic": Provider("anthropic", "Claude", "sk-ant-…",
                          "https://console.anthropic.com/settings/keys",
                          ["claude-sonnet-5-6", "claude-haiku-5-5", "claude-opus-5-6"]),
    "google": Provider("google", "Gemini", "AIza…", "https://aistudio.google.com/apikey",
                       ["gemini-2.5-flash", "gemini-2.5-pro"]),
}


def make_llm(provider: str, api_key: str, model: str, temperature: float = 0.2) -> BaseChatModel:
    if provider == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(api_key=api_key, model=model, temperature=temperature)
    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(api_key=api_key, model=model, temperature=temperature)
    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(api_key=api_key, model=model, temperature=temperature, max_tokens=4096)
    if provider == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(google_api_key=api_key, model=model, temperature=temperature)
    raise ValueError(f"Unknown provider: {provider}")


def validate_llm(provider: str, api_key: str, model: str) -> str:
    """Make one tiny call. Returns '' on success, else a short error message."""
    try:
        make_llm(provider, api_key, model).invoke("Reply with the single word: ok")
        return ""
    except Exception as e:  # surface the provider's message, trimmed
        msg = str(e)
        return msg[:300] + ("…" if len(msg) > 300 else "")
