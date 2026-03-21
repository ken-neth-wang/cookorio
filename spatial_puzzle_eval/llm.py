"""Simple LLM adapter for the spatial eval CLI.

Provides a minimal LLM calling interface without FLE dependencies.
Supports OpenAI-compatible APIs (OpenAI, Z.ai, DeepSeek, etc.)
"""

import os
import asyncio
from typing import Optional


async def call_llm(
    prompt: str,
    model: str,
    max_tokens: int = 100000,
    temperature: float = 0.0,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
) -> str:
    """Call an LLM with the given prompt.
    
    Args:
        prompt: The user prompt to send
        model: Model identifier (e.g., "gpt-4o", "zai-glm-4.7")
        max_tokens: Maximum tokens in response
        temperature: Sampling temperature
        api_key: API key (defaults to env var based on model prefix)
        base_url: API base URL (defaults to provider-specific URL)
    
    Returns:
        The LLM response text
    
    Environment variables:
        OPENAI_API_KEY - For openai-* models
        ZAI_API_KEY - For zai-* models  
        DEEPSEEK_API_KEY - For deepseek-* models
        ANTHROPIC_API_KEY - For anthropic-* models
    """
    # Try to import openai
    try:
        from openai import AsyncOpenAI
    except ImportError:
        raise ImportError(
            "The 'openai' package is required for LLM calls. "
            "Install with: pip install openai"
        )
    
    # Determine provider from model prefix
    if model.startswith("zai-"):
        actual_model = model[4:]  # Remove "zai-" prefix
        api_key = api_key or os.environ.get("ZAI_API_KEY")
        # Coding Plan endpoint (for GLM Coding Plan subscription)
        base_url = base_url or "https://api.z.ai/api/coding/paas/v4"
    elif model.startswith("openai-"):
        actual_model = model[7:]  # Remove "openai-" prefix
        api_key = api_key or os.environ.get("OPENAI_API_KEY")
        base_url = base_url or None  # Use OpenAI default
    elif model.startswith("deepseek-"):
        actual_model = model[9:]  # Remove "deepseek-" prefix
        api_key = api_key or os.environ.get("DEEPSEEK_API_KEY")
        base_url = base_url or "https://api.deepseek.com/v1"
    elif model.startswith("anthropic-"):
        # Anthropic via OpenAI-compatible API (if available)
        actual_model = model[10:]  # Remove "anthropic-" prefix
        api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        base_url = base_url or "https://api.anthropic.com/v1"
    else:
        # Treat as bare model name, use OpenAI
        actual_model = model
        api_key = api_key or os.environ.get("OPENAI_API_KEY")
    
    if not api_key:
        raise ValueError(
            f"No API key found for model '{model}'. "
            f"Set the appropriate environment variable (e.g., ZAI_API_KEY, OPENAI_API_KEY)."
        )
    
    client = AsyncOpenAI(api_key=api_key, base_url=base_url)
    
    response = await client.chat.completions.create(
        model=actual_model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
        temperature=temperature,
    )
    
    # Handle GLM models that return reasoning_content
    message = response.choices[0].message
    content = message.content
    if not content and hasattr(message, 'reasoning_content') and message.reasoning_content:
        content = message.reasoning_content
    
    return content


def get_llm_caller(model: str, timeout: float = 300.0):
    """Get an async LLM caller function for the given model.
    
    Usage:
        llm_call = get_llm_caller("zai-glm-4.7")
        response = await llm_call("What is 2+2?")
    """
    async def llm_call(prompt: str) -> str:
        import time
        print(f"[LLM] calling {model}...", flush=True)
        t0 = time.time()
        try:
            result = await asyncio.wait_for(
                call_llm(prompt, model),
                timeout=timeout
            )
            print(f"[LLM] responded in {time.time()-t0:.1f}s", flush=True)
            return result
        except asyncio.TimeoutError:
            print(f"[LLM] TIMEOUT after {time.time()-t0:.0f}s!", flush=True)
            raise
        except Exception as e:
            print(f"[LLM] ERROR after {time.time()-t0:.0f}s: {e}", flush=True)
            raise
    
    return llm_call
