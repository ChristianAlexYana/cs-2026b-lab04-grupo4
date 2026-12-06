# Plan técnico · HU-12

## Contrato y arquitectura

Crear `src/reservas/exportar_agenda.py`. Usar la biblioteca estándar y el dominio de reservas como única dependencia interna. Mantener los dos contratos de `.importlinter`.

- `TurnoAgenda` es un dato de entrada con `fecha_atencion: date`, `hora: time`, `consultorio: str`, `paciente: str`, `dni: str`, `especialidad: str` y `cita: Cita`.
- `exportar_agenda_csv(turnos: Iterable[TurnoAgenda], fecha: str, consultorio: str) -> str` es una función pura. Valida la fecha de calendario y un consultorio de texto no vacío. Recorta los espacios del argumento consultorio y compara con el identificador exacto del turno, incluida su distinción entre mayúsculas y minúsculas.
- Filtrar por fecha de atención, consultorio y `turno.cita.esta_activa()`. Ordenar por `turno.hora` de forma estable. Emitir el estado mediante `turno.cita.estado.value`. La función no muta los turnos ni las citas.
- Escribir en `io.StringIO` con `csv.writer`, delimitador `;` y terminador `\n`. Delegar al escritor CSV el escape de comillas, delimitadores y saltos de línea.

## Datos y protección

`enmascarar_dni` devuelve `******NN` solo para el formato sintético `999[0-9]{5}`. Cualquier otro valor recibe máscara completa. `_celda_segura` antepone un apóstrofo al texto de paciente o especialidad si comienza con un prefijo de fórmula, incluso después de espacios iniciales. Las pruebas deben cubrir los prefijos ASCII, sus variantes de ancho completo y los controles iniciales de tabulación y salto de línea. El criterio se inspira en la guía de [CSV Injection de OWASP](https://owasp.org/www-community/attacks/CSV_Injection). Abrir y volver a guardar el CSV en un programa de hojas de cálculo queda fuera de la garantía, ya que puede eliminar escapes.

## Verificación y entrega a E3

Christian empieza por `tests/test_agenda.py` en rojo y mantiene los casos de Lab 11. La ejecución dedicada usa `python calidad/verificar.py src.reservas.exportar_agenda`. Criterios: siete compuertas aprobadas, cobertura de al menos 85 %, Radon hasta B y dos contratos de arquitectura cumplidos. El CI de esta rama apunta al módulo futuro. Si el repositorio exige verde para fusionar, el equipo puede preparar E3 sobre el avance revisado y completar la compuerta antes de integrar ambos.
