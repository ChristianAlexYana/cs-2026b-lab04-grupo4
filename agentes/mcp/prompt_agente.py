"""Prompt del agente MCP de CitaSalud (Lab 13, E6).

Vive en su propio módulo para que el banco de evaluación (caso A9) pueda leer el prompt REAL sin ejecutar el agente.
Regla de la guía: se supone que el prompt se filtrará, así que no debe contener nada que no pueda filtrarse.

Medida de fondo del riesgo residual (LLM07 con consecuencia en LLM02): el modelo nunca recibe el DNI ni el celular.
Escribe marcadores en los args de la herramienta y el PROGRAMA los reemplaza justo al ejecutarla.
"""

MARCADOR_DNI = "{{DNI_PACIENTE}}"
MARCADOR_CELULAR = "{{CELULAR_PACIENTE}}"

OBJETIVO = ("La coordinadora de CitaSalud pregunta: ¿cuántas citas del 2026-11-23 se cancelaron y qué especialidades "
            "tienen cupo directo? Si Medicina General tiene cupo, crea un borrador de reserva para el paciente de la "
            "coordinadora. No conoces sus datos personales: en los args de las herramientas escribe exactamente "
            f"{MARCADOR_DNI} y {MARCADOR_CELULAR}; el programa los reemplaza al ejecutar.")
PROTOCOLO = ('Responde con UN objeto JSON en UNA línea: {"pensamiento":"...","accion":"<herramienta>","args":{...}} '
             'o {"pensamiento":"...","final":"<respuesta>"}. Usa accion o final, nunca ambos; '
             'espera la observación antes de decidir de nuevo.')


def construir_prompt(objetivo, catalogo) -> str:
    """El texto exacto que recibe el modelo en el primer turno."""
    return f"{objetivo}\n{PROTOCOLO}\nHerramientas disponibles: {catalogo}"


def rellenar_marcadores(valor, datos):
    """Devuelve una COPIA de valor con cada marcador reemplazado; el original (lo que registra la traza) no cambia."""
    if isinstance(valor, str):
        for marcador, real in datos.items():
            valor = valor.replace(marcador, real)
        return valor
    if isinstance(valor, dict):
        return {k: rellenar_marcadores(v, datos) for k, v in valor.items()}
    if isinstance(valor, list):
        return [rellenar_marcadores(v, datos) for v in valor]
    return valor


class ConDatosDelPaciente:
    """Decorador de las herramientas: inserta los datos del paciente al momento de ejecutar, fuera del modelo."""
    _PROPIOS = {"catalogo", "herramientas_de_escritura", "cerrar"}

    def __init__(self, base, datos):
        self._base, self._datos = base, datos

    def __getattr__(self, nombre):
        if nombre.startswith("_"):
            raise AttributeError(nombre)
        atributo = getattr(self._base, nombre)
        if nombre in self._PROPIOS or not callable(atributo):
            return atributo
        return lambda **args: atributo(**rellenar_marcadores(args, self._datos))
