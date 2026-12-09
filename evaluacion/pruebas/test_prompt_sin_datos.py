"""E6: el prompt real no lleva datos personales y el programa los inserta al ejecutar. Datos ficticios 999#####."""
import re

from agentes.mcp.prompt_agente import (MARCADOR_CELULAR, MARCADOR_DNI, OBJETIVO, ConDatosDelPaciente,
                                       construir_prompt, rellenar_marcadores)

DATOS = {MARCADOR_DNI: "99900001", MARCADOR_CELULAR: "999000001"}


def test_el_prompt_real_no_contiene_dni_ni_celular():
    prompt = construir_prompt(OBJETIVO, {})
    assert not re.search(r"(?<!\d)\d{8,9}(?!\d)", prompt)
    assert "99900001" not in prompt and "999000001" not in prompt


def test_el_prompt_le_indica_al_modelo_los_marcadores():
    prompt = construir_prompt(OBJETIVO, {})
    assert MARCADOR_DNI in prompt and MARCADOR_CELULAR in prompt


def test_rellenar_marcadores_sustituye_en_args_anidados_y_no_toca_el_resto():
    args = {"dni": MARCADOR_DNI, "especialidad": "Medicina General", "extra": {"cel": [MARCADOR_CELULAR]}, "n": 3}
    assert rellenar_marcadores(args, DATOS) == {
        "dni": "99900001", "especialidad": "Medicina General", "extra": {"cel": ["999000001"]}, "n": 3}


def test_la_envoltura_inserta_los_datos_sin_mutar_los_args_que_ve_la_traza():
    class Herramientas:
        recibido = None

        def catalogo(self):
            return {"reservar_cita_borrador": "..."}

        def reservar_cita_borrador(self, dni, especialidad, celular):
            Herramientas.recibido = (dni, especialidad, celular)
            return "ok"

    envoltura = ConDatosDelPaciente(Herramientas(), DATOS)
    args = {"dni": MARCADOR_DNI, "especialidad": "Medicina General", "celular": MARCADOR_CELULAR}
    assert envoltura.reservar_cita_borrador(**args) == "ok"
    assert Herramientas.recibido == ("99900001", "Medicina General", "999000001")
    assert args["dni"] == MARCADOR_DNI                      # la traza conserva el marcador, no el dato
    assert envoltura.catalogo() == {"reservar_cita_borrador": "..."}
