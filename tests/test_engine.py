import pytest

from commonkads import CommonKADSRuleEngine
from model.diagnosis_model import DiagnosisModel


@pytest.fixture
def engine():
    return CommonKADSRuleEngine()


def hypotheses(engine, *symptoms):
    result = engine.diagnose(list(symptoms), {})
    return [h["hypothesis_name"] for h in result["inferred_hypotheses"]]


def test_sobrecalentamiento_no_es_ransomware(engine):
    """Antes, estos síntomas devolvían "Ataque de Ransomware"."""
    names = hypotheses(engine, "Sobrecalentamiento", "Reinicio inesperado")
    assert names[0] == "Sobrecalentamiento del sistema"
    assert not any("Ransomware" in name for name in names)


def test_cada_hipotesis_es_la_conclusion_de_una_regla_cumplida(engine):
    result = engine.diagnose(["No enciende", "Sonido de pitido al iniciar"], {})
    conclusions = {r.id: r.conclusion["diagnosis"] for r in engine.rules}
    assert [h["hypothesis_name"] for h in result["inferred_hypotheses"]] == [
        conclusions[r["rule_id"]] for r in result["applied_rules"]
    ]


def test_ordena_por_confianza(engine):
    result = engine.diagnose(list(DiagnosisModel.AVAILABLE_SYMPTOMS), {})
    confidences = [h["confidence"] for h in result["inferred_hypotheses"]]
    assert len(confidences) == len(engine.rules)
    assert confidences == sorted(confidences, reverse=True)
    assert result["confidence"] == confidences[0]


def test_una_regla_exige_todos_sus_sintomas(engine):
    assert "Posible infección por malware" not in hypotheses(engine, "Lentitud general")


def test_sin_regla_no_inventa_un_diagnostico(engine):
    result = engine.diagnose(["USB no funciona"], {})
    assert result["inferred_hypotheses"] == []
    assert result["confidence"] == 0.0


def test_las_reglas_solo_usan_sintomas_de_la_interfaz(engine):
    used = {symptom for rule in engine.rules for symptom in rule.condition}
    assert used <= set(DiagnosisModel.AVAILABLE_SYMPTOMS)
