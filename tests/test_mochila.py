"""Pruebas con oráculo exhaustivo independiente y regresión contra TP1."""

import importlib.util
import itertools
from pathlib import Path
from random import Random
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mochila import (aproximacion_escalado, cotas, dinamica_capacidad, escalados,
                     greedy, parsear_epsilon, randomizado, sahni)
from resolver import leer_instancia


def optimo_exhaustivo(elementos, capacidad):
    return max(sum(p for (_, p), elegido in zip(elementos, mascara) if elegido)
               for mascara in itertools.product([False, True], repeat=len(elementos))
               if sum(w for (w, _), elegido in zip(elementos, mascara) if elegido) <= capacidad)


class MochilaTest(unittest.TestCase):
    def verificar(self, elementos, capacidad):
        original = list(elementos)
        optimo = optimo_exhaustivo(elementos, capacidad)
        lineal, mt = cotas(elementos, capacidad)
        self.assertLessEqual(optimo, mt)
        self.assertLessEqual(mt, lineal)
        self.assertEqual(dinamica_capacidad(elementos, capacidad).beneficio, optimo)
        algoritmos = [greedy(elementos, capacidad)]
        for k in (0, 1, 2, 3):
            solucion = sahni(elementos, capacidad, k)
            self.assertGreaterEqual(solucion.beneficio * (k + 1), k * optimo)
            algoritmos.append(solucion)
        for epsilon in ("1", "1/2", "1/5"):
            solucion = aproximacion_escalado(elementos, capacidad, epsilon)
            self.assertGreaterEqual((1 + parsear_epsilon(epsilon)) * solucion.beneficio, optimo)
            algoritmos.append(solucion)
        aleatoria = randomizado(elementos, capacidad, 30, 17)
        self.assertGreaterEqual(aleatoria.beneficio, algoritmos[0].beneficio)
        self.assertEqual(aleatoria, randomizado(elementos, capacidad, 30, 17))
        algoritmos.append(aleatoria)
        for solucion in algoritmos:
            self.assertEqual(len(solucion.indices), len(set(solucion.indices)))
            self.assertTrue(all(0 <= i < len(elementos) for i in solucion.indices))
            self.assertEqual(solucion.peso, sum(elementos[i][0] for i in solucion.indices))
            self.assertEqual(solucion.beneficio, sum(elementos[i][1] for i in solucion.indices))
            self.assertLessEqual(solucion.peso, capacidad)
            self.assertLessEqual(solucion.beneficio, optimo)
        self.assertEqual(elementos, original)

    def test_bordes(self):
        for elementos, capacidad in [
            ([], 0), ([], 10), ([(1, 2)], 0), ([(20, 100)], 10),
            ([(1, 0), (2, 0)], 3), ([(2, 4)], 2),
            ([(2, 3), (2, 3), (2, 3)], 4),
            ([(3, 5), (2, 3), (2, 3), (5, 1), (6, 1)], 4),
            ([(2, 5), (3, 6)], 4),  # crítico último
            ([(1, 8), (5, 30), (1, 4), (1, 3), (1, 2)], 5),
            ([(10, 10**30), (3, 7), (2, 5)], 5),
        ]:
            with self.subTest(elementos=elementos, capacidad=capacidad):
                self.verificar(elementos, capacidad)

    def test_aleatorios_con_oraculo(self):
        rng = Random(2026)
        for _ in range(160):
            elementos = [(rng.randint(1, 15), rng.randint(0, 40))
                         for _ in range(rng.randint(0, 9))]
            self.verificar(elementos, rng.randint(0, 35))

    def test_dominio_pequeno_exhaustivo(self):
        for elementos in itertools.product([(1, 1), (2, 3), (3, 4)], repeat=4):
            for capacidad in range(7):
                self.verificar(list(elementos), capacidad)

    def test_escalado_hacia_arriba(self):
        indices, valores = escalados([(1, 1), (1, 10), (100, 100000)], 2, "1/2")
        self.assertEqual(indices, [0, 1])
        self.assertEqual(valores, [1, 8])

    def test_entradas_invalidas(self):
        for elementos, capacidad in [([(0, 3)], 4), ([(-1, 2)], 4),
                                     ([(1, -1)], 4), ([(1.5, 3)], 4), ([], -1)]:
            for funcion in (greedy, dinamica_capacidad, sahni, cotas,
                            aproximacion_escalado, randomizado):
                with self.assertRaises(ValueError):
                    funcion(elementos, capacidad)
        for epsilon in ("0", "-1", "2", "0.3", "abc", "1/0"):
            with self.assertRaises(ValueError):
                aproximacion_escalado([], 0, epsilon)
        with self.assertRaises(ValueError):
            sahni([], 0, -1)
        with self.assertRaises(ValueError):
            randomizado([], 0, -1)

    def test_reinicios_y_k_monotonos(self):
        elementos = [(3, 5), (2, 3), (2, 3), (5, 1), (6, 1)]
        self.assertEqual(randomizado(elementos, 4, 0), greedy(elementos, 4))
        beneficios = [randomizado(elementos, 4, r, 5).beneficio for r in (0, 1, 5, 20)]
        self.assertEqual(beneficios, sorted(beneficios))
        beneficios = [sahni(elementos, 4, k).beneficio for k in range(6)]
        self.assertEqual(beneficios, sorted(beneficios))
        self.assertEqual(beneficios[-1], optimo_exhaustivo(elementos, 4))

    def test_no_modifica_rng_global(self):
        estado = random.getstate()
        randomizado([(3, 5), (2, 3), (2, 3)], 4, 20, 11)
        self.assertEqual(estado, random.getstate())

    def test_formato_tp1(self):
        elementos, capacidad = leer_instancia(Path(__file__).parents[1] / "datos" / "ejemplo.txt")
        self.assertEqual(capacidad, 4)
        self.assertEqual(dinamica_capacidad(elementos, capacidad).beneficio, 6)

    def test_regresion_tp1_si_esta_disponible(self):
        carpeta = Path(__file__).resolve().parents[2] / "tp1"
        if not carpeta.exists():
            self.skipTest("TP1 no incluido en la entrega autónoma")
        for archivo, funcion in [("greedy.py", greedy), ("prog_dinamica_trad.py", dinamica_capacidad)]:
            spec = importlib.util.spec_from_file_location("referencia", carpeta / archivo)
            modulo = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modulo)
            rng = Random(11)
            for _ in range(40):
                elementos = [(rng.randint(1, 15), rng.randint(0, 30)) for _ in range(8)]
                capacidad = rng.randint(0, 40)
                esperado = sum(p for _, p in modulo.mochila(elementos, capacidad))
                self.assertEqual(funcion(elementos, capacidad).beneficio, esperado)


if __name__ == "__main__":
    unittest.main()
