"""
Unified Diagnosis Controller for the Unified Diagnosis System

This module implements the main controller that coordinates between
CommonKADS rule-based diagnosis and LLM-based diagnosis, providing
a unified interface for the MVC architecture.

Integration points:
- OllamaService (real LLM) with automatic fallback to MockLLMService
- PDFReader for extracting text from PDFs as LLM context
- CommonKADS engine as the rule-based alternative

The controller now uses switch_to_page() for navigation instead of
opening separate QDialog windows. All views live as permanent pages
in the MainWindow's QStackedWidget.
"""

import logging
from typing import List, Dict, Any, Optional

from PyQt6.QtCore import QObject, pyqtSignal, QThread

from model.diagnosis_model import DiagnosisModel, Hypothesis, Diagnosis, WebSource
from llm_service import get_llm_service, check_ollama_status
from llm_service.mock_llm import MockLLMService
from llm_service.ollama_service import OllamaService, DEFAULT_MODEL
from commonkads.engine import CommonKADSRuleEngine
from pdf_reader import PDFReader

logger = logging.getLogger(__name__)


class LLMEvaluationThread(QThread):
    """Thread for evaluating hypotheses via LLM without blocking the UI."""
    
    result_ready = pyqtSignal(list)  # hypotheses
    error = pyqtSignal(str)
    
    def __init__(self, llm_service, symptoms: List[str],
                 pdf_context: List[str], mode: str,
                 knowledge_model: str = "General"):
        super().__init__()
        self.llm_service = llm_service
        self.symptoms = symptoms
        self.pdf_context = pdf_context
        self.mode = mode
        self.knowledge_model = knowledge_model
    
    def run(self):
        try:
            hypotheses_raw = self.llm_service.evaluate_hypotheses(
                self.symptoms, self.pdf_context, self.mode, self.knowledge_model
            )
            hypotheses = []
            for name, confidence in hypotheses_raw:
                hypotheses.append(Hypothesis(
                    name=name,
                    confidence=confidence,
                    status=""
                ))
            self.result_ready.emit(hypotheses)
        except Exception as e:
            logger.error(f"Error in LLM evaluation thread: {e}")
            self.error.emit(str(e))


class CommonKADSEvaluationThread(QThread):
    """Thread for evaluating hypotheses via CommonKADS without blocking the UI."""
    
    result_ready = pyqtSignal(dict)  # diagnosis result
    error = pyqtSignal(str)
    
    def __init__(self, commonkads_engine: CommonKADSRuleEngine,
                 symptoms: List[str], context: Dict[str, Any]):
        super().__init__()
        self.engine = commonkads_engine
        self.symptoms = symptoms
        self.context = context
    
    def run(self):
        try:
            result = self.engine.diagnose(self.symptoms, self.context)
            self.result_ready.emit(result)
        except Exception as e:
            logger.error(f"Error in CommonKADS evaluation thread: {e}")
            self.error.emit(str(e))


class LLMDiagnosisThread(QThread):
    """Thread for running LLM diagnosis without blocking the UI."""
    
    result_ready = pyqtSignal(object, str)  # diagnosis, justification
    error = pyqtSignal(str)
    
    def __init__(self, llm_service, symptoms: List[str],
                 pdf_context: List[str], web_source_objects: List[WebSource],
                 web_context: str, mode: str,
                 knowledge_model: str = "General"):
        super().__init__()
        self.llm_service = llm_service
        self.symptoms = symptoms
        self.pdf_context = pdf_context
        self.web_source_objects = web_source_objects
        self.web_context = web_context
        self.mode = mode
        self.knowledge_model = knowledge_model
    
    def run(self):
        try:
            # Build web context list from WebSource objects and manual context text
            web_context_list = [s.summary for s in self.web_source_objects]
            if self.web_context:
                web_context_list.append(self.web_context)
            
            # Use extracted PDF text content for LLM context
            pdf_ctx = self.pdf_context if self.pdf_context else None
            
            result = self.llm_service.diagnose(
                self.symptoms, pdf_ctx, web_context_list, self.mode,
                self.knowledge_model
            )
            
            # BUG 2 FIX: Parse confidence from LLM response instead of hardcoding
            # result is a 4-tuple: (diagnosis_name, justification, recommendations, confidence)
            # For backward compatibility, also handle 3-tuple from old mock service
            if len(result) >= 4:
                confidence = result[3]
            else:
                # Fallback: use 0.75 for mock if somehow we get a 3-tuple
                confidence = 0.75
            
            diagnosis = Diagnosis(
                name=result[0],
                confidence=confidence,
                recommendations=result[2]
            )
            justification = result[1]
            self.result_ready.emit(diagnosis, justification)
        except Exception as e:
            logger.error(f"Error in LLM diagnosis thread: {e}")
            self.error.emit(str(e))


class OllamaCheckThread(QThread):
    """Thread for checking Ollama availability without blocking the UI."""
    
    result = pyqtSignal(dict)  # status dict
    
    def run(self):
        try:
            status = check_ollama_status()
            self.result.emit(status)
        except Exception as e:
            logger.error(f"Error checking Ollama status: {e}")
            self.result.emit({
                "available": False,
                "models": [],
                "service_type": "mock",
                "default_model": "mock",
                "error": str(e),
            })


class UnifiedDiagnosisController(QObject):
    """
    Main controller for the unified diagnosis system.
    
    Coordinates between:
    - CommonKADS rule engine (structured expert knowledge)
    - LLM service (AI-based reasoning, via Ollama or mock fallback)
    - PDF reader (extracts text from PDFs for LLM context)
    - Data model (application state)
    - View components (user interface via MainWindow pages)
    
    Navigation uses switch_to_page() instead of opening QDialog windows.
    """
    
    # Signals for UI updates
    hypotheses_updated = pyqtSignal(list)
    diagnosis_updated = pyqtSignal(object)
    justification_updated = pyqtSignal(str, list, list)
    status_updated = pyqtSignal(str)
    commonkads_result_updated = pyqtSignal(dict)
    loading_started = pyqtSignal()
    loading_finished = pyqtSignal()
    ollama_status_updated = pyqtSignal(dict)
    
    def __init__(self, view_main_window=None):
        super().__init__()
        
        # Core components
        self.view = view_main_window
        self.model = DiagnosisModel()
        self.commonkads_engine = CommonKADSRuleEngine()
        self.pdf_reader = PDFReader()
        
        # Last CommonKADS result (for showing in views)
        self._last_commonkads_result: Optional[Dict[str, Any]] = None
        
        # LLM service — initialized via factory (Ollama or mock fallback)
        self._llm_service = None
        self._ollama_status = {
            "available": False,
            "models": [],
            "service_type": "mock",
            "default_model": "mock",
        }
        
        # Threads for non-blocking operations
        self._evaluation_thread = None
        self._commonkads_thread = None
        self._diagnosis_thread = None
        self._ollama_check_thread = None
        
        # Initialize LLM service in background
        self._initialize_llm_service()
        
        # Update views with initial state
        self._update_all_views()
    
    def _initialize_llm_service(self):
        """Initialize the LLM service, checking Ollama availability."""
        self.status_updated.emit("Verificando conexión con Ollama...")
        
        self._ollama_check_thread = OllamaCheckThread()
        self._ollama_check_thread.result.connect(self._on_ollama_status_checked)
        self._ollama_check_thread.start()
    
    def _on_ollama_status_checked(self, status: dict):
        """Handle Ollama availability check result."""
        self._ollama_status = status
        self.ollama_status_updated.emit(status)
        
        # Initialize appropriate LLM service
        if status.get("available", False):
            model = status.get("default_model", DEFAULT_MODEL)
            self._llm_service = OllamaService(model=model)
            service_type = "Ollama (IA real)"
            self.status_updated.emit(f"Ollama conectado — modelo: {model}")
        else:
            self._llm_service = MockLLMService()
            service_type = "Mock (simulación)"
            self.status_updated.emit("Ollama no disponible — usando servicio Mock")
    
    @property
    def llm_service(self):
        """Get the current LLM service, initializing if needed."""
        if self._llm_service is None:
            self._llm_service = get_llm_service()
        return self._llm_service
    
    def get_ollama_status(self) -> dict:
        """Get the current Ollama status info."""
        return self._ollama_status.copy()
    
    def refresh_ollama_status(self):
        """Re-check Ollama availability (useful after starting Ollama)."""
        self._initialize_llm_service()
    
    def set_llm_model(self, model_name: str):
        """
        Switch the LLM model (Ollama models only).
        
        Args:
            model_name: Name of the Ollama model (e.g., "gemma3", "deepseek-r1", "cogito").
        """
        if isinstance(self._llm_service, OllamaService):
            self._llm_service = OllamaService(model=model_name)
            self.status_updated.emit(f"Modelo cambiado a: {model_name}")
        else:
            self.status_updated.emit("Cambio de modelo solo disponible con Ollama")
    
    def set_view(self, view):
        """Set the main view reference"""
        self.view = view
        self._update_all_views()
    
    def _connect_view_signals(self):
        """Connect view signals to controller handlers"""
        if not self.view:
            return
        
        # Signals are now connected in MainWindow.set_controller()
        # which calls this method after setting the controller.
        # The views are persistent pages, not transient dialogs.
    
    # === Event handlers from the View ===
    
    def _on_symptoms_changed(self, symptoms: list):
        """Handle symptom change"""
        self.model.symptoms = symptoms
        self.status_updated.emit(f"Síntomas seleccionados: {len(symptoms)}")
    
    def _on_mode_changed(self, mode: str):
        """Handle mode change"""
        self.model.mode = mode
        self.status_updated.emit(f"Modo cambiado a: {mode}")
    
    def _on_knowledge_model_changed(self, knowledge_model: str):
        """Handle knowledge model change"""
        self.model.knowledge_model = knowledge_model
        self.status_updated.emit(f"Modelo de conocimiento: {knowledge_model}")
    
    def _on_add_pdf(self, path: str):
        """Add a PDF to the model and extract its text content"""
        self.model.add_pdf(path)
        # Extract PDF text content immediately
        self._extract_pdf_context()
        
        if self.view:
            self.view.update_pdf_view(self.model.get_pdf_info())
        self.status_updated.emit(f"PDF añadido: {path}")
    
    def _on_remove_pdf(self, path: str):
        """Remove a PDF from the model and re-extract remaining PDFs"""
        self.model.remove_pdf(path)
        self._extract_pdf_context()
        
        if self.view:
            self.view.update_pdf_view(self.model.get_pdf_info())
        self.status_updated.emit(f"PDF eliminado: {path}")
    
    def _on_clear_pdfs(self):
        """Clear all PDFs and their extracted context"""
        self.model.clear_pdfs()
        self.model.pdf_context = []
        
        if self.view:
            self.view.update_pdf_view(self.model.get_pdf_info())
        self.status_updated.emit("Todos los PDFs eliminados")
    
    # BUG 3: Web source management handlers
    def _on_add_web_source(self, source_data: dict):
        """Handle adding a web source from the view"""
        source = WebSource(
            title=source_data["title"],
            url=source_data["url"],
            summary=source_data["summary"],
        )
        self.model.add_web_source(source)
        
        # Update web_context with all source summaries
        self._update_web_context()
        
        if self.view:
            self.view.update_web_sources_view(self.model.web_sources)
        self.status_updated.emit(f"Fuente web añadida: {source.title}")
    
    def _on_remove_web_source(self, index: int):
        """Handle removing a web source by index"""
        self.model.remove_web_source(index)
        
        # Update web_context
        self._update_web_context()
        
        if self.view:
            self.view.update_web_sources_view(self.model.web_sources)
        self.status_updated.emit("Fuente web eliminada")
    
    def _on_clear_web_sources(self):
        """Handle clearing all web sources"""
        self.model.clear_web_sources()
        self.model.web_context = ""
        
        if self.view:
            self.view.update_web_sources_view(self.model.web_sources)
        self.status_updated.emit("Todas las fuentes web eliminadas")
    
    def _update_web_context(self):
        """Update the model's web_context from all web sources"""
        summaries = [s.summary for s in self.model.web_sources]
        self.model.web_context = "\n\n".join(summaries) if summaries else ""
    
    # BUG 6: Show CommonKADS results
    def _on_show_commonkads(self):
        """Show CommonKADS results in the hypothesis view"""
        if self._last_commonkads_result is None:
            if self.view:
                self.view.show_error("No hay resultados CommonKADS. Ejecute 'Evaluar Hipótesis' primero.")
            return
        
        if self.view:
            # Navigate to hypothesis page and show results
            self.view.enable_page("hypothesis")
            self.view.switch_to_page("hypothesis")
            self.view.update_commonkads_results(self._last_commonkads_result)
    
    def _on_evaluate_hypotheses(self):
        """Evaluate hypotheses using both CommonKADS and LLM"""
        if not self.model.has_symptoms():
            if self.view:
                self.view.show_error("Seleccione al menos un síntoma")
            return
        
        self._start_unified_evaluation()
    
    def _on_diagnose(self):
        """Execute diagnosis using both CommonKADS and LLM"""
        ready, error_message = self.model.is_ready_for_diagnosis()
        if not ready:
            if self.view:
                self.view.show_error(error_message)
            return
        
        self._start_unified_diagnosis()
    
    def _on_show_justification(self):
        """Show the justification view"""
        if not self.model.has_diagnosis():
            if self.view:
                self.view.show_warning("Primero debe ejecutar el diagnóstico")
            return
        
        if self.view:
            self.view.enable_page("justification")
            self.view.switch_to_page("justification")
            references = []
            if self.model.pdf_paths:
                references = self.model.pdf_paths
            if self.model.web_sources:
                references.extend([s.url for s in self.model.web_sources])
            self.view.update_justification_view(
                self.model.justification,
                self.model.symptoms,
                references
            )
    
    def _on_show_pdfs(self):
        """Show the PDFs view"""
        if self.view:
            self.view.switch_to_page("pdfs")
            self.view.update_pdf_view(self.model.get_pdf_info())
    
    def _on_show_web_sources(self):
        """Show the web sources view"""
        if self.view:
            self.view.switch_to_page("web_sources")
            self.view.update_web_sources_view(self.model.web_sources)
    
    # === Unified diagnostic methods ===
    
    def _start_unified_evaluation(self):
        """Start unified evaluation using both CommonKADS and LLM"""
        self.loading_started.emit()
        self.status_updated.emit("Evaluando con CommonKADS y LLM...")
        
        # Ensure PDF context is up-to-date before evaluation
        if self.model.pdf_paths and not self.model.pdf_context:
            self._extract_pdf_context()
        
        # Start CommonKADS evaluation in background
        self._commonkads_thread = CommonKADSEvaluationThread(
            self.commonkads_engine,
            self.model.symptoms,
            {"mode": self.model.mode, "knowledge_model": self.model.knowledge_model}
        )
        self._commonkads_thread.result_ready.connect(self._on_commonkads_evaluation_finished)
        self._commonkads_thread.error.connect(self._on_evaluation_error)
        self._commonkads_thread.start()
        
        # BUG 5: Pass knowledge_model to LLM evaluation
        # Start LLM evaluation in background
        self._evaluation_thread = LLMEvaluationThread(
            self.llm_service,
            self.model.symptoms,
            self.model.pdf_context,
            self.model.mode,
            self.model.knowledge_model
        )
        self._evaluation_thread.result_ready.connect(self._on_llm_evaluation_finished)
        self._evaluation_thread.error.connect(self._on_evaluation_error)
        self._evaluation_thread.start()
        
        # Loading finished after both threads complete (built-in QThread.finished)
        self._commonkads_thread.finished.connect(self.loading_finished)
        self._evaluation_thread.finished.connect(self.loading_finished)
    
    def _on_commonkads_evaluation_finished(self, result: dict):
        """Handle CommonKADS evaluation result"""
        # BUG 1/6: Store result and display in hypothesis view
        self._last_commonkads_result = result
        self.commonkads_result_updated.emit(result)
        self.status_updated.emit(
            f"CommonKADS: {len(result.get('applied_rules', []))} reglas aplicadas"
        )
        
        # Show CommonKADS results in the hypothesis view
        if self.view:
            self.view.update_commonkads_results(result)
    
    def _on_llm_evaluation_finished(self, hypotheses: list):
        """Handle LLM evaluation result"""
        self.model.hypotheses = hypotheses
        
        if self.view:
            # Enable and navigate to hypothesis page
            self.view.enable_page("hypothesis")
            self.view.switch_to_page("hypothesis")
            self.view.update_hypothesis_view(hypotheses, simulated=self.llm_service.used_fallback)
        
        self.hypotheses_updated.emit(hypotheses)
        self.status_updated.emit(f"LLM: {len(hypotheses)} hipótesis evaluadas")
    
    def _on_evaluation_error(self, error: str):
        """Handle evaluation error"""
        self.loading_finished.emit()
        if self.view:
            self.view.show_error(f"Error en evaluación: {error}")
        self.status_updated.emit("Error en evaluación")
    
    def _start_unified_diagnosis(self):
        """Start unified diagnosis using LLM (CommonKADS result already available)"""
        self.loading_started.emit()
        self.status_updated.emit("Generando diagnóstico unificado...")
        
        # Run CommonKADS synchronously (fast, ensures fallback is available)
        try:
            self._last_commonkads_result = self.commonkads_engine.diagnose(
                self.model.symptoms,
                {"mode": self.model.mode, "knowledge_model": self.model.knowledge_model}
            )
            self.commonkads_result_updated.emit(self._last_commonkads_result)
        except Exception as e:
            logger.warning(f"CommonKADS evaluation failed: {e}")
            self._last_commonkads_result = None
        
        # Ensure PDF context is up-to-date before diagnosis
        if self.model.pdf_paths and not self.model.pdf_context:
            self._extract_pdf_context()
        
        # BUG 5: Pass knowledge_model to LLM diagnosis
        self._diagnosis_thread = LLMDiagnosisThread(
            self.llm_service,
            self.model.symptoms,
            self.model.pdf_context,
            self.model.web_sources,
            self.model.web_context,
            self.model.mode,
            self.model.knowledge_model
        )
        
        self._diagnosis_thread.result_ready.connect(self._on_diagnosis_finished)
        self._diagnosis_thread.error.connect(self._on_diagnosis_error)
        self._diagnosis_thread.finished.connect(self.loading_finished)
        
        self._diagnosis_thread.start()
    
    # Phrases that indicate the LLM couldn't produce a real diagnosis
    _LLM_REFUSAL_PATTERNS = [
        "necesito información adicional",
        "necesito informacion adicional",
        "no puedo diagnosticar",
        "no es posible determinar",
        "no se pudo determinar",
        "datos insuficientes",
        "información insuficiente",
        "requiere más información",
        "requiere mas informacion",
        "no puedo proporcionar",
        "por favor, proporcione",
        "por favor proporcione",
        "no hay suficientes",
        "imposible determinar",
        "no tengo suficiente",
        "no es posible realizar",
        "como realizar un diagnóstico",
        "para poder realizar",
    ]

    @classmethod
    def _is_llm_refusal(cls, name: str) -> bool:
        """Check if the LLM response is a refusal/unable-to-diagnose message."""
        if not name:
            return True
        name_lower = name.lower().strip()
        return any(pattern in name_lower for pattern in cls._LLM_REFUSAL_PATTERNS)

    def _on_diagnosis_finished(self, diagnosis: object, justification: str):
        """Handle LLM diagnosis result, combine with CommonKADS"""
        if not isinstance(diagnosis, Diagnosis):
            if isinstance(diagnosis, tuple) and len(diagnosis) >= 4:
                diagnosis = Diagnosis(
                    name=str(diagnosis[0]),
                    confidence=float(diagnosis[3]) if isinstance(diagnosis[3], (int, float)) else 0.75,
                    recommendations=diagnosis[2] if isinstance(diagnosis[2], list) else [],
                )
                if isinstance(diagnosis[1], str):
                    justification = diagnosis[1]
            else:
                diagnosis = Diagnosis(
                    name=str(diagnosis) if diagnosis else "Diagnóstico no determinado",
                    confidence=0.5,
                    recommendations=["Consulte con un técnico especializado"],
                )

        # If the LLM refused to diagnose, discard it and rely on CommonKADS only
        ck_diagnosis = self._commonkads_to_diagnosis(self._last_commonkads_result) if self._last_commonkads_result else None

        if self._is_llm_refusal(diagnosis.name):
            logger.info(f"LLM produced a refusal response: '{diagnosis.name}'. Using CommonKADS only.")
            if ck_diagnosis:
                combined = ck_diagnosis
                # Use CommonKADS explanation as justification if the LLM didn't give one
                if not justification or self._is_llm_refusal(justification):
                    justification = self._last_commonkads_result.get("explanation", justification) if self._last_commonkads_result else justification
            else:
                combined = diagnosis  # fallback: show the refusal as-is (shouldn't happen with CommonKADS)
        else:
            combined = self._combine_diagnoses(diagnosis, ck_diagnosis)

        if self.llm_service.used_fallback:
            justification = (
                "[Simulación: Ollama no ha respondido, así que este texto no lo ha generado una IA]\n\n"
                + justification
            )

        self.model.final_diagnosis = combined
        self.model.justification = justification

        if self.view:
            self.view.enable_page("diagnosis")
            self.view.switch_to_page("diagnosis")
            self.view.update_diagnosis_view(combined)
            self.view.enable_page("justification")
            references = []
            if self.model.pdf_paths:
                references = self.model.pdf_paths
            if self.model.web_sources:
                references.extend([s.url for s in self.model.web_sources])
            self.view.update_justification_view(
                justification,
                self.model.symptoms,
                references
            )

        self.diagnosis_updated.emit(combined)
        self.status_updated.emit(f"Diagnóstico completado: {combined.name}")

    def _commonkads_to_diagnosis(self, result: dict) -> Optional[Diagnosis]:
        """Convert CommonKADS result dict to a Diagnosis dataclass."""
        inferred = result.get("inferred_hypotheses", [])
        if not inferred:
            return None  # No rule fired: the engine has no opinion
        name = inferred[0]["hypothesis_name"]

        confidence = result.get("confidence", 0.0)
        recommendations = result.get("recommendations", [])

        return Diagnosis(
            name=name,
            confidence=confidence,
            recommendations=recommendations,
        )

    def _combine_diagnoses(self, llm_diagnosis: Diagnosis, commonkads_diagnosis: Diagnosis = None) -> Diagnosis:
        """Combine LLM and CommonKADS diagnoses into a unified result."""
        if commonkads_diagnosis is None:
            return llm_diagnosis

        combined_name = llm_diagnosis.name
        ck_name = commonkads_diagnosis.name
        if ck_name and ck_name != llm_diagnosis.name:
            combined_name = f"{llm_diagnosis.name} (también: {ck_name})"

        combined_confidence = (llm_diagnosis.confidence + commonkads_diagnosis.confidence) / 2.0

        seen = set(llm_diagnosis.recommendations)
        combined_recommendations = list(llm_diagnosis.recommendations)
        for rec in commonkads_diagnosis.recommendations:
            if rec not in seen:
                combined_recommendations.append(rec)
                seen.add(rec)

        return Diagnosis(
            name=combined_name,
            confidence=combined_confidence,
            recommendations=combined_recommendations,
        )
    
    def _on_diagnosis_error(self, error: str):
        """Handle diagnosis error"""
        self.loading_finished.emit()
        if self.view:
            self.view.show_error(f"Error en diagnóstico: {error}")
        self.status_updated.emit("Error en diagnóstico")
    
    def _extract_pdf_context(self):
        """
        Extract text content from all selected PDFs and store in model.
        This is called whenever PDFs are added or removed.
        """
        contexts = []
        for pdf_path in self.model.pdf_paths:
            text = self.pdf_reader.extract_text(pdf_path)
            if text:
                contexts.append(text)
        
        self.model.pdf_context = contexts
        
        total_chars = sum(len(c) for c in contexts)
        self.status_updated.emit(
            f"PDFs procesados: {len(contexts)}/{len(self.model.pdf_paths)} "
            f"({total_chars} caracteres extraídos)"
        )
    
    # === View update methods ===
    
    def _update_all_views(self):
        """Update all views with current model state"""
        if not self.view:
            return
        
        self.view.update_symptoms_view(
            self.model.symptoms,
            self.model.mode,
            self.model.knowledge_model
        )
        self.view.update_pdf_view(self.model.get_pdf_info())
        self.view.update_web_sources_view(self.model.web_sources)
        
        if self.model.hypotheses:
            self.view.update_hypothesis_view(self.model.hypotheses)
            self.view.enable_page("hypothesis")
        
        if self._last_commonkads_result:
            self.view.update_commonkads_results(self._last_commonkads_result)
        
        if self.model.final_diagnosis:
            self.view.update_diagnosis_view(self.model.final_diagnosis)
            self.view.enable_page("diagnosis")
            self.view.enable_page("justification")
            references = []
            if self.model.pdf_paths:
                references = self.model.pdf_paths
            references.extend([s.url for s in self.model.web_sources])
            self.view.update_justification_view(
                self.model.justification,
                self.model.symptoms,
                references
            )