import random
import time
from problema1 import (
    leer_mochila,
    beneficio_total,
    sahni,
    cota_relajacion_lineal,
    cota_martello_toth,
)
from problema2 import mochila_aproximada
from problema3 import mochila_randomizada
from tp1.fb import fuerza_bruta
from tp1.bt import bt
from tp1.greedy import mochila as greedy
from tp1.prog_dinamica_trad import mochila as pd_tradicional
from tp1.prog_lineal import mochila as prog_lineal

K_SAHNI = 2  # Algoritmo aproximado 1: Sahni con k=2
EPSILON = 0.5  # Algoritmo aproximado 2: esquema con epsilon fijo
K_MAX = 3  # Randomizado: tamanio maximo de la base
# El randomizado hace 5*n intentos (se calcula adentro de la lista de abajo)


def sahni_k2(elementos, W):
    return sahni(elementos, W, K_SAHNI)


def aproximado_epsilon(elementos, W):
    return mochila_aproximada(elementos, W, EPSILON)


def randomizado(elementos, W):
    return mochila_randomizada(elementos, W, 5 * len(elementos), K_MAX)


# (nombre, funcion, n maximo hasta el que se ejecuta)
algoritmos = [
    ("fuerza_bruta", fuerza_bruta, 25),
    ("backtracking", bt, 25),
    ("greedy", greedy, 1000),
    ("pd_tradicional", pd_tradicional, 1000),
    ("prog_lineal", prog_lineal, 1000),
    ("aprox1_sahni", sahni_k2, 500),
    ("aprox2_epsilon", aproximado_epsilon, 200),
    ("randomizado", randomizado, 1000),
]

# Los exactos tienen que dar todos el mismo beneficio
exactos = ["fuerza_bruta", "backtracking", "pd_tradicional", "prog_lineal"]


if __name__ == "__main__":
    random.seed(2026)

    tipos = ["aleatoria", "correlacionada"]
    tamanios = [5, 10, 15, 20, 25, 30, 40, 50, 100, 200, 500, 1000]
    repeticiones = 3  # cada algoritmo se ejecuta 3 veces y se promedia el tiempo

    resultados = open("resultados/problema4.csv", "w")
    encabezado = "tipo,n,capacidad,cota_lineal,cota_martello_toth"
    for nombre, funcion, n_max in algoritmos:
        encabezado += "," + nombre + "_beneficio," + nombre + "_tiempo"
    resultados.write(encabezado + "\n")

    for tipo in tipos:
        for n in tamanios:
            elementos, W = leer_mochila("datos/" + tipo + str(n) + ".txt")
            cota_lineal = cota_relajacion_lineal(elementos, W)
            cota_mt = cota_martello_toth(elementos, W)

            print(f"{tipo} n={n} capacidad={W}")
            print(f"  cota lineal={cota_lineal:.2f}  cota Martello-Toth={cota_mt}")

            linea = f"{tipo},{n},{W},{cota_lineal:.2f},{cota_mt}"
            beneficios_exactos = []
            for nombre, funcion, n_max in algoritmos:
                if n > n_max:
                    linea += ",,"  # no se ejecuta: se deja vacio
                    continue

                tiempo_total = 0
                for _ in range(repeticiones):
                    inicio = time.time()
                    solucion = funcion(elementos, W)
                    tiempo_total += time.time() - inicio
                beneficio = beneficio_total(solucion)
                tiempo = tiempo_total / repeticiones

                if nombre in exactos:
                    beneficios_exactos.append(beneficio)
                print(f"  {nombre:15s} beneficio={beneficio:8d}  tiempo={tiempo:.6f} s")
                linea += f",{beneficio},{tiempo:.6f}"

            # Control: los algoritmos exactos deben coincidir
            if len(set(beneficios_exactos)) > 1:
                print("  ATENCION: los algoritmos exactos dieron valores distintos!")
            print("-" * 50)
            resultados.write(linea + "\n")

    resultados.close()
