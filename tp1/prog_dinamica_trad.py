def mochila(elementos, W):
    n = len(elementos)
    OPT = []
    for _ in range(n + 1):
        fila = []
        for _ in range(W + 1):
            fila.append(0)
        OPT.append(fila)

    for i in range(1, n + 1):
        peso, beneficio = elementos[i - 1]
        for w in range(W + 1):
            if peso <= w:
                OPT[i][w] = max(OPT[i - 1][w], OPT[i - 1][w - peso] + beneficio)
            else:
                OPT[i][w] = OPT[i - 1][w]
    return reconstruir_solucion(OPT, elementos, W)


def reconstruir_solucion(OPT, elementos, W):
    solucion = []
    n = len(elementos)
    w = W

    for i in range(n, 0, -1):
        if OPT[i][w] != OPT[i - 1][w]:
            solucion.append(elementos[i - 1])
            w -= elementos[i - 1][0]
    solucion.reverse()
    return solucion
    
