"""
CommonKADS Rule Engine for Unified Diagnosis System

Rule-based diagnosis of PC faults and security incidents, with the knowledge
base organised following CommonKADS.

Inference is a single forward pass: every active rule whose symptoms are all
present contributes its conclusion as a hypothesis, sorted by confidence.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum
import uuid
from datetime import datetime


class RulePriority(Enum):
    """Rule priority levels for CommonKADS inference"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    CRITICAL = "critical"


class RuleStatus(Enum):
    """Rule execution status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DEPRECATED = "deprecated"
    EXPERIMENTAL = "experimental"


@dataclass
class DiagnosticSymptom:
    """Represents a diagnostic symptom or observable"""
    id: str
    name: str
    description: str
    severity: int = 1
    category: str = "general"
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())


@dataclass
class DiagnosticRule:
    """Represents a CommonKADS diagnostic rule"""
    id: str
    name: str
    description: str
    condition: Dict[str, Any]
    conclusion: Dict[str, Any]
    priority: RulePriority = RulePriority.MEDIUM
    status: RuleStatus = RuleStatus.ACTIVE
    confidence: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
    
    @staticmethod
    def _matches_symptom(condition_symptom: str, symptoms: List[str]) -> bool:
        """Check if a condition symptom matches any symptom in the list.

        Uses flexible matching to handle naming variations:
        1. Exact match (fast path)
        2. Substring containment — e.g. "Pantalla azul" matches
           "Pantalla azul (BSOD)" and vice versa.

        Minimum length guard (5 chars) prevents short tokens like
        "Sin" from spuriously matching "Sin conexión a internet".
        """
        if condition_symptom in symptoms:
            return True
        for symptom in symptoms:
            if len(condition_symptom) >= 5 and len(symptom) >= 5:
                if condition_symptom in symptom or symptom in condition_symptom:
                    return True
        return False

    def evaluate_condition(self, symptoms: List[str], context: Dict[str, Any]) -> bool:
        """Evaluate if the rule condition is satisfied.

        Uses flexible symptom matching so that minor naming differences
        (e.g. "Pantalla azul" vs "Pantalla azul (BSOD)") still trigger rules.
        """
        for symptom_id, expected_value in self.condition.items():
            if expected_value is True:
                if not self._matches_symptom(symptom_id, symptoms):
                    return False
            elif expected_value is False:
                if self._matches_symptom(symptom_id, symptoms):
                    return False
        return True
    


class KnowledgeBase:
    """
    Knowledge base for CommonKADS rule engine.
    
    Stores the rules and the symptoms they refer to.
    """
    
    def __init__(self):
        self.rules: Dict[str, DiagnosticRule] = {}
        self.symptoms: Dict[str, DiagnosticSymptom] = {}
        self.domain_categories: List[str] = []
    
    def add_rule(self, rule: DiagnosticRule):
        """Add a rule to the knowledge base"""
        self.rules[rule.id] = rule
    
    def add_symptom(self, symptom: DiagnosticSymptom):
        """Add a symptom to the knowledge base"""
        self.symptoms[symptom.id] = symptom
        if symptom.category not in self.domain_categories:
            self.domain_categories.append(symptom.category)
    
    def get_active_rules(self) -> List[DiagnosticRule]:
        """Get all active rules"""
        return [r for r in self.rules.values() if r.status == RuleStatus.ACTIVE]
    


class CommonKADSRuleEngine:
    """
    CommonKADS rule engine for PC faults and security incidents.
    """
    
    def __init__(self):
        self.knowledge_base = KnowledgeBase()
        self.rules: List[DiagnosticRule] = []
        self.symptoms: List[DiagnosticSymptom] = []
        self.inference_log: List[Dict[str, Any]] = []
        self._load_default_knowledge()
    
    def _load_default_knowledge(self):
        """Load the default knowledge base"""
        self.rules = _get_diagnostic_rules()
        self.symptoms = _get_diagnostic_symptoms()
        
        for rule in self.rules:
            self.knowledge_base.add_rule(rule)
        for symptom in self.symptoms:
            self.knowledge_base.add_symptom(symptom)
    
    def diagnose(self, symptoms: List[str], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Diagnose by applying every rule whose symptoms are present.
        
        Args:
            symptoms: List of symptom names present
            context: Additional context information
            
        Returns:
            Dictionary with diagnosis results
        """
        diagnosis_result = {
            "symptoms": symptoms,
            "context": context,
            "applied_rules": [],
            "inferred_hypotheses": [],
            "confidence": 0.0,
            "recommendations": [],
            "explanation": "",
            "timestamp": datetime.now().isoformat()
        }
        
        matching = [
            rule for rule in self.knowledge_base.get_active_rules()
            if rule.evaluate_condition(symptoms, context)
        ]
        matching.sort(key=lambda rule: rule.confidence, reverse=True)

        for rule in matching:
            diagnosis_result["applied_rules"].append({
                "rule_id": rule.id,
                "rule_name": rule.name,
                "confidence": rule.confidence
            })
            # Each hypothesis is the conclusion of the rule that fired
            diagnosis_result["inferred_hypotheses"].append({
                "hypothesis_id": rule.id,
                "hypothesis_name": rule.conclusion["diagnosis"],
                "confidence": rule.confidence,
                "priority": rule.priority.value
            })
            for recommendation in rule.conclusion["recommendations"]:
                if recommendation not in diagnosis_result["recommendations"]:
                    diagnosis_result["recommendations"].append(recommendation)

        # The overall confidence is that of the best hypothesis
        if matching:
            diagnosis_result["confidence"] = matching[0].confidence

        # Generate explanation
        if diagnosis_result["applied_rules"]:
            diagnosis_result["explanation"] = (
                "Reglas cumplidas: " + "; ".join(
                    f"{rule.name} ({rule.description.lower()})" for rule in matching
                )
            )
        
        self.inference_log.append(diagnosis_result)
        return diagnosis_result
    
    def get_knowledge_summary(self) -> Dict[str, Any]:
        """Get summary of knowledge base"""
        return {
            "total_rules": len(self.rules),
            "total_symptoms": len(self.symptoms),
            "active_rules": len(self.knowledge_base.get_active_rules()),
            "domain_categories": list(set(s.category for s in self.symptoms)),
            "inference_count": len(self.inference_log)
        }


# ============================================================
# Base de conocimiento
#
# Las confianzas son estimaciones puestas a mano, no salen de datos.
# ============================================================

def _get_diagnostic_rules() -> List[DiagnosticRule]:
    """Get the predefined diagnostic rules"""
    return [
        DiagnosticRule(
            id="rule-overheat-001",
            name="Sobrecalentamiento con reinicios",
            description="El equipo se apaga o reinicia para proteger sus componentes",
            condition={"Sobrecalentamiento": True, "Reinicio inesperado": True},
            conclusion={
                "diagnosis": "Sobrecalentamiento del sistema",
                "recommendations": ["Limpiar ventiladores y rejillas", "Renovar la pasta térmica"],
            },
            priority=RulePriority.HIGH,
            confidence=0.90,
        ),
        DiagnosticRule(
            id="rule-overheat-002",
            name="Sobrecalentamiento con ruido",
            description="El ruido apunta a la refrigeración",
            condition={"Sobrecalentamiento": True, "Ruido extraño (ventiladores/disco)": True},
            conclusion={
                "diagnosis": "Ventilador averiado o sucio",
                "recommendations": ["Limpiar o sustituir el ventilador"],
            },
            priority=RulePriority.HIGH,
            confidence=0.85,
        ),
        DiagnosticRule(
            id="rule-overheat-003",
            name="Temperatura alta",
            description="La temperatura alta por sí sola no aclara el origen",
            condition={"Sobrecalentamiento": True},
            conclusion={
                "diagnosis": "Refrigeración insuficiente",
                "recommendations": ["Comprobar la ventilación y la temperatura en la BIOS"],
            },
            priority=RulePriority.MEDIUM,
            confidence=0.70,
        ),
        DiagnosticRule(
            id="rule-post-004",
            name="Pitidos al arrancar",
            description="Los pitidos son el aviso de la placa cuando falla la comprobación inicial",
            condition={"Sonido de pitido al iniciar": True},
            conclusion={
                "diagnosis": "Fallo de hardware detectado en el arranque",
                "recommendations": ["Consultar el código de pitidos de la placa", "Volver a colocar los módulos de memoria RAM"],
            },
            priority=RulePriority.HIGH,
            confidence=0.80,
        ),
        DiagnosticRule(
            id="rule-power-005",
            name="Sin arranque",
            description="Lo primero es descartar la corriente y la fuente",
            condition={"No enciende": True},
            conclusion={
                "diagnosis": "Fallo de alimentación eléctrica",
                "recommendations": ["Comprobar el enchufe y el cable", "Probar con otra fuente de alimentación"],
            },
            priority=RulePriority.CRITICAL,
            confidence=0.70,
        ),
        DiagnosticRule(
            id="rule-bsod-006",
            name="Pantalla azul con reinicios",
            description="Es la causa habitual de los errores críticos de Windows",
            condition={"Pantalla azul (BSOD)": True, "Reinicio inesperado": True},
            conclusion={
                "diagnosis": "Fallo de memoria RAM o de un controlador",
                "recommendations": ["Anotar el código de error", "Analizar la memoria RAM", "Actualizar los controladores"],
            },
            priority=RulePriority.HIGH,
            confidence=0.75,
        ),
        DiagnosticRule(
            id="rule-malware-007",
            name="Lentitud con errores en aplicaciones",
            description="También puede deberse a un disco dañado, así que hay que confirmarlo",
            condition={"Lentitud general": True, "Error al iniciar aplicaciones": True},
            conclusion={
                "diagnosis": "Posible infección por malware",
                "recommendations": ["Hacer un análisis antivirus completo", "Revisar los programas de inicio"],
            },
            priority=RulePriority.HIGH,
            confidence=0.60,
        ),
        DiagnosticRule(
            id="rule-network-008",
            name="Sin conexión",
            description="Router, cable o configuración del equipo",
            condition={"Sin conexión a internet": True},
            conclusion={
                "diagnosis": "Problema de red local",
                "recommendations": ["Reiniciar el router", "Probar con otro equipo en la misma red"],
            },
            priority=RulePriority.MEDIUM,
            confidence=0.75,
        ),
        DiagnosticRule(
            id="rule-disk-009",
            name="Disco no detectado",
            description="La BIOS no ve el disco",
            condition={"Disco duro no detectado": True},
            conclusion={
                "diagnosis": "Disco duro desconectado o averiado",
                "recommendations": ["Revisar los cables del disco", "Hacer copia de seguridad en cuanto vuelva a detectarse"],
            },
            priority=RulePriority.CRITICAL,
            confidence=0.85,
        ),
        DiagnosticRule(
            id="rule-video-010",
            name="Sin imagen",
            description="Puede ser el cable, el monitor o la tarjeta gráfica",
            condition={"Pantalla negra": True},
            conclusion={
                "diagnosis": "Problema de vídeo o de monitor",
                "recommendations": ["Revisar el cable del monitor", "Probar con otra pantalla"],
            },
            priority=RulePriority.MEDIUM,
            confidence=0.65,
        ),
    ]


def _get_diagnostic_symptoms() -> List[DiagnosticSymptom]:
    """Get the predefined diagnostic symptoms"""
    symptoms = [
        DiagnosticSymptom(id="sym-no-enciende", name="No enciende", description="El equipo no arranca", severity=5, category="hardware"),
        DiagnosticSymptom(id="sym-bsod", name="Pantalla azul (BSOD)", description="Pantalla azul de la muerte", severity=4, category="software"),
        DiagnosticSymptom(id="sym-restart", name="Reinicio inesperado", description="Reinicio del sistema sin aviso", severity=3, category="software"),
        DiagnosticSymptom(id="sym-no-internet", name="Sin conexión a internet", description="Problemas de conectividad", severity=2, category="network"),
        DiagnosticSymptom(id="sym-slow", name="Lentitud general", description="Rendimiento del sistema lento", severity=2, category="software"),
        DiagnosticSymptom(id="sym-noise", name="Ruido extraño (ventiladores/disco)", description="Sonidos inusuales del hardware", severity=2, category="hardware"),
        DiagnosticSymptom(id="sym-heat", name="Sobrecalentamiento", description="Temperatura del sistema alta", severity=3, category="hardware"),
        DiagnosticSymptom(id="sym-apps", name="Error al iniciar aplicaciones", description="Errores al abrir programas", severity=2, category="software"),
        DiagnosticSymptom(id="sym-blackscreen", name="Pantalla negra", description="Pantalla en negro sin respuesta", severity=4, category="hardware"),
        DiagnosticSymptom(id="sym-beep", name="Sonido de pitido al iniciar", description="Beeps del POST", severity=4, category="hardware"),
        DiagnosticSymptom(id="sym-hdd", name="Disco duro no detectado", description="BIOS no detecta disco", severity=4, category="hardware"),
        DiagnosticSymptom(id="sym-usb", name="USB no funciona", description="Puertos USB sin respuesta", severity=2, category="hardware"),
    ]
    return symptoms
