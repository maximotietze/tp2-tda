# Genera los graficos (graficos/*.png) y las tablas (tex/tabla_*.tex) del informe
# a partir de los CSV de ../resultados. Se ejecuta desde la carpeta informe/:
#   python3 generar_graficos_y_tablas.py

import csv
import math
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def leer_csv(nombre):
    arch = open("../resultados/" + nombre)
    filas = list(csv.DictReader(arch))
    arch.close()
    return filas


def ajuste(ns, ts, f):
    # minimos cuadrados para t = c * f(n)
    num = 0
    den = 0
    for n, t in zip(ns, ts):
        num += t * f(n)
        den += f(n) * f(n)
    return num / den


def coma(x, dec):
    return f"{x:.{dec}f}".replace(".", ",")


def ms(segundos):
    # tiempo en milisegundos con formato espanol
    m = segundos * 1000
    if m >= 100:
        return coma(m, 0)
    if m >= 10:
        return coma(m, 1)
    if m >= 1:
        return coma(m, 2)
    return coma(m, 3)


def entero(x):
    return f"{int(x):,}".replace(",", ".")


def guardar_tabla(nombre, texto):
    # las tablas se achican si no entran en el ancho de la pagina
    texto = texto.replace("\\begin{tabular}", "\\begin{adjustbox}{max width=\\textwidth}\n\\begin{tabular}")
    texto = texto.replace("\\end{tabular}", "\\end{tabular}\n\\end{adjustbox}")
    arch = open("tex/" + nombre, "w")
    arch.write(texto)
    arch.close()


TIPOS = ["aleatoria", "correlacionada"]
NOMBRE_TIPO = {"aleatoria": "Aleatoria", "correlacionada": "Correlacionada"}
COLOR_TIPO = {"aleatoria": "tab:blue", "correlacionada": "tab:orange"}

p1 = leer_csv("problema1.csv")
p2 = leer_csv("problema2.csv")
p3 = leer_csv("problema3.csv")
p4 = leer_csv("problema4.csv")

# ---------------------------------------------------------------------------
# PROBLEMA 1
# ---------------------------------------------------------------------------
fig, ejes = plt.subplots(1, 2, figsize=(11, 4))
for k, eje in zip([1, 2], ejes):
    todos_n = []
    todos_t = []
    for tipo in TIPOS:
        ns = [int(f["n"]) for f in p1 if f["tipo"] == tipo and int(f["k"]) == k]
        ts = [float(f["tiempo_sahni"]) for f in p1 if f["tipo"] == tipo and int(f["k"]) == k]
        eje.plot(ns, ts, "o", color=COLOR_TIPO[tipo], label="Medido (" + tipo + ")")
        todos_n += ns
        todos_t += ts
    c = ajuste(todos_n, todos_t, lambda n: n ** (k + 1))
    xs = list(range(0, max(todos_n) + 1, 5))
    eje.plot(xs, [c * x ** (k + 1) for x in xs], "r-", label=f"Ajuste $c\\cdot n^{k + 1}$")
    eje.set_title(f"Sahni con k = {k}")
    eje.set_xlabel("Cantidad de elementos (n)")
    eje.set_ylabel("Tiempo (s)")
    eje.grid(alpha=0.3)
    eje.legend()
plt.tight_layout()
plt.savefig("graficos/grafico_sahni.png", dpi=150)
plt.close()

# Tabla: los cuatro valores (por tipo)
for tipo in TIPOS:
    txt = "\\begin{table}[H]\n\\centering\n\\small\n"
    txt += "\\begin{tabular}{|r|r|r|r|r|r|}\n\\hline\n"
    txt += "$n$ & \\textbf{Sahni $k=1$} & \\textbf{Sahni $k=2$} & \\textbf{Óptimo (PD)} & \\textbf{Cota Martello-Toth} & \\textbf{Cota rel. lineal} \\\\\n\\hline\n"
    ns = sorted(set(int(f["n"]) for f in p1 if f["tipo"] == tipo))
    for n in ns:
        fila = [f for f in p1 if f["tipo"] == tipo and int(f["n"]) == n]
        f1 = [f for f in fila if int(f["k"]) == 1][0]
        f2 = [f for f in fila if int(f["k"]) == 2]
        k2 = entero(f2[0]["sahni"]) if f2 else "--"
        txt += f"{n} & {entero(f1['sahni'])} & {k2} & {entero(f1['optimo'])} & {entero(f1['cota_martello_toth'])} & {coma(float(f1['cota_lineal']), 2)} \\\\\n\\hline\n"
    txt += "\\end{tabular}\n"
    txt += "\\caption{Problema 1: los cuatro valores para las instancias " + tipo + "s.}\n"
    txt += "\\label{tab:p1-" + tipo + "}\n\\end{table}\n"
    guardar_tabla("tabla_p1_valores_" + tipo + ".tex", txt)

# Tabla: desvios respecto del optimo (en %)
txt = "\\begin{table}[H]\n\\centering\n\\small\n"
txt += "\\begin{tabular}{|l|r|r|r|r|r|}\n\\hline\n"
txt += "\\textbf{Tipo} & $n$ & \\textbf{Sahni $k=1$} & \\textbf{Sahni $k=2$} & \\textbf{Cota M-T} & \\textbf{Cota R.L.} \\\\\n\\hline\n"
for tipo in TIPOS:
    ns = sorted(set(int(f["n"]) for f in p1 if f["tipo"] == tipo))
    for n in ns:
        fila = [f for f in p1 if f["tipo"] == tipo and int(f["n"]) == n]
        f1 = [f for f in fila if int(f["k"]) == 1][0]
        f2 = [f for f in fila if int(f["k"]) == 2]
        opt = float(f1["optimo"])
        d1 = (opt - float(f1["sahni"])) / opt * 100
        d2 = coma((opt - float(f2[0]["sahni"])) / opt * 100, 3) if f2 else "--"
        dmt = (float(f1["cota_martello_toth"]) - opt) / opt * 100
        dlp = (float(f1["cota_lineal"]) - opt) / opt * 100
        txt += f"{NOMBRE_TIPO[tipo]} & {n} & {coma(d1, 3)} & {d2} & {coma(dmt, 3)} & {coma(dlp, 3)} \\\\\n\\hline\n"
txt += "\\end{tabular}\n"
txt += "\\caption{Problema 1: distancia porcentual al óptimo. Las soluciones de Sahni quedan por debajo del óptimo y las cotas, por encima.}\n"
txt += "\\label{tab:p1-desvios}\n\\end{table}\n"
guardar_tabla("tabla_p1_desvios.tex", txt)

# Tabla de tiempos
txt = "\\begin{table}[H]\n\\centering\n\\small\n"
txt += "\\begin{tabular}{|r|r|r|r|r|}\n\\hline\n"
txt += "$n$ & \\textbf{Aleatoria $k=1$ (ms)} & \\textbf{Aleatoria $k=2$ (ms)} & \\textbf{Correlac. $k=1$ (ms)} & \\textbf{Correlac. $k=2$ (ms)} \\\\\n\\hline\n"
ns = sorted(set(int(f["n"]) for f in p1))
for n in ns:
    celdas = []
    for tipo in TIPOS:
        for k in [1, 2]:
            f = [x for x in p1 if x["tipo"] == tipo and int(x["n"]) == n and int(x["k"]) == k]
            celdas.append(ms(float(f[0]["tiempo_sahni"])) if f else "--")
    txt += f"{n} & " + " & ".join(celdas) + " \\\\\n\\hline\n"
txt += "\\end{tabular}\n"
txt += "\\caption{Problema 1: tiempos de ejecución del algoritmo de Sahni.}\n"
txt += "\\label{tab:p1-tiempos}\n\\end{table}\n"
guardar_tabla("tabla_p1_tiempos.tex", txt)

# ---------------------------------------------------------------------------
# PROBLEMA 2
# ---------------------------------------------------------------------------
EPS = [1, 0.5, 0.25, 0.1]
fig, ejes = plt.subplots(1, 2, figsize=(11, 4))
colores = ["tab:blue", "tab:green", "tab:orange", "tab:purple"]
constantes_p2 = {}
for tipo, eje in zip(TIPOS, ejes):
    todos_n = []
    todos_t = []
    todos_f = []
    for e in EPS:
        filas = [f for f in p2 if f["tipo"] == tipo and float(f["epsilon"]) == e]
        todos_n += [int(f["n"]) for f in filas]
        todos_t += [float(f["tiempo"]) for f in filas]
        todos_f += [int(f["n"]) ** 3 / e for f in filas]
    # el ajuste se hace sobre f = n^3/epsilon
    num = sum(t * f for t, f in zip(todos_t, todos_f))
    den = sum(f * f for f in todos_f)
    c = num / den
    constantes_p2[tipo] = c
    for e, color in zip(EPS, colores):
        filas = [f for f in p2 if f["tipo"] == tipo and float(f["epsilon"]) == e]
        ns = [int(f["n"]) for f in filas]
        ts = [float(f["tiempo"]) for f in filas]
        eje.plot(ns, ts, "o", color=color, label=f"Medido $\\varepsilon$={e}".replace(".", ","))
        xs = list(range(0, 201, 2))
        eje.plot(xs, [c * x ** 3 / e for x in xs], "-", color=color, alpha=0.7)
    eje.set_title("Instancias " + tipo + "s (líneas: ajuste $c\\cdot n^3/\\varepsilon$)")
    eje.set_xlabel("Cantidad de elementos (n)")
    eje.set_ylabel("Tiempo (s)")
    eje.grid(alpha=0.3)
    eje.legend()
plt.tight_layout()
plt.savefig("graficos/grafico_aprox_epsilon.png", dpi=150)
plt.close()

# Tiempo en funcion de 1/epsilon con n fijo
fig, eje = plt.subplots(figsize=(6, 4))
for tipo in TIPOS:
    filas = [f for f in p2 if f["tipo"] == tipo and int(f["n"]) == 200]
    xs = [1 / float(f["epsilon"]) for f in filas]
    ts = [float(f["tiempo"]) for f in filas]
    eje.plot(xs, ts, "o", color=COLOR_TIPO[tipo], label="Medido (" + tipo + ")")
    c = ajuste(xs, ts, lambda x: x)
    xx = [i / 10 for i in range(0, 101)]
    eje.plot(xx, [c * x for x in xx], "-", color=COLOR_TIPO[tipo], alpha=0.7)
eje.set_title("n = 200 (líneas: ajuste $c\\cdot 1/\\varepsilon$)")
eje.set_xlabel("$1/\\varepsilon$")
eje.set_ylabel("Tiempo (s)")
eje.grid(alpha=0.3)
eje.legend()
plt.tight_layout()
plt.savefig("graficos/grafico_aprox_inv_epsilon.png", dpi=150)
plt.close()

# Tablas del problema 2
for tipo in TIPOS:
    txt = "\\begin{table}[H]\n\\centering\n\\small\n"
    txt += "\\begin{tabular}{|r|r|r|r|r|r|}\n\\hline\n"
    txt += "$n$ & \\textbf{Óptimo} & $\\varepsilon=1$ & $\\varepsilon=0,5$ & $\\varepsilon=0,25$ & $\\varepsilon=0,1$ \\\\\n\\hline\n"
    ns = sorted(set(int(f["n"]) for f in p2 if f["tipo"] == tipo))
    for n in ns:
        fila = [f for f in p2 if f["tipo"] == tipo and int(f["n"]) == n]
        opt = entero(fila[0]["optimo"])
        celdas = []
        for e in EPS:
            f = [x for x in fila if float(x["epsilon"]) == e][0]
            celdas.append(entero(f["aproximado"]))
        txt += f"{n} & {opt} & " + " & ".join(celdas) + " \\\\\n\\hline\n"
    txt += "\\end{tabular}\n"
    txt += "\\caption{Problema 2: beneficio obtenido para cada $\\varepsilon$ en instancias " + tipo + "s.}\n"
    txt += "\\label{tab:p2-valores-" + tipo + "}\n\\end{table}\n"
    guardar_tabla("tabla_p2_valores_" + tipo + ".tex", txt)

txt = "\\begin{table}[H]\n\\centering\n\\small\n"
txt += "\\begin{tabular}{|l|r|r|r|r|r|}\n\\hline\n"
txt += "\\textbf{Tipo} & $n$ & $\\varepsilon=1$ & $\\varepsilon=0,5$ & $\\varepsilon=0,25$ & $\\varepsilon=0,1$ \\\\\n\\hline\n"
for tipo in TIPOS:
    ns = sorted(set(int(f["n"]) for f in p2 if f["tipo"] == tipo))
    for n in ns:
        fila = [f for f in p2 if f["tipo"] == tipo and int(f["n"]) == n]
        celdas = []
        for e in EPS:
            f = [x for x in fila if float(x["epsilon"]) == e][0]
            celdas.append(ms(float(f["tiempo"])))
        txt += f"{NOMBRE_TIPO[tipo]} & {n} & " + " & ".join(celdas) + " \\\\\n\\hline\n"
txt += "\\end{tabular}\n"
txt += "\\caption{Problema 2: tiempos de ejecución (ms) para cada $\\varepsilon$.}\n"
txt += "\\label{tab:p2-tiempos}\n\\end{table}\n"
guardar_tabla("tabla_p2_tiempos.tex", txt)

txt = "\\begin{table}[H]\n\\centering\n\\small\n"
txt += "\\begin{tabular}{|l|r|r|r|r|}\n\\hline\n"
txt += "\\textbf{Tipo} & $\\varepsilon$ & \\textbf{Máximo permitido (\\%)} & \\textbf{Desvío máximo medido (\\%)} & \\textbf{Desvío promedio (\\%)} \\\\\n\\hline\n"
for tipo in TIPOS:
    for e in EPS:
        filas = [f for f in p2 if f["tipo"] == tipo and float(f["epsilon"]) == e]
        desvios = [float(f["desvio_pct"]) for f in filas]
        permitido = e / (1 + e) * 100
        txt += f"{NOMBRE_TIPO[tipo]} & {coma(e, 2)} & {coma(permitido, 1)} & {coma(max(desvios), 3)} & {coma(sum(desvios) / len(desvios), 3)} \\\\\n\\hline\n"
txt += "\\end{tabular}\n"
txt += "\\caption{Problema 2: desvío respecto del óptimo frente al máximo que garantiza el esquema ($\\varepsilon/(1+\\varepsilon)$).}\n"
txt += "\\label{tab:p2-desvios}\n\\end{table}\n"
guardar_tabla("tabla_p2_desvios.tex", txt)

# ---------------------------------------------------------------------------
# PROBLEMA 3
# ---------------------------------------------------------------------------
fig, ejes = plt.subplots(1, 2, figsize=(11, 4))
todos_n = []
todos_t = []
for tipo in TIPOS:
    ns = [int(f["n"]) for f in p3 if f["tipo"] == tipo]
    ts = [float(f["tiempo_rand_prom"]) for f in p3 if f["tipo"] == tipo]
    ejes[0].plot(ns, ts, "o", color=COLOR_TIPO[tipo], label="Medido (" + tipo + ")")
    todos_n += ns
    todos_t += ts
c = ajuste(todos_n, todos_t, lambda n: n * n)
xs = list(range(0, 1001, 10))
ejes[0].plot(xs, [c * x * x for x in xs], "r-", label="Ajuste $c\\cdot n^2$")
ejes[0].set_title("Randomizado: tiempo promedio (T = 5n)")
ejes[0].set_xlabel("Cantidad de elementos (n)")
ejes[0].set_ylabel("Tiempo (s)")
ejes[0].grid(alpha=0.3)
ejes[0].legend()

for col, nombre, color in [("tiempo_pd", "PD tradicional", "tab:red"), ("tiempo_rand_prom", "Randomizado", "tab:blue"), ("tiempo_greedy", "Greedy", "tab:green")]:
    ns = [int(f["n"]) for f in p3 if f["tipo"] == "aleatoria"]
    ts = [float(f[col]) for f in p3 if f["tipo"] == "aleatoria"]
    ejes[1].plot(ns, ts, "o-", color=color, label=nombre)
ejes[1].set_xscale("log")
ejes[1].set_yscale("log")
ejes[1].set_title("Comparación de tiempos (instancias aleatorias)")
ejes[1].set_xlabel("Cantidad de elementos (n)")
ejes[1].set_ylabel("Tiempo (s)")
ejes[1].grid(alpha=0.3, which="both")
ejes[1].legend()
plt.tight_layout()
plt.savefig("graficos/grafico_randomizado.png", dpi=150)
plt.close()

# Tabla de calidad
txt = "\\begin{table}[H]\n\\centering\n\\small\n"
txt += "\\begin{tabular}{|l|r|r|r|r|r|r|}\n\\hline\n"
txt += "\\textbf{Tipo} & $n$ & \\textbf{PD (óptimo)} & \\textbf{Greedy} & \\textbf{Rand. mín.} & \\textbf{Rand. prom.} & \\textbf{Rand. máx.} \\\\\n\\hline\n"
for tipo in TIPOS:
    for f in [x for x in p3 if x["tipo"] == tipo]:
        txt += f"{NOMBRE_TIPO[tipo]} & {f['n']} & {entero(f['optimo_pd'])} & {entero(f['greedy'])} & {entero(f['rand_min'])} & {coma(float(f['rand_prom']), 1)} & {entero(f['rand_max'])} \\\\\n\\hline\n"
txt += "\\end{tabular}\n"
txt += "\\caption{Problema 3: beneficio obtenido por la PD, el Greedy y el algoritmo randomizado (10 ejecuciones).}\n"
txt += "\\label{tab:p3-valores}\n\\end{table}\n"
guardar_tabla("tabla_p3_valores.tex", txt)

txt = "\\begin{table}[H]\n\\centering\n\\small\n"
txt += "\\begin{tabular}{|l|r|r|r|r|r|}\n\\hline\n"
txt += "\\textbf{Tipo} & $n$ & \\textbf{Intentos $T$} & \\textbf{PD (ms)} & \\textbf{Greedy (ms)} & \\textbf{Randomizado (ms)} \\\\\n\\hline\n"
for tipo in TIPOS:
    for f in [x for x in p3 if x["tipo"] == tipo]:
        txt += f"{NOMBRE_TIPO[tipo]} & {f['n']} & {entero(f['intentos'])} & {ms(float(f['tiempo_pd']))} & {ms(float(f['tiempo_greedy']))} & {ms(float(f['tiempo_rand_prom']))} \\\\\n\\hline\n"
txt += "\\end{tabular}\n"
txt += "\\caption{Problema 3: tiempos de ejecución (el del randomizado es el promedio de 10 ejecuciones).}\n"
txt += "\\label{tab:p3-tiempos}\n\\end{table}\n"
guardar_tabla("tabla_p3_tiempos.tex", txt)

# ---------------------------------------------------------------------------
# PROBLEMA 4
# ---------------------------------------------------------------------------
ALGS = [
    ("fuerza_bruta", "Fuerza bruta", "tab:red"),
    ("backtracking", "Backtracking", "tab:brown"),
    ("greedy", "Greedy", "tab:green"),
    ("pd_tradicional", "PD tradicional", "tab:blue"),
    ("prog_lineal", "Prog. lineal", "tab:purple"),
    ("aprox1_sahni", "Aprox. 1 (Sahni $k=2$)", "tab:orange"),
    ("aprox2_epsilon", "Aprox. 2 ($\\varepsilon=0,5$)", "tab:cyan"),
    ("randomizado", "Randomizado", "tab:pink"),
]


def serie(tipo, alg, n_max):
    ns = []
    ts = []
    for f in p4:
        if f["tipo"] == tipo and f[alg + "_tiempo"] != "" and int(f["n"]) <= n_max:
            ns.append(int(f["n"]))
            ts.append(float(f[alg + "_tiempo"]))
    return ns, ts


for tipo in TIPOS:
    # Rango chico: todos los algoritmos hasta n=25
    plt.figure(figsize=(7, 4.5))
    for alg, nombre, color in ALGS:
        ns, ts = serie(tipo, alg, 25)
        plt.plot(ns, ts, "o-", color=color, label=nombre)
    plt.yscale("log")
    plt.xlabel("Cantidad de elementos (n)")
    plt.ylabel("Tiempo (s)")
    plt.title("Todos los algoritmos, n $\\leq$ 25 (instancias " + tipo + "s)")
    plt.grid(alpha=0.3, which="both")
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig("graficos/grafico_comparacion_chico_" + tipo + ".png", dpi=150)
    plt.close()

    # Rango grande: sin fuerza bruta ni backtracking
    plt.figure(figsize=(7, 4.5))
    for alg, nombre, color in ALGS:
        if alg in ["fuerza_bruta", "backtracking"]:
            continue
        ns, ts = serie(tipo, alg, 1000)
        plt.plot(ns, ts, "o-", color=color, label=nombre)
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Cantidad de elementos (n)")
    plt.ylabel("Tiempo (s)")
    plt.title("Algoritmos polinomiales, hasta n = 1000 (instancias " + tipo + "s)")
    plt.grid(alpha=0.3, which="both")
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig("graficos/grafico_comparacion_grande_" + tipo + ".png", dpi=150)
    plt.close()

# Tablas de tiempos del problema 4 (en dos partes por ancho)
for tipo in TIPOS:
    filas = [f for f in p4 if f["tipo"] == tipo]
    for parte, algs in [(1, ALGS[:4]), (2, ALGS[4:])]:
        txt = "\\begin{table}[H]\n\\centering\n\\small\n"
        txt += "\\begin{tabular}{|r|" + "r|" * len(algs) + "}\n\\hline\n"
        txt += "$n$ & " + " & ".join("\\textbf{" + a[1] + " (ms)}" for a in algs) + " \\\\\n\\hline\n"
        for f in filas:
            celdas = []
            for alg, nombre, color in algs:
                celdas.append(ms(float(f[alg + "_tiempo"])) if f[alg + "_tiempo"] != "" else "--")
            txt += f"{f['n']} & " + " & ".join(celdas) + " \\\\\n\\hline\n"
        txt += "\\end{tabular}\n"
        txt += "\\caption{Problema 4: tiempos de ejecución, instancias " + tipo + "s (parte " + str(parte) + "). Los guiones indican que el algoritmo no se ejecutó para ese tamaño.}\n"
        txt += "\\label{tab:p4-tiempos-" + tipo + str(parte) + "}\n\\end{table}\n"
        guardar_tabla("tabla_p4_tiempos_" + tipo + str(parte) + ".tex", txt)

    # Tabla de calidad de aproximados con las cotas
    txt = "\\begin{table}[H]\n\\centering\n\\small\n"
    txt += "\\begin{tabular}{|r|r|r|r|r|r|r|r|}\n\\hline\n"
    txt += "$n$ & \\textbf{Cota R.L.} & \\textbf{Cota M-T} & \\textbf{Óptimo} & \\textbf{Greedy} & \\textbf{Sahni $k=2$} & \\textbf{$\\varepsilon=0,5$} & \\textbf{Rand.} \\\\\n\\hline\n"
    for f in filas:
        def val(col):
            return entero(f[col]) if f[col] != "" else "--"
        txt += f"{f['n']} & {coma(float(f['cota_lineal']), 2)} & {entero(f['cota_martello_toth'])} & {val('pd_tradicional_beneficio')} & {val('greedy_beneficio')} & {val('aprox1_sahni_beneficio')} & {val('aprox2_epsilon_beneficio')} & {val('randomizado_beneficio')} \\\\\n\\hline\n"
    txt += "\\end{tabular}\n"
    txt += "\\caption{Problema 4: beneficio de los algoritmos aproximados junto con las cotas y el óptimo, instancias " + tipo + "s.}\n"
    txt += "\\label{tab:p4-calidad-" + tipo + "}\n\\end{table}\n"
    guardar_tabla("tabla_p4_calidad_" + tipo + ".tex", txt)

# Constantes de ajuste (para citarlas en el texto)
print("c Sahni:")
for k in [1, 2]:
    nn = []
    tt = []
    for f in p1:
        if int(f["k"]) == k:
            nn.append(int(f["n"]))
            tt.append(float(f["tiempo_sahni"]))
    print("  k =", k, ajuste(nn, tt, lambda n: n ** (k + 1)))
print("c eps:", constantes_p2)
print("c rand:", c)
print("listo")
