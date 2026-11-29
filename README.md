# TP2 - Teoria de Algoritmos - Problema de la Mochila

Lenguaje: Python 3. Solo hace falta instalar **PuLP** (lo usa la programacion lineal del TP1):

```bash
python3 -m pip install -r requirements.txt
```

Todos los programas se ejecutan **desde esta carpeta** (para que encuentren `datos/` y `resultados/`):

| Archivo | Que hace | Ejecucion |
|---|---|---|
| `problema1.py` | Sahni (1975) + cota de relajacion lineal + cota de Martello y Toth + optimo exacto (PD) | `python3 problema1.py` |
| `problema2.py` | Esquema de aproximacion arbitrariamente bueno (epsilon parametrizable) | `python3 problema2.py` |
| `problema3.py` | Algoritmo randomizado (Sahni randomizado, Monte Carlo) vs. Greedy y PD | `python3 problema3.py` |
| `problema4.py` | Comparacion de tiempos de todos los algoritmos del TP1 y TP2 | `python3 problema4.py` |
| `crear_mochila.py` | Genera los sets de datos de `datos/` | `python3 crear_mochila.py` |

Los elementos son tuplas `(peso, beneficio)`, igual que en el TP1.

## Carpetas

- `tp1/`: algoritmos del TP1 (fuerza bruta, backtracking, greedy, PD, PL). Son los del TP1 sin cambios,
  salvo `fb.py`, al que se le agrego el `if __name__ == "__main__"` para poder importarlo.
- `datos/`: sets de datos. Formato: primera linea la capacidad, despues `peso,beneficio` por linea.
  - `aleatoriaN.txt`: pesos 1-200, beneficios 1-1000, capacidad `N*50`.
  - `correlacionadaN.txt`: pesos 1-200, beneficio = peso + 100, capacidad `N*50` (instancias dificiles para greedy).
- `informe/`: fuentes LaTeX del informe (`main.tex`) y `generar_graficos_y_tablas.py`, que arma los gráficos y las tablas a partir de `resultados/`.
  `informe_overleaf.zip` tiene todo lo necesario para compilarlo en Overleaf.
- `resultados/`: salida de cada problema (`.csv` con los datos y `_salida.txt` con lo que se imprimio por pantalla).

## Parametros

- `problema1.py`: `valores_k` (k de Sahni) y `n_max_k2` (con k=2 es O(n^3), no se corre para n=1000).
- `problema2.py`: `epsilones` (lista de valores de epsilon a probar).
- `problema3.py`: `intentos` (5*n) y `k_max` (tamanio maximo de la base). Semilla fija con `random.seed(2026)`.
- `problema4.py`: `K_SAHNI`, `EPSILON`, `K_MAX` y el n maximo de cada algoritmo en la lista `algoritmos`.
