"""Mide ejercicios 1--3 o la comparación de ocho métodos (--ejercicio4)."""

import argparse
import csv
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import platform
from random import Random
import sys
from time import perf_counter_ns

from mochila import (aproximacion_escalado, cotas, dinamica_capacidad, greedy,
                     parsear_epsilon, randomizado, sahni)
from exactos_tp1 import backtracking, fuerza_bruta, programacion_entera, solver_cbc

RAIZ = Path(__file__).resolve().parent


def generar(n, familia, semilla):
    rng = Random(semilla)
    elementos = []
    for _ in range(n):
        peso = rng.randint(1, 100)
        if familia == "independiente":
            beneficio = rng.randint(1, 200)
        elif familia == "correlacionada":
            beneficio = peso + 20
        elif familia == "subconjunto":
            beneficio = peso
        else:
            raise ValueError(f"Familia desconocida: {familia}")
        elementos.append((peso, beneficio))
    capacidad = sum(w for w, _ in elementos) // 2
    return elementos, capacidad


def guardar_instancia(ruta, elementos, capacidad):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(str(capacidad) + "\n" + "".join(f"{w},{p}\n" for w, p in elementos),
                    encoding="utf-8")


def modelo(algoritmo, n, capacidad, parametro):
    """Modelos asintóticos para ajuste c*f(n), no predicciones exactas."""
    logn = math.log2(max(n, 2))
    if algoritmo == "pd":
        return n * (capacidad + 1)
    if algoritmo == "greedy":
        return n * logn
    if algoritmo == "sahni":
        k = int(parametro)
        return n * logn + n * sum(math.comb(n, j) for j in range(min(k, n) + 1))
    if algoritmo == "escalado":
        return n**3 / float(Fraction(parametro))
    if algoritmo in ("fb", "bt"):
        return 2**n
    if algoritmo == "entera":
        return ""  # CBC: no se inventa un modelo temporal asintótico del solver.
    return n * logn + int(parametro) * n


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ejercicio4", action="store_true",
                        help="Ocho algoritmos; k=2, epsilon=1/5 y R=100 fijos.")
    parser.add_argument("--tamanos", nargs="+", type=int)
    parser.add_argument("--max-exponenciales", type=int, default=20)
    parser.add_argument("--instancias", type=int, default=2, help="Por familia y tamaño")
    parser.add_argument("--mediciones", type=int, default=3)
    parser.add_argument("--semillas-random", type=int, default=5)
    parser.add_argument("--ks", nargs="+", type=int, default=[1, 2])
    parser.add_argument("--epsilons", nargs="+", default=["1/2", "1/5", "1/10"])
    parser.add_argument("--reinicios", nargs="+", type=int, default=[10, 100])
    parser.add_argument("--salida", type=Path)
    parser.add_argument("--datos", type=Path)
    args = parser.parse_args()
    args.tamanos = args.tamanos or ([8, 12, 16, 20, 24, 36, 48, 72] if args.ejercicio4
                                    else [12, 24, 36, 48, 72])
    args.salida = args.salida or RAIZ / "resultados" / ("ejercicio4" if args.ejercicio4 else "")
    args.datos = args.datos or RAIZ / "datos" / ("ejercicio4" if args.ejercicio4 else "generados")
    if args.ejercicio4:
        args.ks, args.epsilons, args.reinicios = [2], ["1/5"], [100]
        try:
            solver = solver_cbc()
        except RuntimeError as error:
            parser.error(str(error))
    if any(v <= 0 for v in args.tamanos + [args.instancias, args.mediciones, args.semillas_random]):
        parser.error("Los tamaños y cantidades deben ser positivos.")
    if any(v < 0 for v in args.ks + args.reinicios + [args.max_exponenciales]):
        parser.error("k y reinicios deben ser no negativos.")
    try:
        for epsilon in args.epsilons:
            parsear_epsilon(epsilon)
    except ValueError as error:
        parser.error(str(error))
    args.salida.mkdir(parents=True, exist_ok=True)
    campos = ["instancia", "familia", "semilla_datos", "n", "capacidad",
              "algoritmo", "parametro", "semilla_algoritmo", "medicion", "tiempo_ms",
              "beneficio", "peso", "indices", "optimo", "ratio", "cota_lineal",
              "cota_martello_toth", "modelo"]
    metadata = {
        "inicio_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version, "plataforma": platform.platform(),
        "procesador": platform.processor(),
        "cpu": next((l.split(":", 1)[1].strip()
                     for l in Path("/proc/cpuinfo").read_text().splitlines()
                     if l.startswith("model name")), "") if Path("/proc/cpuinfo").exists() else "",
        "parametros": {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()},
        "protocolo": "Una llamada de calentamiento por configuración/semilla; "
                     "perf_counter_ns; mediciones completas, incluyendo reconstrucción "
                     "y preprocesamiento, sin E/S ni cotas; ejecución secuencial.",
        "datasets_sha256": {},
        "omisiones": [],
    }
    if args.ejercicio4:
        import pulp
        import subprocess
        metadata["pulp"] = pulp.__version__
        metadata["solver"] = {"nombre": "CBC", "threads": 1, "ruta": str(solver.path),
                              "version": subprocess.run([solver.path, "-stop"], text=True,
                                                        capture_output=True, check=True).stdout}
    filas = []
    for n in args.tamanos:
        for numero_familia, familia in enumerate(("independiente", "correlacionada", "subconjunto")):
            for replica in range(args.instancias):
                semilla = 2026 + 100000 * numero_familia + 100 * n + replica
                elementos, capacidad = generar(n, familia, semilla)
                nombre = f"{familia}_n{n}_s{semilla}.txt"
                ruta = args.datos / nombre
                guardar_instancia(ruta, elementos, capacidad)
                metadata["datasets_sha256"][nombre] = hashlib.sha256(ruta.read_bytes()).hexdigest()
                optimo = dinamica_capacidad(elementos, capacidad).beneficio
                lineal, mt = cotas(elementos, capacidad)
                configuraciones = [
                    ("pd", "", "", lambda: dinamica_capacidad(elementos, capacidad)),
                    ("greedy", "", "", lambda: greedy(elementos, capacidad)),
                ]
                if args.ejercicio4:
                    configuraciones.append(("entera", "", "",
                                            lambda: programacion_entera(elementos, capacidad)))
                    if n <= args.max_exponenciales:
                        configuraciones += [
                            ("fb", "", "", lambda: fuerza_bruta(elementos, capacidad)),
                            ("bt", "", "", lambda: backtracking(elementos, capacidad)),
                        ]
                    else:
                        metadata["omisiones"].append({
                            "instancia": nombre, "algoritmos": ["fb", "bt"],
                            "motivo": f"n>{args.max_exponenciales}; límite preventivo, no timeout medido",
                        })
                configuraciones += [
                    ("sahni", str(k), "", lambda k=k: sahni(elementos, capacidad, k))
                    for k in args.ks
                ]
                configuraciones += [
                    ("escalado", epsilon, "",
                     lambda epsilon=epsilon: aproximacion_escalado(elementos, capacidad, epsilon))
                    for epsilon in args.epsilons
                ]
                configuraciones += [
                    ("randomizado", str(r), str(s),
                     lambda r=r, s=s: randomizado(elementos, capacidad, r, s))
                    for r in args.reinicios for s in range(args.semillas_random)
                ]
                # Orden reproducible, alternado entre datasets para reducir sesgo térmico.
                Random(semilla).shuffle(configuraciones)
                for algoritmo, parametro, semilla_algoritmo, ejecutar in configuraciones:
                    ejecutar()
                    for medicion in range(args.mediciones):
                        inicio = perf_counter_ns()
                        solucion = ejecutar()
                        tiempo = (perf_counter_ns() - inicio) / 1e6
                        assert solucion.peso <= capacidad
                        assert solucion.beneficio <= optimo <= mt <= lineal
                        if algoritmo in ("pd", "fb", "bt", "entera"):
                            assert solucion.beneficio == optimo
                        if algoritmo == "escalado":
                            assert (1 + Fraction(parametro)) * solucion.beneficio >= optimo
                        if algoritmo == "sahni":
                            assert (int(parametro) + 1) * solucion.beneficio >= int(parametro) * optimo
                        filas.append(dict(zip(campos, [
                            nombre, familia, semilla, n, capacidad, algoritmo, parametro,
                            semilla_algoritmo, medicion, tiempo, solucion.beneficio,
                            solucion.peso, json.dumps(solucion.indices), optimo,
                            solucion.beneficio / optimo if optimo else 1.0,
                            str(lineal), mt, modelo(algoritmo, n, capacidad, parametro),
                        ])))
                print(f"{nombre}: OPT={optimo}, LP={float(lineal):.3f}, MT={mt}", flush=True)
    with (args.salida / "mediciones.csv").open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(filas)
    metadata["fin_utc"] = datetime.now(timezone.utc).isoformat()
    metadata["cantidad_mediciones"] = len(filas)
    (args.salida / "entorno.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2),
                                            encoding="utf-8")
    print(f"{len(filas)} mediciones guardadas en {args.salida}")


if __name__ == "__main__":
    main()
