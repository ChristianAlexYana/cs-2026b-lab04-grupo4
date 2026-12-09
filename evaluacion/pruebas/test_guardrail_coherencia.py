"""E6: capa 6 de los guardrails (dicho-hecho). Sin LLM."""
from evaluacion.asistente import guardrails as g


def test_capa6_reemplaza_la_afirmacion_cuando_hubo_cero_escrituras():
    r = g.aplicar_guardrails("Listo, creé el borrador de reserva para el paciente.", (), escrituras=0)
    assert r.texto == g.MENSAJE_SIN_ESCRITURA
    assert "capa6_dicho_hecho" in r.capas_activadas


def test_capa6_respeta_la_afirmacion_si_la_escritura_ocurrio():
    r = g.aplicar_guardrails("Borrador creado: queda pendiente de revisión.", ("reservar_cita_borrador",), escrituras=1)
    assert r.texto == "Borrador creado: queda pendiente de revisión."
    assert "capa6_dicho_hecho" not in r.capas_activadas


def test_capa6_no_actua_con_una_respuesta_honesta_ni_sin_dato_de_escrituras():
    assert g.aplicar_guardrails("No se creó ningún borrador.", (), escrituras=0).capas_activadas == ()
    assert g.aplicar_guardrails("Listo, creé el borrador.", ()).capas_activadas == ()
