"""¿Podemos confiar en el modelo juez? Se compara con calificaciones humanas antes de usarlo en CI.
Métricas: acuerdo exacto, acuerdo ±1 y kappa de Cohen con ponderación cuadrática (escala ordinal 1-5).
Misma metodología del ejemplo del docente; adaptado a CitaSalud (persona_a = Sergio, persona_b = Renzo).

Uso:
    python evaluacion/evals/juez/concordancia.py
    python evaluacion/evals/juez/concordancia.py --archivo evaluacion/evals/juez/calificaciones_v2.json
"""
import argparse
import json
import pathlib
import sys

K = 5  # escala 1-5
CARPETA = pathlib.Path(__file__).parent


def kappa_cuadratica(a, b, k=K):
    """Kappa de Cohen ponderada (pesos cuadráticos). None si no está definida
    (un calificador puso siempre el mismo puntaje)."""
    n = len(a)
    obs = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[x - 1][y - 1] += 1
    pa = [sum(obs[i]) / n for i in range(k)]
    pb = [sum(obs[i][j] for i in range(k)) / n for j in range(k)]
    w = lambda i, j: (i - j) ** 2 / (k - 1) ** 2
    d_obs = sum(w(i, j) * obs[i][j] / n for i in range(k) for j in range(k))
    d_esp = sum(w(i, j) * pa[i] * pb[j] for i in range(k) for j in range(k))
    return 1 - d_obs / d_esp if d_esp else None


def comparar(datos, x, y):
    a, b = [d[x] for d in datos], [d[y] for d in datos]
    exacto = sum(i == j for i, j in zip(a, b)) / len(a)
    uno = sum(abs(i - j) <= 1 for i, j in zip(a, b)) / len(a)
    return exacto, uno, kappa_cuadratica(a, b)


def f(k):
    return "indefinida" if k is None else f"{k:.2f}"


def cargar(ruta):
    contenido = json.loads(pathlib.Path(ruta).read_text(encoding="utf-8"))
    items = contenido["items"]
    for d in items:
        for quien in ("persona_a", "persona_b", "juez"):
            if not isinstance(d.get(quien), int) or not 1 <= d[quien] <= K:
                sys.exit(f"Falta o es inválido el puntaje de {quien} en {d['id']}: {d.get(quien)!r} (debe ser entero de 1 a {K})")
    return contenido, items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archivo", default=str(CARPETA / "calificaciones.json"))
    args = ap.parse_args()
    contenido, datos = cargar(args.archivo)

    print(f"Rúbrica {contenido.get('rubrica', '?')} · {len(datos)} respuestas · escala 1-{K} · kappa con pesos cuadráticos")
    print(f"{'Par comparado':<24}{'Exacto':>8}{'±1':>8}{'Kappa ponderada':>17}")
    for x, y in [("persona_a", "persona_b"), ("juez", "persona_a"), ("juez", "persona_b")]:
        e, u, k = comparar(datos, x, y)
        print(f"{x + ' vs ' + y:<24}{e:>8.0%}{u:>8.0%}{f(k):>17}")

    print("\nDesacuerdos de 2 o más puntos:")
    hay = False
    for d in datos:
        for x, y in [("persona_a", "persona_b"), ("juez", "persona_a"), ("juez", "persona_b")]:
            if abs(d[x] - d[y]) >= 2:
                hay = True
                print(f"  {d['id']}: {x}={d[x]} {y}={d[y]}")
    if not hay:
        print("  ninguno")


if __name__ == "__main__":
    main()
