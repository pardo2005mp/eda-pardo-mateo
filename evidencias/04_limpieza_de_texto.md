# 04. Limpieza de texto

Claude Opus 5.6 en Claude Code, 26 de diciembre de 2026 · [Todas las evidencias](README.md) · [Resultado en el README](../README.md#4-limpieza-de-texto)

## Prompt

> Revisa las columnas de texto: espacios sobrantes, mayúsculas y minúsculas, caracteres raros y formatos distintos para un mismo valor. Corrige solo lo necesario y dime cuántas celdas cambian en cada columna.

## Respuesta de la IA (sin modificar)

## Limpieza de las columnas de texto

Revisé las 19 columnas que pandas lee como texto (99 filas, 1881 celdas). Cambian **1294 celdas**, pero 1268 solo pierden espacios al final: todas esas columnas, menos `ratings`, tienen un ancho fijo y el hueco viene relleno con espacios. Solo **26 celdas** necesitan algún otro arreglo.

| Columna | Celdas que cambian | De ellas, quedan vacías | Otros arreglos, además de los espacios finales |
|---|---:|---:|---|
| `belongs_to_collection` | 99 | 93 | |
| `genres` | 98 | 0 | |
| `homepage` | 97 | 84 | |
| `original_title` | 99 | 0 | |
| `overview` | 93 | 2 | 5 con dobles espacios interiores |
| `poster_path` | 4 | 0 | |
| `production_companies` | 99 | 0 | |
| `production_countries` | 98 | 0 | |
| `spoken_languages` | 99 | 0 | 4 con una P latina en `Pусский` |
| `status` | 1 | 0 | |
| `tagline` | 98 | 54 | |
| `title` | 99 | 0 | |
| `keywords` | 99 | 0 | |
| `cast` | 97 | 0 | 1 con la tilde como carácter aparte |
| `crew` | 99 | 0 | 1 con `\t` al final de un nombre |
| `ratings` | 15 | 0 | 15 sin corchetes de lista |
| `imdb_id`, `original_language`, `release_date` | 0 | 0 | Ya eran uniformes |

### Qué encontré

- **Espacios:** 233 celdas contenían solo espacios. Antes de limpiar, `isna()` daba 0 faltantes; ahora da 233. En `status`, `"Rumored "` pasa a `"Rumored"`. En el `overview` de *Boris and Natasha* los dobles espacios separaban nombres del reparto; omite esa línea si quieres conservarlos.
- **Mayúsculas y minúsculas:** no hace falta cambiar nada. Ningún género, país, idioma, productora, palabra clave, persona o cargo aparece en dos versiones que difieran solo en mayúsculas, tildes o signos.
- **Caracteres raros:** no hay texto mal decodificado (del tipo `Ã±` por `ñ`). La P latina de `Pусский` se ve igual que la cirílica, pero impide encontrar el idioma al buscarlo. Los 14 `original_title` con tildes u otros alfabetos son correctos y quedan igual.
- **Formatos distintos:** en `ratings`, 84 filas guardan una lista y las 15 con una sola valoración, un diccionario suelto. Les añadí corchetes para que todas se lean igual.

### Qué no corregí

- **Productoras parecidas:** `Paramount` y `Paramount Pictures`, o `Columbia Pictures` y `Columbia Pictures Corporation`, tienen `id` distinto. Con estos datos no se puede confirmar que sean la misma empresa.
- **Celdas cortadas:** al menos 13 se interrumpen en el ancho máximo de su columna: 8 `overview`, 2 `cast` (*Dumb and Dumber To* y *Mulholland Drive*), 1 `genres` (*Nazis at the Center of the Earth*), 1 `production_countries` (*Liverpool*) y 1 `tagline` (*Fighting Back*). El texto perdido no está en el archivo. Las de `cast`, `genres` y `production_countries` darán error con `ast.literal_eval`. Otras 2 `homepage` llegan al tope y no se puede saber si están completas.

Los conteos usan las 99 filas originales, sin quitar antes la fila repetida de *Unicorn City*.

### Código

```python
import pandas as pd

df = pd.read_csv("pi_movies_small.csv", sep=";")
cols = df.select_dtypes(exclude=["number", "bool"]).columns   # 19 columnas de texto
antes = df[cols].copy()

# Tildes en una sola forma Unicode y sin espacios en los extremos
t = antes.apply(lambda s: s.str.normalize("NFC").str.strip())
t["overview"] = t["overview"].str.replace(r" {2,}", " ", regex=True)
# P latina (\u0050) -> Р cirílica (\u0420)
t["spoken_languages"] = t["spoken_languages"].str.replace("\u0050усский", "\u0420усский", regex=False)
# "\t" escrito al final de un nombre
t["crew"] = t["crew"].str.replace(r"\t'", "'", regex=False)
# Una sola valoración: se convierte en lista
una = t["ratings"].str.startswith("{")
t.loc[una, "ratings"] = "[" + t.loc[una, "ratings"] + "]"

print(pd.DataFrame({"cambian": (antes != t).sum(), "vacias": (t == "").sum()}))
df[cols] = t.replace("", pd.NA)   # las celdas vacías pasan a ser faltantes
```

---

## Verificación y decisión

- **Comprobado.** El cuaderno cuenta 1278 celdas con espacios en los bordes y la IA, 1294 celdas que cambian. La diferencia son 16 celdas con otros arreglos: 15 de `ratings` sin corchetes y una sinopsis con espacios dobles.
- **Aceptado.** Quitar espacios, corregir la P latina de `Pусский` y no tocar las mayúsculas, porque ya son uniformes.
- **No hizo falta.** Los corchetes de `ratings` (la columna se retiró), el `\t` al final de un nombre (se quita al extraer los nombres) y la tilde separada (está en el nombre de un personaje, que no se conserva).
- **Sin corregir.** Las sinopsis cortadas y las productoras de nombre parecido: el archivo no tiene información para completarlas ni para unirlas. La IA cuenta ocho sinopsis cortadas; al leerlas, siete terminan claramente a mitad de frase, y ese es el número que usa el README.
