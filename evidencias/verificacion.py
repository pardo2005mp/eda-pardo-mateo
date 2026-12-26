"""Verificación independiente de las cifras del README.

Repite los cálculos solo con la biblioteca estándar de Python (sin pandas) y los compara
con los valores reportados. Requiere Python 3.12 o superior.

Uso: python verificacion.py     (con pi_movies_small.csv en la misma carpeta)
"""
import csv
import json
import statistics as st
from datetime import datetime, timezone

csv.field_size_limit(10**9)
with open("pi_movies_small.csv", encoding="utf-8", newline="") as archivo:
    crudas = list(csv.DictReader(archivo, delimiter=";"))
filas = [{columna: valor.strip() for columna, valor in fila.items()} for fila in crudas]

peliculas = []                                   # filas sin la copia repetida
for fila in filas:
    if fila not in peliculas:
        peliculas.append(fila)

fallos = 0


def comprobar(nombre, obtenido, reportado):
    """Compara lo recalculado con lo que dice el README, redondeado a los mismos decimales."""
    global fallos
    decimales = len(str(reportado).split(".")[1]) if isinstance(reportado, float) else 0
    correcto = obtenido == reportado or (isinstance(reportado, float) and abs(obtenido - reportado) <= 0.51 * 10**-decimales)
    fallos += not correcto
    print(f"{'OK   ' if correcto else 'ERROR'} {nombre}: {obtenido if not isinstance(obtenido, float) else round(obtenido, 4)}")


def columna(nombre, tabla=peliculas):
    """Valores numéricos con dato real: un 0 en estas columnas significa que no hay dato."""
    return [float(p[nombre]) for p in tabla if float(p[nombre]) > 0]


def resumen(valores):
    q1, _, q3 = st.quantiles(valores, n=4, method="inclusive")     # mismo método que usa pandas
    bajo, alto = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    return q1, q3, bajo, alto, sum(v < bajo or v > alto for v in valores)


def correlaciones(x, y, tabla):
    a, b = [float(p[x]) for p in tabla], [float(p[y]) for p in tabla]
    return len(a), st.correlation(a, b), st.correlation(a, b, method="ranked")


print("--- Limpieza")
comprobar("Filas originales", len(filas), 99)
comprobar("Películas sin duplicados", len(peliculas), 98)
blancos = sum(valor == "" for fila in filas for valor in fila.values())
listas = sum(valor == "[]" for fila in filas for valor in fila.values())
ceros = sum(float(fila[c]) == 0 for fila in filas for c in ("budget", "revenue", "runtime", "vote_count"))
comprobar("Celdas en blanco", blancos, 233)
comprobar("Listas vacías", listas, 137)
comprobar("Ceros sin sentido", ceros, 183)
comprobar("Faltantes ocultos en total", blancos + listas + ceros, 553)

calificaciones = anteriores = 0
for p in peliculas:
    votos = json.loads(p["ratings"])
    estreno = datetime.fromisoformat(p["release_date"]).replace(tzinfo=timezone.utc).timestamp()
    for voto in votos if isinstance(votos, list) else [votos]:
        calificaciones += 1
        anteriores += int(voto["timestamp"]) < estreno
comprobar("Votos en la columna ratings", calificaciones, 21816)
comprobar("Votos con fecha anterior al estreno", anteriores, 8468)

print("--- Duración")
duracion = columna("runtime")
q1, q3, bajo, alto, atipicos = resumen(duracion)
comprobar("Películas con dato", len(duracion), 94)
comprobar("Media", st.mean(duracion), 103.35)
comprobar("Mediana", st.median(duracion), 99.0)
comprobar("Modas", sorted(st.multimode(duracion)), [87.0, 100.0])
comprobar("Desviación estándar", st.stdev(duracion), 39.92)
comprobar("Varianza", st.variance(duracion), 1593.24)
comprobar("Q1", q1, 85.5)
comprobar("Q3", q3, 111.5)
comprobar("IQR", q3 - q1, 26.0)
comprobar("Límites", (bajo, alto), (46.5, 150.5))
comprobar("Valores atípicos", atipicos, 10)
comprobar("Entre 80 y 119 minutos", sum(80 <= d < 120 for d in duracion), 64)
sin_extremos = [d for d in duracion if bajo <= d <= alto]
comprobar("Media sin atípicos", st.mean(sin_extremos), 97.49)
comprobar("Desviación estándar sin atípicos", st.stdev(sin_extremos), 17.13)
imputada = duracion + [st.median(duracion)] * (len(peliculas) - len(duracion))
comprobar("IQR si se imputara la mediana", resumen(imputada)[1] - resumen(imputada)[0], 23.0)
comprobar("Atípicos si se imputara la mediana", resumen(imputada)[4], 13)
comprobar("Atípicos si no se quitara el duplicado", resumen(columna("runtime", filas))[4], 11)

print("--- Calificación promedio")
nota = [float(p["vote_average"]) for p in peliculas if int(p["vote_count"]) > 0]
q1, q3, bajo, alto, atipicos = resumen(nota)
comprobar("Películas con dato", len(nota), 88)
comprobar("Media", st.mean(nota), 6.05)
comprobar("Mediana", st.median(nota), 6.1)
comprobar("Moda", st.mode(nota), 7.0)
comprobar("Desviación estándar", st.stdev(nota), 1.62)
comprobar("Varianza", st.variance(nota), 2.62)
comprobar("IQR", q3 - q1, 1.93)
comprobar("Valores atípicos", atipicos, 4)

print("--- Relaciones")
n, pearson, spearman = correlaciones("popularity", "vote_count", peliculas)
comprobar("Popularidad y votos, películas", n, 98)
comprobar("Popularidad y votos, Pearson", pearson, 0.89)
comprobar("Popularidad y votos, Spearman", spearman, 0.87)
sin_populares = sorted(peliculas, key=lambda p: float(p["popularity"]))[:-5]
n, pearson, spearman = correlaciones("popularity", "vote_count", sin_populares)
comprobar("Sin las cinco más populares, Pearson", pearson, 0.65)
comprobar("Sin las cinco más populares, Spearman", spearman, 0.84)
dinero = [p for p in peliculas if float(p["budget"]) > 0 and float(p["revenue"]) > 0]
n, pearson, spearman = correlaciones("budget", "revenue", dinero)
comprobar("Presupuesto y recaudación, películas", n, 9)
comprobar("Presupuesto y recaudación, Pearson", pearson, 0.96)
comprobar("Presupuesto y recaudación, Spearman", spearman, 0.81)
comprobar("Recaudaron más que su presupuesto", sum(float(p["revenue"]) > float(p["budget"]) for p in dinero), 7)
sin_caras = sorted(dinero, key=lambda p: float(p["budget"]))[:-3]
n, pearson, spearman = correlaciones("budget", "revenue", sin_caras)
comprobar("Sin las tres más caras, Pearson", pearson, 0.59)
comprobar("Sin las tres más caras, Spearman", spearman, 0.37)
con_votos = [p for p in peliculas if int(p["vote_count"]) > 0]
comprobar("Votos y calificación, Spearman", correlaciones("vote_count", "vote_average", con_votos)[2], 0.10)

print("\nTodo coincide." if not fallos else f"\nHay {fallos} diferencias.")
