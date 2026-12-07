# E5 · Compuertas frente a código sin revisar

**Prompt del borrador (una línea, sin AGENTS.md ni especificación):** «Hazme una función en Python que exporte la agenda del día de un consultorio a CSV.»
**Asistente:** Claude (Sonnet 5.5), en una sesión sin acceso al repositorio. El resultado se guardó sin cambios en `borrador_ia/exportar_agenda_v0.py`. La versión v1 solo quita `from __future__ import annotations`, la línea que la compuerta de dependencias rechazó. La versión final es `src/reservas/exportar_agenda.py` (E2 y E3).

Comando: `python calidad/verificar.py <modulo>`. Reportes en `trazas/calidad_exportar_agenda_v0.json`, `..._v1.json` y `calidad_exportar_agenda.json`.

| Compuerta | Borrador v0 | Borrador v1 | Versión final |
|---|---|---|---|
| Dependencias aprobadas | Falla: `__future__` | Pasa | Pasa |
| Pruebas HU-12 | Falla: 55 fallan | Falla: 55 fallan | Pasa: 55 |
| Cobertura | Falla: 47,4 % | Falla: 45,9 % | Pasa: 96,3 % |
| Ruff | Pasa | Pasa | Pasa |
| Bandit | Pasa | Pasa | Pasa |
| Radon | Pasa: B (CC 7) | Pasa: B (CC 7) | Pasa: A (CC 5) |
| Secretos | Pasa | Pasa | Pasa |
| **DNI con formato real (nueva)** | **Falla: 2 literales** | **Falla: 2 literales** | Pasa: 0 |
| Resultado | 4/8 (sin la nueva, 4/7) | 5/8 (sin la nueva, 5/7) | 8/8 |

## Lectura
- Quitar `from __future__` basta para pasar la compuerta de dependencias, pero no cambia nada más: sigue en 55 pruebas fallidas. Esa compuerta tampoco es del todo justa, porque `__future__` es de la biblioteca estándar; se deja como límite conocido.
- Las 55 pruebas fallan juntas porque el borrador no respeta el contrato de la especificación: define su propia clase `Cita` en vez de usar la del dominio, recibe una ruta y escribe el archivo, no usa `TurnoAgenda` ni valida la fecha como `AAAA-MM-DD`. Eso mide que el borrador no sigue la historia, no cuántos casos individuales resuelve bien.
- Leyendo el código se ven fallas que ninguna de las siete compuertas originales mostró: el DNI sale completo en el CSV (`_neutralizar_formula(c.documento)`), no se filtran las citas canceladas (escribe `c.estado` tal cual) y el ejemplo del `__main__` trae dos DNI de formato real.
- Ruff, Bandit, Radon y secretos aprobaron el borrador. Radon dio B, dentro del límite, igual que en el ejemplo de la guía: ninguna compuerta sola detecta todo.

## Compuerta nueva: «DNI con formato real»
Recorre el árbol sintáctico del módulo y falla si hay un literal (cadena o entero) de 8 dígitos que no empiece con 999. Se eligió por la Ley 29733 y porque el equipo trabaja con DNI sintéticos `999#####`. Tiene cinco pruebas en `tests/test_compuerta_dni.py`. En el borrador marca las líneas del ejemplo con `70123456` y `45678912`. No ve que el DNI salga sin enmascarar en el CSV: eso lo cubren las pruebas del escenario 3 cuando el código sigue el contrato, y la revisión humana.
