# Revisión del Pull Request · Lab 12 · E4 (Christian)

PR: https://github.com/ChristianAlexYana/cs-2026b-lab04-grupo4/pull/42, rama `lab12-e3-e4` hacia `main`. Alcance: HU-12 (T1 a T5), `sesion-ia.md` y `bitacora-ia.md`.

## Quién revisó

- **Revisión automática:** GitHub Copilot Chat en VS Code, modo agente, en una sesión nueva y solo lectura. Delegó en el subagente "HU12 Branch Reviewer" con el modelo GPT-6 Luna, elegido por Copilot Fusion. Revisó `git diff origin/main...HEAD` con la lista de `calidad/revision_pr.md`. El plan del equipo no ofrece a Copilot como revisor en el PR, por eso se usó el chat.
- **Revisión humana:** Renzo, con `calidad/revision_pr.md`, sobre Files changed. Dejó su revisión formal en el PR con el estado Approved.
- **Observaciones propias:** las anoté yo (Christian) al revisar el código de cada tarea con apoyo de Claude (chat). No son una revisión independiente de la IA; se declaran por separado.

## Qué encontró cada una

**IA (Copilot):** ningún hallazgo de severidad alta, media o baja. Puntos positivos: el CSV reutiliza `Cita.esta_activa()` y nunca escribe el DNI completo.

**Renzo:** comprobó que T1 (`6045600`) precede a los commits de implementación (`f294751`, `8f37a9a`, `726c466` y `ba21ffa`) y que `tests/test_agenda.py` no cambió después. Revisó el módulo, el cambio de `verificar.py` y el CI. Dejó una observación no bloqueante (la 1 de la tabla). Nota: en su texto figura `f296751`; el hash real de T2 es `f294751`.

## Comparación

| # | Hallazgo | Lo vio la IA | Lo vio la persona | ¿Falso positivo? | Corrección |
|---|---|---|---|---|---|
| 1 | `verificar.py`, línea 68: `.replace("\\", "/")` sobre `as_posix()` es redundante; la normalización que arregla Windows es la de `ruta_normalizada` | No | Sí (Renzo y Christian) | No | Aplicada en `ad7804d` |
| 2 | Los mensajes de `ValueError` de fecha no indican el formato esperado (`AAAA-MM-DD`) | No | Sí (Christian) | No | No aplicada: cumple el escenario 6 y no hay riesgo; se evita cambiar el comportamiento después de dos revisiones |
| 3 | `_celda_segura` devuelve sin cambios un valor que no es texto | No | Sí (Christian) | No | No aplicada: los campos de `TurnoAgenda` son siempre texto y ninguna ruta del código llama a la función con otro tipo |

## Lectura

- ¿Coincidieron? La IA no reportó hallazgos y Renzo reportó uno, que coincide con el mío. Los otros dos solo los anoté yo.
- Falsos positivos: ninguno. La IA no emitió hallazgos, así que no hubo ninguno que descartar.
- Limitación: que una revisión automática no encuentre nada no demuestra que no haya nada. Aquí la persona vio lo que la IA no, aunque eran observaciones menores.
- La corrección se aplicó en su propio commit y las compuertas siguieron en 7/7 (cobertura 96,3 %, 132 pruebas del proyecto).
- CI del PR #42 tras `ad7804d`: los cuatro checks en verde (Compuertas de calidad del Lab 12, `fitness` en push y pull_request, y `prompts / evals`), sin conflictos con `main`. Se fusiona solo con CI en verde.