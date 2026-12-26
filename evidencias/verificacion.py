"""Segunda comprobación de las cifras del README.

Repite los cálculos solo con la biblioteca estándar de Python (sin pandas) y los compara
con los valores reportados. Requiere Python 3.12 o superior.

Uso: python verificacion.py     (con pi_movies_small.csv en la misma carpeta)
"""
import csv
import json
import math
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
    """Compara lo recalculado con lo que dice el README, redondeado a dos decimales."""
    global fallos
    correcto = obtenido == reportado or (isinstance(reportado, float) and abs(obtenido - reportado) <= 0.0051)
    fallos += not correcto
    print(f"{'OK   ' if correcto else 'ERROR'} {nombre}: {obtenido if not isinstance(obtenido, float) else round(obtenido, 4)}")


def columna(nombre, tabla=peliculas):
    """Valores numéricos con dato real: un 0 en estas columnas significa que no hay dato."""
    return [float(p[nombre]) for p in tabla if float(p[nombre]) > 0]


def resumen(valores):
    q1, _, q3 = st.quantiles(valores, n=4, method="inclusive")     # mismo método que usa pandas
    bajo, alto = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    return q1, q3, bajo, alto, sum(v < bajo or v > alto for v in valores)


def asimetria(valores):
    n, media, desviacion = len(valores), st.mean(valores), st.stdev(valores)
    return n / ((n - 1) * (n - 2)) * sum(((v - media) / desviacion) ** 3 for v in valores)   # misma fórmula que pandas


def correlaciones(x, y, tabla):
    a, b = [float(p[x]) for p in tabla], [float(p[y]) for p in tabla]
    return len(a), st.correlation(a, b), st.correlation(a, b, method="ranked")


def tendencia(x, y, tabla, valor):
    """Altura de la línea de tendencia en un valor: es una recta ajustada a los logaritmos."""
    recta = st.linear_regression([math.log10(float(p[x])) for p in tabla], [math.log10(float(p[y])) for p in tabla])
    return 10 ** (recta.intercept + recta.slope * math.log10(valor))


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
comprobar("Películas con colección", sum(p["belongs_to_collection"] != "" for p in peliculas), 6)
comprobar("Películas con eslogan", sum(p["tagline"] != "" for p in peliculas), 44)
comprobar("Películas con sinopsis", sum(p["overview"] != "" for p in peliculas), 96)
ingles = [p for p in peliculas if p["original_language"] == "en"]
comprobar("Idioma original inglés", len(ingles), 74)
otro_idioma = [p for p in ingles if p["spoken_languages"].count("iso_639_1") == 1 and "'en'" not in p["spoken_languages"]]
comprobar("  y su único idioma hablado es otro", len(otro_idioma), 6)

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
comprobar("Asimetría", asimetria(duracion), 3.32)
comprobar("Entre 80 y 119 minutos", sum(80 <= d < 120 for d in duracion), 64)
sin_extremos = [d for d in duracion if bajo <= d <= alto]
comprobar("Media sin atípicos", st.mean(sin_extremos), 97.49)
comprobar("Mediana sin atípicos", st.median(sin_extremos), 98.0)
comprobar("Modas sin atípicos", sorted(st.multimode(sin_extremos)), [87.0, 100.0])
comprobar("Desviación estándar sin atípicos", st.stdev(sin_extremos), 17.13)
comprobar("Varianza sin atípicos", st.variance(sin_extremos), 293.55)
comprobar("IQR sin atípicos", resumen(sin_extremos)[1] - resumen(sin_extremos)[0], 19.75)
comprobar("Asimetría sin atípicos", asimetria(sin_extremos), 0.74)
sin_la_mayor = sorted(duracion)[:-1]
comprobar("Media sin la película más larga", st.mean(sin_la_mayor), 100.59)
comprobar("Mediana sin la más larga", st.median(sin_la_mayor), 99.0)
comprobar("Modas sin la más larga", sorted(st.multimode(sin_la_mayor)), [87.0, 100.0])
comprobar("Desviación estándar sin la más larga", st.stdev(sin_la_mayor), 29.78)
comprobar("Varianza sin la más larga", st.variance(sin_la_mayor), 886.90)
comprobar("IQR sin la más larga", resumen(sin_la_mayor)[1] - resumen(sin_la_mayor)[0], 25.0)
comprobar("Asimetría sin la más larga", asimetria(sin_la_mayor), 1.26)
imputada = duracion + [st.median(duracion)] * (len(peliculas) - len(duracion))
comprobar("IQR si se imputara la mediana", resumen(imputada)[1] - resumen(imputada)[0], 23.0)
comprobar("Atípicos si se imputara la mediana", resumen(imputada)[4], 13)
comprobar("Atípicos si no se quitara el duplicado", resumen(columna("runtime", filas))[4], 11)

print("--- Fuera de los límites en las demás columnas numéricas")
comprobar("vote_count", resumen([float(p["vote_count"]) for p in peliculas])[4], 18)
comprobar("popularity", resumen([float(p["popularity"]) for p in peliculas])[4], 14)
comprobar("budget", resumen(columna("budget"))[4], 3)
comprobar("revenue", resumen(columna("revenue"))[4], 3)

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
comprobar("Asimetría", asimetria(nota), -0.80)
comprobar("Valores atípicos", atipicos, 4)
comprobar("Con cuatro votos o menos", sum(1 <= int(p["vote_count"]) <= 4 for p in peliculas), 40)
comprobar("Media si se contaran los ceros", st.mean(float(p["vote_average"]) for p in peliculas), 5.43)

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
n, pearson, spearman = correlaciones("popularity", "vote_average", con_votos)
comprobar("Popularidad y calificación, películas", n, 88)
comprobar("Popularidad y calificación, Spearman", spearman, 0.02)
con_10_votos = [p for p in peliculas if int(p["vote_count"]) >= 10]
n, pearson, spearman = correlaciones("popularity", "vote_average", con_10_votos)
comprobar("Con 10 votos o más, películas", n, 27)
comprobar("Con 10 votos o más, Spearman", spearman, 0.53)
cortes = [correlaciones("popularity", "vote_average", [p for p in peliculas if int(p["vote_count"]) >= k])[2] for k in range(5, 51)]
comprobar("Con cortes de 5 a 50 votos, la menor", min(cortes), 0.30)
comprobar("Con cortes de 5 a 50 votos, la mayor", max(cortes), 0.58)
votos_dinero = st.median(int(p["vote_count"]) for p in dinero)
comprobar("Mediana de votos con ambos importes", votos_dinero, 1671)
comprobar("Mediana de votos en el resto", st.median(int(p["vote_count"]) for p in peliculas if p not in dinero), 4)
numericas = ["budget", "revenue", "vote_count", "popularity", "vote_average", "runtime"]
def con_dato(p, c):                              # en votos y popularidad el 0 es un valor real
    return c in ("vote_count", "popularity") or float(p[c]) > 0
matriz = [round(correlaciones(a, b, [p for p in peliculas if con_dato(p, a) and con_dato(p, b)])[2], 2)
          for i, a in enumerate(numericas) for b in numericas[:i]]
comprobar("Matriz de Spearman, 15 pares", matriz,
          [0.81, 0.65, 0.78, 0.82, 0.75, 0.87, 0.14, 0.23, 0.10, 0.02, 0.57, 0.76, 0.15, 0.23, 0.18])
veces = {p["title"]: float(p["revenue"]) / float(p["budget"]) for p in dinero}
comprobar("Línea de tendencia con 10 votos, popularidad", tendencia("vote_count", "popularity", con_votos, 10), 0.61)
comprobar("Línea de tendencia con 1000 votos, popularidad", tendencia("vote_count", "popularity", con_votos, 1000), 19.52)
mas_votadas = [p for p in con_votos if int(p["vote_count"]) > 1000]
bajo_la_linea = [p for p in mas_votadas if float(p["popularity"]) < tendencia("vote_count", "popularity", con_votos, int(p["vote_count"]))]
comprobar("Con más de 1000 votos, y cuántas quedan bajo la línea", (len(mas_votadas), len(bajo_la_linea)), (7, 7))
comprobar("Línea de tendencia con 10 millones, recaudación en millones", tendencia("budget", "revenue", dinero, 1e7) / 1e6, 28.24)
comprobar("Línea de tendencia con 100 millones, recaudación en millones", tendencia("budget", "revenue", dinero, 1e8) / 1e6, 305.18)
comprobar("Taxi Driver, recaudación entre presupuesto", veces["Taxi Driver"], 21.74)
comprobar("Catching Fire, recaudación entre presupuesto", veces["The Hunger Games: Catching Fire"], 6.52)

print("\nTodo coincide." if not fallos else f"\nHay {fallos} diferencias.")
