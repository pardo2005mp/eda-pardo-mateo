# 00. Resumen general

Claude Opus 5.6 en Claude Code, 26 de diciembre de 2026 · [Todas las evidencias](README.md) · [Resultado en el README](../README.md#resumen-general)

## Prompt

> Carga pi_movies_small.csv con pandas (separador ;), ejecuta info() y head() y resume qué contiene cada grupo de columnas y dime qué problemas de calidad se ven a simple vista y cuáles podrían estar ocultos.

## Respuesta de la IA (sin modificar)

`pi_movies_small.csv` tiene **99 filas y 28 columnas**: 19 de texto, 7 numéricas y 2 booleanas. Cada fila describe una película. Según `info()` no hay nulos, pero ese resultado engaña: muchas celdas sin información contienen espacios, listas vacías o ceros.

```python
import pandas as pd

df = pd.read_csv("pi_movies_small.csv", sep=";")
df.info()
print(df.head().T.to_string(max_colwidth=25))  # transpuesto, para ver las 28 columnas

# Lo que info() y head() no muestran
texto = df.select_dtypes(include=["object", "string"]).columns
limpio = df[texto].apply(lambda col: col.str.strip())

print(pd.DataFrame({
    "en_blanco": limpio.eq("").sum(),
    "lista_vacia": limpio.eq("[]").sum(),
    "con_espacios_extra": df[texto].ne(limpio).sum(),
}))
print(df[["budget", "revenue", "runtime", "vote_average", "vote_count"]].eq(0).sum())
print("Filas repetidas:", df.duplicated().sum())
```

### Qué contiene cada grupo de columnas

| Grupo | Columnas | Contenido |
|---|---|---|
| Identificación | `id`, `imdb_id`, `title`, `original_title` | Códigos de la película, título y título original |
| Textos y enlaces | `overview`, `tagline`, `homepage`, `poster_path` | Sinopsis, eslogan, web oficial y ruta del póster |
| Estreno y clasificación | `release_date`, `status`, `original_language`, `adult`, `video` | Fecha de estreno, estado, idioma original y dos indicadores que aquí siempre valen `False` |
| Cifras | `budget`, `revenue`, `runtime`, `popularity`, `vote_average`, `vote_count` | Presupuesto, recaudación, duración en minutos, popularidad, nota media y número de votos |
| Datos anidados | `belongs_to_collection`, `genres`, `production_companies`, `production_countries`, `spoken_languages`, `keywords`, `cast`, `crew`, `ratings` | Saga, géneros, productoras, países, idiomas, palabras clave, reparto, equipo técnico y valoraciones de usuarios |

### Problemas a simple vista

- **Ceros poco creíbles:** 3 de las 5 películas de `head()` tienen `budget` y `revenue` en 0.
- **Celdas vacías:** 4 de 5 en `belongs_to_collection` y 4 de 5 en `homepage`, aunque `info()` las cuenta como completas.
- **Tipos:** `release_date` se leyó como texto, no como fecha, y las 9 columnas anidadas guardan listas o diccionarios como texto.

### Problemas ocultos

Comprobados con código en las 99 filas:

- **Faltantes disfrazados:** 233 celdas solo contienen espacios (`belongs_to_collection` 93, `homepage` 84, `tagline` 54, `overview` 2) y otras 137 son listas vacías.
- **Ceros que parecen «sin dato»:** `budget` 85, `revenue` 84, `runtime` 4 y `vote_average` 10 (las mismas que no tienen votos). Solo 9 películas tienen presupuesto y recaudación a la vez.
- **Duplicado:** *Unicorn City* (`id` 102051) aparece dos veces; hay 98 películas distintas.
- **Espacios sobrantes:** en 15 de las 19 columnas de texto.
- **Texto cortado:** 4 celdas (`cast` 2, `genres` 1, `production_countries` 1) están incompletas y no se pueden convertir en listas.
- **Valores extremos:** `runtime` llega a 360 minutos, y *Lenny Bruce: Swear to Tell the Truth* tiene un 9,5 con un solo voto.
- **Contradicciones:** *Baby Snakes* figura como `Rumored` aunque su `release_date` es de 1979, y 8 películas tienen valoraciones en `ratings` anteriores a su estreno (*Adam's Apples*, de 2005, desde 1996).

### Lo que no se puede saber

- Si una celda vacía es un dato perdido o una ausencia real, como una película sin saga.
- El valor real donde `budget` o `revenue` es 0, ni la moneda de esas cifras.
- Por qué `ratings` contradice las fechas de estreno.
- Si la muestra representa al cine en general: todos los `id` empiezan por 10 y siguen un orden alfabético, lo que sugiere un recorte, no una selección al azar.

---

## Verificación y decisión

- **Comprobado.** El cuaderno da las mismas cifras: 99 filas, 28 columnas (19 de texto, 7 numéricas y 2 de verdadero o falso) y ningún nulo según `info()`.
- **Aceptado.** La lista de problemas ocultos sirvió de guía para los seis procesos de limpieza.
- **Ampliado.** La IA avisó de que 8 películas tienen votos anteriores a su estreno. Al contarlos resultaron ser 8468 de 21 816 (38,8 %). La [evidencia 03](03_tipos_de_datos.md) explica la causa y por qué se retiró la columna `ratings`.
- **Sin corregir.** *Baby Snakes* figura como `Rumored` aunque tiene fecha de estreno de 1979. El archivo no permite saber cuál de los dos datos está mal, así que se dejó igual.
