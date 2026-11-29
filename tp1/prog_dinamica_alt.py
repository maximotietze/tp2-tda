def mochila_min_peso(elementos, B):
    n = len(elementos)
    OPT = []
    for _ in range(n + 1):
        fila = []
        for _ in range(B + 1):
            fila.append(float("inf"))
        OPT.append(fila)

    for i in range(n + 1):
        OPT[i][0] = 0

    for i in range(1, n + 1):
        peso, beneficio = elementos[i - 1]
        for b in range(B + 1):
            if beneficio <= b:
                OPT[i][b] = min(OPT[i - 1][b], OPT[i - 1][b - beneficio] + peso)
            else:
                OPT[i][b] = OPT[i - 1][b]

    return reconstruir_solucion(OPT, elementos, B)


def reconstruir_solucion(OPT, elementos, B):
    solucion = []
    n = len(elementos)
    b = B

    for i in range(n, 0, -1):
        if OPT[i][b] != OPT[i - 1][b]:
            solucion.append(elementos[i - 1])
            b -= elementos[i - 1][1]

    solucion.reverse()
    return solucion
