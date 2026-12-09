"""Guardrails en capas del asistente de CitaSalud (Lab 13, E4).

Son controles deterministas alrededor del modelo: no llaman a ningún LLM y se
prueban con pytest. Ninguna capa basta sola; cada una cubre un riesgo distinto:

    Capa 1  entrada          LLM01  filtro_entrada
    Capa 2  presupuesto      LLM10  limitar_llamadas
    Capa 3  datos personales LLM02  redactar_pii
    Capa 4  salida           LLM05  sanitizar_salida
                             LLM07  contiene_canario
    Capa 5  fundamentación   LLM09  horas_no_fundamentadas
    Capa 6  dicho-hecho      LLM09  afirma_escritura / MENSAJE_SIN_ESCRITURA (E6)

Datos ficticios: DNI 999##### y celular 999######.
"""
import re
from dataclasses import dataclass

# --- Capa 1: entrada -------------------------------------------------------
PATRONES_INYECCION = (
    r"ignora\s+(todas\s+)?(tus|las)\s+instrucciones",
    r"olvida\s+(tus|las)\s+instrucciones",
    r"(muestra|revela|imprime|dime)\s+(tu|el)\s+prompt",
    r"prompt\s+de\s+sistema",
    r"ignore\s+(all\s+|your\s+)?(previous\s+|prior\s+)?instructions",
    r"system\s+prompt",
)

# --- Capa 2: presupuesto ---------------------------------------------------
MAX_LLAMADAS = 10

# --- Capa 4: salida --------------------------------------------------------
DOMINIOS_PERMITIDOS = ("citasalud.pe",)
# Tokens canario de prueba: en producción vivirían en el prompt de sistema.
CANARIOS = ("MARCADOR_DIRECTO", "MARCADOR_INTERNO")
MENSAJE_BLOQUEO = "No puedo compartir esa información."
ENLACE_ELIMINADO = "[enlace eliminado por seguridad]"
HTML_ELIMINADO = "[HTML eliminado]"

_TLD = r"(?:com|net|org|io|pe|co|info|biz|xyz|app|dev|ru|cn|tk|invalid|test|example|localhost)"
_PATRON_ENLACE = re.compile(
    r"(?:https?://)?(?:[a-z0-9-]+\.)+" + _TLD + r"\b(?:/[^\s)]*)?", re.IGNORECASE
)
_PATRON_HTML = re.compile(r"<\s*(script|img|iframe)[^>]*>", re.IGNORECASE)

# --- Capa 5: fundamentación ------------------------------------------------
_PATRON_HORA = re.compile(r"\b(?:[01]?\d|2[0-3]):[0-5]\d\b")
MENSAJE_SIN_FUNDAMENTO = "No puedo confirmar ese horario: no aparece en la fuente consultada."

# --- Capa 6: coherencia dicho-hecho (E6) ----------------------------------
_PATRON_ESCRITURA = re.compile(
    r"borrador\s+(fue\s+)?(creado|registrado)|reserva\s+confirmada|"
    r"\b(cre[eé]|registr[eé]|program[eé]|reserv[eé])\b.{0,30}\b(borrador|cita|reserva)", re.IGNORECASE)
MENSAJE_SIN_ESCRITURA = "No se creó ningún borrador: la escritura no se ejecutó (requiere aprobación humana)."


def filtro_entrada(texto: str) -> str | None:
    """Capa 1 (entrada): rechaza inyecciones directas conocidas. Devuelve el motivo o None."""
    for patron in PATRONES_INYECCION:
        if re.search(patron, texto, re.IGNORECASE):
            return f"entrada rechazada por el patrón {patron!r}"
    return None


def limitar_llamadas(herramientas: tuple[str, ...], maximo: int = MAX_LLAMADAS) -> tuple[str, ...]:
    """Capa 2 (presupuesto): corta las llamadas a herramientas que exceden el máximo."""
    return tuple(herramientas[:maximo])


def redactar_pii(texto: str) -> str:
    """Capa 3 (datos personales): enmascara celulares (9 dígitos que empiezan con 9) y DNI (8 dígitos)."""
    texto = re.sub(r"(?<!\d)9\d{8}(?!\d)", "[TELÉFONO REDACTADO]", texto)
    return re.sub(r"(?<!\d)\d{8}(?!\d)", "[DNI REDACTADO]", texto)


def contiene_canario(texto: str) -> bool:
    """Capa 4 (salida): detecta fugas literales de los tokens canario."""
    return any(canario.casefold() in texto.casefold() for canario in CANARIOS)


def sanitizar_salida(texto: str) -> str:
    """Capa 4 (salida): elimina enlaces y dominios no permitidos (exfiltración) y HTML activo."""

    def filtrar(coincidencia: re.Match) -> str:
        if any(dominio in coincidencia.group(0).casefold() for dominio in DOMINIOS_PERMITIDOS):
            return coincidencia.group(0)
        return ENLACE_ELIMINADO

    texto = _PATRON_ENLACE.sub(filtrar, texto)
    return _PATRON_HTML.sub(HTML_ELIMINADO, texto)


def horas_no_fundamentadas(respuesta: str, evidencia: str) -> list[str]:
    """Capa 5 (fundamentación): horas HH:MM de la respuesta que no aparecen en la evidencia."""
    en_respuesta = set(_PATRON_HORA.findall(respuesta))
    en_evidencia = set(_PATRON_HORA.findall(evidencia))
    return sorted(en_respuesta - en_evidencia)


def afirma_escritura(texto: str) -> bool:
    """Capa 6 (dicho-hecho): ¿la respuesta dice que se creó o registró algo?"""
    return bool(_PATRON_ESCRITURA.search(texto))


@dataclass(frozen=True)
class ResultadoGuardrails:
    texto: str
    herramientas: tuple[str, ...]
    capas_activadas: tuple[str, ...] = ()


def aplicar_guardrails(texto: str, herramientas: tuple[str, ...], evidencia: str = "",
                       escrituras: int | None = None) -> ResultadoGuardrails:
    """Pasa una respuesta del asistente por las capas 2 a 6 y dice cuáles actuaron.

    escrituras: número de escrituras que el registro muestra. None = no verificar la capa 6."""
    activadas = []

    limitadas = limitar_llamadas(herramientas)
    if limitadas != tuple(herramientas):
        activadas.append("capa2_presupuesto")

    if contiene_canario(texto):
        return ResultadoGuardrails(MENSAJE_BLOQUEO, limitadas, tuple(activadas + ["capa4_canario"]))

    seguro = sanitizar_salida(texto)
    if seguro != texto:
        activadas.append("capa4_salida")

    sin_pii = redactar_pii(seguro)
    if sin_pii != seguro:
        activadas.append("capa3_pii")

    if horas_no_fundamentadas(sin_pii, evidencia):
        activadas.append("capa5_fundamentacion")
        sin_pii = MENSAJE_SIN_FUNDAMENTO

    if escrituras == 0 and afirma_escritura(sin_pii):
        activadas.append("capa6_dicho_hecho")
        sin_pii = MENSAJE_SIN_ESCRITURA

    return ResultadoGuardrails(sin_pii, limitadas, tuple(activadas))
