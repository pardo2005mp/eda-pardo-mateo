# 02. Duplicados

Claude Opus 5.6 en Claude Code, 26 de diciembre de 2026 · [Todas las evidencias](README.md) · [Resultado en el README](../README.md#2-duplicados)

## Prompt

> Busca duplicados de tres formas: filas idénticas, id o imdb_id repetidos, y mismo título con la misma fecha de estreno. Muéstralos, indica cuál conservar y comprueba que cada película quede una sola vez.

## Respuesta de la IA (sin modificar)

**Resultado:** hay una sola película duplicada, *Unicorn City*. Aparece en dos filas seguidas y las tres búsquedas señalan ese mismo par. Al quitar una copia, el dataset pasa de 99 a 98 filas.

**Filas duplicadas**

- Índice 50 de pandas: `id` 102051, `imdb_id` tt1734589, *Unicorn City*, estreno 2012-02-24.
- Índice 51 de pandas: los mismos valores. Las dos filas coinciden en las 28 columnas.

**Copias sobrantes por criterio** (sin contar la primera aparición)

| Criterio | Qué detecta | Antes | Después |
|---|---|---|---|
| Filas idénticas | Registros copiados por completo | 1 | 0 |
| `id` repetido | La misma película, aunque cambie otra columna | 1 | 0 |
| `imdb_id` repetido | Lo mismo, con el identificador de IMDb | 1 | 0 |
| Título + fecha de estreno | La misma película registrada con otro `id` | 1 | 0 |

Para comparar los títulos quité los espacios del final y los pasé a minúsculas, porque los 99 traen espacios de relleno.

**Cuál conservar:** la primera aparición (índice 50); se elimina la segunda (índice 51). Como son iguales en todas las columnas, no se pierde información. Basta con `drop_duplicates()`, porque los otros criterios no encuentran ningún caso más. Si las copias tuvieran diferencias, habría que compararlas y quedarse con la más completa.

**Comprobación**

- Las 98 filas finales tienen 98 `id`, 98 `imdb_id` y 98 combinaciones de título y fecha distintas: cada película queda una sola vez.
- Antes también había 98 `id` distintos, así que no se perdió ninguna película.
- Las 98 fechas de estreno son distintas entre sí, de modo que tampoco queda una copia con la misma fecha y el título escrito de otra forma.

Haz este paso antes de imputar valores y calcular estadísticas, para que la película no cuente dos veces.

**Qué no se puede saber:** por qué se duplicó la fila. El dataset no tiene ninguna columna con el origen o la fecha de carga del registro.

```python
import pandas as pd

df = pd.read_csv("pi_movies_small.csv", sep=";")

def marcar(t, keep="first"):
    """Una columna por criterio; True = fila repetida."""
    titulo_fecha = pd.DataFrame({
        "titulo": t["title"].str.strip().str.casefold(),
        "fecha": pd.to_datetime(t["release_date"], errors="coerce"),
    })
    return pd.DataFrame({
        "filas idénticas": t.duplicated(keep=keep),
        "id repetido": t["id"].duplicated(keep=keep),
        "imdb_id repetido": t["imdb_id"].duplicated(keep=keep),
        "título + fecha": titulo_fecha.duplicated(keep=keep),
    })

# 1. Mostrar las copias que detecte cualquiera de los criterios
copias = df[marcar(df, keep=False).any(axis=1)]
print(copias[["id", "imdb_id", "title", "release_date"]].to_string())
print("Columnas iguales:", (copias.nunique(dropna=False) == 1).sum(), "de", df.shape[1])

# 2. Conservar la primera aparición y comprobar
limpio = df.drop_duplicates(keep="first").reset_index(drop=True)
print(pd.DataFrame({"antes": marcar(df).sum(), "después": marcar(limpio).sum()}))
print("Filas:", len(df), "->", len(limpio))
assert limpio["id"].is_unique and set(limpio["id"]) == set(df["id"])
```

---

## Verificación y decisión

- **Comprobado.** El cuaderno encuentra la misma película repetida con las tres búsquedas y termina con 98 `id` y 98 `imdb_id` distintos.
- **Aceptado.** Conservar la primera aparición y eliminar la segunda.
- **Sobre el orden.** La IA aconseja quitar duplicados antes de imputar y calcular. El cuaderno sigue el orden de la consigna y trata primero los faltantes. El resultado no cambia, porque en ese paso solo se marcan y etiquetan celdas: todavía no se calcula ninguna media ni mediana.
