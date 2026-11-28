# TP2 — Mochila (ejercicios 1–4)

Implementación en Python e informe en LaTeX con **los cuatro ejercicios**.
Queda pendiente la sección de IA escrita manualmente por el grupo.
La carátula toma los integrantes y padrones del TP1: verificar antes de entregar.

## Ejecutar

Python **3.10+**. Los algoritmos de los ejercicios 1–3, fuerza bruta y
backtracking no necesitan dependencias externas. Para PLE se necesita PuLP
y CBC; para gráficos, NumPy y Matplotlib. Desde esta carpeta:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

PuLP <4 incluye CBC en las distribuciones habituales; los scripts comprueban
su disponibilidad antes de medir. Las pruebas de PLE se omiten si no está
instalado, pero los experimentos del ejercicio 4 lo exigen.

```bash
python -m unittest discover -s tests -v
python resolver.py datos/ejemplo.txt
python resolver.py datos/ejemplo.txt --algoritmo sahni --k 2
python resolver.py datos/ejemplo.txt --algoritmo escalado --epsilon 1/5
python resolver.py datos/ejemplo.txt --algoritmo randomizado --repeticiones 100 --semilla 0
python resolver.py datos/ejemplo.txt --algoritmo ocho
python resolver.py datos/ejemplo.txt --algoritmo entera
```

Formato de entrada (compatible con TP1):

```text
4
3,5
2,3
2,3
5,1
6,1
```

Primera línea: capacidad entera no negativa. Resto: `peso,beneficio`, con
peso entero positivo y beneficio entero no negativo. Se admiten líneas
vacías. Objetos duplicados son objetos distintos. La salida JSON incluye
índices **base cero**, beneficio original, peso, tiempo en milisegundos y cotas.
La cota lineal es una cadena racional exacta, como `"13/2"`.

Épsilon debe cumplir `0 < ε <= 1` y `1/ε` entero, como en las diapositivas.
Se admite `0.2` o `1/5`. El esquema redondea **hacia arriba** los beneficios,
no modifica los pesos y reporta el beneficio original.
`todos` compara los cinco métodos de los ejercicios 1–3; `ocho` agrega
fuerza bruta (`fb`), backtracking (`bt`) y programación entera (`entera`).
FB/BT rechazan entradas con más de 20 objetos salvo que se aumente
explícitamente `--max-exponenciales`.

## Reproducir experimentos y gráficos

```bash
python -m pip install -r requirements.txt
python experimentos.py
python graficar.py
```

Configuración predeterminada: tamaños 12, 24, 36, 48 y 72; tres familias;
dos instancias por familia/tamaño; tres mediciones después de calentamiento;
Sahni con k=1,2; escalado con ε=1/2,1/5,1/10; randomizado con 10 y 100
reinicios, cinco semillas por configuración. **Puede tardar varios minutos.**
Ejecutar sin otras cargas intensivas para reducir interferencias.

Prueba rápida en carpetas separadas para no reemplazar los resultados del informe:

```bash
python experimentos.py --tamanos 8 12 --instancias 1 --mediciones 2 --semillas-random 2 --salida resultados_rapidos --datos datos_rapidos
python graficar.py --resultados resultados_rapidos --salida graficos_rapidos
```

- `datos/generados/`: instancias utilizadas, semillas en sus nombres.
- `resultados/mediciones.csv`: cada medición, beneficio, peso, índices, óptimo,
  parámetros, cotas y modelo de ajuste.
- `resultados/resumen.csv`: mediana temporal por instancia/configuración/semilla.
- `resultados/dispersion_randomizado.csv`: variación de calidad entre semillas.
- `resultados/entorno.json`: entorno, parámetros, protocolo, fechas y SHA-256 de datasets.
- `resultados/ajustes.json`: coeficientes, R² y puntos medidos/ajustados.
- `informe/generado/`: tablas LaTeX y gráficos producidos desde el CSV.

Los tiempos incluyen preprocesamiento y reconstrucción, pero excluyen E/S,
generación de datos, óptimo externo y cotas. El óptimo se calcula mediante
PD tradicional sobre **las mismas instancias**, no se toman tiempos del TP1.
Repetir una medición temporal con igual semilla no cuenta como una nueva
muestra aleatoria de calidad.

### Ejercicio 4: comparación de ocho métodos

```bash
python experimentos.py --ejercicio4
python graficar4.py
```

Esta corrida no reemplaza los resultados de los ejercicios 1–3:

- `datos/ejercicio4/`: 48 instancias (n=8,12,16,20,24,36,48,72; tres
  familias, dos réplicas). La misma regla de generación reproduce los
  datasets anteriores en tamaños coincidentes.
- `resultados/ejercicio4/`: mediciones, resumen, ajustes y entorno; se
  registran versiones de PuLP/CBC y omisiones preventivas de FB/BT.
- `informe/generado/ejercicio4/`: gráficos conjuntos, rango común, tablas
  por tamaño, calidad/cotas por instancia y hallazgos generados desde el CSV.

Se fijan k=2, ε=1/5 y R=100, con cinco semillas de algoritmo, calentamiento
y tres mediciones. **Los ocho métodos se ejecutan en las mismas 24
instancias con n≤20.** En n>20 se omiten preventivamente FB/BT; los
guiones en tablas no representan tiempos cero ni timeouts medidos.

La “programación lineal” del TP1 es un modelo **entero binario** con PuLP/CBC,
distinto de la relajación fraccionaria usada como cota. Su medición incluye
construcción del modelo, invocación del solver y reconstrucción. CBC usa un
hilo; no se le inventa una curva de complejidad polinomial. Sus tiempos se
comparan como mediciones, mientras los otros siete métodos incluyen ajuste
de sus modelos asintóticos.

## Compilar el informe y armar ZIP

Se requiere una distribución LaTeX con soporte de español y `latexmk`:

```bash
cd informe
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Después, desde la carpeta del TP2:

```bash
python empaquetar.py
```

Produce `entrega_tp2.zip`, autónomo, con PDF, fuentes, datasets y
resultados de los cuatro ejercicios.
Revisar `informe/discusion.tex`, confirmar integrantes y completar a mano la
sección de uso de IA antes de una entrega académica.

## Diseño y límites

- Sahni enumera subconjuntos de hasta k objetos, los fuerza y completa por
  densidad. Tiempo O(n^(k+1)) para k≥1 fijo; espacio O(n).
- Cotas: relajación fraccionaria exacta y fórmula U2 de Martello–Toth de clase,
  con manejo de mochila vacía, todos los objetos dentro y crítico final.
- Escalado: b=ε·pmax/(2m), q=ceil(p/b), PD por peso mínimo. Tiempo y espacio
  O(n³/ε) en el peor caso; decisiones de reconstrucción almacenadas en bytes.
  `m` es el número de objetos útiles tras eliminar imposibles y beneficio cero.
- Randomizado: mejor de greedy y R órdenes uniformes aleatorios.
  Tiempo O(n log n + Rn), espacio O(n). La garantía de 1/2 viene del
  greedy de base; los reinicios no tienen una garantía adicional de calidad.
- PD tradicional exacta: O(nW) tiempo/espacio. Capacidades enormes pueden
  agotar memoria; la aproximación escalada también puede ser costosa al
  aumentar n o reducir ε. Sahni con k grande es combinatorio.
- `exactos_tp1.py`: fuerza bruta y backtracking con la poda de capacidad del
  TP1, O(2^n) tiempo y O(n) espacio en peor caso. Una cadena persistente
  evita copiar la mejor solución en cada mejora. PLE conserva el modelo
  binario del TP1; el costo del solver no es el de la relajación continua.
- Las pruebas contrastan con fuerza bruta independiente en instancias pequeñas.
  Si `../tp1/` existe, incluyen regresión contra el greedy y la PD originales;
  también se contrastan FB/BT sin ejecutar sus demos. Esas regresiones se
  omiten en el ZIP autónomo. PLE se contrasta con PD en casos pequeños.
