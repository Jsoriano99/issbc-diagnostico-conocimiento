"""
Ollama LLM Service for Unified Diagnosis System

This module implements a real LLM service that connects to a local Ollama instance
to generate diagnostic hypotheses and diagnoses. It uses the Ollama REST API
(POST http://localhost:11434/api/generate) and falls back to MockLLMService
when Ollama is unavailable.

Key features:
- Real LLM inference via Ollama API
- Model selection (gemma3 default, also deepseek-r1, cogito)
- Streaming response collection
- Graceful fallback to MockLLMService on errors
- Structured prompt engineering for diagnostic output
- PDF and web context integration in prompts
- Knowledge model specialization in prompts
- Confidence parsing from LLM responses
"""

import json
import logging
import re
from typing import List, Tuple, Optional

import requests

from llm_service.mock_llm import MockLLMService

logger = logging.getLogger(__name__)

# Default Ollama configuration
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_GENERATE_ENDPOINT = f"{OLLAMA_BASE_URL}/api/generate"
OLLAMA_TAGS_ENDPOINT = f"{OLLAMA_BASE_URL}/api/tags"
DEFAULT_MODEL = "gemma3"
REQUEST_TIMEOUT = 120  # seconds — LLM inference can take a while

# Knowledge model focus instructions for prompt engineering
KNOWLEDGE_MODEL_FOCUS = {
    "General": "",
    "Hardware": "Enfócate en problemas de hardware: componentes físicos, conexiones, alimentación eléctrica, memoria RAM, discos, periféricos, ventilación y temperatura.",
    "Software": "Enfócate en problemas de software: sistema operativo, drivers, malware, configuración del sistema, aplicaciones y errores de programa.",
    "Redes": "Enfócate en problemas de redes: conectividad, protocolos de red, seguridad de red, firewall, DNS, DHCP, routers y cables de red.",
}


class OllamaService:
    """
    Real LLM service backed by a local Ollama instance.

    Connects to the Ollama REST API for text generation. Falls back to
    MockLLMService when Ollama is unavailable or returns errors.
    """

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
        "proporciona los síntomas",
        "proporcionar los síntomas",
        "proporciona más información",
        "sin más información",
        "sin mas informacion",
    ]

    @staticmethod
    def _is_llm_refusal(text: str) -> bool:
        """Check if the LLM response is a refusal to diagnose rather than a real diagnosis."""
        if not text:
            return True
        text_lower = text.lower()
        return any(pattern in text_lower for pattern in OllamaService._LLM_REFUSAL_PATTERNS)

    def __init__(self, model: str = DEFAULT_MODEL, base_url: str = None):
        """
        Initialize the Ollama service.

        Args:
            model: The Ollama model to use (default: gemma3).
            base_url: Override the Ollama API base URL (default: http://localhost:11434).
        """
        self.model = model
        self._base_url = base_url or OLLAMA_BASE_URL
        self._generate_url = f"{self._base_url}/api/generate"
        self._tags_url = f"{self._base_url}/api/tags"
        self._mock_fallback = MockLLMService()
        self._available: Optional[bool] = None
        # True when the last answer came from the simulated service, not from the LLM
        self.used_fallback = False

    # ── Availability & Model Management ──────────────────────────

    def check_availability(self) -> bool:
        """
        Check if Ollama is running and reachable.

        Returns:
            True if Ollama API responds, False otherwise.
        """
        try:
            response = requests.get(
                self._tags_url,
                timeout=5,
            )
            self._available = response.status_code == 200
            return self._available
        except requests.ConnectionError:
            logger.warning("Ollama is not running — connection refused")
            self._available = False
            return False
        except requests.Timeout:
            logger.warning("Ollama availability check timed out")
            self._available = False
            return False
        except Exception as e:
            logger.error(f"Unexpected error checking Ollama availability: {e}")
            self._available = False
            return False

    def list_models(self) -> List[str]:
        """
        List available Ollama models.

        Returns:
            List of model names. Returns empty list if Ollama is unavailable.
        """
        try:
            response = requests.get(
                self._tags_url,
                timeout=5,
            )
            if response.status_code == 200:
                data = response.json()
                return [m["name"] for m in data.get("models", [])]
            return []
        except Exception as e:
            logger.error(f"Error listing Ollama models: {e}")
            return []

    # ── Core LLM Interaction ─────────────────────────────────────

    def _generate(self, prompt: str) -> Optional[str]:
        """
        Send a generation request to Ollama and collect the full response.

        Ollama's /api/generate endpoint returns newline-delimited JSON:
        each line is a JSON object with a "response" field containing a
        text chunk. The final line contains "done": true.

        Args:
            prompt: The full prompt string to send.

        Returns:
            The complete generated text, or None on error.
        """
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": True,
            }

            response = requests.post(
                self._generate_url,
                json=payload,
                timeout=REQUEST_TIMEOUT,
                stream=True,
            )
            response.raise_for_status()

            full_text = ""
            for line in response.iter_lines(decode_unicode=True):
                if not line:
                    continue
                try:
                    chunk = json.loads(line)
                    full_text += chunk.get("response", "")
                except json.JSONDecodeError:
                    # Some lines may not be valid JSON — skip
                    continue

            return full_text.strip() if full_text else None

        except requests.ConnectionError:
            logger.warning("Ollama connection refused during generation")
            return None
        except requests.Timeout:
            logger.warning("Ollama generation request timed out")
            return None
        except Exception as e:
            logger.error(f"Unexpected error during Ollama generation: {e}")
            return None

    def _simulated_hypotheses(self, *args) -> List[Tuple[str, float]]:
        self.used_fallback = True
        return self._mock_fallback.evaluate_hypotheses(*args)

    def _simulated_diagnosis(self, *args) -> Tuple[str, str, List[str], float]:
        self.used_fallback = True
        return self._mock_fallback.diagnose(*args)

    # ── Diagnostic Methods ───────────────────────────────────────

    def evaluate_hypotheses(
        self,
        symptoms: List[str],
        pdf_context: List[str] = None,
        mode: str = "Local",
        knowledge_model: str = "General",
    ) -> List[Tuple[str, float]]:
        """
        Evaluate diagnostic hypotheses based on symptoms.

        Uses Ollama for inference when available, falls back to MockLLMService.

        Args:
            symptoms: List of symptom strings.
            pdf_context: List of PDF text content strings (optional).
            mode: "Local" or "Web" operation mode.
            knowledge_model: "General", "Hardware", "Software", or "Redes".

        Returns:
            List of (hypothesis_name, confidence) tuples, sorted by confidence.
        """
        self.used_fallback = False
        if not self.check_availability():
            logger.info("Ollama unavailable — falling back to mock service for hypotheses")
            return self._simulated_hypotheses(symptoms, pdf_context, mode, knowledge_model)

        prompt = self._build_hypotheses_prompt(symptoms, pdf_context, mode, knowledge_model)
        raw_response = self._generate(prompt)

        if raw_response is None:
            logger.warning("Ollama generation failed — falling back to mock service")
            return self._simulated_hypotheses(symptoms, pdf_context, mode, knowledge_model)

        hypotheses = self._parse_hypotheses_response(raw_response)

        if not hypotheses:
            logger.warning("Could not parse Ollama response — falling back to mock service")
            return self._simulated_hypotheses(symptoms, pdf_context, mode, knowledge_model)

        return hypotheses

    def diagnose(
        self,
        symptoms: List[str],
        pdf_context: List[str] = None,
        web_context: List[str] = None,
        mode: str = "Local",
        knowledge_model: str = "General",
    ) -> Tuple[str, str, List[str], float]:
        """
        Generate a complete diagnosis using Ollama.

        Uses Ollama for inference when available, falls back to MockLLMService.

        Args:
            symptoms: List of symptom strings.
            pdf_context: List of PDF text content strings (optional).
            web_context: List of web source summary strings (optional).
            mode: "Local" or "Web" operation mode.
            knowledge_model: "General", "Hardware", "Software", or "Redes".

        Returns:
            Tuple of (diagnosis_name, justification, recommendations, confidence).
        """
        self.used_fallback = False
        if not self.check_availability():
            logger.info("Ollama unavailable — falling back to mock service for diagnosis")
            return self._simulated_diagnosis(symptoms, pdf_context, web_context, mode, knowledge_model)

        max_attempts = 3
        for attempt in range(1, max_attempts + 1):
            extra_instruction = ""
            if attempt > 1:
                extra_instruction = (
                    "\nIMPORTANTE: Los síntomas del paciente YA están listados arriba. "
                    "NO pidas más información. Debes proporcionar un diagnóstico basado "
                    "EXCLUSIVAMENTE en los síntomas proporcionados.\n"
                )
            prompt = self._build_diagnosis_prompt(
                symptoms, pdf_context, web_context, mode, knowledge_model,
                extra_instruction=extra_instruction,
            )
            raw_response = self._generate(prompt)

            if raw_response is None:
                logger.warning(f"Ollama generation failed (attempt {attempt}/{max_attempts})")
                if attempt == max_attempts:
                    logger.warning("All attempts failed — falling back to mock service")
                    return self._simulated_diagnosis(symptoms, pdf_context, web_context, mode, knowledge_model)
                continue

            diagnosis_result = self._parse_diagnosis_response(raw_response)

            if diagnosis_result is None:
                logger.warning(f"Could not parse Ollama diagnosis (attempt {attempt}/{max_attempts})")
                if attempt == max_attempts:
                    return self._simulated_diagnosis(symptoms, pdf_context, web_context, mode, knowledge_model)
                continue

            if self._is_llm_refusal(diagnosis_result[0]):
                logger.info(f"LLM refusal detected on attempt {attempt}/{max_attempts}: '{diagnosis_result[0][:60]}'")
                if attempt < max_attempts:
                    continue
                logger.warning("All retry attempts produced refusals — returning last result (controller has CommonKADS fallback)")
                return diagnosis_result

            return diagnosis_result

        return self._simulated_diagnosis(symptoms, pdf_context, web_context, mode, knowledge_model)

    # ── Prompt Engineering ───────────────────────────────────────

    def _build_hypotheses_prompt(
        self,
        symptoms: List[str],
        pdf_context: List[str],
        mode: str,
        knowledge_model: str = "General",
    ) -> str:
        """
        Build a structured prompt for hypothesis evaluation.
        """
        symptoms_text = "\n".join(f"- {s}" for s in symptoms)

        context_section = ""
        if pdf_context:
            combined_pdf = "\n".join(pdf_context)
            # Truncate to avoid excessive token usage (~4000 chars max)
            if len(combined_pdf) > 4000:
                combined_pdf = combined_pdf[:4000] + "\n[...contenido truncado...]"
            context_section = f"""
CONTEXTO ADICIONAL (documentación técnica):
{combined_pdf}
"""

        mode_instruction = (
            "Usa conocimiento técnico general y el contexto proporcionado."
            if mode == "Local"
            else "Integra información de internet si está disponible, además del contexto proporcionado."
        )

        # Knowledge model focus instruction
        focus_instruction = KNOWLEDGE_MODEL_FOCUS.get(knowledge_model, "")
        focus_section = ""
        if focus_instruction:
            focus_section = f"\nENFOQUE ESPECIALIZADO: {focus_instruction}\n"

        prompt = f"""Eres un sistema experto en diagnóstico de averías de PC y problemas de ciberseguridad.
{focus_section}{context_section}
SÍNTOMAS REPORTADOS:
{symptoms_text}

INSTRUCCIONES:
{mode_instruction}

Analiza los síntomas y genera un ranking de posibles causas (hipótesis).
Responde EXCLUSIVAMENTE en el siguiente formato, una hipótesis por línea:

HIPÓTESIS: [nombre de la causa] | CONFIANZA: [0.0 a 1.0]

Ejemplo:
HIPÓTESIS: Fuente de alimentación dañada | CONFIANZA: 0.85
HIPÓTESIS: Placa base averiada | CONFIANZA: 0.60

Proporciona entre 3 y 5 hipótesis, ordenadas de mayor a menor confianza.
No agregues explicaciones adicionales — solo las líneas de hipótesis."""
        return prompt

    def _build_diagnosis_prompt(
        self,
        symptoms: List[str],
        pdf_context: List[str],
        web_context: List[str],
        mode: str,
        knowledge_model: str = "General",
        extra_instruction: str = "",
    ) -> str:
        """
        Build a structured prompt for complete diagnosis.
        """
        symptoms_text = "\n".join(f"- {s}" for s in symptoms)

        context_section = ""
        if pdf_context:
            combined_pdf = "\n".join(pdf_context)
            if len(combined_pdf) > 4000:
                combined_pdf = combined_pdf[:4000] + "\n[...contenido truncado...]"
            context_section += f"""
CONTEXTO ADICIONAL (documentación técnica):
{combined_pdf}
"""
        if web_context:
            combined_web = "\n".join(web_context)
            if len(combined_web) > 3000:
                combined_web = combined_web[:3000] + "\n[...contenido truncado...]"
            context_section += f"""
FUENTES WEB CONSULTADAS:
{combined_web}
"""

        mode_instruction = (
            "Usa conocimiento técnico general y el contexto proporcionado."
            if mode == "Local"
            else "Integra información de internet, además del contexto proporcionado."
        )

        # Knowledge model focus instruction
        focus_instruction = KNOWLEDGE_MODEL_FOCUS.get(knowledge_model, "")
        focus_section = ""
        if focus_instruction:
            focus_section = f"\nENFOQUE ESPECIALIZADO: {focus_instruction}\n"

        prompt = f"""Eres un sistema experto en diagnóstico de averías de PC y problemas de ciberseguridad.
{focus_section}
IMPORTANTE: Los síntomas del paciente YA están listados abajo. NO pidas más información. Debes proporcionar un diagnóstico basado EXCLUSIVAMENTE en los síntomas proporcionados.
{extra_instruction}{context_section}
SÍNTOMAS REPORTADOS:
{symptoms_text}

INSTRUCCIONES:
{mode_instruction}

Realiza un diagnóstico completo y responde EXCLUSIVAMENTE en el siguiente formato:

DIAGNÓSTICO: [nombre del diagnóstico principal]
CONFIANZA: [0.0 a 1.0]
JUSTIFICACIÓN: [explicación técnica detallada de por qué se llega a este diagnóstico]
RECOMENDACIONES:
- [recomendación 1]
- [recomendación 2]
- [recomendación 3]

No agregues texto adicional fuera de este formato."""
        return prompt

    # ── Response Parsing ─────────────────────────────────────────

    @staticmethod
    def _to_unit_scale(value: float) -> float:
        """Convert percentages to 0-1 and clamp the result."""
        if value > 1.0:
            value /= 100.0
        return max(0.0, min(1.0, value))

    @staticmethod
    def _parse_hypotheses_response(raw_text: str) -> List[Tuple[str, float]]:
        """
        Parse Ollama's text response into structured hypotheses.

        Expected format per line:
            HIPÓTESIS: [name] | CONFIANZA: [0.0-1.0]

        Falls back to heuristic parsing if the strict format isn't followed.
        """
        hypotheses: List[Tuple[str, float]] = []
        raw_text = raw_text.replace("**", "")  # Markdown bold

        # Try strict format first
        pattern = re.compile(
            r"HIP[ÓO]TESIS:\s*(.+?)\s*\|\s*CONFIAN[ZA]+:\s*([0-9]*\.?[0-9]+)",
            re.IGNORECASE,
        )

        for match in pattern.finditer(raw_text):
            name = match.group(1).strip()
            confidence = OllamaService._to_unit_scale(float(match.group(2)))
            hypotheses.append((name, confidence))

        # If strict parsing didn't work, try heuristic approach
        if not hypotheses:
            lines = raw_text.strip().split("\n")
            for line in lines:
                line = line.strip()
                if not line or line.startswith("#") or line.startswith("-"):
                    continue
                # Look for any pattern like "name - 0.85" or "name: 0.85"
                heuristic = re.match(
                    r"^(.+?)\s*[-:]\s*([0-9]*\.?[0-9]+)\s*%?\s*$", line
                )
                if heuristic:
                    name = heuristic.group(1).strip()
                    # Remove common prefixes/bullets
                    name = re.sub(r"^\d+[\.\)]\s*", "", name)
                    name = re.sub(r"^[-*]\s*", "", name)
                    confidence = OllamaService._to_unit_scale(float(heuristic.group(2)))
                    hypotheses.append((name, confidence))

        # Sort by confidence (highest first)
        hypotheses.sort(key=lambda x: x[1], reverse=True)
        return hypotheses[:5]  # Max 5 hypotheses

    @staticmethod
    def _parse_confidence(raw_text: str) -> float:
        """
        Parse confidence value from the LLM response text.

        Looks for patterns like 'CONFIANZA: 0.85' or 'CONFIANZA: 85%'.
        Returns 0.80 as default if no confidence is found.
        """
        # Try explicit CONFIANZA pattern
        conf_match = re.search(
            r"CONFIAN[ZA]+:\s*([0-9]*\.?[0-9]+)\s*%?",
            raw_text, re.IGNORECASE
        )
        if conf_match:
            try:
                value = float(conf_match.group(1))
                # If percentage (> 1), convert to 0-1 scale
                if value > 1.0:
                    value = value / 100.0
                return max(0.0, min(1.0, value))
            except ValueError:
                pass

        # Try percentage pattern like "85%" or "85.5%"
        pct_match = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*%", raw_text)
        if pct_match:
            try:
                value = float(pct_match.group(1)) / 100.0
                return max(0.0, min(1.0, value))
            except ValueError:
                pass

        # Try decimal pattern like "0.85" after "confidence" or similar
        dec_match = re.search(
            r"(?:confianza|confidence|nivel)\s*(?:de|:)?\s*([0-1](?:\.[0-9]+)?)",
            raw_text, re.IGNORECASE
        )
        if dec_match:
            try:
                value = float(dec_match.group(1))
                return max(0.0, min(1.0, value))
            except ValueError:
                pass

        # Default confidence when LLM doesn't provide one
        return 0.80

    @staticmethod
    def _parse_diagnosis_response(
        raw_text: str,
    ) -> Optional[Tuple[str, str, List[str], float]]:
        """
        Parse Ollama's text response into a structured diagnosis.

        Expected format:
            DIAGNÓSTICO: [name]
            CONFIANZA: [0.0-1.0]
            JUSTIFICACIÓN: [text]
            RECOMENDACIONES:
            - [rec 1]
            - [rec 2]

        Returns:
            Tuple of (diagnosis_name, justification, recommendations, confidence),
            or None if parsing fails.
        """
        raw_text = raw_text.replace("**", "")  # Markdown bold
        diagnosis_name = ""
        justification = ""
        recommendations: List[str] = []
        confidence = 0.80  # default for real LLM

        # Extract diagnosis name
        diag_match = re.search(
            r"DIAGN[ÓO]STICO:\s*(.+?)(?:\n|$)", raw_text, re.IGNORECASE
        )
        if diag_match:
            diagnosis_name = diag_match.group(1).strip()

        # Extract confidence from response
        confidence = OllamaService._parse_confidence(raw_text)

        # Extract justification
        just_match = re.search(
            r"JUSTIFICACI[ÓO]N:\s*(.+?)(?=\nRECOMENDACIONES|\nDIAGN[ÓO]STICO|\nCONFIAN[ZA]+|$)",
            raw_text,
            re.IGNORECASE | re.DOTALL,
        )
        if just_match:
            justification = just_match.group(1).strip()

        # Extract recommendations
        rec_section_match = re.search(
            r"RECOMENDACIONES:\s*\n(.+)", raw_text, re.IGNORECASE | re.DOTALL
        )
        if rec_section_match:
            rec_text = rec_section_match.group(1).strip()
            for line in rec_text.split("\n"):
                line = line.strip()
                # Clean bullet points
                line = re.sub(r"^(?:[-*•]|\d+[.)])\s*", "", line)
                if line:
                    recommendations.append(line)

        # If we couldn't parse the structured format, try a more flexible approach
        if not diagnosis_name:
            # Try to find a reasonable diagnosis from the first meaningful line
            lines = [l.strip() for l in raw_text.split("\n") if l.strip()]
            if lines:
                # Remove common prefixes
                first_line = re.sub(
                    r"^(DIAGN[ÓO]STICO|EL DIAGN[ÓO]STICO|DIAGNOSIS)[:\s]*",
                    "",
                    lines[0],
                    flags=re.IGNORECASE,
                )
                diagnosis_name = first_line.strip()

        if not justification:
            # Use the raw text as justification if parsing failed
            justification = raw_text.strip()

        if not recommendations:
            recommendations = [
                "Realice pruebas específicas para confirmar el diagnóstico",
                "Consulte documentación técnica adicional",
            ]

        # Validate that we got something meaningful
        if not diagnosis_name or len(diagnosis_name) < 3:
            return None

        return (diagnosis_name, justification, recommendations, confidence)


# Convenience module-level instance
_ollama_service: Optional[OllamaService] = None


def get_ollama_service(model: str = DEFAULT_MODEL) -> OllamaService:
    """
    Get or create a singleton OllamaService instance.

    Args:
        model: The Ollama model name to use.

    Returns:
        An OllamaService instance.
    """
    global _ollama_service
    if _ollama_service is None:
        _ollama_service = OllamaService(model=model)
    elif _ollama_service.model != model:
        _ollama_service = OllamaService(model=model)
    return _ollama_service


__all__ = ["OllamaService", "get_ollama_service", "OLLAMA_BASE_URL", "DEFAULT_MODEL", "KNOWLEDGE_MODEL_FOCUS"]