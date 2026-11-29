from random import randint, seed

# Genera los sets de datos que usan los problemas del TP2.
#
# Cada archivo tiene el mismo formato que el TP1:
#   - la primera linea es la capacidad de la mochila
#   - las lineas siguientes son "peso,beneficio" de cada elemento
#
# Hay dos tipos de instancias:
#   - aleatoria: pesos en 1-200 y beneficios en 1-1000, sin relacion entre ellos
#   - correlacionada: el beneficio es el peso + 100. Son las instancias dificiles
#     para greedy, porque todos los elementos tienen una relacion beneficio/peso parecida
#
# La capacidad es n*50: aprox. la mitad de los elementos cabe en la mochila
# Se usa una semilla fija para que los sets sean siempre los mismos.


def crear_mochila(n, tipo):
    nombre = "datos/" + tipo + str(n) + ".txt"
    arch = open(nombre, "w")
    cap = n * 50
    arch.write(str(cap) + "\n")
    for i in range(n):
        peso = randint(1, 200)
        if tipo == "aleatoria":
            benef = randint(1, 1000)
        else:
            benef = peso + 100
        arch.write(str(peso) + "," + str(benef) + "\n")
    arch.close()


if __name__ == "__main__":
    seed(2026)
    tamanios = [5, 10, 15, 20, 25, 30, 40, 50, 100, 200, 500, 1000]
    for n in tamanios:
        crear_mochila(n, "aleatoria")
        crear_mochila(n, "correlacionada")
