"""Gráficos y tablas LaTeX derivados exclusivamente de las mediciones del CSV."""

import argparse
import csv
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RAIZ = Path(__file__).resolve().parent


def etiqueta(algoritmo, parametro):
    return algoritmo + (f" ({parametro})" if parametro else "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resultados", type=Path, default=RAIZ / "resultados")
    parser.add_argument("--salida", type=Path, default=RAIZ / "informe" / "generado")
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    with (args.resultados / "mediciones.csv").open(encoding="utf-8") as archivo:
        filas = list(csv.DictReader(archivo))
    # Primero mediana de las mediciones de cada instancia/configuración/semilla.
    grupos = defaultdict(list)
    for fila in filas:
        clave = (fila["instancia"], fila["algoritmo"], fila["parametro"], fila["semilla_algoritmo"])
        grupos[clave].append(fila)
    resumidas = []
    for grupo in grupos.values():
        fila = dict(grupo[0])
        fila["tiempo_ms"] = statistics.median(float(f["tiempo_ms"]) for f in grupo)
        resumidas.append(fila)
    with (args.resultados / "resumen.csv").open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(resumidas[0]))
        escritor.writeheader()
        escritor.writerows(resumidas)

    series = defaultdict(list)
    for fila in resumidas:
        series[(fila["algoritmo"], fila["parametro"])].append(fila)
    ajustes = {}
    for nombre, algoritmos in [("ejercicio1", {"sahni", "pd"}),
                               ("ejercicio2", {"escalado", "pd"}),
                               ("ejercicio3", {"randomizado", "greedy", "pd"})]:
        fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
        for (algoritmo, parametro), grupo in sorted(series.items()):
            if algoritmo not in algoritmos:
                continue
            por_n = defaultdict(list)
            for fila in grupo:
                por_n[int(fila["n"])].append(fila)
            ns = sorted(por_n)
            tiempos = np.array([statistics.median(f["tiempo_ms"] for f in por_n[n]) for n in ns])
            modelos = np.array([statistics.median(float(f["modelo"]) for f in por_n[n]) for n in ns])
            coeficiente = float(modelos @ tiempos / (modelos @ modelos))
            prediccion = coeficiente * modelos
            denominador = float(np.sum((tiempos - tiempos.mean()) ** 2))
            r2 = 1 - float(np.sum((tiempos - prediccion) ** 2)) / denominador if denominador else None
            clave = etiqueta(algoritmo, parametro)
            ajustes[clave] = {"c_ms": coeficiente, "r2": r2,
                              "n": ns, "mediana_ms": tiempos.tolist(),
                              "prediccion_ms": prediccion.tolist()}
            linea, = ax.plot(ns, tiempos, "o-", label=clave)
            ax.plot(ns, prediccion, "--", color=linea.get_color(), alpha=0.7)
        ax.set(xlabel="Cantidad de objetos n", ylabel="Tiempo (ms, escala logarítmica)",
               title="Mediciones (línea continua) y ajuste c·f(n) (discontinuo)",
               yscale="log")
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8)
        fig.savefig(args.salida / f"{nombre}_tiempos.pdf")
        plt.close(fig)

    # Calidad: medias entre datasets y semillas; rangos muestran dispersión, no IC.
    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
    for (algoritmo, parametro), grupo in sorted(series.items()):
        if algoritmo == "pd":
            continue
        por_n = defaultdict(list)
        for fila in grupo:
            por_n[int(fila["n"])].append(float(fila["ratio"]))
        ns = sorted(por_n)
        medias = [statistics.mean(por_n[n]) for n in ns]
        linea, = ax.plot(ns, medias, "o-", label=etiqueta(algoritmo, parametro))
        ax.fill_between(ns, [min(por_n[n]) for n in ns], [max(por_n[n]) for n in ns],
                        color=linea.get_color(), alpha=0.08)
    ax.set(xlabel="Cantidad de objetos n", ylabel="Beneficio / óptimo",
           title="Calidad media; bandas mínimo–máximo entre instancias y semillas")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)
    fig.savefig(args.salida / "calidad.pdf")
    plt.close(fig)

    # Semillas del randomizado: reportar dispersión sin contar mediciones como ensayos.
    dispersion = defaultdict(list)
    for fila in resumidas:
        if fila["algoritmo"] == "randomizado":
            dispersion[(fila["instancia"], fila["parametro"])].append(float(fila["ratio"]))
    with (args.resultados / "dispersion_randomizado.csv").open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["instancia", "reinicios", "semillas", "ratio_medio",
                           "ratio_minimo", "ratio_maximo", "desvio_poblacional"])
        for (instancia, r), ratios in sorted(dispersion.items()):
            escritor.writerow([instancia, r, len(ratios), statistics.mean(ratios),
                               min(ratios), max(ratios), statistics.pstdev(ratios)])

    tabla = [
        r"\begin{tabular}{lrrr}\hline",
        r"Algoritmo (parámetro) & Tiempo mediano (ms) & Calidad media & Calidad mínima\\\hline",
    ]
    for (algoritmo, parametro), grupo in sorted(series.items()):
        ratios = [float(f["ratio"]) for f in grupo]
        tiempo = statistics.median(f["tiempo_ms"] for f in grupo)
        tabla.append(f"{etiqueta(algoritmo, parametro)} & {tiempo:.4f} & "
                     f"{statistics.mean(ratios):.5f} & {min(ratios):.5f}" + r"\\")
    tabla += [r"\hline\end{tabular}"]
    (args.salida / "tabla_resumen.tex").write_text("\n".join(tabla) + "\n", encoding="utf-8")

    # Comparación por instancia para ejercicio 1, k=2 (o el mayor k ejecutado).
    ks = sorted(int(p) for a, p in series if a == "sahni")
    comparacion = [r"\begin{longtable}{llrrrrr}\hline",
                   r"Familia & $n$/réplica & Sahni & OPT & LP & MT & LP$-$MT\\\hline\endhead"]
    if ks:
        for fila in sorted(series[("sahni", str(ks[-1]))], key=lambda f: (int(f["n"]), f["instancia"])):
            lp = float(Fraction(fila["cota_lineal"]))
            mt = int(fila["cota_martello_toth"])
            replica = (int(fila["semilla_datos"]) - 2026) % 100
            comparacion.append(f'{fila["familia"]} & {fila["n"]}/{replica} & '
                               f'{fila["beneficio"]} & {fila["optimo"]} & {lp:.2f} & {mt} & {lp-mt:.2f}'
                               + r"\\")
    comparacion.append(r"\hline\end{longtable}")
    (args.salida / "tabla_cotas.tex").write_text("\n".join(comparacion) + "\n", encoding="utf-8")
    (args.resultados / "ajustes.json").write_text(json.dumps(ajustes, indent=2), encoding="utf-8")
    ajustes_tex = [r"\begin{tabular}{lrr}\hline",
                   r"Serie & $c$ (ms por unidad del modelo) & $R^2$\\\hline"]
    for serie, ajuste in sorted(ajustes.items()):
        r2 = f'{ajuste["r2"]:.4f}' if ajuste["r2"] is not None else "--"
        ajustes_tex.append(f'{serie} & {ajuste["c_ms"]:.3e} & {r2}' + r"\\")
    ajustes_tex.append(r"\hline\end{tabular}")
    (args.salida / "tabla_ajustes.tex").write_text("\n".join(ajustes_tex) + "\n", encoding="utf-8")

    entorno = json.loads((args.resultados / "entorno.json").read_text(encoding="utf-8"))
    resumen = [
        f'Se guardaron {entorno["cantidad_mediciones"]} mediciones para '
        f'{len(entorno["datasets_sha256"])} instancias. ',
        "Se utilizó Python " + entorno["python"].split()[0] + ". ",
        r"El detalle del procesador, sistema, semillas y parámetros se encuentra en "
        r"\texttt{resultados/entorno.json}.",
    ]
    (args.salida / "entorno.tex").write_text("\n".join(resumen) + "\n", encoding="utf-8")
    print(f"Tablas y gráficos generados en {args.salida}")


if __name__ == "__main__":
    main()
