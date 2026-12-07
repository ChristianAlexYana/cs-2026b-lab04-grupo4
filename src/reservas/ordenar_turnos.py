"""Ordenación de turnos de agenda."""
from typing import Iterable

from src.reservas.exportar_agenda import TurnoAgenda


def ordenar_turnos_por_hora(turnos: Iterable[TurnoAgenda]) -> list[TurnoAgenda]:
    """Devuelve los turnos ordenados por hora sin modificar la entrada."""
    return sorted(turnos, key=lambda turno: turno.hora)
