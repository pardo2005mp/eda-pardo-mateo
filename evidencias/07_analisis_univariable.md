# 07. Análisis univariable

Claude Opus 5.6 en Claude Code, 26 de diciembre de 2026 · [Todas las evidencias](README.md) · [Resultado en el README](../README.md#23-fase-2-análisis-univariable)

## Prompt

> Con los datos ya limpios, describe la duración de las películas: media, mediana, moda, desviación estándar, varianza, IQR y asimetría. Explica la forma de la distribución y cuánto influyen los valores extremos.

## Respuesta de la IA (sin modificar)

## Duración de las películas (`duracion_minutos`)

La duración típica ronda los 99 minutos. La distribución tiene un bloque central compacto y una cola larga hacia la derecha. Unas pocas películas extremas inflan mucho la desviación estándar, la varianza y la asimetría, pero apenas mueven la mediana.

La tabla usa las 94 películas con duración registrada (faltan 4 de 98). Para medir la influencia de los extremos, repite el cálculo sin la película más larga y sin las 10 atípicas según la regla del rango intercuartílico (IQR).

| Medida | Todas (94) | Sin la más larga (93) | Sin las 10 atípicas (84) |
|---|---:|---:|---:|
| Media (min) | 103,35 | 100,59 | 97,49 |
| Mediana (min) | 99 | 99 | 98 |
| Moda (min) | 87 y 100 | 87 y 100 | 87 y 100 |
| Desviación estándar (min) | 39,92 | 29,78 | 17,13 |
| Varianza (min²) | 1593,24 | 886,90 | 293,55 |
| IQR (min) | 26 | 25 | 19,75 |
| Asimetría | 3,32 | 1,26 | 0,74 |

### Forma de la distribución

- **Centro:** 64 de las 94 películas (68,1 %) duran entre 80 y 119 minutos. La mitad central va de 85,5 (Q1) a 111,5 (Q3) y es casi simétrica: la mediana queda a 13,5 minutos de Q1 y a 12,5 de Q3.
- **Modas:** 87 y 100 minutos, con 6 películas cada una. No indican dos grupos separados, porque entre ambas hay otras 18 películas.
- **Cola derecha:** la asimetría de 3,32 es positiva y alta. Viene sobre todo de las películas muy largas, que también elevan la media 4,35 minutos por encima de la mediana.

### Influencia de los valores extremos

La regla del IQR pone los límites en 46,5 y 150,5 minutos. Quedan fuera 3 películas cortas (12, 37 y 43 minutos) y 7 largas (de 152 a 360), las mismas que marca `duracion_atipica`.

- Sin esas 10, la varianza baja un 81,6 % y la desviación estándar un 57,1 %. El IQR baja un 24,0 % y la mediana, solo 1 minuto.
- Basta quitar la más larga, «Scarlett» (360 minutos), para que la varianza baje un 44,3 %.

Para resumir la duración típica conviene usar la mediana y el IQR, porque la desviación estándar exagera la variación habitual. Eso no justifica eliminar las películas extremas: pueden ser válidas.

### Qué no se puede saber con estos datos

- Si las duraciones extremas son errores o corresponden a cortos o miniseries: ninguna columna identifica esos formatos.
- Si el resultado vale para el cine en general: el archivo no explica cómo se eligieron las 98 películas.

### Código

```python
import pandas as pd

d = pd.read_csv("peliculas_limpias.csv")["duracion_minutos"]
q1, q3 = d.quantile([0.25, 0.75])
lim_inf, lim_sup = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)

t = pd.DataFrame({
    "todas": d,
    "sin_la_mas_larga": d[d < d.max()],
    "sin_atipicas": d[d.between(lim_inf, lim_sup)],
})
r = t.agg(["count", "mean", "median", "std", "var", "skew"])  # std y var: n - 1
r.loc["IQR"] = t.quantile(0.75) - t.quantile(0.25)

print(r.round(2))
print(t.mode())
print((100 * (1 - r.div(r["todas"], axis=0))).round(1))  # % de reducción
print("Límites:", lim_inf, lim_sup)
print("Atípicas:", sorted(d[(d < lim_inf) | (d > lim_sup)]))
print("De 80 a 119 min:", d.between(80, 119).sum())
print("Entre las modas:", d.between(88, 99).sum())
```

---

## Verificación y decisión

- **Comprobado.** Las medidas de las 94 películas coinciden con las del cuaderno, y `verificacion.py` repite las 21 medidas de la tabla con el mismo resultado.
- **Aceptado.** Resumir la duración con la mediana y el IQR, y no eliminar las películas extremas.
- **Ampliado.** La IA advierte que el dataset no dice si las duraciones extremas son cortos o miniseries. Para cuatro de ellas la duda se resolvió con las fuentes externas citadas en el [README](../README.md#5-valores-atípicos).
