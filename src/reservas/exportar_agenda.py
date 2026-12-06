"""Exportación de agenda de reservas."""
import csv
import io
import re
from dataclasses import dataclass
from datetime import date, time
from typing import Iterable

from src.reservas.dominio import Cita


@dataclass(frozen=True)
class TurnoAgenda:
    fecha_atencion: date
    hora: time
    consultorio: str
    paciente: str
    dni: str
    especialidad: str
    cita: Cita


def enmascarar_dni(dni: str) -> str:
    """Enmascara únicamente DNIs sintéticos válidos."""
    if not isinstance(dni, str):
        return "********"
    if re.fullmatch(r"999[0-9]{5}", dni) is None:
        return "********"
    return f"******{dni[-2:]}"


def _celda_segura(texto: str) -> str:
    """Antecede un apóstrofo a posibles prefijos de fórmula."""
    if not isinstance(texto, str):
        return texto
    contenido = texto.lstrip()
    if contenido and contenido[0] in ("=", "+", "-", "@", "＝", "＋", "－", "＠"):
        return "'" + texto
    return texto


def _validar_fecha(fecha: str) -> date:
    if not isinstance(fecha, str) or re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", fecha) is None:
        raise ValueError("fecha inválida")
    try:
        return date.fromisoformat(fecha)
    except ValueError as error:
        raise ValueError("fecha inválida") from error


def _validar_consultorio(consultorio: str) -> str:
    if not isinstance(consultorio, str) or not consultorio.strip():
        raise ValueError("consultorio inválido")
    return consultorio.strip()


def _seleccionar_turnos(
    turnos: Iterable[TurnoAgenda],
    fecha_atencion: date,
    consultorio: str,
) -> list[TurnoAgenda]:
    seleccionados = [
        turno
        for turno in turnos
        if turno.fecha_atencion == fecha_atencion
        and turno.consultorio == consultorio
        and turno.cita.esta_activa()
    ]
    seleccionados.sort(key=lambda turno: turno.hora)
    return seleccionados


def exportar_agenda_csv(
    turnos: Iterable[TurnoAgenda],
    fecha: str,
    consultorio: str,
) -> str:
    """Exporta los turnos activos de una fecha y consultorio como CSV."""
    fecha_atencion = _validar_fecha(fecha)
    consultorio_normalizado = _validar_consultorio(consultorio)
    seleccionados = _seleccionar_turnos(turnos, fecha_atencion, consultorio_normalizado)

    salida = io.StringIO(newline="")
    escritor = csv.writer(salida, delimiter=";", lineterminator="\n")
    escritor.writerow(["hora", "paciente", "dni", "especialidad", "estado"])
    for turno in seleccionados:
        escritor.writerow([
            turno.hora.strftime("%H:%M"),
            _celda_segura(turno.paciente),
            enmascarar_dni(turno.dni),
            _celda_segura(turno.especialidad),
            turno.cita.estado.value,
        ])
    return salida.getvalue()
