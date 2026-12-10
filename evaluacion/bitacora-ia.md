# Bitácora de IA — Lab 13

## Christian

### E7 · `concordancia.py` · 09 de diciembre de 2026

- **Consulta.** Pedí a Claude (chat) un `concordancia.py` para medir el acuerdo entre el modelo juez y dos personas. Subí el zip del repo, que no tiene ese archivo ni la palabra «kappa».
- **Respuesta.** Claude escribió un script propio con acuerdo exacto, acuerdo ±1 y kappa ponderada **lineal y cuadrática**, porque no se conocía qué ponderación pide la guía.
- **Qué se adoptó o descartó.** Después subí el zip del docente, cuyo `concordancia.py` usa ponderación **cuadrática** y un `calificaciones.json` con lista `items`. Se descartó la versión lineal y se adaptó el script al formato del docente (`persona_a`, `persona_b`, `juez`).
- **Verificación.** Error del asistente: había entregado primero una ponderación sin respaldo en la guía. Se detectó al comparar con el script del docente. Se corrió el script final sobre los 10 puntajes reales y se obtuvo la salida de la Figura 14.

### E7 · Rúbrica y respuestas a calificar · 09 de diciembre de 2026

- **Consulta.** Pedí preparar la rúbrica de 1 a 5, 10 respuestas reales del asistente y una hoja de calificación para Sergio y Renzo.
- **Respuesta.** Claude propuso una rúbrica que califica solo claridad y redacción, sacó las 10 respuestas de las trazas del repo (`consulta1` y las comprobaciones M01 a M08 de Renzo) y armó `rubrica.md`, `respuestas.json` y `hoja_calificacion.md`.
- **Qué se adoptó o descartó.** Se adoptó la rúbrica sin evaluar exactitud, porque cifras, herramientas y datos personales los verifican reglas del banco. `consulta2` se descartó por ser idéntica a `consulta1`.
- **Verificación.** Revisé que cada respuesta de `respuestas.json` coincide con su traza de origen y que la hoja no incluye puntajes del juez.

### E7 · Calificación del modelo juez · 09 de diciembre de 2026

- **Consulta.** Pedí a Claude que calificara las 10 respuestas con `rubrica.md`, antes de ver los puntajes de Sergio y Renzo.
- **Respuesta.** Claude puso 4, 4, 4, 5, 5, 5, 5, 5, 4 y 1 (J01 a J10), con una razón por cada una. Calificó J10 con 1 porque no atiende la pregunta ni explica que está fuera de alcance.
- **Qué se adoptó o descartó.** Se adoptaron los 10 puntajes tal cual y se guardaron en `calificaciones.json` como `juez`.
- **Verificación.** Con los puntajes de Sergio y Renzo, `concordancia.py` dio kappa ponderada de 0,87 entre personas, 0,83 entre el juez y Sergio, y 0,90 entre el juez y Renzo. Hubo 100 % de acuerdo ±1 y ningún desacuerdo de 2 o más puntos.

### E7 · Envío de la hoja de calificación · 09 de diciembre de 2026

- **Consulta.** Pregunté qué archivos enviar a Sergio y a Renzo.
- **Respuesta.** Claude respondió que bastaba con `hoja_calificacion.md`, porque la rúbrica «ya iba dentro de la hoja».
- **Qué se adoptó o descartó.** Se descartó esa indicación. Se enviaron `hoja_calificacion.md` y `rubrica.md`, y no se envió `calificaciones.json` para que no vieran los puntajes del juez.
- **Verificación.** Error del asistente detectado por mi pregunta y por la lectura de la hoja, que solo dice «usa SOLO `rubrica.md`» y no la incluye. Claude corrigió la respuesta antes de que se enviara.

## Sergio

PENDIENTE: completar con interacciones reales con asistentes de IA, en este mismo formato.

## Renzo

PENDIENTE: completar con interacciones reales con asistentes de IA, en este mismo formato.
