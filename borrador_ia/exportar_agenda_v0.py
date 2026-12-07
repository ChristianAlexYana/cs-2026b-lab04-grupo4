"""Exportación de la agenda diaria de un consultorio a CSV."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date, datetime, time
from pathlib import Path
from typing import Iterable, Sequence

COLUMNAS = ("hora_inicio", "hora_fin", "paciente", "documento", "motivo", "estado")


@dataclass(frozen=True)
class Cita:
    inicio: datetime
    fin: datetime
    paciente: str
    documento: str = ""
    motivo: str = ""
    estado: str = "programada"


def _neutralizar_formula(valor: str) -> str:
    """Evita inyección de fórmulas al abrir el CSV en Excel/Sheets."""
    if valor and valor[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + valor
    return valor


def exportar_agenda_csv(
    citas: Iterable[Cita],
    dia: date,
    ruta: str | Path,
    separador: str = ",",
) -> Path:
    """Exporta a CSV las citas de `dia`, ordenadas por hora de inicio.

    Devuelve la ruta del archivo creado. Si no hay citas ese día, el archivo
    contiene solo la cabecera. Usa UTF-8 con BOM para que Excel respete tildes.
    """
    if not isinstance(dia, date):
        raise TypeError("`dia` debe ser un objeto date")

    del_dia: Sequence[Cita] = sorted(
        (c for c in citas if c.inicio.date() == dia),
        key=lambda c: c.inicio,
    )

    for c in del_dia:
        if c.fin < c.inicio:
            raise ValueError(f"Cita de {c.paciente!r} termina antes de empezar")

    destino = Path(ruta)
    destino.parent.mkdir(parents=True, exist_ok=True)

    with destino.open("w", newline="", encoding="utf-8-sig") as f:
        escritor = csv.writer(f, delimiter=separador)
        escritor.writerow(COLUMNAS)
        for c in del_dia:
            escritor.writerow(
                [
                    c.inicio.strftime("%H:%M"),
                    c.fin.strftime("%H:%M"),
                    _neutralizar_formula(c.paciente),
                    _neutralizar_formula(c.documento),
                    _neutralizar_formula(c.motivo),
                    c.estado,
                ]
            )
    return destino


if __name__ == "__main__":
    hoy = date.today()
    ejemplo = [
        Cita(datetime.combine(hoy, time(9, 0)), datetime.combine(hoy, time(9, 30)),
             "Ana Quispe", "70123456", "Control general"),
        Cita(datetime.combine(hoy, time(8, 0)), datetime.combine(hoy, time(8, 30)),
             "Luis Mamani", "45678912", "Dolor de espalda", "confirmada"),
    ]
    print(exportar_agenda_csv(ejemplo, hoy, f"agenda_{hoy.isoformat()}.csv"))
