"""Experimento E6 · T-A: contar_turnos_por_estado (datos ficticios, DNI 999#####)."""
from datetime import date, datetime, time
from uuid import uuid4

from src.reservas.contar_turnos import contar_turnos_por_estado
from src.reservas.dominio import Cita, EstadoCita
from src.reservas.exportar_agenda import TurnoAgenda


def turno(estado, hora=time(8, 0), consultorio="C-01", fecha=date(2026, 11, 25)):
    cita = Cita(id=uuid4(), fecha_registro=datetime(2026, 11, 1, 9, 0), estado=estado)
    return TurnoAgenda(
        fecha_atencion=fecha, hora=hora, consultorio=consultorio,
        paciente="Ana Pérez", dni="99900042", especialidad="Pediatría", cita=cita,
    )


def test_cuenta_turnos_por_cada_estado():
    turnos = [
        turno(EstadoCita.RESERVADA), turno(EstadoCita.RESERVADA),
        turno(EstadoCita.CONFIRMADA), turno(EstadoCita.CANCELADA),
        turno(EstadoCita.RESERVADA),
    ]
    assert contar_turnos_por_estado(turnos) == {"RESERVADA": 3, "CONFIRMADA": 1, "CANCELADA": 1}


def test_solo_aparecen_los_estados_presentes():
    assert contar_turnos_por_estado([turno(EstadoCita.ATENDIDA)]) == {"ATENDIDA": 1}


def test_cuenta_todos_los_turnos_sin_filtrar_por_fecha_ni_consultorio():
    turnos = [
        turno(EstadoCita.RESERVADA, consultorio="C-02", fecha=date(2026, 12, 1)),
        turno(EstadoCita.RESERVADA, consultorio="C-01", fecha=date(2026, 11, 25)),
    ]
    assert contar_turnos_por_estado(turnos) == {"RESERVADA": 2}


def test_lista_vacia_devuelve_diccionario_vacio():
    assert contar_turnos_por_estado([]) == {}


def test_acepta_un_iterador():
    turnos = iter([turno(EstadoCita.CONFIRMADA), turno(EstadoCita.CONFIRMADA)])
    assert contar_turnos_por_estado(turnos) == {"CONFIRMADA": 2}


def test_no_modifica_la_entrada():
    turnos = [turno(EstadoCita.NO_ASISTIO), turno(EstadoCita.RESERVADA)]
    antes = [(t.cita.estado, t.hora) for t in turnos]
    contar_turnos_por_estado(turnos)
    assert [(t.cita.estado, t.hora) for t in turnos] == antes
    assert len(turnos) == 2


def test_las_claves_son_el_texto_del_estado():
    resultado = contar_turnos_por_estado([turno(EstadoCita.NO_ASISTIO)])
    assert list(resultado) == ["NO_ASISTIO"]
    assert all(isinstance(clave, str) for clave in resultado)