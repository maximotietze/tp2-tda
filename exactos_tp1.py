"""Métodos exactos adicionales del TP1, adaptados a índices y sin código de demo."""

from mochila import _solucion, validar


def _enumerar(elementos, capacidad, podar):
    validar(elementos, capacidad)
    mejor, beneficio_mejor = None, 0

    def visitar(i, peso, beneficio, cadena):
        nonlocal mejor, beneficio_mejor
        if i == len(elementos):
            if peso <= capacidad and beneficio > beneficio_mejor:
                mejor, beneficio_mejor = cadena, beneficio
            return
        w, p = elementos[i]
        # Fuerza bruta valida sólo en hojas; BT poda únicamente por capacidad,
        # como el TP1. No se incorpora una poda adicional por beneficio.
        if not podar or peso + w <= capacidad:
            visitar(i + 1, peso + w, beneficio + p, (i, cadena))
        visitar(i + 1, peso, beneficio, cadena)

    # Cadena persistente: guardar una mejora cuesta O(1), sin copiar O(n)
    # índices en cada hoja. Sólo la ruta activa y la mejor quedan vivas.
    visitar(0, 0, 0, None)
    indices = []
    while mejor is not None:
        i, mejor = mejor
        indices.append(i)
    return _solucion(elementos, reversed(indices))


def fuerza_bruta(elementos, capacidad):
    """Árbol binario completo: O(2^n) tiempo y O(n) espacio auxiliar."""
    return _enumerar(elementos, capacidad, podar=False)


def backtracking(elementos, capacidad):
    """Poda por capacidad del TP1: O(2^n) peor caso, O(n) espacio auxiliar."""
    return _enumerar(elementos, capacidad, podar=True)


def solver_cbc():
    """Dependencia opcional: no hace falta PuLP para los ejercicios 1--3."""
    try:
        from pulp import PULP_CBC_CMD
    except ImportError as error:
        raise RuntimeError("Instalar PuLP: python -m pip install -r requirements.txt") from error
    solver = PULP_CBC_CMD(msg=False, threads=1)
    if not solver.available():
        raise RuntimeError("PuLP está instalado pero no se encuentra el ejecutable CBC.")
    return solver


def programacion_entera(elementos, capacidad):
    """Mismo modelo binario del TP1. Incluye construir modelo e invocar CBC."""
    validar(elementos, capacidad)
    if not elementos:
        return _solucion(elementos, [])
    solver = solver_cbc()
    from pulp import LpMaximize, LpProblem, LpStatusOptimal, LpVariable, lpSum

    modelo = LpProblem("mochila_01", LpMaximize)
    variables = [LpVariable(f"seleccionar_{i}", cat="Binary") for i in range(len(elementos))]
    modelo += lpSum(p * variables[i] for i, (_, p) in enumerate(elementos))
    modelo += lpSum(w * variables[i] for i, (w, _) in enumerate(elementos)) <= capacidad
    modelo.solve(solver)
    if modelo.status != LpStatusOptimal:
        raise RuntimeError(f"CBC no certificó optimalidad: estado {modelo.status}.")
    solucion = _solucion(elementos, [i for i, x in enumerate(variables)
                                    if x.value() is not None and x.value() > 0.5])
    if solucion.peso > capacidad:
        raise RuntimeError("La solución del solver viola la capacidad entera.")
    return solucion
