"""Pruebas de la compuerta «DNI con formato real» de calidad/verificar.py."""
import importlib.util
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verificar_calidad", RAIZ / "calidad" / "verificar.py")
verificar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verificar)


def revisar(tmp_path, codigo):
    archivo = tmp_path / "modulo.py"
    archivo.write_text(codigo, encoding="utf-8")
    return verificar.dni_reales(archivo)


def test_detecta_un_dni_con_formato_real_en_una_cadena(tmp_path):
    ok, detalle, cantidad = revisar(tmp_path, 'paciente = "70123456"\n')
    assert not ok and cantidad == 1 and "línea 1" in detalle


def test_detecta_un_dni_con_formato_real_escrito_como_entero(tmp_path):
    ok, _, cantidad = revisar(tmp_path, "dni = 45678912\n")
    assert not ok and cantidad == 1


def test_acepta_el_rango_sintetico_999(tmp_path):
    ok, _, cantidad = revisar(tmp_path, 'a = "99900001"\nb = 99912345\n')
    assert ok and cantidad == 0


def test_no_confunde_numeros_de_otra_longitud(tmp_path):
    ok, _, _ = revisar(tmp_path, 'celular = "987654321"\ncodigo = "1234567"\n')
    assert ok


def test_no_marca_el_patron_de_la_mascara_ni_la_hora(tmp_path):
    ok, _, _ = revisar(tmp_path, 'patron = r"999[0-9]{5}"\nformato = "%H:%M"\n')
    assert ok
