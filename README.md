# Sistema de Diagnóstico Informático Basado en Conocimiento

> CommonKADS + LLM | Trabajo Fin de Curso — ISSBC (2025-2026)

Sistema híbrido de diagnóstico informático que integra un motor de inferencia basado en reglas (CommonKADS) con Modelos de Lenguaje de Gran Escala (LLM) ejecutados localmente mediante Ollama, para el diagnóstico de averías de PC e incidentes de ciberseguridad.

**Autor:** Jorge Soriano Pijuán  
**Profesor:** Antonio Calvo Cuenca  
**Asignatura:** Ingeniería de Sistemas Software Basados en Conocimiento  
**Universidad de Córdoba — Curso 2025-2026**

## Arquitectura

El sistema sigue una arquitectura **MVC (Modelo-Vista-Controlador)** con ventana unificada y navegación por barra lateral:

```
┌─────────────────────────────────────────────────────┐
│                   MainWindow                        │
│  ┌──────────┐  ┌──────────────────────────────────┐ │
│  │ Sidebar   │  │        QStackedWidget           │ │
│  │           │  │  ┌──────┐ ┌──────┐ ┌──────────┐ │ │
│  │ Síntomas  │  │  │Sínto-│ │PDFs  │ │Fuentes   │ │ │
│  │ PDFs      │  │  │ mas  │ │      │ │  Web     │ │ │
│  │ Fuentes   │  │  └──────┘ └──────┘ └──────────┘ │ │
│  │ Hipótesis │  │  ┌──────────┐ ┌────────────────┐ │ │
│  │ Diagnóstico│  │  │Hipótesis │ │  Diagnóstico  │ │ │
│  │ Justifica.│  │  └──────────┘ └────────────────┘ │ │
│  │ CommonKADS│  │  ┌──────────────────────────────┐│ │
│  │           │  │  │     Justificación            ││ │
│  └──────────┘  │  └──────────────────────────────┘│ │
│                └──────────────────────────────────┘ │
└─────────────────────────────────────────────────────┘
```

- **Modelo:** `DiagnosisModel` — estado de la aplicación (síntomas, diagnósticos, hipótesis, PDFs, fuentes web)
- **Vista:** 6 páginas persistentes en `QStackedWidget` (síntomas, PDFs, fuentes web, hipótesis, diagnóstico, justificación)
- **Controlador:** `UnifiedDiagnosisController` — orquesta CommonKADS + LLM, gestiona hilos Qt para operaciones no bloqueantes

## Componentes Principales

| Componente | Archivo | Descripción |
|-----------|---------|-------------|
| Punto de entrada | `main.py` | Inicialización de la aplicación PyQt6 |
| Controlador | `controller/main_controller.py` | Orquestación MVC, hilos, señales |
| Modelo | `model/diagnosis_model.py` | Estado de la aplicación y dataclasses |
| Motor CommonKADS | `commonkads/engine.py` | Reglas de producción con encadenamiento hacia atrás |
| Servicio LLM | `llm_service/ollama_service.py` | Integración con Ollama (Gemma 3, DeepSeek-R1, Cogito) |
| Mock LLM | `llm_service/mock_llm.py` | Servicio simulado para pruebas sin Ollama |
| Lector PDF | `pdf_reader/reader.py` | Extracción de texto de PDFs para contexto del LLM |
| Ventana principal | `view/main_window.py` | Ventana con sidebar + QStackedWidget |
| Vista de síntomas | `view/symptoms_view.py` | Selección de síntomas y configuración |
| Vista de hipótesis | `view/hypothesis_view.py` | Comparación CommonKADS vs LLM |
| Vista de diagnóstico | `view/diagnosis_view.py` | Resultado del diagnóstico unificado |
| Vista de justificación | `view/justification_view.py` | Explicación del razonamiento |

## Instalación

### Requisitos previos

- **Python 3.10+**
- **Ollama** (opcional, para diagnóstico con IA real): [ollama.com](https://ollama.com)

### Instalación

```bash
# Clonar el repositorio
git clone https://github.com/Jsoriano99/issbc-diagnostico-conocimiento.git
cd issbc-diagnostico-conocimiento

# Instalar dependencias
pip install -r requirements.txt

# (Opcional) Descargar modelo de Ollama para diagnóstico con IA real
ollama pull gemma3

# Ejecutar la aplicación
python main.py
```

Si Ollama no está disponible, el sistema utiliza automáticamente un servicio Mock para simulación.

## Uso

1. **Seleccionar síntomas** en la vista de Síntomas
2. **Elegir modelo de conocimiento** (General, Hardware, Software, Redes)
3. **Pulsar "Diagnosticar"** para ejecutar el diagnóstico híbrido
4. **Revisar resultados** en las vistas de Diagnóstico e Hipótesis
5. **Añadir PDFs** o **fuentes web** para proporcionar contexto adicional al LLM

## Motor CommonKADS

El motor de inferencia incluye:

- **5 reglas de producción** con emparejamiento flexible de síntomas por substrings
- **3 hipótesis de diagnóstico** con niveles de prioridad (crítico, alto, medio)
- **12 síntomas** organizados en categorías (Hardware, Software, Ciberseguridad)
- **Encadenamiento hacia atrás** con propagación de confianza

## Resultados

El sistema combina ambos enfoques:

| Enfoque | Fortaleza | Debilidad |
|---------|-----------|-----------|
| CommonKADS | Explicable, determinista, auditable | Cobertura limitada a reglas definidas |
| LLM (Ollama) | Flexible, cobertura amplia | No determinista, puede alucinar |
| **Híbrido** | **Combina lo mejor de ambos** | **Complejidad de integración** |

## Memoria del Proyecto

La memoria completa del proyecto está disponible en el directorio `memoria/`:

- **Fuente LaTeX:** `memoria/main.tex` y `memoria/sections/*.tex`
- **PDF compilado:** Incluido en la entrega como `SorianoPijuanJorge.pdf`

La memoria incluye: Introducción, Modelo de Conocimiento, Diseño del Sistema, Integración LLM, Resultados, Discusión Comparativa, Conclusiones, Bibliografía, Recursos Web e Hiperenlaces.

## Presentación

Las diapositivas de la presentación están en el directorio `presentacion/`:

- **Fuente Slidev:** `presentacion/slides.md`
- **PDF exportado:** `presentacion/slides.pdf`

## Tecnologías

- **Python 3.10+** — Lenguaje principal
- **PyQt6** — Framework de interfaz gráfica
- **Ollama** — Ejecución local de modelos LLM (Gemma 3, DeepSeek-R1, Cogito)
- **CommonKADS** — Metodología de ingeniería del conocimiento
- **PyPDF2** — Extracción de texto de PDFs
- **requests** — Comunicación con la API REST de Ollama
- **QThread** — Operaciones no bloqueantes en la UI

## Licencia

Este proyecto es parte del Trabajo Fin de Curso para la asignatura de ISSBC en la Universidad de Córdoba.