import random
import time
from tp1.greedy import mochila as greedy
from tp1.prog_dinamica_trad import mochila as pd_exacta

def completar_con_greedy(ordenados, W, base):
    solucion = []
    peso = 0
    beneficio = 0
    for i in base:
        solucion.append(ordenados[i])
        peso += ordenados[i][0]
        beneficio += ordenados[i][1]

    for i in range(len(ordenados)):
        if i not in base:
            peso_i, beneficio_i = ordenados[i]
            if peso + peso_i <= W:
                solucion.append(ordenados[i])
                peso += peso_i
                beneficio += beneficio_i
    return beneficio, solucion


def mochila_randomizada(elementos, W, intentos, k_max):
    validos = []
    for elemento in elementos:
        if elemento[0] <= W:
            validos.append(elemento)
    ordenados = sorted(validos, key=lambda x: x[1] / x[0], reverse=True)
    n = len(ordenados)
    if n == 0:
        return []

    mejor_beneficio, mejor_solucion = completar_con_greedy(ordenados, W, [])

    for elemento in ordenados:
        if elemento[1] > mejor_beneficio:
            mejor_beneficio = elemento[1]
            mejor_solucion = [elemento]


    for _ in range(intentos):
        k = random.randint(1, min(k_max, n))
        base = random.sample(range(n), k)

        peso_base = 0
        for i in base:
            peso_base += ordenados[i][0]
        if peso_base > W:
            continue

        beneficio, solucion = completar_con_greedy(ordenados, W, base)
        if beneficio > mejor_beneficio:
            mejor_beneficio = beneficio
            mejor_solucion = solucion

    return mejor_solucion



def leer_mochila(nombre):
    arch = open(nombre)
    W = int(arch.readline())
    elementos = []
    for linea in arch:
        peso, beneficio = linea.strip().split(",")
        elementos.append((int(peso), int(beneficio)))
    arch.close()
    return elementos, W


def beneficio_total(solucion):
    total = 0
    for peso, beneficio in solucion:
        total += beneficio
    return total



if __name__ == "__main__":
    random.seed(2026)  # semilla fija para que los resultados se puedan repetir

    tipos = ["aleatoria", "correlacionada"]
    tamanios = [10, 20, 50, 100, 200, 500, 1000]
    k_max = 3
    repeticiones = 10  # al ser randomizado, se ejecuta varias veces cada instancia

    resultados = open("resultados/problema3.csv", "w")
    resultados.write(
        "tipo,n,capacidad,intentos,k_max,optimo_pd,tiempo_pd,greedy,tiempo_greedy,"
        "rand_min,rand_prom,rand_max,tiempo_rand_prom\n"
    )

    for tipo in tipos:
        for n in tamanios:
            elementos, W = leer_mochila("datos/" + tipo + str(n) + ".txt")
            intentos = 5 * n

            inicio = time.time()
            optimo = beneficio_total(pd_exacta(elementos, W))
            tiempo_pd = time.time() - inicio

            inicio = time.time()
            benef_greedy = beneficio_total(greedy(elementos, W))
            tiempo_greedy = time.time() - inicio

            beneficios = []
            tiempo_total = 0
            for _ in range(repeticiones):
                inicio = time.time()
                solucion = mochila_randomizada(elementos, W, intentos, k_max)
                tiempo_total += time.time() - inicio
                beneficios.append(beneficio_total(solucion))
            rand_min = min(beneficios)
            rand_max = max(beneficios)
            rand_prom = sum(beneficios) / repeticiones
            tiempo_rand = tiempo_total / repeticiones

            print(f"{tipo} n={n} capacidad={W} intentos={intentos}")
            print(f"  PD (optimo): {optimo} - {tiempo_pd:.4f} s")
            print(f"  Greedy:      {benef_greedy} - {tiempo_greedy:.6f} s")
            print(
                f"  Randomizado: min={rand_min} prom={rand_prom:.1f} max={rand_max} "
                f"- {tiempo_rand:.4f} s (promedio de {repeticiones} ejecuciones)"
            )
            print("-" * 50)
            resultados.write(
                f"{tipo},{n},{W},{intentos},{k_max},{optimo},{tiempo_pd:.6f},"
                f"{benef_greedy},{tiempo_greedy:.6f},{rand_min},{rand_prom:.1f},"
                f"{rand_max},{tiempo_rand:.6f}\n"
            )

    resultados.close()
