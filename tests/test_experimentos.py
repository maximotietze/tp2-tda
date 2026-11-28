import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experimentos import generar, modelo
from resolver import leer_instancia

RAIZ = Path(__file__).resolve().parents[1]


class ExperimentosTest(unittest.TestCase):
    def test_modelos(self):
        self.assertEqual(modelo("fb", 8, 100, ""), 256)
        self.assertEqual(modelo("bt", 8, 100, ""), 256)
        self.assertEqual(modelo("entera", 8, 100, ""), "")
        self.assertEqual(modelo("escalado", 10, 100, "1/5"), 5000)

    def test_resultados_publicados(self):
        for subcarpeta, datos in [("", "generados"), ("ejercicio4", "ejercicio4")]:
            carpeta = RAIZ / "resultados" / subcarpeta
            if not (carpeta / "mediciones.csv").exists():
                self.skipTest("Resultados aún no generados")
            entorno = json.loads((carpeta / "entorno.json").read_text())
            cache = {}
            with (carpeta / "mediciones.csv").open() as archivo:
                filas = list(csv.DictReader(archivo))
            self.assertEqual(len(filas), entorno["cantidad_mediciones"])
            for fila in filas:
                nombre = fila["instancia"]
                if nombre not in cache:
                    ruta = RAIZ / "datos" / datos / nombre
                    cache[nombre] = leer_instancia(ruta)
                    self.assertEqual(hashlib.sha256(ruta.read_bytes()).hexdigest(),
                                     entorno["datasets_sha256"][nombre])
                    self.assertEqual(cache[nombre],
                                     generar(int(fila["n"]), fila["familia"], int(fila["semilla_datos"])))
                elementos, capacidad = cache[nombre]
                indices = json.loads(fila["indices"])
                self.assertEqual(len(indices), len(set(indices)))
                self.assertTrue(all(0 <= i < len(elementos) for i in indices))
                self.assertEqual(sum(elementos[i][0] for i in indices), int(fila["peso"]))
                self.assertLessEqual(int(fila["peso"]), capacidad)
                self.assertEqual(sum(elementos[i][1] for i in indices), int(fila["beneficio"]))
                self.assertLessEqual(int(fila["beneficio"]), int(fila["optimo"]))
                self.assertLessEqual(int(fila["optimo"]), int(fila["cota_martello_toth"]))
                self.assertLessEqual(int(fila["cota_martello_toth"]), Fraction(fila["cota_lineal"]))
                self.assertGreater(float(fila["tiempo_ms"]), 0)
                if fila["algoritmo"] in ("fb", "bt", "pd", "entera"):
                    self.assertEqual(fila["beneficio"], fila["optimo"])

    def test_rango_comun_y_omisiones(self):
        carpeta = RAIZ / "resultados" / "ejercicio4"
        if not (carpeta / "entorno.json").exists():
            self.skipTest("Ejercicio 4 aún no medido")
        entorno = json.loads((carpeta / "entorno.json").read_text())
        limite = entorno["parametros"]["max_exponenciales"]
        por_instancia = {}
        with (carpeta / "mediciones.csv").open() as archivo:
            for fila in csv.DictReader(archivo):
                por_instancia.setdefault((fila["instancia"], int(fila["n"])), set()).add(fila["algoritmo"])
        ocho = {"fb", "bt", "greedy", "pd", "entera", "sahni", "escalado", "randomizado"}
        omitidas = {o["instancia"] for o in entorno["omisiones"]}
        for (instancia, n), algoritmos in por_instancia.items():
            self.assertEqual(algoritmos, ocho if n <= limite else ocho - {"fb", "bt"})
            self.assertEqual(instancia in omitidas, n > limite)


if __name__ == "__main__":
    unittest.main()
