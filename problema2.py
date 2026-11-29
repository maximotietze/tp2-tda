import math
import time
from tp1.prog_dinamica_trad import mochila as pd_exacta

def mochila_aproximada(elementos, W, epsilon):
    validos = []
    for elemento in elementos:
        if elemento[0] <= W:
            validos.append(elemento)
    n = len(validos)
    if n == 0:
        return []

    #b = (epsilon / 2n) * max(vi)
    #vi redondeado para arriba al multiplo de b mas cercano (v/b)
    v_max = 0
    for peso, beneficio in validos:
        if beneficio > v_max:
            v_max = beneficio
    b = epsilon * v_max / (2 * n)

    escalados = []
    for peso, beneficio in validos:
        escalados.append(math.ceil(beneficio / b))
    suma_escalados = sum(escalados)

    OPT = []
    for _ in range(n + 1):
        fila = []
        for _ in range(suma_escalados + 1):
            fila.append(float("inf"))
        OPT.append(fila)
    OPT[0][0] = 0

    acumulado = 0 
    for i in range(1, n + 1):
        peso = validos[i - 1][0]
        valor = escalados[i - 1]
        acumulado += valor
        for V in range(acumulado + 1):
            OPT[i][V] = OPT[i - 1][V]
            if valor <= V and OPT[i - 1][V - valor] + peso < OPT[i][V]:
                OPT[i][V] = OPT[i - 1][V - valor] + peso

    mejor_V = 0
    for V in range(suma_escalados + 1):
        if OPT[n][V] <= W:
            mejor_V = V

    return reconstruir_solucion(OPT, validos, escalados, mejor_V)


def reconstruir_solucion(OPT, validos, escalados, V):
    solucion = []
    for i in range(len(validos), 0, -1):
        if OPT[i][V] != OPT[i - 1][V]:
            solucion.append(validos[i - 1])
            V -= escalados[i - 1]
    solucion.reverse()
    return solucion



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
    tipos = ["aleatoria", "correlacionada"]
    tamanios = [10, 20, 50, 100, 200]
    epsilones = [1, 0.5, 0.25, 0.1]

    resultados = open("resultados/problema2.csv", "w")
    resultados.write("tipo,n,capacidad,epsilon,aproximado,optimo,desvio_pct,tiempo\n")

    for tipo in tipos:
        for n in tamanios:
            elementos, W = leer_mochila("datos/" + tipo + str(n) + ".txt")
            optimo = beneficio_total(pd_exacta(elementos, W))

            print(f"{tipo} n={n} capacidad={W} optimo={optimo}")
            for epsilon in epsilones:
                inicio = time.time()
                solucion = mochila_aproximada(elementos, W, epsilon)
                fin = time.time()

                aprox = beneficio_total(solucion)
                desvio = (optimo - aprox) / optimo * 100
                print(
                    f"  epsilon={epsilon}: {aprox} (desvio {desvio:.3f}%, "
                    f"maximo permitido {epsilon / (1 + epsilon) * 100:.1f}%) "
                    f"- {fin - inicio:.4f} s"
                )
                resultados.write(
                    f"{tipo},{n},{W},{epsilon},{aprox},{optimo},"
                    f"{desvio:.4f},{fin - inicio:.6f}\n"
                )
            print("-" * 50)

    resultados.close()
