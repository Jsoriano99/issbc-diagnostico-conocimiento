---
marp: true
theme: default
paginate: true
backgroundColor: #1a1a2e
color: #eee
style: |
  section {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  }
  h1 {
    color: #00d4ff;
    border-bottom: 3px solid #00d4ff;
    padding-bottom: 10px;
  }
  h2 {
    color: #00d4ff;
  }
  h3 {
    color: #00d4ff;
  }
  strong {
    color: #00d4ff;
  }
  table {
    font-size: 0.85em;
  }
  th {
    background-color: #16213e;
    color: #00d4ff;
  }
  td {
    background-color: #0f3460;
  }
  code {
    background-color: #16213e;
    color: #00d4ff;
    padding: 2px 6px;
    border-radius: 4px;
  }
  blockquote {
    border-left: 4px solid #00d4ff;
    background-color: #16213e;
    padding: 10px 20px;
    margin: 10px 0;
  }
  ul {
    margin-left: 20px;
  }
  li {
    margin-bottom: 8px;
  }
---

# <!-- _backgroundColor: #0f3460 -->

# Sistema de Diagnóstico Informático Basado en Conocimiento

## CommonKADS + LLM

**Trabajo Fin de Curso — ISSBC**
**Curso Académico 2025-2026**

**Autor:** Jorge Soriano Pijuán
**Profesor:** Antonio Calvo Cuenca

---

# Agenda

1. **Introducción y Objetivos**
2. **Arquitectura del Sistema**
3. **Motor CommonKADS**
4. **Integración LLM (Ollama)**
5. **Interfaz de Usuario**
6. **Resultados y Comparativa**
7. **Conclusiones**
8. **Demo en Vivo**

---

# 1. Introducción

## El Problema

El diagnóstico de incidentes informáticos es **complejo** y requiere:
- Conocimiento especializado
- Razonamiento ante situaciones ambiguas
- Capacidad de adaptación a nuevos escenarios

## La Pregunta Central

> ¿Qué enfoque es mejor para el diagnóstico: la **Ingeniería del Conocimiento Clásica** o los **Modelos de Lenguaje de Gran Escala (LLM)**?

---

# 1. Objetivos del Proyecto

## Objetivo General
Desarrollar un **Sistema de Diagnóstico Híbrido** que compare dos enfoques:

| Enfoque | Tecnología | Característica |
|---------|------------|----------------|
| **Clásico** | CommonKADS | Reglas de producción |
| **Moderno** | LLM/Ollama | Razonamiento con IA |

## Objetivos Específicos
- ✅ Motor de inferencia CommonKADS con reglas de producción
- ✅ Integración LLM con Ollama + fallback automático
- ✅ Interfaz MVC con ventana unificada y barra lateral
- ✅ Lectura de PDFs como contexto para el LLM
- ✅ Estudio comparativo entre ambos enfoques

---

# 1. Alcance del Dominio

## Categorías de Diagnóstico

### 🔧 Hardware
- No enciende, pantalla negra, sobrecalentamiento
- Fallos de RAM, disco duro, GPU, periféricos

### 💻 Software
- Pantallas azules (BSOD), errores de controladores
- Lentitud del sistema, infecciones por malware

### 🌐 Ciberseguridad
- Ataques de red, phishing, ransomware
- Compromisos del sistema

---

# 2. Arquitectura del Sistema

## Patrón: Modelo-Vista-Controlador (MVC)

```
┌─────────────────────────────────────────────────────────┐
│                    Sistema de Diagnóstico                │
│                                                         │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │   Modelo    │◄──►│ Controlador │◄──►│    Vista    │  │
│  │  (Datos)    │    │ (Orquesta)  │    │ (Interfaz)  │  │
│  └─────────────┘    └──────┬──────┘    └─────────────┘  │
│                           │                             │
│         ┌─────────────────┼─────────────────┐          │
│         ▼                 ▼                 ▼          │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │ CommonKADS  │    │  LLM Service│    │ PDF Reader  │  │
│  │ (Reglas)    │    │ (Ollama)    │    │ (PyPDF2)    │  │
│  └─────────────┘    └─────────────┘    └─────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

# 2. Componentes del Sistema

| Componente | Archivo | Responsabilidad |
|------------|---------|-----------------|
| **Model** | `model/diagnosis_model.py` | Datos y estado de la aplicación |
| **View** | `view/*.py` | 6 ventanas PyQt6 |
| **Controller** | `controller/main_controller.py` | Orquestador con hilos QThread |
| **CommonKADS** | `commonkads/engine.py` | Motor de inferencia con reglas |
| **LLM Service** | `llm_service/` | Ollama + Mock (fallback) |
| **PDF Reader** | `pdf_reader/reader.py` | Extracción de texto para contexto |

## Característica Distintiva
**Ventana unificada** con `QStackedWidget` y barra lateral de navegación (no diálogos flotantes).

---

# 2. Hilos de Ejecución

## Operaciones No Bloqueantes

```python
class LLMEvaluationThread(QThread):
    """Evaluación de hipótesis via LLM sin bloquear UI"""
    finished = pyqtSignal(list)
    error = pyqtSignal(str)

class CommonKADSEvaluationThread(QThread):
    """Evaluación via CommonKADS sin bloquear UI"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

class LLMDiagnosisThread(QThread):
    """Diagnóstico LLM sin bloquear UI"""
    finished = pyqtSignal(object, str)
    error = pyqtSignal(str)

class OllamaCheckThread(QThread):
    """Verificación de disponibilidad de Ollama"""
    result = pyqtSignal(dict)
```

---

# 3. Motor CommonKADS

## Arquitectura del Motor de Reglas

```
┌─────────────────────────────────────────────────────────┐
│                 CommonKADS Rule Engine                  │
│                                                         │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │  Knowledge  │    │  Diagnostic │    │  Diagnostic │  │
│  │    Base     │───►│    Rule     │───►│  Hypothesis │  │
│  │ (Reglas)    │    │ (IF-THEN)   │    │ (Resultados)│  │
│  └─────────────┘    └─────────────┘    └─────────────┘  │
│                           │                             │
│                           ▼                             │
│                    ┌─────────────┐                      │
│                    │  Inference  │                      │
│                    │   Engine    │                      │
│                    │ (Backward   │                      │
│                    │  Chaining)  │                      │
│                    └─────────────┘                      │
└─────────────────────────────────────────────────────────┘
```

---

# 3. Reglas de Producción

## Estructura de una Regla

```python
DiagnosticRule(
    id="rule-malware-001",
    name="Deteccion de Malware",
    condition={
        "Pantalla azul (BSOD)": True,
        "Lentitud general": True
    },
    conclusion={
        "diagnosis": "Posible infeccion por malware",
        "confidence": 0.85
    },
    priority=RulePriority.HIGH,
    confidence=0.85
)
```

## Ejemplos de Reglas

| ID | Nombre | Condición | Diagnóstico | Confianza |
|----|--------|-----------|-------------|-----------|
| rule-malware-001 | Detección Malware | BSOD + Lentitud | Infección malware | 0.85 |
| rule-hardware-004 | Fallo Hardware | No enciende + Pitido | Fallo hardware | 0.90 |
| rule-overheat-005 | Sobrecalentamiento | Calor + Reinicio | Sobrecalentamiento | 0.88 |

---

# 3. Emparejamiento Flexible de Síntomas

## Problema
Los nombres de síntomas pueden variar:
- "Pantalla azul" vs "Pantalla azul (BSOD)"
- "Sin conexión" vs "Sin conexión a internet"

## Solución: Matching por Substrings

```python
@staticmethod
def _matches_symptom(condition_symptom: str,
                     symptoms: List[str]) -> bool:
    # 1. Match exacto (fast path)
    if condition_symptom in symptoms:
        return True
    # 2. Substring containment
    for symptom in symptoms:
        if (len(condition_symptom) >= 5 and
            len(symptom) >= 5):
            if (condition_symptom in symptom or
                symptom in condition_symptom):
                return True
    return False
```

**Guarda:** Mínimo 5 caracteres para evitar falsos positivos.

---

# 3. Proceso de Inferencia

## Flujo de Diagnóstico CommonKADS

```
Síntomas del Usuario
        │
        ▼
┌─────────────────┐
│ Evaluación de   │
│ Condiciones     │
│ (Substring      │
│  Matching)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Aplicación de   │
│ Conclusiones    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Cruce con       │
│ Hipótesis       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Cálculo de      │
│ Confianza       │
│ (Media)         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Generación de   │
│ Recomendaciones │
└─────────────────┘
```

---

# 4. Integración LLM (Ollama)

## Arquitectura del Servicio LLM

```
┌─────────────────────────────────────────────────────────┐
│                   LLM Service Layer                     │
│                                                         │
│  ┌─────────────┐         ┌─────────────┐                │
│  │   Ollama    │◄───────►│    Mock     │                │
│  │  Service    │ Fallback│   LLM       │                │
│  │ (Real)      │────────►│  Service    │                │
│  └──────┬──────┘         └─────────────┘                │
│         │                                               │
│         ▼                                               │
│  ┌─────────────┐                                        │
│  │   Ollama    │                                        │
│  │   API       │                                        │
│  │ localhost:  │                                        │
│  │   11434     │                                        │
│  └─────────────┘                                        │
└─────────────────────────────────────────────────────────┘
```

## Características
- **Modelo configurable:** gemma3, deepseek-r1, cogito
- **Streaming:** Respuestas en tiempo real
- **Timeout:** 120 segundos
- **Fallback automático:** Si Ollama no disponible → Mock

---

# 4. Ingeniería de Prompts

## Especialización por Modelo de Conocimiento

```python
KNOWLEDGE_MODEL_FOCUS = {
    "General": "",
    "Hardware": "Enfocate en problemas de hardware: "
                "componentes fisicos, conexiones, "
                "alimentacion electrica, memoria RAM, "
                "discos, perifericos, ventilacion.",
    "Software": "Enfocate en problemas de software: "
                "sistema operativo, drivers, malware, "
                "configuracion del sistema, "
                "aplicaciones y errores de programa.",
    "Redes": "Enfocate en problemas de redes: "
             "conectividad, protocolos de red, "
             "seguridad de red, firewall, DNS, "
             "DHCP, routers y cables de red.",
}
```

---

# 4. Formato de Prompts

## Prompt de Evaluación de Hipótesis

```
Eres un sistema experto en diagnostico de averias de PC
y problemas de ciberseguridad.

{focus_section}
{context_section}

SINTOMAS REPORTADOS:
{symptoms_text}

INSTRUCCIONES:
{mode_instruction}

Analiza los sintomas y genera un ranking de posibles
causas (hipotesis). Responde EXCLUSIVAMENTE en el
siguiente formato:

HIPOTESIS: [nombre] | CONFIANZA: [0.0 a 1.0]

Proporciona entre 3 y 5 hipotesis, ordenadas de mayor
a menor confianza.
```

---

# 4. Parsing Robusto de Respuestas

## Parsing de Confianza (Multi-nivel)

```python
@staticmethod
def _parse_confidence(raw_text: str) -> float:
    # 1. Probar patron CONFIANZA: 0.85
    conf_match = re.search(
        r"CONFIAN[ZA]+:\s*([0-9]*\.?[0-9]+)\s*%?",
        raw_text, re.IGNORECASE)
    if conf_match:
        value = float(conf_match.group(1))
        if value > 1.0: value = value / 100.0
        return max(0.0, min(1.0, value))

    # 2. Probar porcentaje "85%"
    pct_match = re.search(
        r"([0-9]+(?:\.[0-9]+)?)\s*%", raw_text)
    if pct_match:
        return max(0.0, min(1.0,
            float(pct_match.group(1)) / 100.0))

    # 3. Probar decimal "0.85" tras "confianza"
    dec_match = re.search(
        r"(?:confianza|confidence)\s*(?:de|:)?\s*"
        r"([0-1](?:\.[0-9]+)?)",
        raw_text, re.IGNORECASE)
    if dec_match:
        return max(0.0, min(1.0,
            float(dec_match.group(1))))

    # 4. Default
    return 0.80
```

---

# 4. Integración de Contexto

## Contexto PDF

```python
if pdf_context:
    combined_pdf = "\n".join(pdf_context)
    if len(combined_pdf) > 4000:
        combined_pdf = combined_pdf[:4000] + \
                       "\n[...contenido truncado...]"
    context_section += f"""
CONTEXTO ADICIONAL (documentacion tecnica):
{combined_pdf}
"""
```

## Contexto Web

```python
if web_context:
    combined_web = "\n".join(web_context)
    if len(combined_web) > 3000:
        combined_web = combined_web[:3000] + \
                       "\n[...contenido truncado...]"
    context_section += f"""
FUENTES WEB CONSULTADAS:
{combined_web}
"""
```

---

# 5. Interfaz de Usuario

## Ventana Unificada con Barra Lateral

```
┌─────────────────────────────────────────────────────────┐
│ Sistema de Diagnóstico Informático        Ollama: gemma3│
├──────────┬──────────────────────────────────────────────┤
│          │                                              │
│ Síntomas │  ┌──────────────────────────────────────┐   │
│          │  │                                      │   │
│ Fuentes  │  │     Vista Seleccionada               │   │
│   PDF    │  │     (QStackedWidget)                 │   │
│          │  │                                      │   │
│ Fuentes  │  │                                      │   │
│   Web    │  │                                      │   │
│          │  │                                      │   │
│ Hipótesis│  └──────────────────────────────────────┘   │
│          │                                              │
│Diagnóstico│                                             │
│          │                                              │
│Justificac│                                              │
│          │                                              │
│CommonKADS│                                              │
└──────────┴──────────────────────────────────────────────┘
```

**Ventajas:**
- ✅ Persistencia de estado
- ✅ Navegación contextual
- ✅ Comparación directa LLM vs CommonKADS
- ✅ Indicador de estado Ollama

---

# 5. Las 6 Vistas

| # | Vista | Función |
|---|-------|---------|
| 1 | **SymptomsView** | Selección de síntomas, modelo de conocimiento, modo |
| 2 | **PdfView** | Gestión de documentos PDF para contexto LLM |
| 3 | **WebSourcesView** | Fuentes web con título, URL y resumen |
| 4 | **HypothesisView** | Resultados LLM + CommonKADS lado a lado |
| 5 | **DiagnosisView** | Diagnóstico final con confianza y recomendaciones |
| 6 | **JustificationView** | Justificación detallada con referencias |

---

# 5. HypothesisView: Comparación Dual

## Vista Lado a Lado (QSplitter)

```
┌─────────────────────────────────────────────────────────┐
│ Hipótesis LLM — Inteligencia Artificial                │
├──────────┬──────────────┬───────────────────────────────┤
│  Causa   │  Confianza   │  Estado                       │
├──────────┼──────────────┼───────────────────────────────┤
│ Malware  │    0.90      │  🟢 Probable                  │
│ Drivers  │    0.78      │  🟡 Posible                   │
│ Disco    │    0.65      │  🔴 Descartada                │
└──────────┴──────────────┴───────────────────────────────┘
                    ▼ (divisor arrastrable) ▼
┌─────────────────────────────────────────────────────────┐
│ Resultados CommonKADS — Motor de Reglas                │
├──────────┬──────────────┬───────────────────────────────┤
│ Hipótesis│  Confianza   │  Prioridad                    │
├──────────┼──────────────┼───────────────────────────────┤
│ Malware  │    0.85      │  HIGH                         │
│ Ransomw. │    0.90      │  CRITICAL                     │
└──────────┴──────────────┴───────────────────────────────┘
Reglas aplicadas: rule-malware-001
Explicación: Se aplicaron 1 reglas. Confianza: 85.0%
```

---

# 6. Resultados: Caso Sobrecalentamiento

## Síntomas: ["Sobrecalentamiento", "Reinicio inesperado"]

### Resultado CommonKADS

| Campo | Valor |
|-------|-------|
| Reglas aplicadas | rule-overheat-005 (confianza: 0.88) |
| Hipótesis inferidas | Compromiso Sistema (0.80), Sobrecalentamiento (0.88) |
| Confianza global | 0.84 (media) |
| Explicación | Se aplicaron 1 reglas. Se inferieron 2 hipótesis. |

### Resultado LLM (Ollama gemma3)

| Campo | Valor |
|-------|-------|
| Hipótesis | Sobrecalentamiento ventilación (0.87), Fuente degradada (0.75), Pasta térmica (0.70), BIOS (0.45) |
| Diagnóstico | Sobrecalentamiento por falta de mantenimiento |
| Confianza | 0.87 (parseada del LLM) |
| Recomendaciones | Limpiar ventiladores, reemplazar pasta térmica, verificar ventiladores |

---

# 6. Resultados: Caso Malware

## Síntomas: ["Pantalla azul (BSOD)", "Lentitud general"]

### Resultado CommonKADS

| Campo | Valor |
|-------|-------|
| Reglas aplicadas | rule-malware-001 "Detección de Malware" (0.85) |
| Hipótesis inferidas | Ransomware (0.90, CRITICAL), Compromiso Sistema (0.80, HIGH) |
| Confianza global | 0.85 |
| Diagnóstico | Posible infección por malware |

### Resultado LLM (Ollama gemma3)

| Campo | Valor |
|-------|-------|
| Hipótesis | Infección malware (0.90), Corrupción controladores (0.78), Fallo disco (0.65), Sobrecalentamiento (0.50) |
| Diagnóstico | Infección por malware con corrupción de sistema |
| Confianza | 0.90 (parseada del LLM) |
| Recomendaciones | Análisis antivirus, restaurar sistema, verificar integridad archivos |

---

# 6. Efecto del Modelo de Conocimiento

## Especialización del LLM por Dominio

| Modelo | Síntomas | Diagnóstico LLM |
|--------|----------|-----------------|
| **General** | BSOD + Lentitud | Infección por malware (0.90) |
| **Hardware** | BSOD + Lentitud | Fallo memoria RAM (0.85), Sobrecalentamiento GPU (0.72) |
| **Software** | BSOD + Lentitud | Controlador incompatible (0.82), Corrupción registro (0.68) |
| **Redes** | Sin conexión | Ataque MITM (0.78), Configuración DNS incorrecta (0.70) |

## Conclusión
La especialización por modelo de conocimiento **dirige el razonamiento** del LLM hacia el área más relevante.

---

# 6. Comparativa Cuantitativa

## CommonKADS vs LLM (Ollama)

| Criterio | CommonKADS | LLM (Ollama) |
|----------|------------|--------------|
| **Determinismo** | ✅ Completo | ⚠️ Parcial |
| **Explicabilidad** | ✅ Alta (reglas explícitas) | ⚠️ Media (texto natural) |
| **Cobertura** | ❌ Limitada a reglas | ✅ Amplia (conocimiento general) |
| **Tiempo respuesta** | ✅ Milisegundos | ❌ 10-120 segundos |
| **Requisitos HW** | ✅ Mínimos | ❌ GPU recomendada |
| **Mantenimiento** | ❌ Manual (reglas) | ✅ Automático (contexto) |
| **Manejo ambigüedad** | ❌ No | ✅ Sí |
| **Dependencia externa** | ✅ Ninguna | ❌ Ollama en ejecución |

---

# 6. ¿Cuándo Usar Cada Enfoque?

## CommonKADS es preferible cuando:
- ✅ Se requiere **reproducibilidad total** (auditoría, certificación)
- ✅ El dominio está **bien definido** con pocas variaciones
- ✅ Los recursos computacionales son **limitados**
- ✅ La **transparencia** del razonamiento es crítica

## LLM es preferible cuando:
- ✅ El dominio es **amplio** con variaciones imprevistas
- ✅ Se necesita manejar entradas en **lenguaje natural**
- ✅ La **cobertura** es más importante que la precisión exacta
- ✅ Se dispone de **hardware adecuado**

## Enfoque Híbrido (este proyecto):
- ✅ CommonKADS proporciona un **baseline determinista**
- ✅ El LLM complementa con **cobertura y flexibilidad**
- ✅ La comparación lado a lado permite **evaluar confianza**

---

# 7. Conclusiones

## Conclusiones Principales

1. **Complementariedad sobre competencia**
   - CommonKADS: determinismo + explicabilidad
   - LLM: flexibilidad + cobertura
   - El sistema híbrido produce resultados superiores

2. **La Ingeniería del Conocimiento mantiene su relevancia**
   - En dominios críticos, las reglas siguen siendo preferibles
   - CommonKADS produce diagnósticos fiables y auditables

3. **Los LLMs ofrecen ventajas significativas en cobertura**
   - Para combinaciones no previstas, el LLM genera hipótesis razonables
   - La generalización es valiosa en dominios amplios

---

# 7. Conclusiones (cont.)

## Conclusiones Principales

4. **Contexto documental mejora la precisión**
   - PDFs y fuentes web reducen alucinaciones
   - Especializan las respuestas del modelo

5. **La arquitectura MVC escala adecuadamente**
   - Separación de responsabilidades facilita integración
   - Ventana unificada garantiza experiencia fluida
   - Hilos Qt mantienen interfaz reactiva

6. **El fallback automático es esencial**
   - No es un parche, es un patrón de diseño robusto
   - Garantiza disponibilidad continua del servicio

7. **La especialización por modelo mejora la relevancia**
   - Seleccionar Hardware/Software/Redes dirige el razonamiento
   - Diagnósticos más pertinentes

---

# 7. Trabajo Futuro

## Próximos Pasos

- 📈 **Ampliar base de conocimiento CommonKADS**
  - Más reglas y síntomas
  - Mejorar emparejamiento flexible

- 🤖 **Integrar más modelos LLM**
  - deepseek-r1, cogito, OpenAI API
  - Comparar calidad entre modelos

- 🌐 **Migrar a interfaz web**
  - Flask/FastAPI + React
  - Acceso remoto y despliegue cloud

- 🔄 **Aprendizaje continuo**
  - Diagnósticos confirmados → nuevas reglas CommonKADS

- 📊 **Evaluación cuantitativa sistemática**
  - Benchmark con casos estandarizados
  - Métricas: precisión, exhaustividad, tiempo

---

# 7. Reflexión Final

> "La evolución de los sistemas basados en conocimiento no implica la obsolescencia de las aproximaciones clásicas, sino su integración con las nuevas técnicas de IA."

## Contribución Principal

**Demostrar práctica y comparativamente que el futuro del diagnóstico informático reside en la hibridación inteligente de ambos paradigmas:**

```
┌─────────────────────────────────────────────────────────┐
│                                                         │
│   CommonKADS          +              LLM               │
│   (Determinismo)                   (Flexibilidad)       │
│   (Explicabilidad)                 (Cobertura)          │
│                                                         │
│                    = SISTEMA HÍBRIDO                    │
│                      (Mejores resultados)               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

# <!-- _backgroundColor: #0f3460 -->

# ¡Gracias por su atención!

## ¿Preguntas?

**Autor:** Jorge Soriano Pijuán
**Asignatura:** ISSBC — Curso 2025-2026
**Profesor:** Antonio Calvo Cuenca

---

# <!-- _backgroundColor: #1a1a2e -->

# Anexo: Capturas de Pantalla

## Ventana Principal
- Barra lateral de navegación
- Indicador de estado Ollama
- Vista de síntomas seleccionada

## Vista de Hipótesis
- Sección superior: Resultados LLM
- Sección inferior: Resultados CommonKADS
- QSplitter redimensionable

## Vista de Diagnóstico
- Nombre del diagnóstico
- Nivel de confianza
- Recomendaciones

## Vista de Justificación
- Explicación detallada
- Síntomas clave
- Referencias a PDFs y web

---

# <!-- _backgroundColor: #1a1a2e -->

# Anexo: Tecnologías Utilizadas

| Tecnología | Versión | Uso |
|------------|---------|-----|
| Python | 3.8+ | Lenguaje principal |
| PyQt6 | 6.6+ | Interfaz gráfica |
| Ollama | - | Servicio LLM local |
| gemma3 | - | Modelo LLM por defecto |
| PyPDF2 | - | Extracción de texto PDF |
| QThread | - | Hilos no bloqueantes |
| CommonKADS | - | Metodología de ingeniería del conocimiento |
| MVC | - | Patrón arquitectónico |

---

# <!-- _backgroundColor: #1a1a2e -->

# Anexo: Estructura del Proyecto

```
proyecto_final/
├── commonkads/
│   ├── __init__.py
│   └── engine.py              # Motor de inferencia
├── controller/
│   ├── __init__.py
│   └── main_controller.py     # Orquestador principal
├── model/
│   ├── __init__.py
│   └── diagnosis_model.py     # Modelo de datos
├── view/
│   ├── __init__.py
│   ├── main_window.py         # Ventana principal
│   ├── symptoms_view.py       # Vista de síntomas
│   ├── hypothesis_view.py     # Vista de hipótesis
│   ├── diagnosis_view.py      # Vista de diagnóstico
│   ├── justification_view.py  # Vista de justificación
│   ├── pdf_view.py            # Vista de PDFs
│   └── web_sources_view.py    # Vista de fuentes web
├── llm_service/
│   ├── __init__.py
│   ├── ollama_service.py      # Servicio Ollama real
│   └── mock_llm.py            # Servicio Mock (fallback)
├── pdf_reader/
│   ├── __init__.py
│   └── reader.py              # Extractor de texto PDF
├── main.py                    # Punto de entrada
└── requirements.txt           # Dependencias
```
