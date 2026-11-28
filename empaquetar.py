"""Crea un ZIP autónomo del TP2 completo, sin archivos temporales."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

RAIZ = Path(__file__).resolve().parent


def main():
    obligatorios = [RAIZ / "informe/main.pdf", RAIZ / "resultados/mediciones.csv",
                    RAIZ / "resultados/entorno.json",
                    RAIZ / "resultados/ejercicio4/mediciones.csv",
                    RAIZ / "informe/generado/ejercicio4/comparacion.pdf"]
    faltantes = [str(p.relative_to(RAIZ)) for p in obligatorios if not p.exists()]
    if faltantes:
        raise SystemExit("Falta generar: " + ", ".join(faltantes))
    salida = RAIZ / "entrega_tp2.zip"
    incluidos = []
    for patron in ("*.py", "requirements.txt", "README.md", "tests/*.py",
                   "datos/**/*.txt", "resultados/**/*.csv", "resultados/**/*.json",
                   "informe/*.tex", "informe/main.pdf",
                   "informe/generado/**/*.tex", "informe/generado/**/*.pdf"):
        incluidos.extend(RAIZ.glob(patron))
    with ZipFile(salida, "w", compression=ZIP_DEFLATED) as archivo:
        for ruta in sorted(set(incluidos)):
            archivo.write(ruta, Path("tp2") / ruta.relative_to(RAIZ))
    print(f"{salida.name}: {len(set(incluidos))} archivos")
    print("Versión para revisión: falta la sección de IA escrita por el grupo.")


if __name__ == "__main__":
    main()
