"""CLI de mochila. Sólo el algoritmo entero requiere PuLP/CBC."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from time import perf_counter_ns

from mochila import (aproximacion_escalado, cotas, dinamica_capacidad, greedy,
                     randomizado, sahni, validar)
from exactos_tp1 import backtracking, fuerza_bruta, programacion_entera


def leer_instancia(ruta):
    lineas = Path(ruta).read_text(encoding="utf-8").splitlines()
    lineas = [linea.strip() for linea in lineas if linea.strip()]
    if not lineas:
        raise ValueError("Archivo de instancia vacío.")
    capacidad = int(lineas[0])
    elementos = []
    for numero, linea in enumerate(lineas[1:], 2):
        partes = linea.split(",")
        if len(partes) != 2:
            raise ValueError(f"Línea {numero}: se esperaba peso,beneficio.")
        elementos.append(tuple(map(int, partes)))
    validar(elementos, capacidad)
    return elementos, capacidad


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instancia", type=Path)
    parser.add_argument("--algoritmo", choices=["sahni", "escalado", "randomizado",
                                              "greedy", "pd", "fb", "bt", "entera",
                                              "todos", "ocho"], default="todos")
    parser.add_argument("--k", type=int, default=2)
    parser.add_argument("--epsilon", default="1/5")
    parser.add_argument("--repeticiones", type=int, default=100)
    parser.add_argument("--semilla", type=int, default=0)
    parser.add_argument("--max-exponenciales", type=int, default=20,
                        help="Rechaza fb/bt en tamaños mayores; modificar explícitamente para habilitarlos.")
    args = parser.parse_args()
    try:
        elementos, capacidad = leer_instancia(args.instancia)
        algoritmos = {
            "sahni": lambda: sahni(elementos, capacidad, args.k),
            "escalado": lambda: aproximacion_escalado(elementos, capacidad, args.epsilon),
            "randomizado": lambda: randomizado(elementos, capacidad, args.repeticiones, args.semilla),
            "greedy": lambda: greedy(elementos, capacidad),
            "pd": lambda: dinamica_capacidad(elementos, capacidad),
            "fb": lambda: fuerza_bruta(elementos, capacidad),
            "bt": lambda: backtracking(elementos, capacidad),
            "entera": lambda: programacion_entera(elementos, capacidad),
        }
        lineal, mt = cotas(elementos, capacidad)
        resultado = {"instancia": str(args.instancia), "n": len(elementos),
                     "capacidad": capacidad,
                     "parametros": {"k": args.k, "epsilon": args.epsilon,
                                    "repeticiones": args.repeticiones, "semilla": args.semilla},
                     "cota_lineal": str(lineal), "cota_martello_toth": mt,
                     "soluciones": {}}
        nombres = (list(algoritmos)[:5] if args.algoritmo == "todos" else
                   list(algoritmos) if args.algoritmo == "ocho" else [args.algoritmo])
        if len(elementos) > args.max_exponenciales and any(n in ("fb", "bt") for n in nombres):
            raise ValueError("Fuerza bruta/BT exceden --max-exponenciales; elegir otro algoritmo "
                             "o aumentar el límite explícitamente.")
        for nombre in nombres:
            inicio = perf_counter_ns()
            solucion = algoritmos[nombre]()
            tiempo = (perf_counter_ns() - inicio) / 1e6
            resultado["soluciones"][nombre] = {**asdict(solucion), "tiempo_ms": tiempo}
    except (ValueError, OSError, RuntimeError, ImportError) as error:
        parser.error(str(error))
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
