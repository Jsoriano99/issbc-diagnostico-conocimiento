"""
Controller Package for Unified Diagnosis System

This package contains the main application controller that coordinates
between CommonKADS and LLM diagnostic approaches, with Ollama integration
and PDF context extraction.
"""

from .main_controller import (
    UnifiedDiagnosisController,
    LLMEvaluationThread,
    CommonKADSEvaluationThread,
    LLMDiagnosisThread,
    OllamaCheckThread,
)

__all__ = [
    'UnifiedDiagnosisController',
    'LLMEvaluationThread',
    'CommonKADSEvaluationThread',
    'LLMDiagnosisThread',
    'OllamaCheckThread',
]