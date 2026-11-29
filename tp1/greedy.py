def mochila(elementos, W):  # elementos -> (peso,beneficio)
    ordenados = sorted(elementos, key=lambda x: x[1] / x[0], reverse=True)
    solucion_greedy = []
    peso_acumulado = 0
    beneficio_greedy = 0
    elemento_critico = None

    for elemento in ordenados:
        peso, beneficio = elemento
        if peso_acumulado + peso <= W:
            solucion_greedy.append(elemento)
            peso_acumulado += peso
            beneficio_greedy += beneficio
        else:
            if elemento_critico is None and peso <= W:
                elemento_critico = elemento

    if elemento_critico is not None and elemento_critico[1] > beneficio_greedy:
        return [elemento_critico]
    return solucion_greedy


set_datos = [
    [(1, 8), (5, 30), (1, 4), (1, 3), (1, 2)],
    [(2, 12), (3, 15), (6, 25), (1, 1), (2, 1)],
    [(3, 5), (2, 3), (2, 3), (5, 1), (6, 1)],
]

CASOS = [
    {
        "nombre": "conviene el elemento critico",
        "elementos": [(1, 8), (5, 30), (1, 4), (1, 3), (1, 2)],
        "capacidad": 5,
        "esperado": [(5, 30)],
    },
    {
        "nombre": "conviene la solucion greedy y no el critico",
        "elementos": [(2, 12), (3, 15), (6, 25), (1, 1), (2, 1)],
        "capacidad": 6,
        "esperado": [(2, 12), (3, 15), (1, 1)],
    },
    {
        "nombre": "el greedy mejorado puede no ser optimo",
        "elementos": [(3, 5), (2, 3), (2, 3), (5, 1), (6, 1)],
        "capacidad": 4,
        "esperado": [(3, 5)],
        "optimo": [(2, 3), (2, 3)],
    },
]

if __name__ == "__main__":
    print(mochila(set_datos[0], 5))
    print(mochila(set_datos[1], 6))
    print(mochila(set_datos[2], 4))
