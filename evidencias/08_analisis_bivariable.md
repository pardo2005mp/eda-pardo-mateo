# 08. Análisis bivariable

Claude Opus 5.6 en Claude Code, 26 de diciembre de 2026 · [Todas las evidencias](README.md) · [Resultado en el README](../README.md#24-fase-3-análisis-de-relaciones)

## Prompt

> Con los datos ya limpios, analiza presupuesto frente a recaudación y popularidad frente a número de votos. Calcula Pearson y Spearman, indica cuántas películas entran en cada caso y advierte qué conclusiones no se pueden sacar.

## Respuesta de la IA (sin modificar)

**Las dos relaciones son positivas y altas, pero la primera se apoya en solo 9 de las 98 películas; la segunda, en todas.**

| Relación | Películas usadas | Pearson | Spearman |
|---|---:|---:|---:|
| Presupuesto y recaudación | 9 de 98 | 0,959 | 0,812 |
| Popularidad y cantidad de votos | 98 de 98 | 0,890 | 0,865 |

Pearson mide cuánto se acercan los puntos a una recta y es sensible a los valores extremos; Spearman compara solo el orden y los resiste mejor.

### Presupuesto y recaudación

Hay 14 películas con presupuesto y 15 con recaudación, pero solo 9 tienen ambos datos. El resultado depende de las tres más caras: *The Hunger Games: Catching Fire*, *Ant-Man* y *Dumb and Dumber To*. Sin ellas, Pearson baja a 0,589 y Spearman a 0,371. Con las seis restantes no se puede afirmar ni descartar una relación.

### Popularidad y cantidad de votos

La mediana es de 4 votos y el máximo, de 6656. Las 10 películas con cero votos también entran: son justo las 10 sin calificación, así que el cero parece un conteo real. Sin las cinco más populares, Pearson baja a 0,645, pero Spearman se mantiene en 0,843. Por eso Spearman resume mejor esta relación.

### Qué no se puede concluir

- **Que una variable cause la otra.** Estos datos no prueban que gastar más haga recaudar más, ni que la popularidad traiga votos o al revés.
- **Que valga para todo el cine.** Las 9 películas del primer caso son mucho más conocidas que las otras 89 (mediana de 1671 votos frente a 4). El archivo tampoco dice cómo se eligieron las 98.
- **Que la primera relación sea más fuerte.** Su Pearson es mayor, pero su Spearman es menor y sale de muy pocas películas.
- **Que las películas caras sean más rentables.** Recaudación no es ganancia: faltan costos como publicidad y distribución. Tampoco se sabe si los montos (estrenos de 1976 a 2015) están ajustados por inflación.
- **Que más votos signifiquen mejor película.** Entre votos y calificación promedio, Spearman es apenas 0,102 (88 películas).
- **Que popularidad y votos sean medidas independientes.** El archivo no explica cómo se calcula la popularidad. Hasta donde sé, TMDB incluye los votos en ese cálculo, pero no lo comprobé; revísalo en su documentación.

### Código

```python
import pandas as pd

df = pd.read_csv("peliculas_limpias.csv")

def relacion(datos, x, y):
    pares = datos[[x, y]].dropna()  # solo películas con ambos datos
    pearson = pares.corr().iloc[0, 1]
    spearman = pares.corr(method="spearman").iloc[0, 1]
    print(f"{x} y {y}: n={len(pares)}, Pearson={pearson:.3f}, Spearman={spearman:.3f}")

relacion(df, "presupuesto_usd", "recaudacion_usd")
relacion(df, "popularidad", "cantidad_votos")

# ¿Cuánto dependen los resultados de los valores más altos?
completas = df.dropna(subset=["presupuesto_usd", "recaudacion_usd"])
sin_3 = completas.drop(completas.nlargest(3, "presupuesto_usd").index)
sin_5 = df.drop(df.nlargest(5, "popularidad").index)
relacion(sin_3, "presupuesto_usd", "recaudacion_usd")
relacion(sin_5, "popularidad", "cantidad_votos")
```

---

## Verificación y decisión

- **Comprobado.** Las correlaciones coinciden con las del cuaderno y con las de `verificacion.py`.
- **Aceptado.** La prueba de quitar las películas con los valores más altos se incorporó al cuaderno: la relación entre popularidad y votos se mantiene (Spearman 0,84), pero la de presupuesto y recaudación cae a 0,37.
- **Verificado.** La IA dijo que TMDB usa los votos para calcular la popularidad, pero que no lo había comprobado. La [documentación de TMDB](https://developer.themoviedb.org/docs/popularity-and-trending) lo confirma.
- **Ampliado.** El README añade una matriz con las seis variables numéricas y el número de películas de cada par.
- **Matizado.** La IA advierte que más votos no significan mejor película, porque entre votos y calificación Spearman es apenas 0,10. Muchas de esas notas salen de muy pocos votos. Al dejar solo las 27 películas con 10 votos o más, la correlación entre popularidad y calificación pasa de 0,02 a 0,53, y con cualquier corte entre 5 y 50 votos queda entre 0,30 y 0,58. Por eso el README no afirma que no haya relación.
