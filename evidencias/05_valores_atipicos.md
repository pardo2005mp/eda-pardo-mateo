# 05. Valores atípicos

Claude Opus 5.6 en Claude Code, 26 de diciembre de 2026 · [Todas las evidencias](README.md) · [Resultado en el README](../README.md#5-valores-atípicos)

## Prompt

> Aplica la regla de 1,5 × IQR a runtime, sin contar los ceros. Lista qué películas quedan fuera de los límites, investiga si son errores o valores reales y recomienda si conviene eliminarlas, corregirlas o conservarlas.

## Respuesta de la IA (sin modificar)

**Conclusión:** la regla marca 11 películas. No encontré indicios de que alguna duración sea errónea, así que recomiendo conservarlas y marcarlas.

### Límites

Con 95 duraciones válidas (excluidos 4 ceros), Q1 = 86, Q3 = 111 e IQR = 25 minutos. Los límites son 48,5 y 148,5: quedan fuera 3 películas por abajo y 8 por arriba (11,6 %).

**Atención al duplicado:** el archivo repite la fila de *Unicorn City*. Si ya la eliminaste, tienes 94 valores, los límites pasan a 46,5 y 150,5, y quedan fuera 10 películas, porque *The Patent Leather Kid* (150) pasa a estar dentro. Usa esta versión si limpias los duplicados antes que los atípicos.

### Películas fuera de los límites

| Película (año) | Min | Qué muestra el dataset | Interpretación probable |
|---|---:|---|---|
| Gertie the Dinosaur (1914) | 12 | Animación de cine mudo | Cortometraje |
| God is the Bigger Elvis (2012) | 37 | Género documental | Corto documental |
| Trapped in the Closet: Chapters 1-12 (2005) | 43 | Musical de 12 capítulos (unos 3,6 min cada uno) | Recopilación de capítulos |
| The Patent Leather Kid (1927) | 150 | Drama bélico mudo | Largometraje, caso límite |
| Camp de Thiaroye (1988) | 152 | Drama histórico | Largometraje |
| Rakht (2004) | 162 | Producción india en hindi | Largometraje |
| Baby Snakes (1979) | 166 | Concierto de Frank Zappa; `status` dice "Rumored" | Largometraje; lo dudoso es `status` |
| China Gate (1998) | 179 | Producción india en hindi; `original_language` dice "en" | Largometraje; lo dudoso es `original_language` |
| The Great Los Angeles Earthquake (1990) | 180 | Drama con varias subtramas | Posible producción de TV |
| Cambridge Spies (2003) | 235 | Sin género registrado | Posible miniserie |
| Scarlett (1994) | 360 | Secuela épica; 6 horas exactas | Posible miniserie |

### ¿Errores o valores reales?

Nada en el título, el género o la sinopsis contradice estas duraciones. Aun así, el dataset no permite confirmarlas: no tiene un campo de formato (corto, largometraje o serie) ni otra fuente de duración. El género *TV Movie* existe en el archivo, pero ninguna de las 11 lo lleva.

Por conocimiento general, que no he contrastado con otra fuente, *Scarlett* y *Cambridge Spies* son miniseries y *The Great Los Angeles Earthquake* se emitió en televisión en dos partes. Verifícalo con su `imdb_id` antes de citarlo.

### Recomendación

- **No eliminarlas.** Perderías el 11,6 % de las duraciones válidas y, al repetir la regla, saldrían otras dos: *The Hunger Games: Catching Fire* (146) y *Mulholland Drive* (147).
- **No corregirlas.** No hay un valor alternativo que justifique el cambio.
- **Conservarlas y marcarlas**, y resumir con mediana e IQR. Sin las 11, la media baja de 103,3 a 96,9 y la desviación estándar de 39,7 a 16,1; la mediana, solo de 99 a 98.
- **Filtrar solo si tu pregunta lo exige.** Para estudiar únicamente largometrajes de cine, excluye cortos y miniseries por su formato, no porque la regla los marque.

Los 4 ceros son otro caso: una película no dura 0 minutos, así que trátalos como valores faltantes.

```python
import pandas as pd

df = pd.read_csv("pi_movies_small.csv", sep=";")

def atipicos(datos):
    r = datos.loc[datos["runtime"] > 0, "runtime"]  # sin ceros
    q1, q3 = r.quantile(0.25), r.quantile(0.75)
    inf, sup = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    print(f"n={len(r)}, límites: {inf} a {sup}")
    return datos[(datos["runtime"] > 0) & ~datos["runtime"].between(inf, sup)]

fuera = atipicos(df)
print(fuera[["title", "runtime", "imdb_id"]].sort_values("runtime"))  # 11 películas
print(len(atipicos(df.drop_duplicates())))  # 10 sin la fila repetida

df["runtime_atipico"] = df.index.isin(fuera.index)
```

---

## Verificación y decisión

- **Comprobado.** Con la fila repetida salen 11 películas y sin ella, 10, tal como avisó la IA. El trabajo usa 10, porque el duplicado se elimina antes.
- **Diferencias.** Por el mismo motivo cambian otras cifras: sin las atípicas, la desviación estándar es 17,1 (la IA da 16,1) y la regla señalaría otras tres películas (la IA dice dos).
- **Comprobado fuera del dataset.** La IA pidió verificar los formatos que recordaba. Las fuentes externas confirman que *Scarlett* y *Cambridge Spies* son miniseries de cuatro partes y que *The Great Los Angeles Earthquake* se emitió en dos noches. También confirman los 37 minutos de *God Is the Bigger Elvis*. Las citas están en el [README](../README.md#5-valores-atípicos) y los enlaces, en sus [referencias](../README.md#5-referencias).
- **Aceptado.** Conservarlas y marcarlas en una columna nueva, `duracion_atipica`.
- **Ampliado.** El cuaderno aplica la misma regla a las demás columnas numéricas. Esos valores también se conservaron.
