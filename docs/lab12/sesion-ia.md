# Sesión con IA · Lab 12 · E3 (Christian)

Rama `lab12-e3-e4`, desde `origin/main` (`f1bf670`). Historia HU-12: exportar la agenda del día de un consultorio. Datos ficticios (DNI 999#####).

- **T1:** Claude, en chat. No tiene acceso al repositorio; yo copié y ejecuté todo.
- **T2 a T5:** GitHub Copilot en VS Code, modo agente **Interactivo**, permisos **Manual**, con el prompt del equipo `/implementar-tarea` (`.github/prompts/`). Modelo: Copilot Fusion (Standard).
- Solicitudes del agente omitidas o rechazadas: Ninguna
- Después de cada tarea corrí yo mismo las pruebas antes del commit.

## T1 · Pruebas en rojo (Claude, chat)

**Prompt:** pedí las pruebas de los seis escenarios de `specs/hu-12/spec.md` para `tests/test_agenda.py`, con la variable `MODULO` del ejemplo del docente.

**Respuesta:** 55 casos (varios parametrizados) que cubren filtro por fecha y consultorio, orden estable por hora, solo citas activas, máscara de DNI, prefijos de fórmula (incluido ancho completo y espacios iniciales), agenda vacía, y fecha o consultorio inválidos sin datos del paciente. Las pruebas usan `mod.enmascarar_dni`, `mod._celda_segura` y `mod.exportar_agenda_csv`, de modo que T2 y T3 se pueden verificar por separado.

**Comprobación:** `python -m pytest -q tests/test_agenda.py` terminó con `ModuleNotFoundError: No module named 'src.reservas.exportar_agenda'` y `1 error` en la recolección. Eso cuenta como rojo (Figura 5).

**Decisión:** aceptadas. Commit `6045600`, antes de cualquier código.

## T2 · Máscara de DNI (Copilot)

**Prompt:** `/implementar-tarea hu-12 T2`

**Respuesta:** confirmó el rojo, creó `src/reservas/exportar_agenda.py` con solo `enmascarar_dni` (`re.fullmatch(r"999[0-9]{5}", dni)`, `********` para cualquier otra entrada) y marcó T1 y T2 en `tasks.md`. No tocó las pruebas. Resultado informado: 8 pasan en las pruebas focalizadas, 85 pasan y 47 fallan en la suite completa, 5/7 compuertas.

**Comprobación propia:** `pytest -k enmascarar_dni` → 8 passed. `git status` mostró solo `tasks.md` modificado y el módulo nuevo; `tests/test_agenda.py` intacto.

**Decisión:** aceptada. `[0-9]` y `fullmatch` rechazan dígitos no ASCII y el salto de línea final. Commit `f294751`.

## T3 · Texto seguro en CSV (Copilot)

**Prompt:** `/implementar-tarea hu-12 T3`

**Respuesta:** añadió `_celda_segura`: quita los espacios y controles iniciales solo para mirar el primer carácter y antepone `'` si es `=`, `+`, `-`, `@` o su variante de ancho completo. Resultado informado: 16 pasan, 101 en la suite completa, 5/7 compuertas.

**Comprobación propia:** `pytest -k celda_segura` → 16 passed. Revisé que no se adelantara a T4 (no había `TurnoAgenda` ni `exportar_agenda_csv`).

**Decisión:** aceptada. Observación: si recibe algo que no es texto lo devuelve sin cambios; en T4 los campos son siempre texto. Commit `8f37a9a`.

## T4 · Exportación en verde (Copilot)

**Prompt:** `/implementar-tarea hu-12 T4`

**Respuesta:** añadió `TurnoAgenda` (dataclass inmutable), `_validar_fecha` (regex estricta `AAAA-MM-DD` y luego `date.fromisoformat`), `_validar_consultorio`, `_seleccionar_turnos` y `exportar_agenda_csv`. Resultado informado: 55 pasan en HU-12, 132 en la suite completa, 36 en MCP, 2 contratos cumplidos, 6/7 compuertas. Declaró que el verificador no midió la cobertura.

**Comprobación propia:** revisé el código. Reutiliza `turno.cita.esta_activa()` sin duplicar la lista de estados, los errores no incluyen DNI ni nombre y no muta la entrada.

**Decisión:** aceptada. Observación para el PR: los mensajes de error no indican el formato esperado de la fecha. Commit `726c466`.

## T5 · Compuertas y revisión (Copilot)

**Prompt:** `/implementar-tarea hu-12 T5`, con el hallazgo: en Windows `verificar.py` da "Cobertura: sin medición" aunque las 55 pruebas pasan. Pedí corregir solo eso, sin cambiar el umbral ni otras compuertas.

**Hallazgo:** el reporte JSON de cobertura guarda `src\reservas\exportar_agenda.py` (comprobado con `--cov-report=json`) y el verificador buscaba la clave con `/`. Es un defecto de portabilidad de la compuerta, no del código de la historia.

**Respuesta:** normalizó los separadores de las claves del reporte antes de buscar el archivo; escribió `trazas/calidad_exportar_agenda.json` y marcó T5. Resultado: 132 pasan, 36 de MCP, 2 contratos, 7/7 compuertas, cobertura 96,3 %.

**Comprobación propia:** el diff toca solo la búsqueda del archivo. `UMBRAL_COBERTURA` sigue en 85 y si el archivo no aparece en el reporte la compuerta sigue fallando. Corrí `pytest -q` y `verificar.py` yo mismo (Figura 6).

**Decisión:** aceptada. Observación: `.replace("\\", "/")` sobre `as_posix()` es redundante, sin efecto. Commit `ba21ffa`.