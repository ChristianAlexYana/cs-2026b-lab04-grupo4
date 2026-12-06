"""HU-12 · Exportar la agenda de un consultorio (T1: pruebas en rojo).

Todos los datos son ficticios (DNI 999#####). El módulo bajo prueba se puede
cambiar con la variable de entorno MODULO (por ejemplo, para un borrador).
"""
import csv
import importlib
import io
import os
from datetime import date, datetime, time
from uuid import uuid4

import pytest

from src.reservas.dominio import Cita, EstadoCita

mod = importlib.import_module(os.environ.get("MODULO", "src.reservas.exportar_agenda"))

FECHA = "2026-11-25"
CABECERA = ["hora", "paciente", "dni", "especialidad", "estado"]
CABECERA_TEXTO = "hora;paciente;dni;especialidad;estado\n"


def hacer_turno(hora=time(8, 30), consultorio="C-01", paciente="Ana Pérez",
                dni="99900042", especialidad="Pediatría",
                estado=EstadoCita.RESERVADA, fecha=date(2026, 11, 25)):
    cita = Cita(id=uuid4(), fecha_registro=datetime(2026, 11, 1, 9, 0), estado=estado)
    return mod.TurnoAgenda(
        fecha_atencion=fecha, hora=hora, consultorio=consultorio,
        paciente=paciente, dni=dni, especialidad=especialidad, cita=cita,
    )


def filas(texto):
    return list(csv.reader(io.StringIO(texto, newline=""), delimiter=";"))


# --- Escenario 1: filtro por fecha y consultorio, orden por hora -------------

def test_filtra_por_fecha_y_consultorio_y_ordena_por_hora():
    turnos = [
        hacer_turno(hora=time(10, 0), paciente="Luis Rojas"),
        hacer_turno(hora=time(8, 30), paciente="Ana Pérez"),
        hacer_turno(hora=time(9, 0), consultorio="C-02", paciente="Otro Consultorio"),
        hacer_turno(hora=time(9, 15), fecha=date(2026, 11, 26), paciente="Otra Fecha"),
    ]
    texto = mod.exportar_agenda_csv(turnos, FECHA, "C-01")
    f = filas(texto)
    assert f[0] == CABECERA
    assert [fila[0] for fila in f[1:]] == ["08:30", "10:00"]
    assert [fila[1] for fila in f[1:]] == ["Ana Pérez", "Luis Rojas"]
    assert texto.endswith("\n")


def test_turnos_a_la_misma_hora_conservan_el_orden_de_entrada():
    turnos = [
        hacer_turno(hora=time(9, 0), paciente="Primero"),
        hacer_turno(hora=time(9, 0), paciente="Segundo"),
        hacer_turno(hora=time(9, 0), paciente="Tercero"),
    ]
    f = filas(mod.exportar_agenda_csv(turnos, FECHA, "C-01"))
    assert [fila[1] for fila in f[1:]] == ["Primero", "Segundo", "Tercero"]


def test_consultorio_distingue_mayusculas_y_recorta_espacios():
    turnos = [hacer_turno(consultorio="C-01")]
    assert len(filas(mod.exportar_agenda_csv(turnos, FECHA, "  C-01  "))) == 2
    assert filas(mod.exportar_agenda_csv(turnos, FECHA, "c-01")) == [CABECERA]


def test_acepta_cualquier_iterable_y_no_modifica_la_entrada():
    turnos = [
        hacer_turno(hora=time(10, 0), estado=EstadoCita.CONFIRMADA),
        hacer_turno(hora=time(8, 30), estado=EstadoCita.CANCELADA),
    ]
    antes = [(t.hora, t.cita.estado, t.dni, t.paciente) for t in turnos]
    mod.exportar_agenda_csv(turnos, FECHA, "C-01")
    assert [(t.hora, t.cita.estado, t.dni, t.paciente) for t in turnos] == antes
    assert len(filas(mod.exportar_agenda_csv(iter(turnos), FECHA, "C-01"))) == 2


# --- Escenario 2: solo citas activas ------------------------------------------

def test_solo_se_exportan_citas_reservadas_y_confirmadas():
    estados = [
        EstadoCita.CANCELADA, EstadoCita.ATENDIDA, EstadoCita.NO_ASISTIO,
        EstadoCita.CONFIRMADA, EstadoCita.RESERVADA,
    ]
    turnos = [hacer_turno(hora=time(8 + i, 0), estado=e) for i, e in enumerate(estados)]
    f = filas(mod.exportar_agenda_csv(turnos, FECHA, "C-01"))
    assert [fila[4] for fila in f[1:]] == ["CONFIRMADA", "RESERVADA"]


# --- Escenario 3 (T2): el DNI completo nunca aparece ----------------------------

def test_dni_se_enmascara_y_el_texto_no_contiene_el_dni_completo():
    texto = mod.exportar_agenda_csv([hacer_turno(dni="99900042")], FECHA, "C-01")
    assert filas(texto)[1][2] == "******42"
    assert "99900042" not in texto


@pytest.mark.parametrize("dni", ["12345678", "9990004", "999000421", "", "abcdefgh", "٩٩٩٠٠٠٤٢", "99900042\n"])
def test_enmascarar_dni_invalido_devuelve_mascara_completa(dni):
    assert mod.enmascarar_dni(dni) == "********"


def test_enmascarar_dni_de_prueba_muestra_solo_dos_ultimos_digitos():
    assert mod.enmascarar_dni("99900042") == "******42"
    assert mod.enmascarar_dni("99912399") == "******99"


def test_dni_con_formato_real_no_aparece_en_el_csv():
    texto = mod.exportar_agenda_csv([hacer_turno(dni="12345678")], FECHA, "C-01")
    assert filas(texto)[1][2] == "********"
    assert "12345678" not in texto


# --- Escenario 4 (T3): protección contra fórmulas ----------------------------

PELIGROSOS = [
    '=HYPERLINK("http://x.invalid")', "+51 999", "-1+1", "@SUMA(A1)",
    "  =A1", "\t=1+1", "\n=1+1", "＝A1", "＋1", "－1", "＠A1",
]


@pytest.mark.parametrize("nombre", PELIGROSOS)
def test_celda_segura_antepone_apostrofo_a_prefijos_de_formula(nombre):
    assert mod._celda_segura(nombre) == "'" + nombre


@pytest.mark.parametrize("nombre", ["Ana Pérez", "Luis-Miguel", "A=B", "", "Lácteos El Pedregal"])
def test_celda_segura_no_modifica_texto_normal(nombre):
    assert mod._celda_segura(nombre) == nombre


@pytest.mark.parametrize("nombre", PELIGROSOS)
def test_paciente_peligroso_sale_con_apostrofo(nombre):
    f = filas(mod.exportar_agenda_csv([hacer_turno(paciente=nombre)], FECHA, "C-01"))
    assert f[1][1] == "'" + nombre


def test_especialidad_peligrosa_tambien_se_protege():
    f = filas(mod.exportar_agenda_csv([hacer_turno(especialidad="=1+1")], FECHA, "C-01"))
    assert f[1][3] == "'=1+1"


def test_comillas_y_punto_y_coma_conservan_cinco_columnas():
    nombre = '=A;"B";C'
    texto = mod.exportar_agenda_csv([hacer_turno(paciente=nombre)], FECHA, "C-01")
    f = filas(texto)
    assert all(len(fila) == 5 for fila in f)
    assert f[1][1] == "'" + nombre


# --- Escenario 5: agenda sin turnos ------------------------------------------

def test_agenda_sin_turnos_activos_devuelve_solo_la_cabecera():
    cancelado = hacer_turno(estado=EstadoCita.CANCELADA)
    assert mod.exportar_agenda_csv([cancelado], FECHA, "C-01") == CABECERA_TEXTO
    assert mod.exportar_agenda_csv([], FECHA, "C-01") == CABECERA_TEXTO


# --- Escenario 6: consulta inválida ------------------------------------------

@pytest.mark.parametrize("fecha", ["2026-02-30", "25/11/2026", "2026-1-5", "20261125", "", "2026-11-25T08:00", "mañana"])
def test_fecha_invalida_lanza_value_error_sin_datos_del_paciente(fecha):
    with pytest.raises(ValueError, match="fecha") as error:
        mod.exportar_agenda_csv([hacer_turno()], fecha, "C-01")
    assert "99900042" not in str(error.value)
    assert "Ana Pérez" not in str(error.value)


@pytest.mark.parametrize("consultorio", ["", "   ", "\t"])
def test_consultorio_en_blanco_lanza_value_error(consultorio):
    with pytest.raises(ValueError, match="consultorio") as error:
        mod.exportar_agenda_csv([hacer_turno()], FECHA, consultorio)
    assert "99900042" not in str(error.value)