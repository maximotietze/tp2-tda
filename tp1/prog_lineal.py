"""Solucion de la mochila 0/1 mediante programacion lineal entera.

Cada elemento se representa con una variable binaria: vale 1 si el elemento
se incorpora a la mochila y 0 en caso contrario.
"""

import time

from pulp import PULP_CBC_CMD, LpMaximize, LpProblem, LpVariable, lpSum


def mochila(elementos, capacidad):
    """Devuelve una solucion optima para la mochila 0/1.

    Args:
        elementos: lista de tuplas ``(peso, beneficio)``.
        capacidad: peso maximo que puede soportar la mochila.

    Returns:
        Lista de elementos seleccionados, en el mismo orden que la entrada.

    Raises:
        RuntimeError: si el solver no encuentra una solucion optima.
        ValueError: si la capacidad o algun peso es negativo.
    """
    if capacidad < 0:
        raise ValueError("La capacidad no puede ser negativa")
    if any(peso < 0 for peso, _ in elementos):
        raise ValueError("Los pesos no pueden ser negativos")

    modelo = LpProblem("mochila_01", LpMaximize)
    seleccion = [
        LpVariable(f"seleccionar_{indice}", cat="Binary")
        for indice in range(len(elementos))
    ]

    modelo += lpSum(
        beneficio * seleccion[indice] for indice, (_, beneficio) in enumerate(elementos)
    )
    modelo += (
        lpSum(peso * seleccion[indice] for indice, (peso, _) in enumerate(elementos))
        <= capacidad
    )

    modelo.solve(PULP_CBC_CMD(msg=False))

    # El estado 1 es ``Optimal`` en las versiones soportadas de PuLP.
    if modelo.status != 1:
        raise RuntimeError(f"No se encontro una solucion optima: {modelo.status}")

    return [
        elemento
        for indice, elemento in enumerate(elementos)
        if seleccion[indice].value() == 1
    ]


datasets = {
    4: ([(5, 10), (3, 20), (4, 30), (5, 40)], 7),
    5: ([(2, 10), (3, 15), (4, 20), (5, 25), (6, 30)], 10),
    10: (
        [
            (2, 10),
            (3, 15),
            (4, 20),
            (5, 25),
            (6, 30),
            (7, 35),
            (8, 40),
            (9, 45),
            (10, 50),
            (4, 18),
        ],
        25,
    ),
    15: (
        [
            (2, 10),
            (3, 15),
            (4, 20),
            (5, 25),
            (6, 30),
            (7, 35),
            (8, 40),
            (9, 45),
            (10, 50),
            (4, 18),
            (5, 22),
            (6, 28),
            (7, 32),
            (3, 17),
            (8, 38),
        ],
        35,
    ),
    20: (
        [
            (2, 10),
            (3, 15),
            (4, 20),
            (5, 25),
            (6, 30),
            (7, 35),
            (8, 40),
            (9, 45),
            (10, 50),
            (4, 18),
            (5, 22),
            (6, 28),
            (7, 32),
            (3, 17),
            (8, 38),
            (9, 42),
            (2, 14),
            (5, 27),
            (7, 36),
            (4, 21),
        ],
        45,
    ),
    50: (
        [
            (2, 10),
            (3, 15),
            (4, 20),
            (5, 25),
            (6, 30),
            (7, 35),
            (8, 40),
            (9, 45),
            (10, 50),
            (4, 18),
            (5, 22),
            (6, 28),
            (7, 32),
            (3, 17),
            (8, 38),
            (9, 42),
            (2, 14),
            (5, 27),
            (7, 36),
            (4, 21),
            (6, 24),
            (8, 34),
            (3, 19),
            (10, 55),
            (5, 29),
            (7, 31),
            (4, 23),
            (9, 48),
            (2, 12),
            (6, 33),
            (8, 41),
            (5, 26),
            (3, 16),
            (10, 52),
            (7, 39),
            (4, 24),
            (6, 35),
            (9, 46),
            (2, 11),
            (8, 37),
            (5, 28),
            (3, 18),
            (7, 43),
            (4, 22),
            (10, 49),
            (6, 32),
            (8, 44),
            (5, 30),
            (9, 47),
            (3, 20),
        ],
        100,
    ),
    100: (
        [
            (2, 10),
            (3, 15),
            (4, 20),
            (5, 25),
            (6, 30),
            (7, 35),
            (8, 40),
            (9, 45),
            (10, 50),
            (4, 18),
            (5, 22),
            (6, 28),
            (7, 32),
            (3, 17),
            (8, 38),
            (9, 42),
            (2, 14),
            (5, 27),
            (7, 36),
            (4, 21),
            (6, 24),
            (8, 34),
            (3, 19),
            (10, 55),
            (5, 29),
            (7, 31),
            (4, 23),
            (9, 48),
            (2, 12),
            (6, 33),
            (8, 41),
            (5, 26),
            (3, 16),
            (10, 52),
            (7, 39),
            (4, 24),
            (6, 35),
            (9, 46),
            (2, 11),
            (8, 37),
            (5, 28),
            (3, 18),
            (7, 43),
            (4, 22),
            (10, 49),
            (6, 32),
            (8, 44),
            (5, 30),
            (9, 47),
            (3, 20),
            (4, 26),
            (7, 38),
            (9, 51),
            (2, 13),
            (6, 29),
            (8, 45),
            (5, 31),
            (3, 21),
            (10, 54),
            (7, 34),
            (4, 19),
            (6, 37),
            (9, 43),
            (2, 15),
            (8, 39),
            (5, 24),
            (3, 14),
            (7, 41),
            (10, 56),
            (4, 28),
            (6, 31),
            (9, 49),
            (2, 16),
            (8, 46),
            (5, 27),
            (3, 22),
            (7, 40),
            (4, 25),
            (10, 53),
            (6, 36),
            (9, 44),
            (2, 17),
            (8, 42),
            (5, 32),
            (3, 19),
            (7, 37),
            (4, 23),
            (10, 51),
            (6, 34),
            (9, 50),
        ],
        200,
    ),
}


if __name__ == "__main__":
    for n, (elementos, capacidad) in datasets.items():
        inicio = time.time()

        solucion = mochila(elementos, capacidad)

        fin = time.time()

        print(f"n = {n}")
        print(f"Capacidad = {capacidad}")
        print(f"Solucion = {solucion}")
        print(f"Tiempo = {fin - inicio:.6f} segundos")
        print("-" * 40)
