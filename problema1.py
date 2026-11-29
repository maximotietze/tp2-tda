import time
from tp1.prog_dinamica_trad import mochila as pd_exacta

def ordenar_beneficio_peso(elementos, W):
    entran = []
    for elemento in elementos:
        if elemento[0] <= W:
            entran.append(elemento)
    return sorted(entran, key=lambda x: x[1] / x[0], reverse=True)


def sahni(elementos, W, k):
    ordenados = ordenar_beneficio_peso(elementos, W)
    _, solucion = sahni_rec(ordenados, W, k, 0, [], 0, 0, 0, [])
    return solucion


def completar_con_greedy(ordenados, W, base, peso_base, beneficio_base):
    solucion = []
    for i in base:
        solucion.append(ordenados[i])
    peso = peso_base
    beneficio = beneficio_base

    for i in range(len(ordenados)):
        if i not in base:
            peso_i, beneficio_i = ordenados[i]
            if peso + peso_i <= W:
                solucion.append(ordenados[i])
                peso += peso_i
                beneficio += beneficio_i
    return beneficio, solucion


def sahni_rec(ordenados, W, k, inicio, base, peso_base, beneficio_base, mejor_beneficio, mejor_solucion):
    beneficio, solucion = completar_con_greedy(ordenados, W, base, peso_base, beneficio_base)
    if beneficio > mejor_beneficio:
        mejor_beneficio = beneficio
        mejor_solucion = solucion

    if len(base) < k:
        for i in range(inicio, len(ordenados)):
            peso_i, beneficio_i = ordenados[i]
            if peso_base + peso_i <= W:
                base.append(i)
                mejor_beneficio, mejor_solucion = sahni_rec(ordenados, W, k, i + 1, base, peso_base + peso_i, beneficio_base + beneficio_i, mejor_beneficio, mejor_solucion)
                base.pop()
    return mejor_beneficio, mejor_solucion


def cota_relajacion_lineal(elementos, W):
    ordenados = ordenar_beneficio_peso(elementos, W)
    peso = 0
    beneficio = 0
    for peso_i, beneficio_i in ordenados:
        if peso + peso_i <= W:
            peso += peso_i
            beneficio += beneficio_i
        else:
            return beneficio + (W - peso) * beneficio_i / peso_i
    return beneficio


def cota_martello_toth(elementos, W):
    ordenados = ordenar_beneficio_peso(elementos, W)
    n = len(ordenados)
    peso = 0
    beneficio = 0
    indice_critico = 0
    
    while indice_critico < n and peso + ordenados[indice_critico][0] <= W:
        peso += ordenados[indice_critico][0]
        beneficio += ordenados[indice_critico][1]
        indice_critico += 1
    if indice_critico == n:
        return beneficio
    capacidad_restante = W - peso
    peso_critico, beneficio_critico = ordenados[indice_critico]

    #no se incluye el elemento critico
    cota_sin_critico = beneficio
    if indice_critico + 1 < n:
        peso_sig, beneficio_sig = ordenados[indice_critico + 1]
        cota_sin_critico = beneficio + (capacidad_restante * beneficio_sig) // peso_sig

    #se inclute el elemento critico
    cota_con_critico = beneficio + beneficio_critico
    if indice_critico > 0:
        peso_ant, beneficio_ant = ordenados[indice_critico - 1]
        cota_con_critico += ((capacidad_restante - peso_critico) * beneficio_ant) // peso_ant

    return max(cota_sin_critico, cota_con_critico)


# ---------------------------------------------------------------------------
# Ejecucion sobre los sets de datos
# ---------------------------------------------------------------------------

def beneficio_total(solucion):
    total = 0
    for peso, beneficio in solucion:
        total += beneficio
    return total


def leer_mochila(nombre):
    arch = open(nombre)
    W = int(arch.readline())
    elementos = []
    for linea in arch:
        peso, beneficio = linea.strip().split(",")
        elementos.append((int(peso), int(beneficio)))
    arch.close()
    return elementos, W



if __name__ == "__main__":
    tipos = ["aleatoria", "correlacionada"]
    tamanios = [10, 20, 50, 100, 200, 500, 1000]
    valores_k = [1, 2]
    n_max_k2 = 500  # con k=2 el algoritmo es O(n^3): para n=1000 tarda demasiado

    resultados = open("resultados/problema1.csv", "w")
    resultados.write(
        "tipo,n,capacidad,k,sahni,tiempo_sahni,cota_lineal,cota_martello_toth,optimo\n"
    )

    for tipo in tipos:
        for n in tamanios:
            elementos, W = leer_mochila("datos/" + tipo + str(n) + ".txt")

            optimo = beneficio_total(pd_exacta(elementos, W))
            cota_lineal = cota_relajacion_lineal(elementos, W)
            cota_mt = cota_martello_toth(elementos, W)

            print(f"{tipo} n={n} capacidad={W}")
            print(f"  Cota relajacion lineal: {cota_lineal:.2f}")
            print(f"  Cota Martello y Toth:   {cota_mt}")
            print(f"  Optimo exacto (PD):     {optimo}")

            for k in valores_k:
                if k == 2 and n > n_max_k2:
                    continue
                inicio = time.time()
                solucion = sahni(elementos, W, k)
                fin = time.time()

                aprox = beneficio_total(solucion)
                desvio = (optimo - aprox) / optimo * 100
                print(
                    f"  Sahni k={k}: {aprox} (desvio {desvio:.3f}%) "
                    f"- {fin - inicio:.4f} s"
                )
                resultados.write(
                    f"{tipo},{n},{W},{k},{aprox},{fin - inicio:.6f},"
                    f"{cota_lineal:.2f},{cota_mt},{optimo}\n"
                )
            print("-" * 50)

    resultados.close()
