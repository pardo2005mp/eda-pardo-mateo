# Evidencias del uso de IA

Prompts enviados, respuestas completas y verificación de cada una. El trabajo está en el [README principal](../README.md).

- **Herramienta:** Claude Opus 5.6 en Claude Code
- **Fecha:** 26 de diciembre de 2026
- **Consultas:** nueve, una por archivo; las respuestas están copiadas sin modificar
- **Fuera de estas consultas:** con la misma herramienta se generaron el cuaderno, los gráficos y `verificacion.py`, se buscaron las fuentes, se compararon los votos con los de MovieLens y se propuso la primera versión de los textos

## Consultas

| N.º | Tema | Qué se decidió después de verificar |
|---|---|---|
| [00](00_resumen_general.md) | Resumen general | Usar la lista de problemas ocultos como guía de la limpieza |
| [01](01_valores_faltantes.md) | Valores faltantes | Aceptar el conteo. No imputar la duración y conservar la colección |
| [02](02_duplicados.md) | Duplicados | Aceptar: se conserva la primera fila |
| [03](03_tipos_de_datos.md) | Tipos de datos | Aceptar casi todas las conversiones. Guardar solo los nombres de cada lista y retirar `ratings` |
| [04](04_limpieza_de_texto.md) | Limpieza de texto | Aceptar que se quiten los espacios y se corrija la letra. Mayúsculas sin cambios |
| [05](05_valores_atipicos.md) | Valores atípicos | Aceptar: conservarlos y marcarlos, después de comprobar cuatro en fuentes externas |
| [06](06_renombrado_de_columnas.md) | Renombrado de columnas | Aceptar casi todos los nombres y cambiar tres |
| [07](07_analisis_univariable.md) | Análisis univariable | Aceptar: describir la duración con la mediana y el IQR |
| [08](08_analisis_bivariable.md) | Análisis bivariable | Aceptar e incorporar al cuaderno la prueba sin los valores más altos. Añadir otra con las películas de 10 votos o más |

Cada archivo tiene tres partes: el prompt, la respuesta de la IA y la verificación, donde se indica qué se comprobó, qué se aceptó y qué se cambió.

## Contexto enviado con todos los prompts

En las consultas 00 a 06:

> Eres el asistente de IA de un estudiante de Computación que realiza un análisis exploratorio de datos (EDA) con el dataset de películas pi_movies_small.csv (separador ;). Responde en español y con claridad. Ejecuta el código antes de responder y usa solo cifras que hayas obtenido al ejecutarlo. Máximo 350 palabras, más un bloque breve de código en pandas y, si ayuda, una tabla. Si algo no se puede saber con estos datos, dilo.

Las consultas 07 y 08 usaron el mismo texto, pero con el archivo ya limpio (`peliculas_limpias.csv`).

Además se enviaron instrucciones técnicas: dónde estaba el archivo, qué versión de Python usar y que la respuesta final no incluyera rutas ni nombres de usuario. No se publican porque contienen rutas de una computadora personal.

## Código

- [eda_peliculas.ipynb](eda_peliculas.ipynb): cuaderno con el código de limpieza y análisis y sus resultados. De aquí salen las capturas y los gráficos del README.
- [verificacion.py](verificacion.py): repite los cálculos solo con la biblioteca estándar de Python, sin pandas, y los compara con las cifras del README y de la evidencia 07: 85 comprobaciones, sin diferencias.
