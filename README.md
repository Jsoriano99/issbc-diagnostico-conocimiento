# Diagnóstico de averías con reglas y un LLM local

Aplicación de escritorio en Python que diagnostica averías de PC de dos formas a la vez y muestra los resultados juntos para compararlos:

- **Un modelo de lenguaje (LLM) local**, ejecutado con [Ollama](https://ollama.com). Los síntomas no salen del equipo.
- **Un motor de reglas**, con el conocimiento organizado según la metodología CommonKADS.

![Vista de hipótesis sin Ollama: arriba, los resultados simulados; abajo, el motor de reglas](docs/hipotesis.png)

Es el trabajo final de la asignatura Ingeniería de Sistemas Software Basados en Conocimiento (Universidad de Córdoba, curso 2025-2026).

## Qué se puede comparar

| | Motor de reglas | LLM local |
|---|---|---|
| Explicación | Muestra qué reglas se han cumplido | Redacta una justificación |
| Repetible | Siempre da el mismo resultado | Puede variar entre ejecuciones |
| Cobertura | Solo lo que recogen sus 10 reglas | Amplia, pero puede equivocarse |

## Cómo funciona

1. El usuario marca los síntomas y, si quiere, añade documentos PDF o resúmenes de páginas web como contexto.
2. El motor aplica todas las reglas cuyos síntomas se cumplen y ordena sus conclusiones por confianza.
3. La aplicación pide al LLM hipótesis y un diagnóstico con un formato fijo, y extrae de su respuesta la causa, la confianza y las recomendaciones.
4. El diagnóstico final reúne ambos resultados.

Si Ollama no responde, la aplicación usa respuestas simuladas para poder probarla, y lo indica en pantalla.

## Probarlo

Necesitas Python 3.10 o superior.

```bash
git clone https://github.com/Jsoriano99/issbc-diagnostico-conocimiento.git
cd issbc-diagnostico-conocimiento
pip install -r requirements.txt
python main.py
```

Para usar un LLM de verdad, instala Ollama y descarga un modelo antes de abrir la aplicación:

```bash
ollama pull gemma3
```

## Tests

```bash
pytest
```

Prueban las reglas y la comunicación con Ollama. Para esto último usan un servidor local que imita su API, así que no hace falta instalarlo.

## Estructura

| Ruta | Contenido |
|---|---|
| `commonkads/` | Motor y base de reglas |
| `llm_service/` | Cliente de Ollama y servicio simulado |
| `pdf_reader/` | Extracción de texto de PDF |
| `model/`, `view/`, `controller/` | Aplicación en PyQt6, con patrón modelo-vista-controlador |
| `memoria/`, `presentacion/` | Documentos entregados en la asignatura |

## Limitaciones

- Es un prototipo académico. No sustituye a un técnico.
- Las reglas y sus confianzas están puestas a mano, no se han obtenido de datos.
- No se ha medido qué enfoque acierta más.
- La memoria y la presentación describen la versión entregada. Después se corrigió el motor, que podía dar conclusiones sin relación con la regla cumplida, y se ampliaron las reglas de 5 a 10.
