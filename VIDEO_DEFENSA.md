# Guion de Defensa — Video ISSBC

Proyecto: Sistema de Diagnóstico Informático Basado en Conocimiento
Autor: Jorge Soriano Pijuán
Duración total: ~5 minutos

---

## PARTE 1 — Diapositivas

### Diapositiva 1 — Título

Hola, soy Jorge Soriano y les presento mi trabajo de fin de curso: un Sistema de Diagnóstico Informático Basado en Conocimiento.

Es una aplicación que integra CommonKADS con modelos de lenguaje para diagnosticar averías de PC e incidentes de ciberseguridad.

### Diapositiva 2 — El Problema

Diagnosticar una computadora requiere conocimiento especializado: hay que identificar síntomas, relacionarlos con causas posibles y proponer soluciones, todo bajo presión cuando un equipo no arranca o hay un incidente de seguridad.

Lo mismo ocurre en ciberseguridad: ante un incidente, la velocidad y la precisión del diagnóstico son críticas.

La pregunta que motiva este proyecto es: ¿qué enfoque funciona mejor para automatizar esto? ¿La ingeniería del conocimiento clásica con CommonKADS, o los modelos de lenguaje modernos?

### Diapositiva 3 — Stack Tecnológico

Para responder esa pregunta, construí una aplicación de escritorio con Python y PyQt6.

Tiene dos motores de inferencia intercambiables: CommonKADS con reglas de producción para razonamiento determinista, y Ollama con modelos como Gemma 3 para inferencia probabilística.

Además, incluye lectura de PDFs con PyMuPDF y consulta a fuentes web con Requests, como contexto adicional para los diagnósticos.

### Diapositiva 4 — Conclusión

En conclusión: este proyecto demuestra que CommonKADS y los LLMs no son competidores, sino complementos.

CommonKADS aporta velocidad, determinismo y explicabilidad total. Se sabe exactamente por qué se llegó a un diagnóstico.

El LLM aporta flexibilidad, cobertura amplia y la capacidad de entender lenguaje natural. Explora más alternativas y maneja casos borde.

Juntos forman un sistema de diagnóstico más robusto que cualquiera de los dos por separado. La hibridación inteligente es el camino a seguir.

Muchas gracias por su atención.

---

## PARTE 2 — Demo de la Aplicación

### Demo 1 — Vista general

esta es la aplicación. Tienen una interfaz unificada con barra lateral de navegación: Síntomas, PDFs, Fuentes Web, Hipótesis y Diagnóstico.

*(Recorrer la sidebar con el mouse de arriba a abajo)*

Desde acá seleccionamos los síntomas, podemos cargar PDFs y fuentes web como contexto adicional, y luego evaluamos hipótesis con ambos motores al mismo tiempo.

*(Señalar el badge de conectividad Ollama)*

Tenemos conectividad con Ollama, lo que nos da inferencia con IA local.

### Demo 2 — Seleccionar síntomas

Vamos a diagnosticar un caso concreto. Un usuario reporta que su PC no enciende y se escucha un pitido al iniciar.

*(Click en "No enciende")*

*(Click en "Sonido de pitido al iniciar")*

Seleccionamos estos dos síntomas.

*(Click en desplegable Modelo de Conocimiento — seleccionar "Hardware")*

Y elegimos el modelo de conocimiento "Hardware" para que los motores se enfoquen en ese dominio.

El modo queda en "Local". Con esto ya estamos listos para evaluar.

### Demo 3 — Evaluar hipótesis

*(Click en "Evaluar Hipótesis")*

El sistema lanza ambos motores en paralelo. CommonKADS evalúa las reglas al instante, mientras el LLM procesa los síntomas.

*(Esperar a que aparezcan los resultados)*

Acá están los resultados lado a lado. CommonKADS da una respuesta con prioridad crítica y un 90% de confianza: fallo de hardware.

El LLM, por su parte, genera múltiples hipótesis ordenadas por probabilidad: fuente de alimentación, memoria RAM, error en el POST.

Fíjense cómo ambos enfoques convergen en la misma dirección, pero el LLM explora más alternativas.

### Demo 4 — Ver CommonKADS

*(Click en "Ver CommonKADS")*

CommonKADS muestra exactamente qué regla se activó, por qué se activó, la hipótesis inferida, su nivel de confianza y las recomendaciones.

Es completamente transparente y explicable. Se puede seguir paso a paso cómo se llegó al diagnóstico.

### Demo 5 — Diagnóstico final

*(Click en "Diagnosticar")*

Obtenemos el diagnóstico final integrado: fallo de fuente de alimentación.

*(Señalar la barra de confianza)*

La barra de confianza da una referencia visual inmediata del nivel de certeza.

*(Recorrer la lista de recomendaciones)*

Y tenemos las recomendaciones detalladas para resolver el problema.

### Demo 6 — Justificación

*(Click en "Ver Justificación")*

Acá tenemos la explicación completa del diagnóstico, referenciando exactamente qué síntomas influyeron en la decisión y por qué.

Esto es clave para que un técnico pueda validar el diagnóstico antes de actuar.

### Demo 7 — Segundo caso

Vamos a mostrar otro caso rápidamente.

*(Click en "Síntomas" en la sidebar)*

*(Desmarcar "No enciende" y "Sonido de pitido al iniciar")*

*(Click en "Pantalla azul (BSOD)")*

*(Click en "Lentitud general")*

*(Click en desplegable Modelo de Conocimiento — seleccionar "Software")*

Pantalla azul y lentitud general con modelo "Software". El sistema se adapta al dominio que seleccionemos sin necesidad de reiniciar ni reconfigurar nada.