"""Exportación de agenda de reservas."""
import re


def enmascarar_dni(dni: str) -> str:
    """Enmascara únicamente DNIs sintéticos válidos."""
    if not isinstance(dni, str):
        return "********"
    if re.fullmatch(r"999[0-9]{5}", dni) is None:
        return "********"
    return f"******{dni[-2:]}"
