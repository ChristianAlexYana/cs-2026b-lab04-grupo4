"""Ejecuta las siete compuertas de calidad de un módulo del proyecto."""

import argparse
import ast
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

RAIZ = Path(__file__).resolve().parents[1]
TRAZAS = RAIZ / "trazas"
UMBRAL_COBERTURA = 85
PRUEBAS_PREDETERMINADAS = "tests/test_agenda.py"
SECRETOS = re.compile(
    r"""sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|(?i:api[_-]?key|password)\s*=\s*['"][^'"]+"""
)


def correr(herramienta, *args, env=None):
    # Los módulos se fijan en las compuertas y la ruta de pytest se valida en main.
    return subprocess.run(  # noqa: S603
        [sys.executable, "-m", herramienta, *args],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def dependencias(archivo):
    lista = RAIZ / "calidad/dependencias_aprobadas.txt"
    aprobadas = {
        entrada for linea in lista.read_text(encoding="utf-8").splitlines()
        if (entrada := linea.partition("#")[0].strip())
    }
    usadas = set()
    for nodo in ast.walk(ast.parse(archivo.read_text(encoding="utf-8"))):
        if isinstance(nodo, ast.Import):
            usadas.update(alias.name.split(".")[0] for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom):
            usadas.add("src" if nodo.level else nodo.module.split(".")[0])
    faltantes = sorted(usadas - aprobadas)
    if faltantes:
        return False, f"no aprobadas: {', '.join(faltantes)}", len(faltantes)
    return True, f"Importaciones aprobadas: {len(usadas)}", 0


def pruebas_y_cobertura(modulo, archivo, pruebas):
    if not pruebas.is_file():
        detalle = f"no existe {pruebas.relative_to(RAIZ)}"
        return (False, detalle, 0), (False, "sin medición porque faltan las pruebas", None)

    with TemporaryDirectory(prefix=".cov-", dir=TRAZAS) as temporal:
        reporte = Path(temporal) / ".cov.json"
        r = correr(
            "pytest", "-q", "--no-header", "-p", "no:cacheprovider", str(pruebas),
            f"--cov={modulo}", f"--cov-report=json:{reporte}",
            env={**os.environ, "MODULO": modulo, "COVERAGE_FILE": str(Path(temporal) / ".coverage")},
        )
        porcentaje = None
        if reporte.is_file():
            datos = json.loads(reporte.read_text(encoding="utf-8"))["files"]
            ruta_archivo = archivo.relative_to(RAIZ).as_posix()
            ruta_normalizada = {ruta.replace("\\", "/"): datos_ruta for ruta, datos_ruta in datos.items()}
            archivo_medido = ruta_normalizada.get(ruta_archivo)
            if archivo_medido:
                porcentaje = archivo_medido["summary"]["percent_covered"]
    lineas = (r.stdout or r.stderr).strip().splitlines()
    resumen = lineas[-1] if lineas else f"pytest terminó con código {r.returncode}"
    if porcentaje is None:
        return (r.returncode == 0, resumen, r.returncode), (False, "sin medición", None)
    detalle = f"{porcentaje:.1f} % (mínimo {UMBRAL_COBERTURA} %)"
    return (r.returncode == 0, resumen, r.returncode), (porcentaje >= UMBRAL_COBERTURA, detalle, porcentaje)


def reporte_json(herramienta, argumentos, codigos):
    r = correr(herramienta, *argumentos)
    if r.returncode not in codigos or not r.stdout.strip():
        return None, f"{herramienta} no pudo verificar el módulo (código {r.returncode})"
    try:
        return json.loads(r.stdout), ""
    except json.JSONDecodeError:
        return None, f"{herramienta} devolvió un reporte JSON inválido"


def ruff(archivo):
    datos, error = reporte_json("ruff", ["check", "--output-format=json", str(archivo)], {0, 1})
    if datos is None:
        return False, error, None
    detalle = ", ".join(sorted({fila["code"] for fila in datos if fila["code"]})) or "sin hallazgos"
    return not datos, f"{len(datos)} hallazgo(s): {detalle}", len(datos)


def bandit(archivo):
    datos, error = reporte_json("bandit", ["-q", "-f", "json", str(archivo)], {0, 1})
    if datos is None or datos.get("errors"):
        return False, error or "Bandit no pudo analizar el archivo", None
    hallazgos = datos["results"]
    detalle = ", ".join(sorted({fila["test_id"] for fila in hallazgos})) or "sin hallazgos"
    return not hallazgos, detalle, len(hallazgos)


def radon(archivo):
    datos, error = reporte_json("radon", ["cc", "-j", str(archivo)], {0})
    if datos is None or any(isinstance(bloques, dict) for bloques in datos.values()):
        return False, error or "Radon no pudo analizar el archivo", None
    bloques = [bloque for lista in datos.values() for bloque in lista]
    bloques.extend(metodo for bloque in bloques.copy() for metodo in bloque.get("methods", []))
    peor = max(map(lambda bloque: bloque["rank"], bloques), default="A")
    maxima = max(map(lambda bloque: bloque["complexity"], bloques), default=0)
    return peor <= "B", f"máximo {peor} (CC={maxima})", maxima


def secretos(archivo):
    coincidencias = SECRETOS.findall(archivo.read_text(encoding="utf-8"))
    return not coincidencias, f"{len(coincidencias)} posible(s) secreto(s)", len(coincidencias)


CODIGO_DNI_REAL = re.compile(r"(?<![0-9])(?!999)[0-9]{8}(?![0-9])")


def dni_reales(archivo):
    """Falla si el módulo trae un literal de 8 dígitos que no sea un DNI sintético (999#####)."""
    lineas = []
    for nodo in ast.walk(ast.parse(archivo.read_text(encoding="utf-8"))):
        if not isinstance(nodo, ast.Constant) or isinstance(nodo.value, bool):
            continue
        if isinstance(nodo.value, (str, int)) and CODIGO_DNI_REAL.search(str(nodo.value)):
            lineas.append(nodo.lineno)
    if lineas:
        donde = ", ".join(f"línea {n}" for n in sorted(set(lineas)))
        return False, f"{len(lineas)} literal(es) con formato de DNI real ({donde})", len(lineas)
    return True, "0 literal(es) con formato de DNI real", 0


def verificar(modulo, archivo, pruebas):
    TRAZAS.mkdir(exist_ok=True)
    ejecucion, cobertura = pruebas_y_cobertura(modulo, archivo, pruebas)
    resultados = {
        "Dependencias aprobadas": dependencias(archivo),
        "Pruebas (HU-12)": ejecucion,
        "Cobertura": cobertura,
        "Ruff (estilo y errores)": ruff(archivo),
        "Bandit (seguridad)": bandit(archivo),
        "Radon (complejidad)": radon(archivo),
        "Secretos en el código": secretos(archivo),
        "DNI con formato real": dni_reales(archivo),
    }
    print(f"Compuertas de calidad · {modulo}")
    for nombre, (ok, detalle, _) in resultados.items():
        estado = "PASA" if ok else "FALLA"
        print(f"  [{estado}] {nombre}: {detalle}")
    aprobadas = sum(ok for ok, _, _ in resultados.values())
    print(f"  Resultado: {aprobadas}/{len(resultados)} compuertas aprobadas")
    salida = TRAZAS / f"calidad_{modulo.rsplit('.', 1)[-1]}.json"
    reporte = {
        nombre: {"ok": ok, "detalle": detalle, "valor": valor}
        for nombre, (ok, detalle, valor) in resultados.items()
    }
    salida.write_text(json.dumps(reporte, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return aprobadas == len(resultados)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modulo")
    parser.add_argument("pruebas", nargs="?", default=PRUEBAS_PREDETERMINADAS)
    args = parser.parse_args()
    sys.path.insert(0, str(RAIZ))
    try:
        spec = importlib.util.find_spec(args.modulo)
    except (ImportError, ValueError):
        spec = None
    if not spec or not spec.origin:
        parser.exit(1, f"No existe el módulo {args.modulo}\n")
    archivo = Path(spec.origin).resolve()
    if not archivo.is_relative_to(RAIZ) or not archivo.is_file() or archivo.suffix != ".py":
        parser.error("El módulo debe corresponder a un archivo Python del proyecto.")
    pruebas = (RAIZ / args.pruebas).resolve()
    if not pruebas.is_relative_to(RAIZ) or pruebas.suffix != ".py":
        parser.error("El archivo de pruebas debe ser un archivo Python del proyecto.")
    return 0 if verificar(args.modulo, archivo, pruebas) else 1


if __name__ == "__main__":
    sys.exit(main())
