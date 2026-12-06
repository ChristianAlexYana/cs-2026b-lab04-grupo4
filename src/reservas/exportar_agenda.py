"""Exportación de agenda de reservas."""
import re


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
