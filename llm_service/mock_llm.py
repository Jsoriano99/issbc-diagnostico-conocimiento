"""
Mock LLM Service for Unified Diagnosis System

This module implements a mock LLM (Large Language Model) service that simulates
the behavior of ChatGPT for diagnostic purposes. The service provides
structured diagnostic capabilities for both cybersecurity and PC troubleshooting
domains.

The mock service includes:
- Symptom-hypothesis mapping
- Diagnostic reasoning
- Response generation
- Processing simulation
"""

import random
import time
from typing import List, Tuple, Dict, Any


class MockLLMService:
    """
    Mock LLM service that simulates ChatGPT diagnostic capabilities.
    
    Provides structured diagnostic responses based on symptoms and context,
    read from fixed tables. No language model is involved.
    """
    
    # The answers of this service are always simulated
    used_fallback = True

    def __init__(self):
        # Symptom-hypothesis mappings for cybersecurity domain
        self.cybersecurity_symptom_hypotheses = {
            "No enciende": [
                ("Fuente de alimentación dañada", 0.85),
                ("Placa base averiada", 0.60),
                ("Cable de corriente suelto", 0.90),
                ("Botón de inicio defectuoso", 0.40),
            ],
            "Pantalla azul (BSOD)": [
                ("Fallo de controlador de memoria", 0.75),
                ("Controlador de video corrupto", 0.70),
                ("Driver incompatible", 0.65),
                ("Sobrecalentamiento", 0.50),
            ],
            "Reinicio inesperado": [
                ("Sobrecalentamiento", 0.80),
                ("Fuente de alimentación insuficiente", 0.70),
                ("Fallo de memoria RAM", 0.65),
                ("Driver defectuoso", 0.45),
            ],
            "Sin conexión a internet": [
                ("Router/módem fuera de servicio", 0.80),
                ("Driver de tarjeta de red", 0.60),
                ("Configuración de red incorrecta", 0.55),
                ("Cable de red dañado", 0.70),
            ],
            "Lentitud general": [
                ("Poca memoria RAM disponible", 0.80),
                ("Disco duro lleno o fragmentado", 0.70),
                ("Malware/virus presente", 0.75),
                ("Procesos innecesarios en background", 0.65),
            ],
            "Ruido extraño (ventiladores/disco)": [
                ("Ventilador CPU sucio o averiado", 0.85),
                ("Disco duro falla inminente", 0.80),
                ("Falta de lubricación en enfriamiento", 0.70),
                ("Disipador mal montado", 0.60),
            ],
            "Sobrecalentamiento": [
                ("Pasta térmica seca", 0.85),
                ("Ventilador averiado", 0.80),
                ("Acumulación de polvo", 0.75),
                ("Rejillas de ventilación obstruidas", 0.70),
            ],
            "Error al iniciar aplicaciones": [
                ("Librerías dinámicas faltantes", 0.70),
                ("Archivo de aplicación corrupto", 0.65),
                ("Permisos insuficientes", 0.50),
                ("Falta de actualización", 0.60),
            ],
            "Pantalla negra": [
                ("Cable de monitor desconectado", 0.90),
                ("Driver de video fallido", 0.70),
                ("Tarjeta gráfica averiada", 0.65),
                ("Monitor defectuoso", 0.50),
            ],
            "Sonido de pitido al iniciar": [
                ("Fallo de memoria RAM", 0.85),
                ("Problema de tarjeta gráfica", 0.70),
                ("Error de POST", 0.75),
                ("Fuente de alimentación inestable", 0.65),
            ],
            "Disco duro no detectado": [
                ("Cable SATA/disco desconectado", 0.85),
                ("Fallo del disco duro", 0.70),
                ("Controladora SATA defectuosa", 0.55),
                ("Configuración BIOS incorrecta", 0.60),
            ],
            "USB no funciona": [
                ("Driver USB deshabilitado", 0.70),
                ("Puerto USB físico dañado", 0.65),
                ("Sobrecarga de energía", 0.50),
                ("Conflicto de IRQ", 0.45),
            ],
        }
        
        # Final diagnosis mappings for single symptoms
        self.cybersecurity_diagnosis_map = {
            ("No enciende",): (
                "Fuente de alimentación defectuosa",
                "Reemplace la fuente de alimentación por una de potencia adecuada. Verifique que el cable de corriente esté bien conectado. Si el problema persiste, la placa base puede estar dañada.",
                ["Verificar conexiones de cableado", "Probar con otra fuente", "Efectuar diagnóstico de POST"],
                0.85  # confidence
            ),
            ("Pantalla azul (BSOD)",): (
                "Fallo de controlador de video",
                "Los síntomas indican un problema de driver o conflicto de software. Inicie en modo seguro y actualice los controladores de video. Si el problema continua, podría ser un fallo de hardware de memoria.",
                ["Iniciar modo seguro", "Actualizar drivers", "Verificar memoria con Memtest86"],
                0.75
            ),
            ("Sobrecalentamiento",): (
                "Sobrecalentamiento por falta de mantenimiento",
                "El sistema presenta síntomas de sobrecalentamiento. Reemplace la pasta térmica y limpie los ventiladores. Verifique que el flujo de aire sea adecuado.",
                ["Limpiar ventiladores", "Reemplazar pasta térmica", "Verificar funcionamiento de enfriamiento"],
                0.85
            ),
            ("Lentitud general",): (
                "Sistema sobrecargado o infectado",
                "La combinación de síntomas indica problema de software. Ejecute un escaneo completo de antivirus. Libere espacio en disco y detenga procesos innecesarios.",
                ["Escanear malware", "Liberar espacio en disco", "Optimizar inicio del sistema"],
                0.80
            ),
            ("Sin conexión a internet",): (
                "Problema de red local",
                "El equipo no tiene conectividad de red. Verifique el router, módem y cables. Reinicie los dispositivos de red.",
                ["Reiniciar router/módem", "Verificar cables", "Actualizar driver de red"],
                0.80
            ),
        }
        
        # PC troubleshooting mappings
        self.pc_symptom_hypotheses = {
            "No enciende": [
                ("Problema de fuente de alimentación", 0.90),
                ("Falla de placa base", 0.70),
                ("Problema de batería (laptops)", 0.60),
                ("Error de arranque", 0.50),
            ],
            "Pantalla negra": [
                ("Cable de monitor desconectado", 0.95),
                ("Problema de GPU", 0.70),
                ("Falla de tarjeta gráfica", 0.65),
                ("Configuración de video incorrecta", 0.55),
            ],
            "Ruido extraño": [
                ("Problema de ventilador", 0.85),
                ("Falla de disco duro", 0.80),
                ("Sobrecalentamiento", 0.75),
                ("Componente suelto", 0.60),
            ],
        }
        
        # Final diagnosis mappings for PC
        self.pc_diagnosis_map = {
            ("No enciende",): (
                "Problema de fuente de alimentación o batería",
                "El sistema no enciende. Verifique la fuente de alimentación, la batería (si es laptop) y las conexiones.",
                ["Verificar fuente de alimentación", "Probar con otra fuente", "Revisar batería"],
                0.90
            ),
            ("Pantalla negra",): (
                "Problema de display o GPU",
                "El sistema enciende pero no hay imagen. Verifique conexiones, configuración de video y estado de la GPU.",
                ["Verificar conexiones de monitor", "Actualizar drivers de video", "Revisar tarjeta gráfica"],
                0.80
            ),
            ("Ruido extraño",): (
                "Problema de hardware o refrigeración",
                "Ruidos extraños indican problema de hardware. Revise ventiladores, discos y sistema de refrigeración.",
                ["Limpiar ventiladores", "Revisar disco duro", "Verificar sistema de refrigeración"],
                0.85
            ),
        }
    
    def generate_prompt(self, symptoms: List[str], mode: str, knowledge_model: str) -> str:
        """
        Generate a structured prompt for the LLM based on symptoms and mode.
        
        Args:
            symptoms: List of symptoms
            mode: "Local" or "Web"
            knowledge_model: Knowledge model ("General", "Hardware", etc.)
            
        Returns:
            Formatted prompt string
        """
        symptoms_text = "\n".join(f"- {s}" for s in symptoms)
        
        prompt = f"""Eres un sistema experto en diagnóstico de averías de PC.

Modelo de conocimiento: {knowledge_model}
Modo de operación: {mode}

Síntomas reportados:
{symptoms_text}

Basándote en los síntomas, proporciona:
1. Un ranking de posibles causas (hipótesis) con nivel de confianza
2. El diagnóstico más probable
3. Justificación técnica
4. Recomendaciones de acción

Considera:
- Modo Local: Usa conocimiento técnico general
- Modo Web: Integra información de internet si está disponible
"""
        return prompt
    
    def evaluate_hypotheses(
        self, 
        symptoms: List[str], 
        pdf_context: List[str] = None,
        mode: str = "Local",
        knowledge_model: str = "General",
    ) -> List[Tuple[str, float]]:
        """
        Evaluate hypotheses based on symptoms.
        
        Args:
            symptoms: List of symptoms
            pdf_context: Content of PDFs (simulated)
            mode: "Local" or "Web"
            knowledge_model: Knowledge model focus ("General", "Hardware", etc.)
            
        Returns:
            List of (hypothesis_name, confidence) tuples
        """
        # Choose appropriate mapping based on mode
        if mode == "Local":
            symptom_hypotheses_map = self.cybersecurity_symptom_hypotheses
        else:
            symptom_hypotheses_map = self.pc_symptom_hypotheses
        
        # Collect hypotheses from symptoms
        hypothesis_scores = {}
        
        for symptom in symptoms:
            if symptom in symptom_hypotheses_map:
                for hypothesis_name, base_confidence in symptom_hypotheses_map[symptom]:
                    # Acumular puntuaciones
                    if hypothesis_name in hypothesis_scores:
                        hypothesis_scores[hypothesis_name] += base_confidence
                    else:
                        hypothesis_scores[hypothesis_name] = base_confidence
        
        # Normalize scores
        if hypothesis_scores:
            max_score = max(hypothesis_scores.values())
            if max_score > 0:
                # Add variation
                normalized = []
                for name, score in hypothesis_scores.items():
                    confidence = (score / max_score) * random.uniform(0.7, 1.0)
                    normalized.append((name, min(confidence, 1.0)))
                # Sort by confidence
                normalized.sort(key=lambda x: x[1], reverse=True)
                return normalized[:5]  # Top 5
        
        return []
    
    def diagnose(
        self,
        symptoms: List[str],
        pdf_context: List[str] = None,
        web_context: List[str] = None,
        mode: str = "Local",
        knowledge_model: str = "General",
    ) -> Tuple[str, str, List[str], float]:
        """
        Generate the final diagnosis.
        
        Args:
            symptoms: List of symptoms
            pdf_context: Content of PDFs (simulated)
            web_context: Web source summaries (simulated)
            mode: "Local" or "Web"
            knowledge_model: Knowledge model focus ("General", "Hardware", etc.)
            
        Returns:
            Tuple (diagnosis_name, justification, recommendations, confidence)
        """
        # Choose appropriate diagnosis map based on mode
        if mode == "Local":
            diagnosis_map = self.cybersecurity_diagnosis_map
        else:
            diagnosis_map = self.pc_diagnosis_map
        
        # Search for direct diagnosis
        for key, result in diagnosis_map.items():
            if any(s in key for s in symptoms):
                return result  # (name, justification, recommendations, confidence)
        
        # Generic diagnosis based on primary symptom
        if symptoms:
            primary_symptom = symptoms[0]
            if primary_symptom in self.cybersecurity_symptom_hypotheses:
                top_hypothesis = self.cybersecurity_symptom_hypotheses[primary_symptom][0]
                diagnosis_name = top_hypothesis[0]
                confidence = top_hypothesis[1]
                
                justification = (
                    f"Basado en el síntoma '{primary_symptom}', la causa más probable es {diagnosis_name}. "
                    f"Este diagnóstico tiene una confianza del {confidence*100:.0f}%. "
                )
                
                if mode == "Web" and web_context:
                    justification += (
                        "Se consultaron fuentes adicionales de internet para confirmar el diagnóstico."
                    )
                
                recommendations = [
                    f"Diagnóstico: {diagnosis_name}",
                    "Realice pruebas específicas para confirmar",
                    "Consulte documentación técnica si es necesario",
                ]
                
                return (diagnosis_name, justification, recommendations, confidence)
        
        # Default
        return (
            "Diagnóstico no determinado",
            "No se pudo determinar un diagnóstico específico con los síntomas proporcionados.",
            ["Proporcione más síntomas", "Cargue documentación técnica"],
            0.50,  # Low confidence for undetermined diagnosis
        )
    
    def simulate_processing(self, seconds: float = 1.5):
        """
        Simulate the time taken by the LLM to process the request.
        
        Args:
            seconds: Seconds to wait
        """
        time.sleep(seconds)


# Create a global instance for easy access
llm_service = MockLLMService()

__all__ = ['MockLLMService', 'llm_service']