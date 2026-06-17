"""
Diagnosis Model for Unified Diagnosis System

This module implements the data model for the unified diagnosis system,
managing symptoms, hypotheses, diagnoses, and other diagnostic data.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple
from datetime import datetime


@dataclass
class WebSource:
    """Represents a web source for diagnostic information"""
    title: str
    url: str
    summary: str
    accessed_date: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))


@dataclass
class Hypothesis:
    """Represents a diagnostic hypothesis or possible cause"""
    name: str
    confidence: float  # 0.0 to 1.0
    status: str     # "Descartada", "Posible", "Probable"
    
    def __post_init__(self):
        # Normalize status based on confidence
        if self.confidence < 0.3:
            self.status = "Descartada"
        elif self.confidence < 0.7:
            self.status = "Posible"
        else:
            self.status = "Probable"


@dataclass
class Diagnosis:
    """Represents the final diagnosis"""
    name: str
    confidence: float  # 0.0 to 1.0
    recommendations: List[str] = field(default_factory=list)


class DiagnosisModel:
    """
    Core model for the unified diagnosis system.
    
    Manages all diagnostic data including symptoms, hypotheses, diagnoses,
    and web sources for both CommonKADS and LLM diagnostic approaches.
    """
    
    # Symptoms available for the unified diagnosis domain
    AVAILABLE_SYMPTOMS = [
        "No enciende",
        "Pantalla azul (BSOD)",
        "Reinicio inesperado",
        "Sin conexión a internet",
        "Lentitud general",
        "Ruido extraño (ventiladores/disco)",
        "Sobrecalentamiento",
        "Error al iniciar aplicaciones",
        "Pantalla negra",
        "Sonido de pitido al iniciar",
        "Disco duro no detectado",
        "USB no funciona"
    ]
    
    def __init__(self):
        self._symptoms: List[str] = []
        self._selected_pdf_paths: List[str] = []
        self._web_sources: List[WebSource] = []
        self._hypotheses: List[Hypothesis] = []
        self._final_diagnosis: Optional[Diagnosis] = None
        self._justification: str = ""
        self._mode: str = "Local"  # "Local" or "Web"
        self._knowledge_model: str = "General"  # Modelo de conocimiento a usar
        # Extracted text contexts for LLM consumption
        self._pdf_context: List[str] = []   # Extracted text from PDFs
        self._web_context: str = ""           # Manual web source text
        
    # === Getters and Setters ===
    
    @property
    def symptoms(self) -> List[str]:
        return self._symptoms.copy()
    
    @symptoms.setter
    def symptoms(self, value: List[str]):
        self._symptoms = value
        # Clear diagnosis when symptoms change
        self._hypotheses = []
        self._final_diagnosis = None
        self._justification = ""
    
    def add_symptom(self, symptom: str):
        if symptom not in self._symptoms:
            self._symptoms.append(symptom)
            self._clear_diagnosis()
    
    def remove_symptom(self, symptom: str):
        if symptom in self._symptoms:
            self._symptoms.remove(symptom)
            self._clear_diagnosis()
    
    def clear_symptoms(self):
        self._symptoms = []
        self._clear_diagnosis()
    
    def _clear_diagnosis(self):
        """Clear diagnosis when symptoms change"""
        self._hypotheses = []
        self._final_diagnosis = None
        self._justification = ""
    
    @property
    def pdf_paths(self) -> List[str]:
        return self._selected_pdf_paths.copy()
    
    def add_pdf(self, path: str):
        if path not in self._selected_pdf_paths:
            self._selected_pdf_paths.append(path)
    
    def remove_pdf(self, path: str):
        if path in self._selected_pdf_paths:
            self._selected_pdf_paths.remove(path)
    
    def clear_pdfs(self):
        self._selected_pdf_paths = []
    
    @property
    def web_sources(self) -> List[WebSource]:
        return self._web_sources.copy()
    
    def add_web_source(self, source: WebSource):
        self._web_sources.append(source)
    
    def remove_web_source(self, index: int):
        if 0 <= index < len(self._web_sources):
            self._web_sources.pop(index)
    
    def clear_web_sources(self):
        self._web_sources = []
    
    @property
    def hypotheses(self) -> List[Hypothesis]:
        return self._hypotheses.copy()
    
    @hypotheses.setter
    def hypotheses(self, value: List[Hypothesis]):
        self._hypotheses = value
    
    @property
    def final_diagnosis(self) -> Optional[Diagnosis]:
        return self._final_diagnosis
    
    @final_diagnosis.setter
    def final_diagnosis(self, value: Optional[Diagnosis]):
        self._final_diagnosis = value
    
    @property
    def justification(self) -> str:
        return self._justification
    
    @justification.setter
    def justification(self, value: str):
        self._justification = value
    
    @property
    def mode(self) -> str:
        return self._mode
    
    @mode.setter
    def mode(self, value: str):
        if value in ["Local", "Web"]:
            self._mode = value
    
    @property
    def knowledge_model(self) -> str:
        return self._knowledge_model
    
    @knowledge_model.setter
    def knowledge_model(self, value: str):
        self._knowledge_model = value
    
    @property
    def pdf_context(self) -> List[str]:
        """Get extracted PDF text content for LLM context"""
        return self._pdf_context.copy()

    @pdf_context.setter
    def pdf_context(self, value: List[str]):
        """Set extracted PDF text content"""
        self._pdf_context = value

    @property
    def web_context(self) -> str:
        """Get manual web source text for LLM context"""
        return self._web_context

    @web_context.setter
    def web_context(self, value: str):
        """Set manual web source text"""
        self._web_context = value

    # === Utility Methods ===
    
    def has_symptoms(self) -> bool:
        """Check if there are symptoms selected"""
        return len(self._symptoms) > 0
    
    def has_diagnosis(self) -> bool:
        """Check if there is a completed diagnosis"""
        return self._final_diagnosis is not None
    
    def has_pdfs(self) -> bool:
        """Check if there are PDFs loaded"""
        return len(self._selected_pdf_paths) > 0
    
    def get_pdf_info(self) -> List[Tuple[str, str, int]]:
        """Get PDF information: (path, name, size)"""
        import os
        info = []
        for path in self._selected_pdf_paths:
            if os.path.exists(path):
                size = os.path.getsize(path)
                info.append((path, os.path.basename(path), size))
            else:
                info.append((path, os.path.basename(path), 0))
        return info
    
    def is_ready_for_diagnosis(self) -> tuple:
        """
        Check if system is ready for diagnosis.
        Returns (bool, str): (is ready, error message)
        
        PDFs and web sources are optional — the LLM can diagnose with symptoms
        alone. However, if PDFs are selected, their context should be extracted
        before diagnosis for better results.
        """
        if not self.has_symptoms():
            return False, "Seleccione al menos un síntoma"
        
        # PDFs and web sources are no longer mandatory — the LLM can diagnose
        # with symptoms alone, but context improves accuracy when provided.
        # No blocking requirement for PDFs.
        
        return True, ""

__all__ = [
    'DiagnosisModel',
    'Hypothesis',
    'Diagnosis',
    'WebSource'
]