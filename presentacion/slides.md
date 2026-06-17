---
theme: seriph
title: Sistema de Diagnóstico Informático Basado en Conocimiento
author: Jorge Soriano Pijuán
transition: slide-left
colorSchema: dark
aspectRatio: 16/9
canvasWidth: 980
fonts:
  sans: Inter
  mono: Fira Code
  provider: google
drawings:
  enabled: true
  persist: false
  presenterOnly: true
themeConfig:
  primary: '#60a5fa'
  secondary: '#34d399'
  tertiary: '#a78bfa'
  darkBg: '#0f172a'
  accent: '#f59e0b'
---

<div v-motion :initial="{ x: -100, opacity: 0 }" :enter="{ x: 0, opacity: 1, transition: { duration: 600 } }">

# Sistema de Diagnóstico Informático
## Basado en Conocimiento

</div>

<div v-motion :initial="{ y: 50, opacity: 0 }" :enter="{ y: 0, opacity: 1, transition: { delay: 400, duration: 600 } }" class="text-xl mt-2 opacity-80">
CommonKADS + LLM — Un estudio comparativo
</div>

<div v-motion :initial="{ opacity: 0 }" :enter="{ opacity: 1, transition: { delay: 800 } }" class="abs-br m-8">
  <div class="text-sm opacity-60">
    Jorge Soriano Pijuán<br>
    Prof. Antonio Calvo Cuenca<br>
    ISSBC — 2025-2026
  </div>
</div>

---
layout: center
---

# El Problema

<div class="grid grid-cols-2 gap-8 mt-4">

<div v-click>

<div class="p-6 rounded-xl bg-blue-500/10 border border-blue-500/30 h-full">

### 🖥️ Diagnóstico de PC

Requiere **conocimiento especializado** y horas de trabajo para identificar síntomas, relacionar causas y proponer soluciones.

</div>

</div>

<div v-click>

<div class="p-6 rounded-xl bg-purple-500/10 border border-purple-500/30 h-full">

### 🛡️ Ciberseguridad

Exige **respuesta rápida** y detección de patrones: correlacionar eventos, priorizar amenazas y mantener registro forense.

</div>

</div>

</div>

<div v-click class="mt-6 p-5 rounded-xl bg-amber-500/10 border border-amber-500/30 text-center">

**La pregunta clave:** ¿Podemos automatizar el diagnóstico y comparar dos paradigmas de IA?

</div>

---

# Stack Tecnológico

<div class="grid grid-cols-3 gap-4 mt-2">

<div class="p-4 rounded-xl bg-blue-500/10 border border-blue-500/30 text-center">
<div class="text-3xl mb-1">🐍</div>
<div class="font-bold">Python 3.12</div>
<div class="text-sm opacity-70 mt-1">Lenguaje principal</div>
</div>

<div class="p-4 rounded-xl bg-green-500/10 border border-green-500/30 text-center">
<div class="text-3xl mb-1">🖼️</div>
<div class="font-bold">PyQt6</div>
<div class="text-sm opacity-70 mt-1">Interfaz gráfica unificada</div>
</div>

<div class="p-4 rounded-xl bg-blue-500/10 border border-blue-500/30 text-center">
<div class="text-3xl mb-1">⚙️</div>
<div class="font-bold">CommonKADS</div>
<div class="text-sm opacity-70 mt-1">Motor de reglas, inferencia determinista</div>
</div>

<div class="p-4 rounded-xl bg-purple-500/10 border border-purple-500/30 text-center">
<div class="text-3xl mb-1">🤖</div>
<div class="font-bold">Ollama (Gemma 3)</div>
<div class="text-sm opacity-70 mt-1">IA generativa local, inferencia probabilística</div>
</div>

<div class="p-4 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-center">
<div class="text-3xl mb-1">📄</div>
<div class="font-bold">PyMuPDF</div>
<div class="text-sm opacity-70 mt-1">Lectura de PDFs como contexto</div>
</div>

<div class="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-center">
<div class="text-3xl mb-1">🌐</div>
<div class="font-bold">Requests</div>
<div class="text-sm opacity-70 mt-1">Fuentes web como contexto</div>
</div>

</div>

---
layout: center
class: text-center
---

# Conclusión

<div class="max-w-3xl mx-auto mt-4 space-y-4">

<div v-click class="p-5 rounded-xl bg-blue-500/10 border border-blue-500/30 text-left">
<strong>⚙️ CommonKADS</strong> — velocidad, determinismo, explicabilidad total
</div>

<div v-click class="p-5 rounded-xl bg-purple-500/10 border border-purple-500/30 text-left">
<strong>🤖 LLM</strong> — flexibilidad, cobertura amplia, lenguaje natural
</div>

<div v-click class="p-5 rounded-xl bg-green-500/10 border border-green-500/30 text-left">
<strong>🔗 Híbrido</strong> — lo mejor de ambos mundos: precisión donde hay reglas, cobertura donde no las hay
</div>

</div>

<div v-click class="mt-8 opacity-80">
<p class="text-lg font-bold">CommonKADS y LLMs no son competidores — son complementarios.</p>
</div>

<div class="abs-b m-6 text-sm opacity-50">
Jorge Soriano Pijuán — ISSBC 2025-2026
</div>