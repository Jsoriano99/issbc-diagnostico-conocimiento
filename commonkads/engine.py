"""
CommonKADS Rule Engine for Unified Diagnosis System

This module implements the CommonKADS (Common Knowledge-based Approach to
Diagnostic Systems) rule engine for cybersecurity incident diagnosis.

The CommonKADS methodology provides a structured approach to expert system
knowledge representation and inference, combining rule-based reasoning with
structured knowledge organization.

Key Features:
- Backward chaining inference engine
- Structured knowledge base
- Rule management and versioning
- Cybersecurity domain expertise
- Integration with LLM hybrid approach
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
class DiagnosticHypothesis:
    """Represents a diagnostic hypothesis or possible cause"""
    id: str
    name: str
    description: str
    confidence: float = 0.0
    priority: RulePriority = RulePriority.MEDIUM
    symptoms: List[str] = field(default_factory=list)
    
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
    
    def apply_conclusion(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply the rule conclusion to the context"""
        result = context.copy()
        for key, value in self.conclusion.items():
            result[key] = value
        return result


class KnowledgeBase:
    """
    Knowledge base for CommonKADS rule engine.
    
    Manages rules, hypotheses, and symptoms with versioning and organization.
    """
    
    def __init__(self):
        self.rules: Dict[str, DiagnosticRule] = {}
        self.hypotheses: Dict[str, DiagnosticHypothesis] = {}
        self.symptoms: Dict[str, DiagnosticSymptom] = {}
        self.domain_categories: List[str] = []
    
    def add_rule(self, rule: DiagnosticRule):
        """Add a rule to the knowledge base"""
        self.rules[rule.id] = rule
    
    def add_hypothesis(self, hypothesis: DiagnosticHypothesis):
        """Add a hypothesis to the knowledge base"""
        self.hypotheses[hypothesis.id] = hypothesis
    
    def add_symptom(self, symptom: DiagnosticSymptom):
        """Add a symptom to the knowledge base"""
        self.symptoms[symptom.id] = symptom
        if symptom.category not in self.domain_categories:
            self.domain_categories.append(symptom.category)
    
    def get_active_rules(self) -> List[DiagnosticRule]:
        """Get all active rules"""
        return [r for r in self.rules.values() if r.status == RuleStatus.ACTIVE]
    
    def get_rules_by_category(self, category: str) -> List[DiagnosticRule]:
        """Get rules by category"""
        return [rule for rule in self.rules.values() if rule.condition.get("category") == category]
    
    def get_hypotheses_by_priority(self, priority: RulePriority) -> List[DiagnosticHypothesis]:
        """Get hypotheses by priority"""
        return [h for h in self.hypotheses.values() if h.priority == priority]


class CommonKADSRuleEngine:
    """
    CommonKADS Rule Engine for cybersecurity incident diagnosis.
    
    Implements backward chaining inference with structured knowledge base.
    Supports rule management, versioning, and integration with LLM hybrid approach.
    """
    
    def __init__(self):
        self.knowledge_base = KnowledgeBase()
        self.rules: List[DiagnosticRule] = []
        self.hypotheses: List[DiagnosticHypothesis] = []
        self.symptoms: List[DiagnosticSymptom] = []
        self.inference_log: List[Dict[str, Any]] = []
        self.confidence_threshold = 0.7
        self._load_default_knowledge()
    
    def _load_default_knowledge(self):
        """Load default cybersecurity knowledge"""
        self.rules = _get_cybersecurity_rules()
        self.hypotheses = _get_cybersecurity_hypotheses()
        self.symptoms = _get_cybersecurity_symptoms()
        
        for rule in self.rules:
            self.knowledge_base.add_rule(rule)
        for hypothesis in self.hypotheses:
            self.knowledge_base.add_hypothesis(hypothesis)
        for symptom in self.symptoms:
            self.knowledge_base.add_symptom(symptom)
    
    def diagnose(self, symptoms: List[str], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform diagnosis using CommonKADS backward chaining.
        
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
        
        # Backward chaining inference
        for rule in self.knowledge_base.get_active_rules():
            if rule.evaluate_condition(symptoms, context):
                rule_result = rule.apply_conclusion(context)
                diagnosis_result["applied_rules"].append({
                    "rule_id": rule.id,
                    "rule_name": rule.name,
                    "confidence": rule.confidence
                })
                
                # Check for matching hypotheses
                for hypothesis in self.hypotheses:
                    matching_symptoms = [s for s in hypothesis.symptoms if s in symptoms]
                    if matching_symptoms:
                        diagnosis_result["inferred_hypotheses"].append({
                            "hypothesis_id": hypothesis.id,
                            "hypothesis_name": hypothesis.name,
                            "confidence": hypothesis.confidence,
                            "priority": hypothesis.priority.value
                        })
        
        # Calculate overall confidence
        if diagnosis_result["inferred_hypotheses"]:
            total_confidence = sum(h["confidence"] for h in diagnosis_result["inferred_hypotheses"])
            diagnosis_result["confidence"] = total_confidence / len(diagnosis_result["inferred_hypotheses"])
        
        # Generate recommendations
        high_confidence = [h for h in diagnosis_result["inferred_hypotheses"] if h["confidence"] >= self.confidence_threshold]
        for hypothesis in high_confidence:
            diagnosis_result["recommendations"].append(
                f"Investigar {hypothesis['hypothesis_name']} (confianza: {hypothesis['confidence']*100:.1f}%)"
            )
        
        # Generate explanation
        if diagnosis_result["applied_rules"]:
            diagnosis_result["explanation"] = (
                f"Se aplicaron {len(diagnosis_result['applied_rules'])} reglas diagnósticas. "
                f"Se inferaron {len(diagnosis_result['inferred_hypotheses'])} hipótesis. "
                f"Confianza general: {diagnosis_result['confidence']*100:.1f}%"
            )
        
        self.inference_log.append(diagnosis_result)
        return diagnosis_result
    
    def get_knowledge_summary(self) -> Dict[str, Any]:
        """Get summary of knowledge base"""
        return {
            "total_rules": len(self.rules),
            "total_hypotheses": len(self.hypotheses),
            "total_symptoms": len(self.symptoms),
            "active_rules": len(self.knowledge_base.get_active_rules()),
            "domain_categories": list(set(s.category for s in self.symptoms)),
            "inference_count": len(self.inference_log)
        }


# ============================================================
# Default cybersecurity knowledge
# ============================================================

def _get_cybersecurity_rules() -> List[DiagnosticRule]:
    """Get predefined cybersecurity diagnostic rules"""
    rules = [
        DiagnosticRule(
            id="rule-malware-001",
            name="Detección de Malware",
            description="Detectar infección por malware basada en síntomas del sistema",
            condition={"Pantalla azul (BSOD)": True, "Lentitud general": True},
            conclusion={"diagnosis": "Posible infección por malware", "confidence": 0.85},
            priority=RulePriority.HIGH,
            status=RuleStatus.ACTIVE,
            confidence=0.85
        ),
        DiagnosticRule(
            id="rule-phishing-002",
            name="Detección de Phishing",
            description="Detectar ataque de phishing basado en mensajes sospechosos",
            condition={"Sin conexión a internet": True, "Ruido extraño (ventiladores/disco)": False},
            conclusion={"diagnosis": "Posible ataque de phishing", "confidence": 0.75},
            priority=RulePriority.MEDIUM,
            status=RuleStatus.ACTIVE,
            confidence=0.75
        ),
        DiagnosticRule(
            id="rule-network-003",
            name="Detección de Ataque de Red",
            description="Detectar ataque de red basado en problemas de conectividad",
            condition={"Sin conexión a internet": True},
            conclusion={"diagnosis": "Posible ataque de red", "confidence": 0.80},
            priority=RulePriority.HIGH,
            status=RuleStatus.ACTIVE,
            confidence=0.80
        ),
        DiagnosticRule(
            id="rule-hardware-004",
            name="Fallo de Hardware",
            description="Detectar fallo de hardware basado en síntomas físicos",
            condition={"No enciende": True, "Sonido de pitido al iniciar": True},
            conclusion={"diagnosis": "Fallo de hardware", "confidence": 0.90},
            priority=RulePriority.CRITICAL,
            status=RuleStatus.ACTIVE,
            confidence=0.90
        ),
        DiagnosticRule(
            id="rule-overheat-005",
            name="Sobrecalentamiento",
            description="Detectar sobrecalentamiento basado en temperatura y rendimiento",
            condition={"Sobrecalentamiento": True, "Reinicio inesperado": True},
            conclusion={"diagnosis": "Sobrecalentamiento del sistema", "confidence": 0.88},
            priority=RulePriority.HIGH,
            status=RuleStatus.ACTIVE,
            confidence=0.88
        ),
    ]
    return rules


def _get_cybersecurity_hypotheses() -> List[DiagnosticHypothesis]:
    """Get predefined cybersecurity diagnostic hypotheses"""
    hypotheses = [
        DiagnosticHypothesis(
            id="hyp-ransomware-001",
            name="Ataque de Ransomware",
            description="Sistema cifrado por ransomware",
            confidence=0.9,
            priority=RulePriority.CRITICAL,
            symptoms=["No enciende", "Pantalla azul (BSOD)", "Reinicio inesperado"]
        ),
        DiagnosticHypothesis(
            id="hyp-breach-002",
            name="Brecha de Datos",
            description="Acceso no autorizado a datos sensibles",
            confidence=0.7,
            priority=RulePriority.HIGH,
            symptoms=["Sin conexión a internet", "Ruido extraño (ventiladores/disco)"]
        ),
        DiagnosticHypothesis(
            id="hyp-compromise-003",
            name="Compromiso del Sistema",
            description="Control del sistema tomado por atacante",
            confidence=0.8,
            priority=RulePriority.HIGH,
            symptoms=["Sobrecalentamiento", "Error al iniciar aplicaciones", "Lentitud general"]
        ),
    ]
    return hypotheses


def _get_cybersecurity_symptoms() -> List[DiagnosticSymptom]:
    """Get predefined cybersecurity diagnostic symptoms"""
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