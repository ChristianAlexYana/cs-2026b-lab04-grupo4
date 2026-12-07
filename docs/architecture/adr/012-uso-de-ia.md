# ADR-012: Uso de asistentes de IA en el desarrollo de CitaSalud
Estado: Aceptado
Fecha: 2026-12-06
Decisores: Equipo 04 (Sergio, Christian, Renzo)

## Contexto
En el Laboratorio 12 el equipo construyó la HU-12 (exportar la agenda del día de un consultorio) con asistentes de programación. El proyecto maneja datos de pacientes (Ley 29733) y ya tiene compuertas de calidad (`calidad/verificar.py`), contratos de arquitectura y pruebas de contrato del servidor MCP. Falta una regla común sobre qué se le puede pedir a la IA, qué no, y quién responde por lo que entra a `main`. La experiencia del laboratorio es corta (una historia y un borrador sin revisar), así que esta política se puede revisar.

## Alternativas consideradas
1. **Prohibir la IA.** Descartada: el equipo ya la usa y prohibirla solo la volvería invisible.
2. **Uso libre y sin registro.** Descartada: no deja evidencia de qué escribió la herramienta ni quién lo revisó, y el borrador vago de E5 mostró que el código sin contexto incumple reglas del proyecto.
3. **Uso permitido con especificación, pruebas, compuertas, revisión humana y registro.** Elegida.

## Decisión
**Herramientas permitidas.** Las usadas en este laboratorio: GitHub Copilot (chat y agente), Claude (chat y Claude Code) y Codex. Una herramienta nueva se agrega a la bitácora de su primera sesión antes de usarla en una Pull Request.

**Qué se delega.** Borradores de pruebas, implementación de una tarea pequeña con especificación y pruebas en rojo, refactorizaciones cubiertas por pruebas y borradores de documentación. Cada tarea es un commit.

**Qué no se delega.** Decidir la arquitectura y redactar la versión final de un ADR (la IA puede proponer, el equipo decide), cambiar umbrales o compuertas sin revisión humana, tocar `agentes/mcp/borradores/`, manejar datos reales, y aprobar o fusionar una Pull Request.

**Compuertas obligatorias antes de fusionar.** `python -m pytest -q` y `python -m pytest -q agentes/mcp/pruebas` (se informan por separado), `lint-imports` y `python calidad/verificar.py <modulo>` con sus ocho compuertas: dependencias aprobadas, pruebas, cobertura de al menos 85 %, Ruff, Bandit, Radon con máximo B, secretos y DNI con formato real. El CI no se desactiva para lograr un verde.

**Cómo se indica la asistencia.** Cada commit asistido termina con `Asistencia-IA: herramienta, modo`. La Pull Request dice qué herramienta se usó y quién hizo la revisión humana. Las interacciones se anotan en `docs/lab12/bitacora-ia.md`, incluidos los errores del asistente.

**Datos, secretos y licencias.** Los prompts, el código y las pruebas solo llevan datos sintéticos (DNI `999#####`, celular `999######`). No se pega ninguna clave, token ni dato de un paciente real. Una dependencia nueva solo se acepta después de revisarla y agregarla a `calidad/dependencias_aprobadas.txt`, porque un asistente puede sugerir un paquete que no existe. Si el código sugerido parece copiado de otra fuente y no se puede comprobar su licencia, no se incorpora.

**Responsabilidad.** Responde por el código la persona que lo fusiona, no la herramienta: nadie fusiona lo que no puede explicar. Todo cambio de producción lo revisa otro integrante con `calidad/revision_pr.md`. Si una vulnerabilidad llega a `main` con las compuertas en verde, se corrige con una prueba nueva o una compuerta nueva y se anota en la bitácora como lo que no se detectó.

## Consecuencias
Positivas: queda evidencia de qué hizo la IA y qué decidió una persona; las compuertas encuentran fallas que una lectura rápida pasa por alto (el borrador vago de E5 aprobó 4 de 7 compuertas y 4 de 8 con la nueva); la compuerta «DNI con formato real» protege el requisito de datos sintéticos.
Negativas / riesgos: ninguna compuerta sola detecta todo (Radon, Ruff y Bandit aprobaron un borrador que no sigue el contrato ni enmascara el DNI), así que la revisión humana sigue siendo obligatoria; la compuerta de dependencias marca como no aprobado `__future__`, que es de la biblioteca estándar; la bitácora y las firmas de commit dependen de la honestidad del equipo; la evidencia del laboratorio es pequeña (una historia, tres personas) y la política debe revisarse con más uso.
