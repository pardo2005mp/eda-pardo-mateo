# 01. Valores faltantes

Claude Opus 5.6 en Claude Code, 26 de diciembre de 2026 · [Todas las evidencias](README.md) · [Resultado en el README](../README.md#1-valores-faltantes)

## Prompt

> info() indica que ninguna columna tiene nulos. Busca faltantes ocultos: celdas solo con espacios, ceros imposibles y listas vacías []. Cuéntalos por columna y recomienda en cuáles imputar, en cuáles eliminar y en cuáles dejar el dato como faltante.

## Respuesta de la IA (sin modificar)

**Sí hay faltantes ocultos: 553 celdas (19,9 % de la tabla), repartidas en 15 de las 28 columnas.** `info()` no los detecta porque solo cuenta `NaN` o `None`, y aquí los huecos son valores válidos para pandas: un texto formado por espacios, el número 0 o el texto `[]`.

### Conteo sobre las 99 filas originales

| Columna | Faltante oculto | Cantidad | % | Recomendación |
|---|---|---:|---:|---|
| `belongs_to_collection` | espacios | 93 | 93,9 | Eliminar columna |
| `budget` | 0 | 85 | 85,9 | Dejar como faltante |
| `homepage` | espacios | 84 | 84,8 | Eliminar columna |
| `revenue` | 0 | 84 | 84,8 | Dejar como faltante |
| `tagline` | espacios | 54 | 54,5 | Dejar como faltante |
| `keywords` | `[]` | 43 | 43,4 | Dejar como faltante |
| `production_companies` | `[]` | 38 | 38,4 | Dejar como faltante |
| `production_countries` | `[]` | 25 | 25,3 | Dejar como faltante |
| `spoken_languages` | `[]` | 12 | 12,1 | Dejar como faltante |
| `genres` | `[]` | 10 | 10,1 | Dejar como faltante |
| `vote_average` | 0 | 10 | 10,1 | Dejar como faltante |
| `cast` | `[]` | 7 | 7,1 | Dejar como faltante |
| `runtime` | 0 | 4 | 4,0 | Imputar con la mediana |
| `overview` | espacios | 2 | 2,0 | Dejar como faltante |
| `crew` | `[]` | 2 | 2,0 | Dejar como faltante |

`vote_count` también tiene 10 ceros, pero son válidos: significan "sin votos".

### Por qué

- **Imputar `runtime`.** Son solo 4 casos. Usa la mediana de los 95 valores reales (99 min) y no la media (103,3), porque hay duraciones extremas de 12 y 360 min. Es una aproximación: dos de esas películas son documentales, cuya mediana aquí es 82 min (n = 7). Por eso el código marca los valores imputados. La desviación estándar apenas cambia: de 39,7 a 38,9.
- **Eliminar `homepage` y `belongs_to_collection`.** Están casi vacías, no se deducen de otras columnas y no sirven para el análisis numérico. No elimines filas: aun sin esas columnas, `dropna()` dejaría 8 de 99 películas.
- **Dejar `budget` y `revenue` como faltantes.** Imputar sería inventar cerca del 85 % de cada columna. Consérvalas para estudiar su relación, aunque solo 9 películas tienen ambos datos.
- **Dejar `vote_average` como faltante.** Sus 10 ceros son justo las películas con `vote_count` = 0. Al excluirlos, la media pasa de 5,43 a 6,04. No la rellenes con la media de `ratings`: su correlación con `vote_average` es casi nula (r = 0,02 en las 89 películas con votos).
- **Dejar listas y textos como faltantes.** No tienen un valor típico que los sustituya. En gráficos, usa la etiqueta "Desconocido".

### Código

```python
import pandas as pd

df = pd.read_csv("pi_movies_small.csv", sep=";")
texto = df.select_dtypes(["object", "string"]).columns
ceros = ["budget", "revenue", "runtime", "vote_average"]  # vote_count = 0 es válido

# Convertir en NaN los tres tipos de faltante oculto
df[texto] = df[texto].apply(lambda c: c.str.strip()).replace(["", "[]"], pd.NA)
df[ceros] = df[ceros].mask(df[ceros] == 0)

# Contar: ahora isna() sí los detecta
n = df.isna().sum()
tabla = pd.DataFrame({"faltantes": n, "%": (n / len(df) * 100).round(1)})
print(tabla[n > 0].sort_values("faltantes", ascending=False))

# Aplicar las decisiones
df = df.drop(columns=["homepage", "belongs_to_collection"])
df["runtime_imputado"] = df["runtime"].isna()
df["runtime"] = df["runtime"].fillna(df["runtime"].median())
```

### Ten en cuenta

- Hay una fila repetida (*Unicorn City*). Al quitarla, bajan en uno los conteos de `belongs_to_collection`, `budget`, `revenue` y `production_companies`.
- Cuatro listas no están vacías, pero llegan cortadas y fallan con `ast.literal_eval`: `cast` (2), `genres` (1) y `production_countries` (1).
- Los datos no permiten saber si un vacío significa "no existe" o "no se registró", ni si algún `revenue` de 0 es real.

---

## Verificación y decisión

- **Comprobado.** El cuaderno y `verificacion.py` llegan al mismo total por separado: 553 celdas (233 en blanco, 137 listas vacías y 183 ceros).
- **Diferencias.** La IA calculó con las 99 filas, antes de quitar la repetida: 95 duraciones, una calificación media de 6,04 y una desviación estándar de 39,7 (38,9 al imputar). Con las 98 películas son 94, 6,05 y 39,9 (39,1), las cifras del README.
- **Aceptado.** Convertir esos huecos en `NaN`, eliminar `homepage` y no rellenar `budget`, `revenue` ni `vote_average`.
- **Cambiado: `runtime` no se imputó.** La IA propuso usar la mediana porque solo faltan cuatro datos y la desviación estándar apenas cambia. Es cierto, pero el IQR baja de 26 a 23 minutos y las duraciones atípicas pasan de 10 a 13. Con 94 datos reales no hace falta inventar cuatro.
- **Cambiado: `belongs_to_collection` se conservó.** Saber qué películas pertenecen a una saga es útil. Las demás llevan la etiqueta "Sin colección", que significa que el archivo no registra ninguna.
- **Cambiado: `tagline` y `overview` también llevan etiqueta** ("Sin eslogan", "Sin sinopsis"). Son textos descriptivos que no entran en ningún cálculo.
