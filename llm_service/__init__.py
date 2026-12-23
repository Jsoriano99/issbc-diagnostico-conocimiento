"""
LLM Service Package for Unified Diagnosis System

This package provides LLM diagnostic services with automatic fallback:
- OllamaService: Real LLM inference via local Ollama instance (primary)
- MockLLMService: Hardcoded mock responses (fallback when Ollama is unavailable)

The factory function get_llm_service() automatically selects the best available
service, preferring Ollama when running and falling back to mock responses.
"""

import logging
from typing import Optional

from llm_service.mock_llm import MockLLMService
from llm_service.ollama_service import OllamaService, DEFAULT_MODEL

logger = logging.getLogger(__name__)


def get_llm_service(model: str = DEFAULT_MODEL):
    """
    Factory function that returns the appropriate LLM service.

    Tries OllamaService first. If Ollama is not running or unreachable,
    falls back to MockLLMService so the application never crashes.

    Args:
        model: The Ollama model to use (default: gemma3).
               Options: gemma3, deepseek-r1, cogito, etc.

    Returns:
        An LLM service instance (OllamaService or MockLLMService).
    """
    try:
        service = OllamaService(model=model)

        if service.check_availability():
            logger.info(f"Using Ollama LLM service (model: {model})")
            return service
        else:
            logger.warning("Ollama not available — using MockLLMService as fallback")
            return MockLLMService()

    except Exception as e:
        logger.error(f"Unexpected error initializing OllamaService: {e} — using MockLLMService")
        return MockLLMService()


def check_ollama_status() -> dict:
    """
    Check the status of the Ollama service and return diagnostic info.

    Returns:
        Dictionary with keys:
        - 'available': bool — whether Ollama is reachable
        - 'models': list[str] — available model names (empty if unavailable)
        - 'service_type': str — "ollama" or "mock"
        - 'default_model': str — the configured default model
    """
    try:
        service = OllamaService(model=DEFAULT_MODEL)
        available = service.check_availability()
        models = service.list_models() if available else []

        # If the default model is not installed, use the first one that is
        model = DEFAULT_MODEL
        if models and not any(m.split(":")[0] == DEFAULT_MODEL for m in models):
            model = models[0]

        return {
            "available": available,
            "models": models,
            "service_type": "ollama" if available else "mock",
            "default_model": model,
        }

    except Exception as e:
        logger.error(f"Error checking Ollama status: {e}")
        return {
            "available": False,
            "models": [],
            "service_type": "mock",
            "default_model": "mock",
        }


__all__ = ['MockLLMService', 'OllamaService', 'llm_service', 'get_llm_service', 'check_ollama_status']