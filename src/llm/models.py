"""Groq Model Registry and Runtime Fallback Management for SQLGPT.

Configures primary, fast, and backup Groq LLM models and provides
automatic fallback chains for high reliability against rate limits (HTTP 429)
or service disruptions.
"""

from typing import Dict, Any, List, Optional
from langchain_groq import ChatGroq


# Catalog of Groq models supported by SQLGPT (active production models)
GROQ_MODELS: Dict[str, Dict[str, Any]] = {
    "llama-3.1-8b-instant": {
        "name": "Llama 3.1 8B Instant",
        "description": "Primary default: Ultra-fast, universal free-tier access, optimal for high throughput SQL generation.",
        "context_length": 131072,
        "is_default": True,
        "role": "primary"
    },
    "openai/gpt-oss-120b": {
        "name": "GPT-OSS 120B",
        "description": "Advanced reasoning model: 120B MoE flagship for complex multi-table joins and analytics.",
        "context_length": 131072,
        "is_default": False,
        "role": "flagship"
    },
    "openai/gpt-oss-20b": {
        "name": "GPT-OSS 20B",
        "description": "Balanced reasoning: Lightweight MoE model with fast response and structured SQL output.",
        "context_length": 131072,
        "is_default": False,
        "role": "fast_reasoning"
    },
    "qwen/qwen3.8-27b": {
        "name": "Qwen 3.8 27B",
        "description": "High-capability reasoning model with advanced tool and structured output support.",
        "context_length": 131072,
        "is_default": False,
        "role": "preview"
    },
    "llama-3.3-70b-versatile": {
        "name": "Llama 3.3 70B Versatile",
        "description": "Enterprise model: Heavy reasoning for analytical queries (requires funded/enterprise Groq tier).",
        "context_length": 131072,
        "is_default": False,
        "role": "enterprise"
    }
}

DEFAULT_MODEL_ID = "llama-3.1-8b-instant"
FALLBACK_ORDER = ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "qwen/qwen3.8-27b"]


def build_groq_llm(api_key: str, model_name: str, temperature: float = 0.0) -> ChatGroq:
    """Instantiate a single ChatGroq LLM instance."""
    return ChatGroq(
        groq_api_key=api_key,
        model_name=model_name,
        temperature=temperature,
        streaming=True,
        max_retries=2
    )


def get_groq_llm_with_fallbacks(api_key: str, preferred_model: Optional[str] = None,
                                temperature: float = 0.0) -> Any:
    """Construct an LCEL Runnable with automatic runtime fallbacks across Groq models.

    If the primary model hits a rate limit (429) or transient error,
    LangChain automatically executes the request using the next fallback model.
    """
    primary_id = preferred_model if preferred_model in GROQ_MODELS else DEFAULT_MODEL_ID
    primary_llm = build_groq_llm(api_key, primary_id, temperature=temperature)

    # Build list of backup models excluding the primary
    backup_ids = [m for m in [DEFAULT_MODEL_ID] + FALLBACK_ORDER if m != primary_id]
    fallback_llms = [build_groq_llm(api_key, m_id, temperature=temperature) for m_id in backup_ids]

    # Bind fallbacks in LangChain LCEL
    return primary_llm.with_fallbacks(fallback_llms)
