# Bitácora de asistencia de IA · Lab 12

## Renzo · Bloque E1 y E2

| Fecha | Consulta y respuesta observada | Decisión y comprobación |
|---|---|---|
| 05/12/2026 | Pedí adaptar el kit de calidad y el contexto de AgroConecta a CitaSalud. Codex propuso las siete compuertas, el workflow y las reglas de MCP en AGENTS.md. | Se registró el resultado inicial de 4/7, incluidas las pruebas faltantes de HU-12 y el hallazgo B904 previo. Se comprobó el mecanismo con una suite existente, que midió 92,9 % para el servicio de reserva. |
| 05/12/2026 | Pedí preparar el contrato HU-12. Codex propuso un exportador puro con turnos ficticios, máscara de DNI, tratamiento de celdas y seis escenarios. | Se reutilizó la regla de cita activa del dominio y se distinguió horario de atención de fecha de registro. La propuesta queda disponible para la revisión de Christian y Sergio. |


## Christian · Bloque E3 y E4

| Fecha | Consulta y respuesta observada | Decisión y comprobación |
|---|---|---|
| 05/12/2026 | Pedí a Claude (chat) las pruebas de los seis escenarios de HU-12. Propuso 55 casos con la variable MODULO, incluidos prefijos de fórmula de ancho completo y fechas como 20261125. | Aceptadas tras revisarlas. T1 en rojo por ModuleNotFoundError; commit 6045600 antes de cualquier código. |
| 05/12/2026 | Pedí a Copilot (agente) T2, la máscara de DNI. Creó enmascarar_dni con regex 999[0-9]{5} y fullmatch. | Aceptada. Comprobé 8 pasan con -k y que tests/test_agenda.py seguía sin cambios. Commit f294751. |
| 05/12/2026 | Pedí T3, _celda_segura. Antepuso apóstrofo a prefijos de fórmula, incluidos espacios iniciales y ancho completo. | Aceptada. 16 pasan con -k. No se adelantó a T4. Commit 8f37a9a. |
| 05/12/2026 | Pedí T4, la exportación. Añadió TurnoAgenda, validación estricta de fecha y reutilizó Cita.esta_activa(). | Aceptada tras revisar el código: sin regla duplicada y sin datos del paciente en los errores. Commit 726c466. |
| 05/12/2026 | Pedí T5 con un hallazgo: verificar.py daba "sin medición" de cobertura en Windows. Normalizó las rutas del reporte. | Detectado porque la compuerta de cobertura fallaba con 55 pruebas pasando; lo confirmé viendo que el reporte JSON usa "\". Aceptada: el umbral de 85 % no cambió. Commit ba21ffa. |