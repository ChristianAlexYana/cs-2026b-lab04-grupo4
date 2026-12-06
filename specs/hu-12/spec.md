# HU-12 · Exportar la agenda de un consultorio

Como personal de un consultorio de CitaSalud, quiero exportar los turnos activos de una fecha a CSV para revisar la agenda del día con los DNI enmascarados.

Entrada: turnos ficticios, una fecha válida en formato `AAAA-MM-DD` y un identificador de consultorio no vacío. Las fechas y horas de los turnos representan la atención local. La salida es texto CSV separado por `;`, con la cabecera `hora;paciente;dni;especialidad;estado` y salto de línea al final. La hora se muestra como `HH:MM`.

## Criterios de aceptación

```gherkin
Característica: Exportar la agenda de un consultorio

  Escenario: Filtro por fecha y consultorio con orden por hora
    Dado que el consultorio C-01 tiene turnos activos a las 10:00 y a las 08:30 del 2026-11-25
    Y hay turnos activos de otro consultorio y de otra fecha
    Cuando se exporta la agenda de C-01 del 2026-11-25
    Entonces el CSV contiene la cabecera hora;paciente;dni;especialidad;estado
    Y solo figuran los turnos de C-01 de ese día, a las 08:30 y a las 10:00, en ese orden

  Escenario: Solo se exportan las citas activas
    Dado que hay turnos RESERVADA, CONFIRMADA, ATENDIDA, NO_ASISTIO y CANCELADA para esa agenda
    Cuando se exporta la agenda
    Entonces el CSV solo incluye las citas RESERVADA y CONFIRMADA

  Escenario: El DNI completo no aparece en el archivo
    Dado un turno activo con el DNI ficticio 99900042
    Cuando se exporta la agenda
    Entonces la celda de DNI contiene ******42
    Y el texto CSV no contiene el DNI completo

  Escenario: Los datos de texto se protegen al abrir el CSV
    Dado un nombre que empieza con un prefijo de fórmula y contiene punto y coma o comillas
    Cuando se exporta la agenda
    Entonces el campo conserva sus datos en una sola celda precedida de un apóstrofo
    Y la lectura como CSV sigue produciendo cinco columnas

  Escenario: Una agenda sin turnos activos conserva la cabecera
    Dado un consultorio que no tiene turnos activos para la fecha solicitada
    Cuando se exporta la agenda
    Entonces se devuelve solo la cabecera con su salto de línea

  Escenario: Una consulta inválida se rechaza
    Dado que se proporciona una fecha inexistente, un formato distinto de AAAA-MM-DD o un consultorio en blanco
    Cuando se intenta exportar la agenda
    Entonces se lanza ValueError con un mensaje que identifica el argumento inválido
    Y el error no incluye DNI ni otros datos del paciente
```

Para un DNI que no tenga ocho dígitos ASCII en el rango de prueba se devuelve `********`. Para turnos a la misma hora se conserva el orden de entrada.

## Fuera de alcance

La HU no incorpora una base de agenda, endpoint, herramienta MCP, interfaz de usuario, envío, almacenamiento de archivos, exportación de citas históricas ni datos reales. El resultado se verifica con turnos explícitos en memoria. En esta etapa el servidor MCP mantiene la limitación `SIN_FUENTE`.

## Revisión del equipo

Estado: propuesta de E2 para revisión de Christian y Sergio. Las siguientes decisiones salieron del contraste del borrador con el código actual:

- Separar el horario de atención de `Cita.fecha_registro`; el modelo actual no almacena ese horario.
- Adoptar la regla existente `Cita.esta_activa()`, que incluye RESERVADA y CONFIRMADA. Se excluyen ATENDIDA, NO_ASISTIO y CANCELADA.
- Definir manejo conservador de DNI inválidos y comprobar que la serialización de texto mantenga cinco columnas.
- Mantener el apóstrofo pedido por el informe como mitigación para la apertura inicial y acotar el alcance del control.

La aprobación y cualquier cambio que acuerde el equipo se registrarán con su motivo antes de incorporar E3.
