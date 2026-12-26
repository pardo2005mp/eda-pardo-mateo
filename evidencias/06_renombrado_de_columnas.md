# 06. Renombrado de columnas

Claude Opus 5.6 en Claude Code, 26 de diciembre de 2026 · [Todas las evidencias](README.md) · [Resultado en el README](../README.md#6-renombrado-de-columnas)

## Prompt

> Revisa si los nombres de las columnas siguen un estándar. Propón un diccionario para pasarlos a español en snake_case, con la unidad cuando haga falta (minutos, dólares), y comprueba que no queden nombres repetidos.

## Respuesta de la IA (sin modificar)

**Los 28 nombres ya siguen un estándar**: todos están en `snake_case` (minúsculas, guion bajo, sin espacios ni tildes) y ninguno se repite en la cabecera del archivo. No hay un error de formato que corregir. Renombrar es aquí una decisión de claridad: pasar los nombres al español y añadir la información que les falta a algunos.

| Original | Nuevo | Motivo |
|---|---|---|
| `runtime` | `duracion_minutos` | No indicaba la unidad. La mediana es 98 y el máximo 360, coherente con minutos. `_min` se podría leer como «mínimo». |
| `budget`, `revenue` | `presupuesto_usd`, `ingresos_usd` | No indicaban la moneda. Los máximos (130 000 000 y 847 423 452) muestran que no están en miles ni en millones. |
| `id` | `id_pelicula` | Era ambiguo junto a `imdb_id`. Además, listas como `genres` o `cast` tienen su propia clave `id`. |
| `vote_average`, `ratings` | `voto_promedio`, `valoraciones_usuarios` | Usan escalas distintas: la primera llega a 9,5 y la segunda va de 0,5 a 5. |
| `adult`, `video` | `es_para_adultos`, `es_video` | El prefijo `es_` avisa de que son de verdadero o falso. |

```python
import csv
import pandas as pd

def revisar(columnas):
    """Devuelve: total de nombres, nombres distintos y nombres en snake_case."""
    s = pd.Series(columnas)
    en_snake = s.str.fullmatch(r"[a-z][a-z0-9]*(_[a-z0-9]+)*")
    return len(s), s.nunique(), int(en_snake.sum())

with open("pi_movies_small.csv", encoding="utf-8", newline="") as f:
    cabecera = next(csv.reader(f, delimiter=";"))  # leída sin pandas
df = pd.read_csv("pi_movies_small.csv", sep=";")
print(revisar(cabecera))  # (28, 28, 28)

nombres = {
    "adult": "es_para_adultos", "belongs_to_collection": "coleccion",
    "budget": "presupuesto_usd", "genres": "generos", "homepage": "pagina_web",
    "id": "id_pelicula", "imdb_id": "id_imdb",
    "original_language": "idioma_original", "original_title": "titulo_original",
    "overview": "sinopsis", "popularity": "popularidad",
    "poster_path": "ruta_poster", "production_companies": "productoras",
    "production_countries": "paises_produccion", "release_date": "fecha_estreno",
    "revenue": "ingresos_usd", "runtime": "duracion_minutos",
    "spoken_languages": "idiomas_hablados", "status": "estado",
    "tagline": "eslogan", "title": "titulo", "video": "es_video",
    "vote_average": "voto_promedio", "vote_count": "cantidad_votos",
    "keywords": "palabras_clave", "cast": "reparto", "crew": "equipo_tecnico",
    "ratings": "valoraciones_usuarios",
}
assert set(nombres) == set(cabecera)  # no falta ni sobra ninguna columna
df = df.rename(columns=nombres, errors="raise")
print(revisar(df.columns))  # (28, 28, 28)
```

**Comprobación.** Después del cambio hay 28 nombres distintos y ninguno repetido, todos en `snake_case` y sin tildes ni ñ. Los datos no cambiaron: al deshacer el renombrado se recupera la misma tabla (99 filas, 28 columnas).

**Tres cosas que pandas hace sin avisar**

- Al leer, cambia los nombres repetidos (`title`, `title.1`). Por eso reviso la cabecera sin pandas.
- `rename` ignora las claves mal escritas, salvo con `errors="raise"`.
- `rename` permite crear repetidos: si `title` y `original_title` pasaran a `titulo`, habría dos columnas con ese nombre.

**Lo que no se puede saber con estos datos**

- **La moneda.** El archivo no indica unidades. Los minutos se deducen de los valores; los dólares, no. `_usd` es un supuesto: los campos parecen venir de TMDB, que hasta donde sé usa dólares estadounidenses. Confírmalo en su documentación y decláralo en tu informe: 6 de las 14 películas con presupuesto mayor que 0 no tienen a Estados Unidos entre sus países de producción.
- **La unidad de `popularity`.** El archivo no la explica, así que `popularidad` va sin sufijo.

Dentro de `ratings`, la clave `userId` no está en `snake_case`. Si más adelante la conviertes en columna, llámala `id_usuario`.

---

## Verificación y decisión

- **Comprobado.** Las 26 columnas originales que quedaban se renombraron, todas siguen en `snake_case` y no hay nombres repetidos.
- **Diferencia.** La IA escribe que la mediana de `runtime` es 98 porque contó los cuatro ceros. Sin ellos es 99, la cifra del README.
- **Aceptado.** Casi todos los nombres, incluido `duracion_minutos` en lugar de `duracion_min`, que podría leerse como "duración mínima".
- **Cambiado.** `ingresos_usd` pasó a `recaudacion_usd`, porque "ingresos" se confunde con ganancia. `voto_promedio` pasó a `calificacion_promedio`. `id_pelicula` pasó a `id_tmdb`, para saber de qué catálogo es cada identificador.
- **Comprobado fuera del dataset.** La IA pidió confirmar que los importes están en dólares. El [manual de TMDB](https://www.themoviedb.org/bible/movie) indica que presupuesto y recaudación se registran en dólares estadounidenses y sin ajustar por inflación.
