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


## Sergio · Bloque E5 a E8

| Fecha | Consulta y respuesta observada | Decisión y comprobación |
|---|---|---|
| 06/12/2026 | Pedí a Claude un borrador de la HU-12 con un prompt de una línea y sin acceso al repositorio. Generó `exportar_agenda_v0` con su propia clase `Cita`, escritura a una ruta, DNI completo en el CSV y dos DNI de formato real en el ejemplo. | No se usa; queda como evidencia en `borrador_ia/`. Error del asistente: no respeta el contrato ni enmascara el DNI. Lo mostraron las 55 pruebas fallidas y la lectura del código; Ruff, Bandit y Radon lo aprobaron. |
| 06/12/2026 | Pedí a Claude una compuerta nueva. Propuso «DNI con formato real»: recorre el árbol del módulo y falla con literales de 8 dígitos que no empiecen con 999. | Aceptada con cinco pruebas en `tests/test_compuerta_dni.py`. Comprobé que marca las líneas del borrador (dos literales) y que la versión final da 0. |
| 06/12/2026 | Al correr el borrador, la compuerta de dependencias rechazó `from __future__`, que es de la biblioteca estándar. Armé v1 quitando esa línea. | Se dejó como límite conocido de la compuerta, sin cambiar la lista de aprobadas. v1 sube a 5/8 y las 55 pruebas siguen fallando. |
| 06/12/2026 | Pedí a Claude el borrador de ADR-012 y de la sección del README. Propuso la política de esta Pull Request. | Contrasté cada regla con la guía y con el repo (compuertas, pie `Asistencia-IA`, lista de dependencias). Las cifras del README salen de `trazas/`. Pendiente de la revisión humana de Christian en la PR. |

En E6 pedí a GitHub Copilot en modo agente la función para contar turnos por estado y sus pruebas. Envié un mensaje. El primer intento aprobó 3/8 compuertas y mi comprensión del código fue parcial.
