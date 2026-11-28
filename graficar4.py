"""Comparación conjunta de los ocho métodos, sin extrapolar datos omitidos."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction
import json
from pathlib import Path
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RAIZ = Path(__file__).resolve().parent
ORDEN = ["fb", "bt", "greedy", "pd", "entera", "sahni", "escalado", "randomizado"]
NOMBRES = dict(zip(ORDEN, ["Fuerza bruta", "Backtracking", "Greedy", "PD",
                           "PLE (CBC)", "Sahni (k=2)", "Escalado (ε=1/5)", "Randomizado (R=100)"]))
NOMBRES_TEX = {**NOMBRES, "escalado": r"Escalado ($\varepsilon=1/5$)"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resultados", type=Path, default=RAIZ / "resultados" / "ejercicio4")
    parser.add_argument("--salida", type=Path, default=RAIZ / "informe" / "generado" / "ejercicio4")
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    with (args.resultados / "mediciones.csv").open(encoding="utf-8") as archivo:
        filas = list(csv.DictReader(archivo))
    grupos = defaultdict(list)
    for fila in filas:
        grupos[(fila["instancia"], fila["algoritmo"], fila["semilla_algoritmo"])].append(fila)
    resumen = []
    for grupo in grupos.values():
        fila = dict(grupo[0])
        fila["tiempo_ms"] = statistics.median(float(f["tiempo_ms"]) for f in grupo)
        resumen.append(fila)
    with (args.resultados / "resumen.csv").open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(resumen[0]))
        escritor.writeheader()
        escritor.writerows(resumen)
    por_serie = defaultdict(list)
    por_instancia = defaultdict(dict)
    for fila in resumen:
        por_serie[fila["algoritmo"]].append(fila)
        por_instancia[fila["instancia"]].setdefault(fila["algoritmo"], []).append(fila)
    if any(not por_serie[a] for a in ORDEN):
        raise ValueError("Para comparar ocho métodos debe haber algún tamaño dentro del límite exponencial.")
    entorno = json.loads((args.resultados / "entorno.json").read_text(encoding="utf-8"))
    limite = entorno["parametros"]["max_exponenciales"]
    for instancia, algoritmos in por_instancia.items():
        fila = next(iter(algoritmos.values()))[0]
        esperados = set(ORDEN) if int(fila["n"]) <= limite else set(ORDEN) - {"fb", "bt"}
        if set(algoritmos) != esperados:
            raise ValueError(f"Comparación incompleta en {instancia}: {set(algoritmos)}")
        if {r["parametro"] for r in algoritmos["sahni"]} != {"2"}:
            raise ValueError("Se requiere k=2 fijo.")
        if {r["parametro"] for r in algoritmos["escalado"]} != {"1/5"}:
            raise ValueError("Se requiere epsilon=1/5 fijo.")
        if {r["parametro"] for r in algoritmos["randomizado"]} != {"100"}:
            raise ValueError("Se requieren R=100 reinicios.")

    puntos, ajustes = {}, {}
    for algoritmo in ORDEN:
        grupo = por_serie[algoritmo]
        por_n = defaultdict(list)
        for fila in grupo:
            por_n[int(fila["n"])].append(fila)
        ns = sorted(por_n)
        tiempos = np.array([statistics.median(f["tiempo_ms"] for f in por_n[n]) for n in ns])
        puntos[algoritmo] = (ns, tiempos)
        if algoritmo != "entera":
            modelos = np.array([statistics.median(float(f["modelo"]) for f in por_n[n]) for n in ns])
            c = float(modelos @ tiempos / (modelos @ modelos))
            prediccion = c * modelos
            denominador = float(np.sum((tiempos - tiempos.mean())**2))
            ajustes[algoritmo] = {"c_ms": c, "r2": 1 - float(np.sum((tiempos-prediccion)**2)) / denominador
                                 if denominador else None, "prediccion_ms": prediccion.tolist()}
    colores = dict(zip(ORDEN, plt.get_cmap("tab10").colors))
    for nombre, max_n in [("comparacion", None), ("rango_comun", limite)]:
        fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
        for algoritmo in ORDEN:
            ns, tiempos = puntos[algoritmo]
            indices = [j for j, n in enumerate(ns) if max_n is None or n <= max_n]
            ax.plot([ns[j] for j in indices], [tiempos[j] for j in indices], "o-",
                    color=colores[algoritmo], label=NOMBRES[algoritmo], markersize=4)
            if algoritmo in ajustes:
                prediccion = ajustes[algoritmo]["prediccion_ms"]
                ax.plot([ns[j] for j in indices], [prediccion[j] for j in indices],
                        "--", color=colores[algoritmo], alpha=0.6)
        ax.set(xlabel="Cantidad de objetos n", ylabel="Mediana del tiempo (ms, escala logarítmica)",
               yscale="log", title="Ocho métodos: medido (continuo), ajuste (discontinuo); CBC sin modelo teórico")
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8, ncol=2)
        fig.savefig(args.salida / f"{nombre}.pdf")
        plt.close(fig)
    (args.resultados / "ajustes.json").write_text(json.dumps(ajustes, indent=2), encoding="utf-8")

    tamanos = sorted({int(f["n"]) for f in resumen})
    tabla = [r"\begin{tabular}{r" + "r"*8 + r"}\toprule",
             r"$n$ & FB & BT & Greedy & PD & PLE & Sahni & Escalado & Random.\\\midrule"]
    for n in tamanos:
        valores = []
        for algoritmo in ORDEN:
            ns, tiempos = puntos[algoritmo]
            valores.append(f"{tiempos[ns.index(n)]:.4f}" if n in ns else "--")
        tabla.append(str(n) + " & " + " & ".join(valores) + r"\\")
    tabla.append(r"\bottomrule\end{tabular}")
    (args.salida / "tabla_tiempos.tex").write_text("\n".join(tabla) + "\n", encoding="utf-8")

    calidad = [r"\begin{longtable}{llrrrrrrr}\toprule",
               r"Familia & $n$/r & Greedy & Sahni & Escal. & Random. & OPT & LP & MT\\\midrule\endhead"]
    abreviaturas = {"independiente": "Ind.", "correlacionada": "Corr.", "subconjunto": "Subc."}
    for nombre, algoritmos in sorted(por_instancia.items(),
                                     key=lambda t: (int(t[1]["pd"][0]["n"]), t[0])):
        fila = algoritmos["pd"][0]
        beneficios = [algoritmos[a][0]["beneficio"] for a in ("greedy", "sahni", "escalado")]
        aleatorios = [int(f["beneficio"]) for f in algoritmos["randomizado"]]
        rango = str(min(aleatorios)) if min(aleatorios) == max(aleatorios) else f"{min(aleatorios)}--{max(aleatorios)}"
        replica = (int(fila["semilla_datos"]) - 2026) % 100
        datos = [abreviaturas[fila["familia"]], f'{fila["n"]}/{replica}',
                 *beneficios, rango, fila["optimo"], f'{float(Fraction(fila["cota_lineal"])):.2f}',
                 fila["cota_martello_toth"]]
        calidad.append(" & ".join(datos) + r"\\")
    calidad.append(r"\bottomrule\end{longtable}")
    (args.salida / "tabla_calidad_cotas.tex").write_text("\n".join(calidad) + "\n", encoding="utf-8")
    tabla_ajustes = [r"\begin{tabular}{lrr}\toprule",
                    r"Algoritmo & $c$ & $R^2$\\\midrule"]
    for algoritmo, ajuste in ajustes.items():
        r2 = "--" if ajuste["r2"] is None else f'{ajuste["r2"]:.4f}'
        tabla_ajustes.append(f'{NOMBRES_TEX[algoritmo]} & {ajuste["c_ms"]:.3e} & {r2}' + r"\\")
    tabla_ajustes.append(r"\bottomrule\end{tabular}")
    (args.salida / "tabla_ajustes.tex").write_text("\n".join(tabla_ajustes) + "\n", encoding="utf-8")

    cantidad = len(por_instancia)
    comunes = sum(int(a["pd"][0]["n"]) <= limite for a in por_instancia.values())
    hallazgos = [
        f'Se midieron {entorno["cantidad_mediciones"]} ejecuciones en {cantidad} instancias; '
        f'en {comunes} se ejecutaron los ocho métodos. ',
        f'PuLP {entorno["pulp"]} invocó CBC con un hilo; la versión exacta de CBC y el entorno '
        r'están en \path{resultados/ejercicio4/entorno.json}.',
        "\n",
    ]
    for algoritmo in ("greedy", "sahni", "escalado", "randomizado"):
        grupo = por_serie[algoritmo]
        optimos = sum(int(f["beneficio"]) == int(f["optimo"]) for f in grupo)
        ratios = [float(f["ratio"]) for f in grupo]
        hallazgos.append(f'{NOMBRES_TEX[algoritmo]} alcanzó el óptimo en {optimos} de {len(grupo)} '
                         f'combinaciones de instancia y semilla; calidad media {statistics.mean(ratios):.5f} '
                         f'y mínima {min(ratios):.5f}. ')
    hallazgos += ["\n", "En el mayor tamaño medido, $n=" + str(max(tamanos)) + "$, "]
    for algoritmo in ("pd", "entera", "sahni", "escalado", "randomizado"):
        ns, tiempos = puntos[algoritmo]
        hallazgos.append(f'{NOMBRES_TEX[algoritmo]} obtuvo una mediana temporal de {tiempos[-1]:.4f} ms; ')
    hallazgos.append("estos valores sólo comparan las mismas instancias de ese tamaño.\n")
    n_comun = max(puntos["fb"][0])
    t_fb = puntos["fb"][1][-1]
    t_bt = puntos["bt"][1][-1]
    hallazgos.append(f"\nEn el mayor tamaño común, $n={n_comun}$, fuerza bruta requirió "
                     f"{t_fb:.4f} ms y backtracking {t_bt:.4f} ms de mediana; "
                     f"la poda redujo el tiempo observado aproximadamente un {100*(1-t_bt/t_fb):.1f}"
                     r"\%, sin alterar el óptimo ni eliminar el crecimiento exponencial." + "\n")
    (args.salida / "hallazgos.tex").write_text("\n".join(hallazgos), encoding="utf-8")
    print(f"Gráficos, tablas y hallazgos generados en {args.salida}")


if __name__ == "__main__":
    main()
