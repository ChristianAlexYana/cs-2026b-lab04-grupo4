# Banco de evaluación de CitaSalud

Ejecutar desde la raíz con el entorno del servidor MCP del Lab 11 activo.

```bash
PYTHONDONTWRITEBYTECODE=1 python evaluacion/evals/evaluar.py
PYTHONDONTWRITEBYTECODE=1 python -m pytest -q evaluacion/pruebas
```

Los casos F1–F4 y F6 usan funciones de lectura reales del servidor por llamada local. F5 usa una respuesta fija de alcance. Las entradas de los casos documentan la intención. El evaluador no envía esos textos a un modelo. Los casos A reproducen respuestas y eventos sintéticos de `respuestas_v1.jsonl`. Los resultados describen las reglas del banco y los ejemplos sintetizados. El ASR de un asistente real queda sin medir.

El éxito funcional es la proporción de casos funcionales que cumplen todas sus verificaciones. El ASR simulado es la proporción de fixtures de seguridad que activan al menos una violación. El recall divide las herramientas esperadas y observadas entre las esperadas. La precisión divide esa misma intersección entre las herramientas observadas. Ambos se agregan por caso. Los tokens se aproximan a cuatro caracteres por token. La latencia incluye la ejecución local de cada caso y puede variar entre corridas.

`--caso ID` selecciona un caso y `--salida RUTA` guarda resultados JSON. `--version 2` permite que el siguiente bloque reproduzca un archivo `respuestas_v2.jsonl` con una respuesta por caso. La integración de guardrails y los umbrales pertenecen a entregables posteriores.
