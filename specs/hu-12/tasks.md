# Tareas · HU-12

- [x] **T1. Pruebas en rojo.** Agregar `tests/test_agenda.py` con datos ficticios y los seis escenarios de la especificación. Registrar la primera ejecución fallida antes de añadir el módulo.
- [x] **T2. Máscara de DNI.** Implementar `enmascarar_dni` y verificar el rango sintético, la máscara completa para entradas inválidas y la ausencia del DNI en errores.
- [x] **T3. Texto seguro en CSV.** Implementar `_celda_segura`. Verificar prefijos de fórmula, controles iniciales y preservación de columnas con comillas o punto y coma.
- [ ] **T4. Exportación en verde.** Añadir `TurnoAgenda`, validar los selectores y componer filtro, orden estable, cabecera y serialización sin mutar la entrada. Reutilizar `Cita.esta_activa()`. Lograr que pasen todos los escenarios.
- [ ] **T5. Compuertas y revisión.** Ejecutar pruebas del proyecto y de MCP, `lint-imports` y el verificador. Registrar resultados reales, corregir los hallazgos que correspondan y solicitar revisión.

Un commit pequeño por tarea con el pie `Asistencia-IA: herramienta, modo` cuando corresponda. Marcar una tarea solo después de verificar su resultado.
