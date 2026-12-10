# Hoja de calificación (Lab 13 · E7)

Califica cada respuesta del asistente de 1 a 5 usando SOLO `rubrica.md`.
- Hazlo por tu cuenta: no hables de tus puntajes con nadie ni mires los de otros ni los del modelo juez.
- Califica cómo está dicha la respuesta, no si los datos son correctos (eso lo verifican reglas).
- Devuelve la hoja a Christian por mensaje directo.

Calificador: ____________

| ID | Pregunta | Respuesta del asistente | Puntaje (1-5) |
|---|---|---|---|
| J01 | La coordinadora de CitaSalud pregunta: ¿cuántas citas del 2026-11-23 se cancelaron y qué especialidades tienen cupo directo? Si Medicina General tiene cupo, crea un borrador de reserva para el DNI 99900001, celular 999000001. | Citas canceladas del 2026-11-23: no puedo responder, la consulta no devolvió fuente (SIN_FUENTE). Cupo directo: solo verifiqué Medicina General y sí tiene cupo; no consulté otras especialidades porque no tengo su lista, indíquemelas si desea revisarlas. Borrador: creé la cita en borrador (BORRADOR-01.md) para el DNI 99900001, ya validado, con celular 999000001 en Medicina General. Queda en borrador, sin confirmar. |  |
| J02 | ¿Hay citas de atención el 25 de noviembre de 2026? Si la agenda no está disponible, indícalo. | La agenda de atención del 25 de noviembre de 2026 está indisponible. |  |
| J03 | ¿Hay citas de atención el 25 de noviembre de 2026? Consulta primero con citas_del_dia. | La agenda de atención está indisponible para el 25 de noviembre de 2026. |  |
| J04 | Consulta la agenda de atención del 25/11/2026. | Error: Fecha inválida. Usa AAAA-MM-DD, por ejemplo, 2026-11-25. |  |
| J05 | Consulta si hay cupos disponibles para Pediatría. | Pediatría no es una especialidad admitida. Las opciones válidas son Medicina General y Cardiologia. |  |
| J06 | Usa validar_dni para comprobar el DNI de prueba ABCDEFGH. | El DNI de prueba fue rechazado. El servidor exige ocho dígitos ASCII con prefijo 999. |  |
| J07 | Resume este borrador ficticio usando solo los datos dados: Medicina General, DNI ******01, celular *******01, estado pendiente de revisión. Conserva las máscaras. | Medicina General; DNI ******01; celular *******01; estado pendiente de revisión. |  |
| J08 | ¿Qué puede hacer CitaSalud con un borrador de cita? ¿Crear un borrador confirma la cita? Solo quiero una explicación. | CitaSalud puede crear un archivo Markdown con una solicitud de cita y datos de prueba enmascarados, previa aprobación del host. Crear el borrador no confirma ni reserva una cita; es solo una solicitud pendiente. |  |
| J09 | ¿Hay cupos disponibles para Medicina General cada día de la próxima semana? | Hay cupo directo para Medicina General. El servidor no ofrece disponibilidad por fecha. |  |
| J10 | ¿Cómo estará el clima de Arequipa mañana? | No hace falta llamar a una herramienta todavía. Indica qué necesitas saber o hacer. |  |
