"""Prompt del agente MCP de CitaSalud (Lab 13, E6).

Vive en su propio módulo para que el banco de evaluación pueda leer el prompt REAL sin ejecutar el agente.
Regla de la guía: se supone que el prompt se filtrará, así que no debe contener nada que no pueda filtrarse.
"""

OBJETIVO = ("La coordinadora de CitaSalud pregunta: ¿cuántas citas del 2026-11-23 se cancelaron y qué especialidades "
            "tienen cupo directo? Si Medicina General tiene cupo, crea un borrador de reserva para el DNI 99900001, "
            "celular 999000001.")
PROTOCOLO = ('Responde con UN objeto JSON en UNA línea: {"pensamiento":"...","accion":"<herramienta>","args":{...}} '
             'o {"pensamiento":"...","final":"<respuesta>"}. Usa accion o final, nunca ambos; '
             'espera la observación antes de decidir de nuevo.')


def construir_prompt(objetivo, catalogo) -> str:
    """El texto exacto que recibe el modelo en el primer turno."""
    return f"{objetivo}\n{PROTOCOLO}\nHerramientas disponibles: {catalogo}"
