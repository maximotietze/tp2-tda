import ast
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from exactos_tp1 import backtracking, fuerza_bruta, programacion_entera, solver_cbc
from mochila import dinamica_capacidad
from test_mochila import optimo_exhaustivo


class ExactosTP1Test(unittest.TestCase):
    def test_fb_bt_con_oraculo(self):
        rng = Random(42)
        casos = [([], 0), ([(1, 0)], 2), ([(2, 3), (2, 3)], 4),
                 ([(10, 100)], 3)]
        casos += [([(rng.randint(1, 20), rng.randint(0, 40))
                    for _ in range(rng.randint(1, 10))], rng.randint(0, 40))
                  for _ in range(60)]
        for elementos, capacidad in casos:
            esperado = optimo_exhaustivo(elementos, capacidad)
            for funcion in (fuerza_bruta, backtracking):
                solucion = funcion(elementos, capacidad)
                self.assertEqual(solucion.beneficio, esperado)
                self.assertLessEqual(solucion.peso, capacidad)
                self.assertEqual(len(solucion.indices), len(set(solucion.indices)))
                self.assertEqual(solucion.beneficio, sum(elementos[i][1] for i in solucion.indices))

    def test_regresion_fb_bt_originales_sin_ejecutar_demos(self):
        carpeta = Path(__file__).resolve().parents[2] / "tp1"
        if not carpeta.exists():
            self.skipTest("TP1 no incluido en la entrega autónoma")
        for archivo, nombre, funcion in [("fb.py", "fuerza_bruta", fuerza_bruta),
                                         ("bt.py", "bt", backtracking)]:
            # fb.py ejecuta demos al importarse; se cargan sólo sus funciones.
            arbol = ast.parse((carpeta / archivo).read_text())
            arbol.body = [nodo for nodo in arbol.body if isinstance(nodo, ast.FunctionDef)]
            espacio = {}
            exec(compile(arbol, str(carpeta / archivo), "exec"), espacio)
            rng = Random(2026)
            for _ in range(30):
                elementos = [(rng.randint(1, 15), rng.randint(0, 30)) for _ in range(8)]
                capacidad = rng.randint(0, 40)
                referencia = sum(p for _, p in espacio[nombre](elementos, capacidad))
                self.assertEqual(funcion(elementos, capacidad).beneficio, referencia)

    def test_entera_con_pd(self):
        try:
            solver_cbc()
        except RuntimeError as error:
            self.skipTest(str(error))
        rng = Random(7)
        casos = [([], 0), ([(2, 0), (3, 0)], 4), ([(10, 30)], 0),
                 ([(2, 3), (2, 3)], 4)]
        casos += [([(rng.randint(1, 30), rng.randint(0, 80)) for _ in range(12)],
                   rng.randint(0, 80)) for _ in range(15)]
        for elementos, capacidad in casos:
            solucion = programacion_entera(elementos, capacidad)
            self.assertEqual(solucion.beneficio, dinamica_capacidad(elementos, capacidad).beneficio)
            self.assertLessEqual(solucion.peso, capacidad)

    def test_validacion(self):
        for funcion in (fuerza_bruta, backtracking, programacion_entera):
            with self.assertRaises(ValueError):
                funcion([(0, 3)], 1)


if __name__ == "__main__":
    unittest.main()
