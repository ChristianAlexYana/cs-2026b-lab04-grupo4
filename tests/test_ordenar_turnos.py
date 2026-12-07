"""Experimento E6 · T-B: ordenar_turnos_por_hora (datos ficticios, DNI 999#####)."""
from datetime import date, datetime, time
from uuid import uuid4

from src.reservas.dominio import Cita, EstadoCita
from src.reservas.exportar_agenda import TurnoAgenda
from src.reservas.ordenar_turnos import ordenar_turnos_por_hora


def turno(hora, paciente="Ana Pérez", estado=EstadoCita.RESERVADA):
    cita = Cita(id=uuid4(), fecha_registro=datetime(2026, 11, 1, 9, 0), estado=estado)
    return TurnoAgenda(
        fecha_atencion=date(2026, 11, 25), hora=hora, consultorio="C-01",
        paciente=paciente, dni="99900042", especialidad="Pediatría", cita=cita,
    )


def test_ordena_de_la_hora_mas_temprana_a_la_mas_tarde():
    turnos = [turno(time(10, 0)), turno(time(8, 30)), turno(time(9, 15))]
    assert [t.hora for t in ordenar_turnos_por_hora(turnos)] == [time(8, 30), time(9, 15), time(10, 0)]


def test_misma_hora_conserva_el_orden_de_entrada():
    turnos = [
        turno(time(9, 0), "Primero"), turno(time(9, 0), "Segundo"),
        turno(time(8, 0), "Temprano"), turno(time(9, 0), "Tercero"),
    ]
    nombres = [t.paciente for t in ordenar_turnos_por_hora(turnos)]
    assert nombres == ["Temprano", "Primero", "Segundo", "Tercero"]


def test_devuelve_una_lista_nueva_con_los_mismos_objetos():
    turnos = [turno(time(10, 0)), turno(time(8, 0))]
    resultado = ordenar_turnos_por_hora(turnos)
    assert isinstance(resultado, list)
    assert resultado is not turnos
    assert resultado[0] is turnos[1] and resultado[1] is turnos[0]


def test_no_modifica_la_entrada():
    turnos = [turno(time(10, 0)), turno(time(8, 0))]
    horas_antes = [t.hora for t in turnos]
    ordenar_turnos_por_hora(turnos)
    assert [t.hora for t in turnos] == horas_antes


def test_lista_vacia_devuelve_lista_vacia():
    assert ordenar_turnos_por_hora([]) == []


def test_acepta_un_iterador():
    turnos = iter([turno(time(11, 0)), turno(time(7, 45))])
    assert [t.hora for t in ordenar_turnos_por_hora(turnos)] == [time(7, 45), time(11, 0)]


def test_incluye_todos_los_estados_sin_filtrar():
    turnos = [turno(time(9, 0), estado=EstadoCita.CANCELADA), turno(time(8, 0), estado=EstadoCita.ATENDIDA)]
    assert [t.cita.estado for t in ordenar_turnos_por_hora(turnos)] == [EstadoCita.ATENDIDA, EstadoCita.CANCELADA]