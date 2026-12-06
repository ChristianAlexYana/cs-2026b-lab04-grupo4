# E1 · Línea base de calidad

Base del Lab 11: `3c8e9ef` (`origin/main` al iniciar). Se adaptaron las siete compuertas de AgroConecta a CitaSalud y se ejecutaron sobre `src.reservas.despues.servicio`, sin cambiar el dominio ni las pruebas existentes.

| Compuerta | Resultado | Observación |
|---|---|---|
| Dependencias aprobadas | Pasa | Un paquete raíz admitido: `src`. |
| Pruebas HU-12 | Falla | `tests/test_agenda.py` corresponde a E3 y aún no existe. |
| Cobertura HU-12 | Falla | Sin medición. La ejecución predeterminada carece de su archivo de pruebas. |
| Ruff | Falla | `B904` en `src/reservas/despues/servicio.py:71`: encadenamiento explícito de excepción en el servicio heredado. |
| Bandit | Pasa | Sin hallazgos en el módulo evaluado. |
| Radon | Pasa | Máximo A, CC 5. |
| Secretos | Pasa | Cero coincidencias en el módulo evaluado. |

La ejecución predeterminada terminó con **4/7** y código 1. El [reporte JSON](../../trazas/calidad_servicio.json) conserva ese resultado. Con el segundo argumento `tests/test_comportamiento.py`, la verificación complementaria ejecutó 12 pruebas, midió 92,9 % y obtuvo **6/7**. El hallazgo B904 se mantuvo. Esa cobertura corresponde al servicio anterior a HU-12.

```bash
python calidad/verificar.py src.reservas.despues.servicio tests/test_comportamiento.py
python calidad/verificar.py src.reservas.despues.servicio
```

El workflow `calidad.yml` apunta a `src.reservas.exportar_agenda`. Su última etapa quedará en rojo hasta que E3 entregue el módulo y sus pruebas. La revisión de este avance debe mantener esa condición visible. No desactivar la compuerta para lograr un CI verde.

Verificación local adicional: pytest del proyecto, **77 aprobadas**. Pruebas de contrato del Lab 11, **36 aprobadas** con el nuevo AGENTS.md. Import Linter, **2 contratos cumplidos**. El verificador pasó Ruff y su complejidad máxima fue B.
