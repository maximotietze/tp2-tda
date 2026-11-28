"""Mochila 0/1: algoritmos y cotas de los ejercicios 1--3.

Los objetos son pares (peso, beneficio) de enteros, con peso > 0 y
beneficio >= 0. Las soluciones identifican posiciones de la entrada (base 0).
No se modifica la entrada ni el estado aleatorio global.
"""

from dataclasses import dataclass
from fractions import Fraction
from functools import cmp_to_key
from itertools import combinations
from random import Random


@dataclass(frozen=True)
class Solucion:
    indices: tuple[int, ...]
    peso: int
    beneficio: int


def validar(elementos, capacidad):
    if type(capacidad) is not int or capacidad < 0:
        raise ValueError("La capacidad debe ser un entero no negativo.")
    for peso, beneficio in elementos:
        if type(peso) is not int or peso <= 0:
            raise ValueError("Los pesos deben ser enteros positivos.")
        if type(beneficio) is not int or beneficio < 0:
            raise ValueError("Los beneficios deben ser enteros no negativos.")


def _factibles(elementos, capacidad):
    """Mantiene índices originales; elimina objetos imposibles o sin beneficio."""
    return [i for i, (w, p) in enumerate(elementos) if w <= capacidad and p > 0]


def _ordenados(elementos, indices):
    # Productos cruzados: no se pierde precisión con cocientes muy próximos.
    def comparar(i, j):
        wi, pi = elementos[i]
        wj, pj = elementos[j]
        diferencia = pi * wj - pj * wi
        return -1 if diferencia > 0 else 1 if diferencia < 0 else 0

    return sorted(indices, key=cmp_to_key(comparar))


def _solucion(elementos, indices):
    indices = tuple(indices)
    return Solucion(indices, sum(elementos[i][0] for i in indices),
                    sum(elementos[i][1] for i in indices))


def greedy(elementos, capacidad):
    """Variante del TP1: completar y comparar con el primer crítico factible."""
    validar(elementos, capacidad)
    orden = _ordenados(elementos, _factibles(elementos, capacidad))
    elegidos, peso, beneficio = [], 0, 0
    critico = None
    for i in orden:
        w, p = elementos[i]
        if peso + w <= capacidad:
            elegidos.append(i)
            peso += w
            beneficio += p
        elif critico is None:
            critico = i
    if critico is not None and elementos[critico][1] > beneficio:
        return _solucion(elementos, [critico])
    return _solucion(elementos, elegidos)


def dinamica_capacidad(elementos, capacidad):
    """PD tradicional del TP1, con índices y reconstrucción. O(nW) tiempo/espacio."""
    validar(elementos, capacidad)
    tabla = [[0] * (capacidad + 1)]
    for w, p in elementos:
        anterior = tabla[-1]
        fila = anterior.copy()
        for c in range(w, capacidad + 1):
            fila[c] = max(anterior[c], anterior[c - w] + p)
        tabla.append(fila)
    elegidos, c = [], capacidad
    for i in range(len(elementos), 0, -1):
        if tabla[i][c] != tabla[i - 1][c]:
            elegidos.append(i - 1)
            c -= elementos[i - 1][0]
    return _solucion(elementos, elegidos)


def sahni(elementos, capacidad, k=2):
    """Enumera conjuntos forzados de hasta k elementos y completa por densidad."""
    validar(elementos, capacidad)
    if type(k) is not int or k < 0:
        raise ValueError("k debe ser un entero no negativo.")
    orden = _ordenados(elementos, _factibles(elementos, capacidad))
    mejor = _solucion(elementos, [])
    for tamano in range(min(k, len(orden)) + 1):
        for conjunto in combinations(orden, tamano):
            peso = sum(elementos[i][0] for i in conjunto)
            if peso > capacidad:
                continue
            forzados = set(conjunto)
            elegidos = list(conjunto)
            for i in orden:
                if i not in forzados and peso + elementos[i][0] <= capacidad:
                    elegidos.append(i)
                    peso += elementos[i][0]
            candidata = _solucion(elementos, elegidos)
            if candidata.beneficio > mejor.beneficio:
                mejor = candidata
    return mejor


def cotas(elementos, capacidad):
    """Devuelve (relajación lineal exacta como Fraction, Martello--Toth entero).

    Se aplica la fórmula U2 de clase. Si no hay crítico, ambas son exactas.
    Si el crítico es el último, excluirlo deja sólo el prefijo.
    """
    validar(elementos, capacidad)
    orden = _ordenados(elementos, _factibles(elementos, capacidad))
    peso, beneficio = 0, 0
    for s, i in enumerate(orden):
        w, p = elementos[i]
        if peso + w <= capacidad:
            peso += w
            beneficio += p
            continue
        residual = capacidad - peso
        lineal = Fraction(beneficio) + Fraction(residual * p, w)
        excluir = beneficio
        if s + 1 < len(orden):
            wn, pn = elementos[orden[s + 1]]
            excluir += (residual * pn) // wn
        # Tras eliminar pesos > W, el primer objeto siempre entra: s >= 1.
        wa, pa = elementos[orden[s - 1]]
        incluir = beneficio + (p * wa - (w - residual) * pa) // wa
        return lineal, max(excluir, incluir)
    return Fraction(beneficio), beneficio


def parsear_epsilon(epsilon):
    """Acepta '0.2', '1/5', Fraction o número; evita error de redondeo binario."""
    try:
        valor = Fraction(str(epsilon))
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError("Épsilon debe ser una fracción positiva, por ejemplo 1/5.") from error
    if not 0 < valor <= 1 or (1 / valor).denominator != 1:
        raise ValueError("Se requiere 0 < épsilon <= 1 y 1/épsilon entero (como en clase).")
    return valor


def escalados(elementos, capacidad, epsilon):
    """Índices y beneficios ceil(p/b), con b = epsilon*pmax/(2m)."""
    validar(elementos, capacidad)
    epsilon = parsear_epsilon(epsilon)
    indices = _factibles(elementos, capacidad)
    if not indices:
        return [], []
    m = len(indices)
    pmax = max(elementos[i][1] for i in indices)
    a, d = epsilon.numerator, epsilon.denominator
    divisor = a * pmax
    valores = [(2 * m * d * elementos[i][1] + divisor - 1) // divisor
               for i in indices]
    return indices, valores


def aproximacion_escalado(elementos, capacidad, epsilon="1/5"):
    """FPTAS de clase: redondeo hacia ARRIBA y PD por beneficio mínimo peso.

    Se almacenan pesos en O(S), y decisiones en O(mS) bytes para reconstruir.
    S = sum(ceil(p/b)); tiempo O(mS), a lo sumo O(n^3/epsilon).
    """
    indices, valores = escalados(elementos, capacidad, epsilon)
    if not indices:
        return _solucion(elementos, [])
    total = sum(valores)
    infinito = capacidad + 1
    pesos = [infinito] * (total + 1)
    pesos[0] = 0
    decisiones = []
    alcanzable = 0
    for i, valor in zip(indices, valores):
        w = elementos[i][0]
        tomar = bytearray(total + 1)
        alcanzable += valor
        for v in range(alcanzable, valor - 1, -1):
            candidato = pesos[v - valor] + w
            if candidato < pesos[v]:
                pesos[v] = candidato
                tomar[v] = 1
        decisiones.append(tomar)
    v = next(v for v in range(total, -1, -1) if pesos[v] <= capacidad)
    elegidos = []
    for j in range(len(indices) - 1, -1, -1):
        if decisiones[j][v]:
            elegidos.append(indices[j])
            v -= valores[j]
    return _solucion(elementos, elegidos)


def randomizado(elementos, capacidad, repeticiones=100, semilla=0):
    """Mejor de greedy y R construcciones con permutaciones uniformes."""
    validar(elementos, capacidad)
    if type(repeticiones) is not int or repeticiones < 0:
        raise ValueError("Las repeticiones deben ser un entero no negativo.")
    mejor = greedy(elementos, capacidad)
    orden = _factibles(elementos, capacidad)
    rng = Random(semilla)
    for _ in range(repeticiones):
        rng.shuffle(orden)
        elegidos, peso = [], 0
        for i in orden:
            if peso + elementos[i][0] <= capacidad:
                elegidos.append(i)
                peso += elementos[i][0]
        candidata = _solucion(elementos, elegidos)
        if candidata.beneficio > mejor.beneficio:
            mejor = candidata
    return mejor
