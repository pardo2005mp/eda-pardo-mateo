# 03. Tipos de datos

Claude Opus 5.6 en Claude Code, 26 de diciembre de 2026 · [Todas las evidencias](README.md) · [Resultado en el README](../README.md#3-tipos-de-datos)

## Prompt

> Compara el tipo de cada columna con su contenido real: números, fechas, booleanos y listas guardadas como texto. Propón la conversión de cada una y verifica que no se pierdan datos; si alguna celda falla al convertir, explica por qué.

## Respuesta de la IA (sin modificar)

De las 28 columnas, 10 tienen un tipo que no refleja su contenido: `release_date` es una fecha leída como texto y otras nueve guardan listas o diccionarios como texto. Los números y los booleanos ya se leen bien. Al convertir fallan solo 4 celdas, y todo indica que el CSV ya las trae cortadas.

Comprobé cada conversión con una prueba de ida y vuelta: convertir la celda, volver a escribirla como texto y compararla con la original sin los espacios de relleno. Las cifras corresponden a las 99 filas, antes de quitar duplicados.

| Columnas | Tipo leído | Contenido real | Conversión | Celdas que coinciden |
|---|---|---|---|---|
| `budget`, `revenue`, `runtime`, `vote_count` | `int64` | Enteros | Ninguna | 99/99 |
| `popularity`, `vote_average` | `float64` | Decimales | Ninguna | 99/99 (mismo valor) |
| `adult`, `video` | `bool` | Booleanos (todos `False`) | Ninguna | 99/99 |
| `id` | `int64` | Código, no cantidad | `str` | 99/99 |
| `release_date` | `str` | Fecha AAAA-MM-DD | `datetime64` | 99/99 |
| `original_language`, `status` | `str` | Categorías (14 y 2 valores) | `category` | 99/99 |
| `title`, `original_title`, `overview`, `tagline`, `homepage`, `poster_path`, `imdb_id` | `str` | Texto | Quitar espacios; vacías a `NA` | 99/99 |
| `belongs_to_collection` | `str` | Diccionario de Python | `ast.literal_eval` | 6/6 (93 vacías) |
| `production_companies`, `spoken_languages`, `keywords`, `crew` | `str` | Lista de diccionarios de Python | `ast.literal_eval` | 99/99 |
| `genres`, `production_countries` | `str` | Lista de diccionarios de Python | `ast.literal_eval` | 98/99 cada una |
| `cast` | `str` | Lista de diccionarios de Python | `ast.literal_eval` | 97/99 |
| `ratings` | `str` | JSON: 84 listas y 15 objetos sueltos | `json.loads`; cada objeto suelto pasa a lista | 99/99 |

`str` es el tipo de texto en pandas 3; en versiones anteriores verás `object`.

### Por qué fallan 4 celdas

En el archivo, `genres`, `production_countries` y `cast` tienen un ancho fijo de 164, 187 y 13 345 caracteres. Las únicas celdas que lo llenan por completo son justo las que fallan: el texto se corta ahí, la lista queda sin cerrar y Python devuelve `SyntaxError`.

- **`genres`, id 100089:** se recuperan 5 géneros.
- **`production_countries`, id 101006:** se recuperan 4 países. Del quinto queda el código `DE`, que en otras 3 filas es Germany, así que puedes completarlo.
- **`cast`, id 100042 y 1018:** se recuperan 70 entradas del reparto en cada una; la siguiente está incompleta.

El código descarta solo el fragmento final e incluye la prueba de listas, fechas y `ratings`; las demás columnas las comprobé aparte.

```python
import ast, json
import pandas as pd

df = pd.read_csv("pi_movies_small.csv", sep=";")
texto = df.select_dtypes(exclude=["number", "bool"]).columns
df[texto] = df[texto].apply(lambda c: c.str.strip()).replace("", pd.NA)

def a_lista(t):
    try:
        return ast.literal_eval(t)
    except SyntaxError:  # celda cortada: conserva los elementos completos
        return ast.literal_eval(t[:t.rfind("}") + 1] + "]")

pelis = df.astype({"id": "str", "original_language": "category", "status": "category"})
pelis["release_date"] = pd.to_datetime(df["release_date"], format="%Y-%m-%d")
pelis["ratings"] = df["ratings"].map(json.loads).map(lambda r: r if isinstance(r, list) else [r])

for c in ["belongs_to_collection", "genres", "production_companies", "production_countries",
          "spoken_languages", "keywords", "cast", "crew"]:
    pelis[c] = df[c].map(a_lista, na_action="ignore")
    iguales = pelis[c].map(repr, na_action="ignore").eq(df[c]).sum()  # ida y vuelta
    print(c, iguales, "de", df[c].notna().sum())

print("fechas", pelis["release_date"].dt.strftime("%Y-%m-%d").eq(df["release_date"]).sum())
print("calificaciones", pelis["ratings"].map(len).sum(), "de", df["ratings"].str.count(r"\{").sum())
```

### Qué debes tener en cuenta

- Las 93 celdas vacías de `belongs_to_collection` contienen solo espacios. Si no las pasas antes a `NA`, también dan error.
- Cada una de las 21 859 calificaciones de `ratings` trae otra fecha, `timestamp`, en segundos Unix: usa `pd.to_datetime(..., unit="s")`.
- También parecen cortados 8 `overview`, 1 `tagline` y 1 `homepage`: llegan al límite de su ancho y terminan a medias, pero no dan error.
- **Con este archivo no se puede saber** cuántos elementos faltan después de cada corte. Tampoco si un 0 en `budget` (85 filas) o `revenue` (84) es real o significa "sin dato"; eso se decide al tratar los valores faltantes.

---

## Verificación y decisión

- **Comprobado.** El cuaderno repite las conversiones: 0 fechas perdidas, 4 celdas cortadas y 0 celdas perdidas al convertir las listas.
- **Aceptado.** `release_date` a fecha, `id` a texto, cerrar las listas cortadas en el último elemento completo y completar "Germany" en *Liverpool*.
- **Cambiado: las listas se guardan como nombres separados por `|`** ("Comedy | Crime"), porque así se leen en una tabla y se conservan al exportar a CSV. Los códigos, los personajes y los cargos se descartaron, porque el análisis no los usa.
- **Cambiado: `original_language` y `status` siguen como texto.** El tipo `category` ahorra memoria en tablas grandes, pero con 98 filas no aporta nada.
- **Diferencia.** La IA cuenta 21 859 votos en `ratings` y el cuaderno, 21 816: los 43 de diferencia son los de la fila repetida de *Unicorn City*.
- **Cambiado: `ratings` se retiró.** Al convertir sus fechas, 8468 votos (38,8 %) resultaron anteriores al estreno. Para saber por qué, se compararon con un conjunto público de MovieLens, [`ml-latest-small`](https://grouplens.org/datasets/movielens/latest/) (100 836 votos), buscando la misma nota en el mismo segundo:
  - con la película que MovieLens identifica con ese mismo número coinciden 77 de 83 votos, y los otros seis son de 2018, posteriores al último voto del archivo (agosto de 2017);
  - con la película correcta, en las siete que tienen votos en ese conjunto, no coincide ninguno de 380.

  El archivo usó el `id` de TMDB como si fuera el de MovieLens, pero cada catálogo tiene su propia numeración: *Toy Story*, por ejemplo, es la 862 en TMDB y la 1 en MovieLens ([README de MovieLens](https://files.grouplens.org/datasets/movielens/ml-latest-README.html)). Los votos son, por tanto, de otras películas.
