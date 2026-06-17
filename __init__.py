"""
Unified Diagnosis System - Main Package

This is the main package for the Unified Diagnosis System that combines
CommonKADS rule-based methodology with LLM-based diagnosis.

The system provides a comprehensive diagnostic solution for both
cybersecurity and PC troubleshooting domains, with real Ollama LLM
integration and automatic fallback to mock responses.
"""

from controller.main_controller import UnifiedDiagnosisController
from model.diagnosis_model import DiagnosisModel, Hypothesis, Diagnosis, WebSource
from llm_service.mock_llm import MockLLMService
from llm_service.ollama_service import OllamaService
from llm_service import get_llm_service, check_ollama_status
from commonkads import CommonKADSRuleEngine
from pdf_reader import PDFReader

__version__ = "1.1.0"
__author__ = "Unified Diagnosis System Team"
__description__ = "A unified diagnostic system combining CommonKADS and LLM approaches (Ollama + Mock fallback)"

__all__ = [
    'UnifiedDiagnosisController',
    'DiagnosisModel',
    'Hypothesis',
    'Diagnosis',
    'WebSource',
    'MockLLMService',
    'OllamaService',
    'CommonKADSRuleEngine',
    'PDFReader',
    'get_llm_service',
    'check_ollama_status',
]