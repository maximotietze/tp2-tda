import time


def bt(elementos, w):
    _, solucion = bt_rec(elementos, 0, 0, [], 0, [], w, 0)
    return solucion


def es_valido(suma_pesos_parcial, nuevo, w):
    return suma_pesos_parcial + nuevo[0] <= w


def bt_rec(
    elementos,
    suma_valores_parcial,
    suma_pesos_parcial,
    sol_parcial,
    suma_valores_total,
    sol_total,
    w,
    indice,
):
    if indice == len(elementos):
        if suma_valores_parcial > suma_valores_total:
            return suma_valores_parcial, sol_parcial[:]
        return suma_valores_total, sol_total

    if es_valido(suma_pesos_parcial, elementos[indice], w):
        sol_parcial.append(elementos[indice])
        suma_valores_parcial += elementos[indice][1]
        suma_pesos_parcial += elementos[indice][0]
        suma_valores_total, sol_total = bt_rec(
            elementos,
            suma_valores_parcial,
            suma_pesos_parcial,
            sol_parcial,
            suma_valores_total,
            sol_total,
            w,
            indice + 1,
        )
        sol_parcial.pop()
        suma_valores_parcial -= elementos[indice][1]
        suma_pesos_parcial -= elementos[indice][0]
    return bt_rec(
        elementos,
        suma_valores_parcial,
        suma_pesos_parcial,
        sol_parcial,
        suma_valores_total,
        sol_total,
        w,
        indice + 1,
    )


if __name__ == "__main__":

    # Set 1 - Verificar correctitud del algoritmo
    set_datos_1 = [
        [(5, 10), (3, 20), (4, 30), (2, 10), (1, 40)],
        [
            (5, 10),
            (3, 20),
            (4, 30),
            (5, 40),
            (6, 20),
            (2, 10),
            (3, 80),
            (6, 70),
            (12, 90),
            (15, 100),
            (5, 50),
            (1, 40),
        ],
        [
            (5, 10),
            (3, 20),
            (4, 30),
            (5, 40),
            (6, 20),
            (2, 10),
            (67, 40),
            (3, 80),
            (6, 70),
            (12, 90),
            (15, 100),
            (5, 50),
            (1, 40),
            (4, 60),
            (8, 75),
            (2, 25),
            (10, 110),
            (7, 85),
            (3, 35),
            (9, 95),
        ],
    ]

    # Set 2 - Conjuntos sin Poda
    set_datos_2 = [
        [(2, 10), (1, 20), (3, 30), (2, 40), (4, 20)],
        [
            (2, 10),
            (1, 20),
            (3, 30),
            (2, 40),
            (4, 20),
            (1, 10),
            (5, 40),
            (3, 80),
            (2, 70),
            (4, 90),
            (5, 100),
            (2, 50),
        ],
        [
            (2, 10),
            (1, 20),
            (3, 30),
            (2, 40),
            (4, 20),
            (1, 10),
            (5, 40),
            (3, 80),
            (2, 70),
            (4, 90),
            (5, 100),
            (2, 50),
            (1, 40),
            (3, 60),
            (2, 30),
            (4, 80),
            (1, 25),
            (3, 70),
            (2, 45),
            (5, 90),
        ],
    ]
    # Set 3 - Conjunto con Poda masiva
    set_datos_3 = [
        [(50, 10), (60, 20), (45, 30), (80, 40), (55, 20)],
        [
            (50, 10),
            (60, 20),
            (45, 30),
            (80, 40),
            (55, 20),
            (70, 10),
            (67, 40),
            (90, 80),
            (75, 70),
            (100, 90),
            (85, 100),
            (60, 50),
        ],
        [
            (50, 10),
            (60, 20),
            (45, 30),
            (80, 40),
            (55, 20),
            (70, 10),
            (67, 40),
            (90, 80),
            (75, 70),
            (100, 90),
            (85, 100),
            (60, 50),
            (95, 40),
            (70, 60),
            (80, 75),
            (65, 25),
            (110, 110),
            (85, 85),
            (55, 35),
            (95, 95),
        ],
    ]

    tiempo1 = time.time()
    print(bt(set_datos_1[0], 14))
    print(bt(set_datos_1[1], 200))
    print(bt(set_datos_1[2], 10))

    tiempo2 = time.time()
    print(tiempo2 - tiempo1)
