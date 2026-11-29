import time


def fuerza_bruta(elementos, w):
    _, solucion = fuerza_bruta_rec(elementos, 0, 0, [], 0, [], w, 0)
    return solucion


def fuerza_bruta_rec(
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
        if suma_pesos_parcial <= w and suma_valores_parcial > suma_valores_total:
            return suma_valores_parcial, sol_parcial[:]
        return suma_valores_total, sol_total

    sol_parcial.append(elementos[indice])
    suma_valores_total, sol_total = fuerza_bruta_rec(
        elementos,
        suma_valores_parcial + elementos[indice][1],
        suma_pesos_parcial + elementos[indice][0],
        sol_parcial,
        suma_valores_total,
        sol_total,
        w,
        indice + 1,
    )
    sol_parcial.pop()
    return fuerza_bruta_rec(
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
    print(fuerza_bruta(set_datos_1[0], 14))
    tiempo1 = time.time()
    tiempo2 = time.time()
    print(tiempo2 - tiempo1)

    print(fuerza_bruta(set_datos_1[1], 200))
    tiempo3 = time.time()
    tiempo4 = time.time()
    print(tiempo4 - tiempo3)

    print(fuerza_bruta(set_datos_1[2], 10))
    tiempo5 = time.time()
    tiempo6 = time.time()
    print(tiempo6 - tiempo5)
