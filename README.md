# Análisis exploratorio de datos (EDA) de películas

Trabajo de Consulta 1: EDA y estadística descriptiva

| Estudiante | Mateo Pardo |
|:--|:--|
| **Fecha de entrega** | 7 de enero de 2027 |
| **Dataset** | [pi_movies_small.csv, en Google Drive](https://drive.google.com/file/d/1uHvGXxrcULwZM0QiKZeCpu94GGlcHhiG/view?usp=drive_link) |
| **Herramientas** | Python 3.13, pandas, matplotlib y SciPy |
| **IA utilizada** | Claude Opus 5.6, en Claude Code ([prompts y respuestas](evidencias/README.md)) |
| **Código** | [Cuaderno ejecutado, con todos los resultados](evidencias/eda_peliculas.ipynb) |

Este trabajo explica qué es un EDA y lo aplica a un archivo de películas. Primero se limpian los datos y después se analizan la duración, las calificaciones y la relación entre presupuesto, recaudación, popularidad y votos.

## Resumen de resultados

- **El archivo parecía completo y no lo estaba.** `info()` no muestra ningún nulo, pero el 19,9 % de las celdas (553) no tienen dato: contienen espacios, listas vacías o ceros.
- **La limpieza dejó 98 películas y 27 columnas.** Se eliminó un registro duplicado, se descartaron dos columnas (`homepage`, casi vacía, y `ratings`, con votos de otras películas) y se añadió una que marca las duraciones atípicas.
- **Una película típica dura 99 minutos.** Diez duraciones quedan fuera del rango habitual, de 46,5 a 150,5 minutos. Cuatro se contrastaron con fuentes externas; no hay indicios de error y se conservaron todas.
- **Las películas más populares tienen más votos.** La correlación de Spearman, que va de −1 a 1, es 0,87. Con la calificación no se ve relación (0,02), pero aparece una moderada (0,53) al contar solo las películas con 10 votos o más.
- **Presupuesto y recaudación crecen juntos, pero hay poca evidencia.** Solo 9 de las 98 películas tienen ambos datos.

## Contenido

1. [Consulta teórica](#1-consulta-teórica)
   - [1.1 Qué es el EDA](#11-qué-es-el-eda)
   - [1.2 Objetivos del EDA](#12-objetivos-del-eda)
   - [1.3 Fases del EDA](#13-fases-del-eda)
   - [1.4 Limpieza de datos, proceso por proceso](#14-limpieza-de-datos-proceso-por-proceso)
   - [1.5 Estadística descriptiva](#15-estadística-descriptiva)
   - [1.6 Gráficos básicos](#16-gráficos-básicos)
2. [Desarrollo práctico](#2-desarrollo-práctico)
   - [2.1 Dataset y herramientas](#21-dataset-y-herramientas)
   - [2.2 Fase 1. Limpieza de datos](#22-fase-1-limpieza-de-datos)
   - [2.3 Fase 2. Análisis univariable](#23-fase-2-análisis-univariable)
   - [2.4 Fase 3. Análisis de relaciones](#24-fase-3-análisis-de-relaciones)
   - [2.5 Conclusiones y límites](#25-conclusiones-y-límites)
3. [Uso de IA](#3-uso-de-ia)
4. [Repositorio](#4-repositorio)
5. [Referencias](#5-referencias)

---

## 1. Consulta teórica

### 1.1 Qué es el EDA

El análisis exploratorio de datos (EDA, por *exploratory data analysis*) es una forma de abordar el análisis que busca comprender un conjunto de datos, sobre todo mediante gráficos: descubrir su estructura, detectar valores atípicos y comprobar supuestos. En vez de partir de un modelo fijado de antemano, deja que los datos indiquen qué modelo conviene (NIST/SEMATECH, 2012, sec. 1.1.1). El manual del NIST señala como obra fundacional el libro *Exploratory Data Analysis*, publicado por John W. Tukey en 1977.

**Por qué es importante**

- Descubre a tiempo errores de captura, patrones en los valores ausentes y variables redundantes (Iniciativa Aporta, 2024, p. 1).
- Comprueba los supuestos de las técnicas que se usarán después. Muchas pruebas clásicas suponen, por ejemplo, que los datos siguen una distribución normal; si no se verifica, la validez de sus conclusiones queda en duda (NIST/SEMATECH, 2012, sec. 1.1.2.6).
- Muestra lo que un resumen numérico oculta, como se ve en el primer ejemplo.

**Ejemplos breves**

1. **El mismo resumen, datos distintos.** El cuarteto de Anscombe son cuatro conjuntos de 11 pares de datos con casi la misma media, la misma recta de regresión y la misma correlación (0,82). Al graficarlos resultan muy diferentes: uno es lineal, otro es una curva y en los otros dos un solo punto alejado altera el resultado (Anscombe, 1973, como se citó en NIST/SEMATECH, 2012, sec. 1.1.6).
2. **Ceros que significan "sin dato".** En un conjunto de ejemplo con unos 54 000 diamantes, algunos miden 0 mm de ancho, algo imposible. Eran datos faltantes que no se habrían descubierto buscando solo valores nulos (Wickham et al., 2023, sec. 10.3.2).
3. **El mismo problema en este trabajo.** 85 de los 99 registros tienen presupuesto 0 y pandas los cuenta como datos completos.

### 1.2 Objetivos del EDA

El objetivo principal es comprender lo mejor posible los datos y su estructura (NIST/SEMATECH, 2012, sec. 1.1.4). En la práctica se concreta en estas preguntas, adaptadas del mismo manual (sec. 1.1.1) y de Peng y Matsui (2017, cap. 4):

| Objetivo | Pregunta que responde | Ejemplo en este trabajo |
|---|---|---|
| Conocer la estructura | ¿Cuántos registros y variables hay, y de qué tipo son? | 99 filas, 28 columnas y una fecha guardada como texto |
| Evaluar la calidad | ¿Faltan datos, hay duplicados o valores imposibles? | 553 celdas sin dato y una película repetida |
| Describir cada variable | ¿Cuál es su valor típico y cuánto varía? | La duración mediana es de 99 minutos |
| Detectar valores atípicos | ¿Qué valores se alejan del resto y por qué? | Una miniserie de 360 minutos |
| Encontrar relaciones | ¿Qué variables cambian juntas? | La popularidad y el número de votos |
| Orientar el análisis posterior | ¿Los datos alcanzan para responder? ¿Qué técnica conviene? | Solo 9 películas tienen presupuesto y recaudación a la vez |

### 1.3 Fases del EDA

No hay un número oficial de fases. La guía de datos.gob.es, por ejemplo, propone cinco: análisis descriptivo, ajuste de los tipos de variables, tratamiento de los datos ausentes, tratamiento de los atípicos y análisis de la correlación (Iniciativa Aporta, 2024, pp. 2–3). Este trabajo sigue cinco pasos:

| Paso | Qué se hace | Con qué, en Python |
|---|---|---|
| 1. Cargar y entender | Leer el archivo, contar filas y columnas, revisar los tipos y mirar algunas filas | `read_csv()`, `info()`, `head()` |
| 2. Limpiar | Corregir lo que distorsionaría los resultados ([sección 1.4](#14-limpieza-de-datos-proceso-por-proceso)) | `drop_duplicates()`, `to_datetime()`, `rename()` |
| 3. Analizar cada variable | Calcular estadísticas y ver la forma de la distribución | `describe()`, histograma, diagrama de caja |
| 4. Analizar relaciones | Comparar dos o más variables | Diagrama de dispersión, `corr()` |
| 5. Comunicar | Explicar los hallazgos, las decisiones y los límites | Informe o README |

En el desarrollo práctico, la Fase 1 reúne los pasos 1 y 2; la Fase 2 es el paso 3, y la Fase 3, el paso 4.

Casi siempre conviene estudiar cada variable por separado antes de analizar varias a la vez (Seltman, 2018, p. 62). El proceso es un ciclo y no una línea recta: lo aprendido en un paso genera preguntas nuevas (Wickham et al., 2023, sec. 10.1). En este trabajo, por ejemplo, la decisión de no rellenar las duraciones faltantes se apoya en una prueba hecha más adelante, al estudiar los valores atípicos ([captura 13](#5-valores-atípicos)).

### 1.4 Limpieza de datos, proceso por proceso

Limpiar datos es encontrar y quitar errores e incoherencias para que ganen calidad (Rahm y Do, 2000, p. 3). No es un paso neutro: imputar valores (rellenar los que faltan) o tratar atípicos influye en los resultados. Por eso la limpieza debe poder repetirse igual, algo que se consigue dejando cada acción escrita en código (de Jonge y van der Loo, 2013, p. 7).

Los ejemplos usan esta tabla ficticia de estudiantes, que reúne los seis problemas:

| Fila | Nombre Estudiante | EDAD | Fecha Ingreso | nota |
|---|---|---|---|---|
| 1 | `"  ana pérez "` | 19 | `"05/09/2025"` | `"8,5"` |
| 2 | `"Luis Mora"` | 20 | `"05/09/2025"` | *(vacía)* |
| 3 | `"Luis Mora"` | 20 | `"05/09/2025"` | *(vacía)* |
| 4 | `"EVA RUIZ"` | 21 | `"05/09/2025"` | `"9,0"` |
| 5 | `"Juan Vera"` | 190 | `"05/09/2025"` | `"7,0"` |

#### Valores faltantes: imputar o eliminar

Un valor faltante es un dato que no se registró. Primero hay que encontrarlo, porque puede estar disfrazado de dato válido (Pearson, 2006). Al leer un CSV, pandas marca como `NaN` las celdas vacías (The pandas development team, 2026), pero cuenta como datos un 0 o un texto formado solo por espacios. Después se elige un tratamiento:

- **Eliminar** la fila o la columna. Es cómodo, pero se pierde información. Al quitar filas, además, los resultados pueden quedar sesgados si los datos no faltan completamente al azar (van Buuren, 2018, sec. 1.3.1).
- **Imputar**, es decir, poner un valor estimado, como la media o la mediana, o una etiqueta si es un texto. Conserva el registro, pero usar siempre el mismo número reduce artificialmente la variación, así que conviene reservarlo para cuando faltan muy pocos valores (van Buuren, 2018, sec. 1.3.3; Zhang, 2016).
- **Dejarlo como faltante** cuando no hay una base razonable para estimarlo.

*Ejemplo.* Falta la nota de Luis. Eliminar su fila haría perder también su edad y su fecha de ingreso. Imputarla con la mediana de las demás notas (7,0; 8,5 y 9,0) da 8,5, una vez convertidas en números.

#### Duplicados: unicidad de los registros

Cada persona, producto o película debe aparecer una sola vez, porque los registros repetidos distorsionan las estadísticas y pueden llevar a conclusiones equivocadas (Rahm y Do, 2000, p. 3). Se buscan filas idénticas y también identificadores repetidos: la columna que identifica a cada registro debe tener tantos valores distintos como filas (Rahm y Do, 2000, p. 8). Comparar solo una columna que no identifica al registro, como el nombre, puede borrar datos legítimos.

*Ejemplo.* Las filas 2 y 3 son iguales en todas las columnas, así que se conserva la primera. Dos estudiantes llamados Luis Mora con distinto número de matrícula no serían un duplicado.

#### Tipos de datos: números, fechas y texto

Cada columna debe guardarse en un tipo acorde con lo que representa (de Jonge y van der Loo, 2013, p. 12). Un número guardado como texto no se puede promediar, y con una fecha guardada como texto no se pueden calcular días transcurridos.

*Ejemplo.* `"8,5"` se convierte en el número 8.5, con el punto decimal que usa Python. `"05/09/2025"` puede leerse como 5 de septiembre o como 9 de mayo, por lo que se indica que el formato es día/mes/año y queda 2025-09-05. Un número de matrícula, en cambio, se guardaría como texto: es un código, no una cantidad.

#### Limpieza de texto: formatos, mayúsculas y espacios

Para el computador, `"Eva Ruiz"`, `"EVA RUIZ"` y `"Eva Ruiz "` son tres valores distintos, y cada variante cuenta como una categoría aparte (de Jonge y van der Loo, 2013, p. 23). Por eso se quitan los espacios sobrantes, se fija un criterio de mayúsculas y se usa un solo formato para cada dato.

*Ejemplo.* `"  ana pérez "` pasa a `"Ana Pérez"` y `"EVA RUIZ"`, a `"Eva Ruiz"`. Si la tabla tuviera la carrera escrita como `"Computación"`, `"Comp."` y `"COMPUTACION"`, se dejaría una sola forma.

#### Valores atípicos: identificación y tratamiento

Un valor atípico se aleja mucho del resto. Una regla habitual señala los que quedan por debajo de Q1 − 1,5 × IQR o por encima de Q3 + 1,5 × IQR, donde Q1 y Q3 son el primer y el tercer cuartil (el 25 % de los datos queda por debajo de Q1 y el 75 %, por debajo de Q3) e IQR, el rango intercuartílico, es la distancia entre ambos (NIST/SEMATECH, 2012, sec. 7.1.6). La regla identifica, pero no decide: el valor puede ser un error o un caso real, y primero hay que investigar por qué apareció. Si se comprueba que es un error, se corrige o se elimina; si no, lo habitual es conservarlo y usar medidas resistentes, como la mediana (NIST/SEMATECH, 2012, sec. 1.3.5.17).

*Ejemplo.* Si las edades de todo el curso fueran 18, 19, 19, 20, 20, 21, 21 y 190, entonces Q1 = 19, Q3 = 21 e IQR = 2. El límite superior sería 21 + 1,5 × 2 = 24, así que 190 queda fuera. Es una edad imposible: si la ficha de Juan dice 19, se corrige; si no se puede confirmar, se deja como faltante. Una estudiante de 62 años también quedaría fuera, pero sería un caso real y se conservaría.

#### Renombrado de columnas: estandarización

Los nombres deben ser claros y seguir un solo estilo. La guía de estilo de Python recomienda escribir los nombres de las variables en minúsculas y separar las palabras con guion bajo cuando ayude a leerlos (van Rossum et al., 2001). Conviene aplicar ese criterio a las columnas, evitar espacios y tildes e indicar la unidad cuando haga falta.

*Ejemplo.* `Nombre Estudiante` pasa a `nombre`, `EDAD` a `edad`, `Fecha Ingreso` a `fecha_ingreso` y `nota` a `nota_sobre_10`.

**La tabla de ejemplo después de los seis procesos:**

| nombre | edad | fecha_ingreso | nota_sobre_10 |
|---|---|---|---|
| Ana Pérez | 19 | 2025-09-05 | 8.5 |
| Luis Mora | 20 | 2025-09-05 | 8.5 *(imputada)* |
| Eva Ruiz | 21 | 2025-09-05 | 9.0 |
| Juan Vera | 19 *(corregida)* | 2025-09-05 | 7.0 |

### 1.5 Estadística descriptiva

La estadística descriptiva resume una variable con pocos números. Las medidas de **tendencia central** indican su valor típico y las de **dispersión**, cuánto varían los datos. La tabla usa como ejemplo siete películas que duran 90, 90, 90, 95, 105, 105 y 300 minutos.

| Medida | Qué indica | Cálculo en el ejemplo |
|---|---|---|
| **Media** | El promedio. Los valores extremos la desplazan | (90 + 90 + 90 + 95 + 105 + 105 + 300) ÷ 7 = 125 min |
| **Mediana** | El valor central de los datos ordenados; si hay una cantidad par, el promedio de los dos centrales. Resiste los extremos | 90, 90, 90, **95**, 105, 105, 300 → 95 min |
| **Moda** | El valor que más se repite; puede haber más de uno. También sirve para categorías | 90 min, que aparece tres veces |
| **Varianza** | El promedio de las distancias a la media elevadas al cuadrado | Σ(x − 125)² ÷ (7 − 1) = 6000 min² |
| **Desviación estándar** | La raíz de la varianza: la dispersión en la unidad original | √6000 = 77,5 min |
| **Rango intercuartílico (IQR)** | La amplitud del 50 % central. Resiste los extremos | Q3 − Q1 = 105 − 90 = 15 min |

Las definiciones siguen a Illowsky y Dean (2022, secs. 2.3, 2.5 y 2.7). En la varianza se divide entre n − 1, y no entre n, porque los datos son una muestra y así se estima mejor la varianza de la población. Los cuartiles se calculan con el método que pandas usa por defecto; otros dan valores algo distintos, sobre todo con pocos datos (NIST/SEMATECH, 2012, sec. 7.2.6.2).

Una sola película de 300 minutos lleva la media a 125, aunque ninguna de las otras seis pasa de 105, y también dispara la desviación estándar. La mediana y el IQR no cambiarían si durara 110. Por eso suelen preferirse cuando hay valores extremos (NIST/SEMATECH, 2012, secs. 1.3.5.1 y 1.3.5.6).

La **asimetría** indica hacia qué lado se alarga la distribución: es cercana a 0 si los datos son simétricos, positiva si la cola larga está a la derecha y negativa si está a la izquierda (NIST/SEMATECH, 2012, sec. 1.3.5.11).

### 1.6 Gráficos básicos

| Gráfico | Qué muestra | Cómo se lee |
|---|---|---|
| **Histograma** | Cómo se reparte una variable numérica | Agrupa los valores en intervalos y cada barra cuenta cuántos caen en el suyo. Se observan el centro, la dispersión, la simetría, los picos y los valores alejados |
| **Diagrama de caja** | El resumen de una variable y sus posibles atípicos | La caja va de Q1 a Q3 y la línea interior es la mediana. Cada bigote llega al último dato situado a no más de 1,5 × IQR de la caja; los puntos sueltos son posibles atípicos |
| **Diagrama de dispersión** | La relación entre dos variables numéricas | Cada punto es un registro. Si la nube sube hacia la derecha, la relación es positiva; si baja, es negativa |

Las descripciones siguen el manual del NIST (NIST/SEMATECH, 2012, secs. 1.3.3.14, 1.3.3.7 y 1.3.3.26).

La **correlación** resume esa relación con un número entre −1 y 1. El signo indica si una variable sube o baja cuando la otra aumenta, y cuanto más cerca está de 0, más débil es la relación. La de Pearson mide cuánto se acercan los puntos a una recta y es sensible a los valores extremos. La de Spearman compara el orden de los valores: resiste mejor los extremos y también detecta relaciones que siempre crecen o siempre decrecen, aunque no sean rectas (Schober et al., 2018). Ninguna demuestra que una variable cause la otra.

---

## 2. Desarrollo práctico

### 2.1 Dataset y herramientas

`pi_movies_small.csv` tiene 99 filas y 28 columnas separadas por punto y coma. Cada fila es una película, con su título, sinopsis, fecha de estreno, duración, presupuesto, recaudación, votos, géneros y reparto, entre otros datos. El CSV no se incluye en el repositorio; se descarga desde [Google Drive](https://drive.google.com/file/d/1uHvGXxrcULwZM0QiKZeCpu94GGlcHhiG/view?usp=drive_link).

El archivo no indica su origen, pero sus 28 columnas corresponden a las de *The Movies Dataset* (Banik, 2017a), que reúne dos catálogos: las fichas de películas de The Movie Database (TMDB) y los votos de MovieLens (Harper y Konstan, 2015).

Se trabajó con Python 3.13, pandas 3.1.2, matplotlib 3.11.2 y SciPy 1.18.1. Todas las capturas son del [cuaderno ejecutado](evidencias/eda_peliculas.ipynb). En el texto se usa coma decimal; en las capturas aparece el punto que escribe Python.

### 2.2 Fase 1. Limpieza de datos

#### Resumen general

Prompt y respuesta de la IA: [evidencia 00](evidencias/00_resumen_general.md).

![Salida de info() con 99 filas, 28 columnas y ningún valor nulo](img/captura_01_info.png)

**Captura 1. `info()` antes de limpiar.** Las 28 columnas tienen 99 valores no nulos: según pandas, no falta ningún dato. Los tipos ya dan una señal de alerta, porque `release_date` se leyó como texto (`str`), igual que las columnas que guardan listas, como `genres` o `cast`.

![Primeras cinco filas del archivo original](img/captura_02_head.png)

**Captura 2. `head()` antes de limpiar.** Las primeras filas contradicen a `info()`. Hay presupuestos en 0, una lista vacía (`[]`) en `keywords` y celdas de `belongs_to_collection` y `homepage` que solo contienen espacios (pandas las recorta y muestra `...`). Son datos que faltan, aunque se cuenten como presentes.

#### Tabla de limpieza

Los prompts están copiados tal como se enviaron; todos llevaban además un [contexto común](evidencias/README.md#contexto-enviado-con-todos-los-prompts). Cada uno enlaza a la respuesta completa de la IA y a su verificación.

| Proceso | Problema encontrado | Prompt utilizado | Solución aplicada | Resultado (antes/después) |
|---|---|---|---|---|
| **[1. Valores faltantes](#1-valores-faltantes)** | pandas cuenta 0 nulos, pero hay 553 celdas sin dato en 15 columnas: 233 con espacios, 137 con listas vacías y 183 con ceros sin sentido | "info() indica que ninguna columna tiene nulos. Busca faltantes ocultos: celdas solo con espacios, ceros imposibles y listas vacías []. Cuéntalos por columna y recomienda en cuáles imputar, en cuáles eliminar y en cuáles dejar el dato como faltante." ([respuesta](evidencias/01_valores_faltantes.md)) | Se marcaron como `NaN`. Se eliminó `homepage`, se imputó una etiqueta en tres columnas de texto y se dejaron como faltantes las cifras y las listas | **Antes:** 0 faltantes reconocidos, 28 columnas.<br>**Después:** 553 tratados (84 eliminados, 149 imputados y 320 conservados como `NaN`), 27 columnas |
| **[2. Duplicados](#2-duplicados)** | *Unicorn City* aparece en dos filas idénticas | "Busca duplicados de tres formas: filas idénticas, id o imdb_id repetidos, y mismo título con la misma fecha de estreno. Muéstralos, indica cuál conservar y comprueba que cada película quede una sola vez." ([respuesta](evidencias/02_duplicados.md)) | Se conservó la primera fila con `drop_duplicates()` | **Antes:** 99 filas, 1 `id` repetido.<br>**Después:** 98 filas, 0 `id` repetidos |
| **[3. Tipos de datos](#3-tipos-de-datos)** | La fecha está como texto, el `id` como número y nueve columnas guardan listas o diccionarios como texto; cuatro celdas están cortadas | "Compara el tipo de cada columna con su contenido real: números, fechas, booleanos y listas guardadas como texto. Propón la conversión de cada una y verifica que no se pierdan datos; si alguna celda falla al convertir, explica por qué." ([respuesta](evidencias/03_tipos_de_datos.md)) | Se convirtieron la fecha, el `id` y ocho columnas de listas. Se cerraron las listas cortadas y se descartó `ratings`, con votos de otras películas | **Antes:** 0 columnas de fecha y 0 listas legibles, 27 columnas.<br>**Después:** 1 de fecha y 8 listas legibles, 0 celdas perdidas al convertir, 26 columnas |
| **[4. Limpieza de texto](#4-limpieza-de-texto)** | 1278 de las 1881 celdas de texto tienen espacios de relleno. Además, `status` contiene `"Rumored "` y una letra rusa está escrita con una P latina | "Revisa las columnas de texto: espacios sobrantes, mayúsculas y minúsculas, caracteres raros y formatos distintos para un mismo valor. Corrige solo lo necesario y dime cuántas celdas cambian en cada columna." ([respuesta](evidencias/04_limpieza_de_texto.md)) | Se quitaron los espacios y se corrigió la letra. **Mayúsculas: sin cambios**, porque ya eran uniformes | **Antes:** `"Rumored "`; primer título, 72 caracteres.<br>**Después:** `"Rumored"`; primer título, 35 caracteres; 338 celdas corregidas en este paso y ninguna con espacios sobrantes |
| **[5. Valores atípicos](#5-valores-atípicos)** | 10 de 94 duraciones quedan fuera del rango de 46,5 a 150,5 minutos | "Aplica la regla de 1,5 × IQR a runtime, sin contar los ceros. Lista qué películas quedan fuera de los límites, investiga si son errores o valores reales y recomienda si conviene eliminarlas, corregirlas o conservarlas." ([respuesta](evidencias/05_valores_atipicos.md)) | **Valores: sin cambios**, porque no hay indicios de error. Se marcaron en una columna nueva, `duracion_atipica` | **Antes:** 0 identificadas, 26 columnas.<br>**Después:** 10 identificadas, 0 eliminadas, 27 columnas |
| **[6. Renombrado de columnas](#6-renombrado-de-columnas)** | El formato ya era uniforme, pero los nombres estaban en inglés y no decían la unidad | "Revisa si los nombres de las columnas siguen un estándar. Propón un diccionario para pasarlos a español en snake_case, con la unidad cuando haga falta (minutos, dólares), y comprueba que no queden nombres repetidos." ([respuesta](evidencias/06_renombrado_de_columnas.md)) | Se aplicó un diccionario con 26 nombres en español | **Antes:** `runtime`, `budget`.<br>**Después:** `duracion_minutos`, `presupuesto_usd`; 26 renombradas y ninguna repetida |

#### 1. Valores faltantes

![Conteo de faltantes ocultos por columna](img/captura_03_faltantes_antes.png)

**Captura 3. Faltantes ocultos.** La columna `isna()` está en cero y las otras tres muestran lo que pandas no ve. En `vote_average`, el 0 se cuenta como faltante solo si la película no tiene votos, porque sin votos no puede haber calificación. Aquí, faltante significa que el archivo no tiene el dato, y no siempre es un error: una película puede no pertenecer a una saga, y una miniserie puede no tener recaudación en cines. El autor de *The Movies Dataset* también trata como faltantes los ceros del presupuesto y de la recaudación (Banik, 2017b).

![Gráfico de barras con el porcentaje de faltantes por columna](img/grafico_01_faltantes.png)

**Gráfico 1. Porcentaje de faltantes por columna.** Cinco columnas tienen más de la mitad de sus celdas sin dato, y en la colección, el presupuesto, la página web y la recaudación falta más del 84 %.

No se eliminaron filas porque solo 2 de las 99 están completas. El tratamiento se decidió columna por columna:

| Decisión | Columnas | Motivo |
|---|---|---|
| **Eliminar la columna** | `homepage` | Falta en el 84,8 % y un enlace web no aporta al análisis |
| **Imputar una etiqueta** | `belongs_to_collection`, `tagline`, `overview` | Son textos descriptivos. "Sin colección", "Sin eslogan" y "Sin sinopsis" indican que el archivo no registra ese dato. La colección falta más que `homepage`, pero permite reconocer las sagas |
| **Dejar como faltante** | `budget`, `revenue`, `vote_average` | Rellenar el presupuesto o la recaudación sería inventar más del 84 % de los datos, y una película sin votos no tiene calificación |
| **Dejar como faltante** | `runtime` | Solo faltan 4, pero imputar la mediana distorsiona la distribución ([captura 13](#5-valores-atípicos)) |
| **Dejar como faltante** | `keywords`, `production_companies`, `production_countries`, `spoken_languages`, `genres`, `cast`, `crew` | No hay una forma segura de deducir el dato a partir de otras columnas |

`poster_path`, `adult` y `video` tampoco se usan en el análisis, pero se conservaron porque están completas. `adult` y `video` valen `False` en todas las películas, así que no sirven para compararlas.

![Faltantes después del tratamiento](img/captura_04_faltantes_despues.png)

**Captura 4. Después del tratamiento.** Los 553 faltantes se reparten en 84 eliminados, 149 imputados y 320 conservados como `NaN`. Ahora pandas los reconoce y los excluye de los cálculos: ya no hay películas de 0 minutos ni de 0 dólares.

#### 2. Duplicados

![Filas duplicadas de Unicorn City](img/captura_05_duplicados_antes.png)

**Captura 5. Antes.** Las tres búsquedas (fila idéntica, identificador repetido y mismo título con la misma fecha) señalan el mismo caso: *Unicorn City*, en los índices 50 y 51 de pandas, que cuenta desde 0.

![Comprobación sin duplicados](img/captura_06_duplicados_despues.png)

**Captura 6. Después.** Quedan 98 películas, cada una con `id` e `imdb_id` únicos. Las dos filas eran iguales en todas las columnas, así que no se perdió información. Si no se quitara, esa película contaría dos veces en cada promedio.

#### 3. Tipos de datos

![Comparación entre el tipo actual y el tipo correcto](img/captura_07_tipos_antes.png)

**Captura 7. Antes.** El `id` se leyó como número, pero es un código y no tiene sentido promediarlo. La fecha y las listas se leyeron como texto, así que no se pueden restar fechas ni contar géneros. Los demás números ya estaban bien leídos; `budget` aparece como `float64` porque pandas pasa a decimales una columna de enteros cuando se marcan sus faltantes con `NaN`.

![Resultado de la conversión de tipos](img/captura_08_tipos_despues.png)

**Captura 8. Después.** Las 98 fechas se convirtieron sin pérdidas y van de 1914 a 2015. Las listas pasaron de `[{'id': 35, 'name': 'Comedy'}, …]` a `Comedy | Crime`: siguen siendo texto, pero cada nombre se lee y se puede separar. De cada elemento se guardó solo el nombre; los códigos, los personajes y los cargos se descartaron porque el análisis no los usa. Cuatro listas venían cortadas desde el archivo original y se cerraron en el último elemento completo. En *Liverpool*, el corte dejó solo el código `DE`; como en otras tres filas ese código es Germany, el país se completó.

![Votos de la columna ratings con fecha anterior al estreno](img/captura_09_ratings.png)

**Captura 9. Por qué se descartó `ratings`.** La IA avisó en el resumen general de que ocho películas tenían votos anteriores a su estreno. Al contarlos son 8468 de los 21 816 (38,8 %). Las cantidades tampoco cuadran: *The Hunger Games: Catching Fire* tiene 6656 votos en TMDB y solo 2 en `ratings`. El motivo es que los votos pertenecen a otras películas: TMDB y MovieLens las numeran de forma distinta (GroupLens Research, 2023), pero aquí se unieron como si el número fuera el mismo. El 100, por ejemplo, es *Lock, Stock and Two Smoking Barrels* en TMDB y *City Hall* en MovieLens. Una comparación con datos públicos de MovieLens lo confirma ([evidencia 03](evidencias/03_tipos_de_datos.md)), así que la columna se eliminó.

#### 4. Limpieza de texto

![Espacios sobrantes antes de la limpieza](img/captura_10_texto_antes.png)

**Captura 10. Antes.** El título de la primera película ocupa 72 caracteres, de los que 37 son espacios de relleno. El relleno representa el 72,6 % de los caracteres de texto del archivo. En `status`, el espacio final hace que `'Rumored '` no aparezca al buscar `'Rumored'`.

![Texto corregido](img/captura_11_texto_despues.png)

**Captura 11. Después.** Se corrigieron 338 celdas en siete columnas; las demás ya habían quedado limpias al tratar los faltantes y convertir las listas. En cuatro celdas, `Pусский` ("ruso") tenía una P latina que a simple vista es igual a la letra rusa, pero impide encontrar ese idioma en una búsqueda.

**Las mayúsculas no requirieron cambios.** Ningún título está escrito todo en mayúsculas o en minúsculas, y todos los códigos de idioma tienen dos letras minúsculas.

**Lo que no se pudo corregir.** Al menos siete sinopsis y un eslogan llegan cortados, y el texto perdido no está en el archivo.

#### 5. Valores atípicos

![Diez películas fuera de los límites de duración](img/captura_12_atipicos_antes.png)

**Captura 12. Películas fuera de los límites.** La regla de 1,5 × IQR fija el rango habitual entre 46,5 y 150,5 minutos. Quedan fuera diez películas: tres cortas y siete largas. La regla también señala valores en las demás columnas numéricas, sobre todo en votos (18) y popularidad (14). Todos se conservaron. Los de votos y popularidad muestran que unas pocas películas son mucho más conocidas que el resto; por eso la [Fase 3](#24-fase-3-análisis-de-relaciones) usa la correlación de Spearman.

Una duración extrema puede ser un error o un formato distinto. El dataset no indica el formato, así que se consultaron fuentes externas para las tres más largas y una de las más cortas:

| Película | Minutos en el dataset | Qué dice la fuente externa |
|---|---|---|
| *Scarlett* (1994) | 360 | Miniserie de CBS en cuatro noches de dos horas (Voorhees, 1994) |
| *Cambridge Spies* (2003) | 235 | Miniserie de cuatro episodios (The Movie Database, s. f.-a) |
| *The Great Los Angeles Earthquake* (1990) | 180 | Producción de NBC en dos partes, cuatro horas en total (Hill, 1990) |
| *God Is the Bigger Elvis* (2012) | 37 | Documental de 37 minutos (International Documentary Association, s. f.) |

En *Scarlett* y en la producción de NBC, las fuentes dan la franja de emisión: ocho y cuatro horas. El dataset registra menos (seis y tres), probablemente porque no cuenta la publicidad. Las otras seis duraciones (12, 43, 152, 162, 166 y 179 minutos) son posibles para un corto o un largometraje. **Por eso no se corrigió ni se eliminó ninguna**: se marcaron en la columna `duracion_atipica`, que permite repetir cualquier cálculo con y sin ellas.

![Prueba de imputar o eliminar duraciones](img/captura_13_atipicos_prueba.png)

**Captura 13. Qué pasaría con otras decisiones.** Imputar las cuatro duraciones faltantes con la mediana baja el IQR de 26 a 23 minutos y convierte en atípicas a tres películas que no lo eran. Eliminar las diez atípicas reduce la desviación estándar de 39,9 a 17,1, pero borra películas reales, y la regla volvería a señalar otras tres. Por eso no se imputó ni se eliminó.

#### 6. Renombrado de columnas

![Nombres originales de las columnas](img/captura_14_renombrado_antes.png)

**Captura 14. Antes.** Los 26 nombres ya estaban en minúsculas y con guion bajo (`snake_case`), así que **el formato no requirió cambios**. Faltaba claridad: estaban en inglés, y `runtime` o `budget` no decían en qué unidad están.

![Nombres nuevos de las columnas](img/captura_15_renombrado_despues.png)

**Captura 15. Después.** Se renombraron 26 columnas y ninguna se repite. `_minutos` y `_usd` indican la unidad. El archivo no menciona la moneda; se usó el dólar porque TMDB registra así el presupuesto y la recaudación (The Movie Database, s. f.-c).

<details>
<summary><b>Diccionario completo de nombres (26 columnas)</b></summary>

| Original | Nuevo | Original | Nuevo |
|---|---|---|---|
| `id` | `id_tmdb` | `belongs_to_collection` | `coleccion` |
| `imdb_id` | `id_imdb` | `production_companies` | `productoras` |
| `title` | `titulo` | `production_countries` | `paises_produccion` |
| `original_title` | `titulo_original` | `spoken_languages` | `idiomas_hablados` |
| `original_language` | `idioma_original` | `keywords` | `palabras_clave` |
| `release_date` | `fecha_estreno` | `cast` | `reparto` |
| `runtime` | `duracion_minutos` | `crew` | `equipo_tecnico` |
| `budget` | `presupuesto_usd` | `overview` | `sinopsis` |
| `revenue` | `recaudacion_usd` | `tagline` | `eslogan` |
| `popularity` | `popularidad` | `status` | `estado` |
| `vote_average` | `calificacion_promedio` | `poster_path` | `ruta_poster` |
| `vote_count` | `cantidad_votos` | `adult` | `es_para_adultos` |
| `genres` | `generos` | `video` | `es_video` |

</details>

#### Resultado de la limpieza

![Salida de info() después de limpiar](img/captura_16_info_final.png)

**Captura 16. `info()` después de limpiar.** Comparada con la captura 1, ahora se ve cuántos datos hay de verdad: 94 duraciones, 88 calificaciones, 15 recaudaciones y 14 presupuestos. `coleccion`, `eslogan` y `sinopsis` siguen con 98 porque sus huecos llevan una etiqueta; con dato real hay 6, 44 y 96.

| | Antes | Después |
|---|---:|---:|
| Filas | 99 | 98 |
| Columnas | 28 | 27 |
| Filas duplicadas | 1 | 0 |
| Faltantes que pandas reconoce | 0 | 317 |
| Celdas de texto con espacios sobrantes | 1278 | 0 |
| Columnas con tipo de fecha | 0 | 1 |

De las 28 columnas se descartaron dos y se añadió `duracion_atipica`. Los 320 faltantes conservados en el primer proceso son ahora 317, porque tres estaban en la fila duplicada.

### 2.3 Fase 2. Análisis univariable

Prompt y respuesta de la IA: [evidencia 07](evidencias/07_analisis_univariable.md).

**Variable elegida: la duración en minutos.** Tiene dato en 94 de las 98 películas, mientras que el presupuesto y la recaudación solo lo tienen en 14 y 15.

![Estadísticas de duración y calificación](img/captura_17_estadisticas.png)

**Captura 17. Estadísticas de la duración y la calificación.** Los cálculos excluyen las películas sin dato. La tabla explica las medidas de la duración:

| Medida | Valor | Qué dice de las películas |
|---|---|---|
| Media | 103,35 min | Es el promedio, elevado por unas pocas películas muy largas |
| Mediana | 99 min | La mitad de las películas dura 99 minutos o menos |
| Moda | 87 y 100 min | Son las duraciones más repetidas, con seis películas cada una |
| Desviación estándar | 39,92 min | Es una dispersión alta, causada sobre todo por los valores extremos |
| Varianza | 1593,24 min² | Es la desviación estándar al cuadrado; no se interpreta en minutos |
| Rango intercuartílico | 26 min (de 85,5 a 111,5) | La mitad central de las películas cabe en menos de media hora de diferencia |
| Mínimo y máximo | 12 y 360 min | Van de un corto de animación a una miniserie |
| Asimetría | 3,32 | Es positiva: la cola larga está a la derecha |

![Histograma de la duración](img/grafico_02_histograma_duracion.png)

**Gráfico 2. Histograma de la duración.** 64 de las 94 películas (68 %) duran entre 80 y 119 minutos. Hay un solo bloque central y una cola larga hacia la derecha, formada por pocas películas muy largas. Esa cola explica que la media (103,4) supere a la mediana (99).

![Diagrama de caja de la duración](img/grafico_03_caja_duracion.png)

**Gráfico 3. Diagrama de caja de la duración.** La caja va de 85,5 a 111,5 minutos y los bigotes llegan a 65 y 150, las duraciones más alejadas que siguen dentro de los límites. Los puntos naranjas son los diez valores atípicos; los de 179 y 180 minutos casi coinciden. *Scarlett*, con 360 minutos, está muy separada del resto.

**Interpretación.** Se puede observar que una película típica dura unos 99 minutos y que la mayoría está entre 80 y 119. Comparando la media (103,4) con la mediana (99), vemos que la media es más alta, porque unas pocas películas muy largas la suben. Si quitamos las diez duraciones extremas, la mediana casi no cambia (baja a 98), pero la desviación estándar baja mucho, de 39,9 a 17,1. O sea que solo diez películas causan más de la mitad de la dispersión. Por eso, para la duración es mejor fijarse en la mediana y en el rango intercuartílico.

**Segunda variable: la calificación promedio**

![Histograma y diagrama de caja de la calificación](img/grafico_04_calificacion.png)

**Gráfico 4. Distribución de la calificación.** La mitad central está entre 5,1 y 7, con una mediana de 6,1. Aquí la cola está a la izquierda (asimetría de −0,80): cuatro películas con notas de 1 a 1,8 quedan como atípicas. Se conservaron porque son notas posibles, aunque cada una sale de cinco votos o menos.

**Interpretación.** Se puede observar que cerca de la mitad de las películas tiene una nota entre 5,1 y 7. Pero no todas las notas son igual de confiables: 40 de las 88 películas calificadas tienen cuatro votos o menos, y las dos mejores notas (9,5) salen de un solo voto cada una. Por eso no podemos decir que esas dos sean las mejores películas. Además, en el archivo original las diez películas sin votos tenían nota 0, aunque nadie las había calificado. Comparando las dos medias, con esos ceros y sin ellos, vemos un aumento de 5,43 a 6,05.

### 2.4 Fase 3. Análisis de relaciones

Prompt y respuesta de la IA: [evidencia 08](evidencias/08_analisis_bivariable.md).

Se compararon las seis variables numéricas por pares y se estudiaron con más detalle dos relaciones: popularidad con número de votos y presupuesto con recaudación. La popularidad es un índice de TMDB, sin unidad, que combina votos, visitas y usuarios que marcan la película como favorita, entre otros datos (The Movie Database, s. f.-b). La medida principal es Spearman, porque hay muchos valores extremos; Pearson se muestra como contraste.

![Matriz de correlación de Spearman](img/grafico_05_correlacion.png)

**Gráfico 5. Matriz de correlación.** Cada celda muestra la correlación y el número de películas con ambos datos (n). Presupuesto, recaudación, votos y popularidad crecen juntos, con valores de 0,65 a 0,87. La duración también sube con la recaudación (0,76) y con el presupuesto (0,57). La calificación apenas se relaciona con las demás variables (de 0,02 a 0,23), aunque la captura 18 matiza ese resultado. Las celdas con presupuesto o recaudación usan entre 9 y 15 películas, así que son solo un indicio.

![Tabla de correlaciones con todas las películas y con una prueba para cada par](img/captura_18_correlaciones.png)

**Captura 18. Tres correlaciones, puestas a prueba.** La de popularidad y votos se mantiene al quitar las cinco películas más populares: Spearman pasa de 0,87 a 0,84. Pearson, en cambio, baja de 0,89 a 0,65, porque le afectan más los valores extremos. La de presupuesto y recaudación se debilita mucho al quitar las tres más caras (de 0,81 a 0,37). La de popularidad y calificación pasa de 0,02 a 0,53 al dejar solo las 27 películas con 10 votos o más, cuyas notas son más fiables.

**Popularidad y número de votos**

![Dispersión de popularidad y número de votos](img/grafico_06_popularidad_votos.png)

**Gráfico 6. Popularidad según el número de votos.** Cada punto es una película y la línea azul es la tendencia: la recta que mejor se ajusta a los puntos del gráfico. Se usa escala logarítmica, en la que cada marca del eje vale diez veces más que la anterior, porque los votos llegan a 6656 y en una escala normal casi todos los puntos quedarían amontonados. Las diez películas sin votos no se pueden dibujar en esa escala ni entran en la línea, pero sí cuentan en la correlación.

**Interpretación.** Se puede observar que la línea de tendencia expresa un aumento: mientras más votos tiene una película, más popular suele ser. Comparando dos puntos de la línea, vemos que con 10 votos marca una popularidad de 0,6 y con 1000 votos marca casi 20. Eso sí, la línea es solo una guía, porque las siete películas con más de 1000 votos quedan por debajo de ella. La relación es fuerte (Spearman de 0,87), pero en parte es de esperarse, porque TMDB usa los votos para calcular la popularidad (The Movie Database, s. f.-b). Lo que no podemos asegurar es que las más populares sean mejores. Entre la popularidad y la nota casi no hay relación si contamos todas las películas calificadas (0,02), pero si dejamos solo las que tienen 10 votos o más, vemos un aumento a 0,53, que ya es una relación moderada.

**Presupuesto y recaudación**

![Dispersión de presupuesto y recaudación](img/grafico_07_presupuesto_recaudacion.png)

**Gráfico 7. Recaudación según el presupuesto.** La línea azul es la tendencia, calculada igual que en el gráfico 6. La línea discontinua marca dónde la recaudación es igual al presupuesto: las películas que quedan por encima recaudaron más que su presupuesto. Según el archivo son siete de nueve; las excepciones son *Heavenly Creatures* y *The Spy*.

**Interpretación.** Se puede observar que aquí la línea de tendencia también expresa un aumento: a mayor presupuesto, suele haber mayor recaudación. Comparando dos puntos de la línea, vemos que con 10 millones de dólares de presupuesto marca unos 28 millones de recaudación, y con 100 millones marca unos 305. Pero nueve películas son muy pocas para asegurarlo: si quitamos las tres más caras, la correlación baja de 0,81 a 0,37. Además, las nueve son en general mucho más conocidas que el resto (una mediana de 1671 votos frente a 4), así que no representan a todo el archivo. Gastar más tampoco asegura multiplicar más el dinero. Según el archivo, *Taxi Driver* costó 1,3 millones y recaudó casi 22 veces eso, mientras que *The Hunger Games: Catching Fire* costó 130 millones y recaudó 6,5 veces su presupuesto. Y recaudar más que el presupuesto no siempre significa ganar dinero, porque faltan gastos como la publicidad y la distribución.

Ninguna de estas correlaciones demuestra que una variable cause la otra (NIST/SEMATECH, 2012, sec. 1.3.3.26).

### 2.5 Conclusiones y límites

**Conclusiones**

- Un `info()` sin nulos no garantiza que los datos estén completos. Buscar espacios, listas vacías y ceros cambió los resultados: sin ese paso habría películas de 0 minutos y una calificación media más baja.
- Limpiar no siempre es corregir o borrar. Las decisiones más importantes fueron dejar huecos sin rellenar, conservar duraciones extremas sin indicios de error y descartar una columna que parecía completa.
- Una correlación vale lo que valen los datos que la sostienen. La de popularidad y calificación pasa de 0,02 a 0,53 si se exigen 10 votos, y la de presupuesto y recaudación baja de 0,81 a 0,37 sin las tres películas más caras.
- Con estos datos se puede describir bien la duración. Sobre presupuesto y recaudación solo se puede plantear una hipótesis, porque hay nueve casos.

**Límites**

- **La muestra no representa a todo el cine.** *The Movies Dataset* reúne unas 45 000 películas (Banik, 2017a) y este archivo, 98. Todos los `id` empiezan por 10 y están ordenados como si fueran texto (100, 100010, 100017…), lo que indica un recorte y no una selección al azar. Además, 74 de las 98 figuran con el inglés como idioma original.
- **Los importes no se pueden comparar directamente entre épocas.** TMDB pide registrarlos sin ajustar por inflación (The Movie Database, s. f.-c), y hay películas de 1976 y de 2015.
- **La recaudación tampoco mide siempre lo mismo.** En las películas de Estados Unidos, TMDB pide la mundial y, si no se conoce, acepta la nacional (The Movie Database, s. f.-c). En *Ant-Man* el archivo registra la mundial y en *Taxi Driver*, solo la nacional (Box Office Mojo, s. f.-a, s. f.-b).
- **Quedan datos dudosos que el archivo no permite resolver.** *Baby Snakes* figura como "Rumored" (rumoreada, sin confirmar), aunque tiene fecha de estreno de 1979. Seis películas figuran con idioma original inglés aunque su único idioma hablado es otro, como *China Gate*, en hindi.

---

## 3. Uso de IA

**Herramienta.** Claude Opus 5.6 en Claude Code, el 26 de diciembre de 2026 (Anthropic, 2026).

**Qué hizo la IA.** Mejoro los prompts a partir de la redacción propia, ejecutó uno por cada proceso, generó el código y los gráficos, buscó las fuentes y propuso la primera versión de los textos. Después, las interpretaciones se mejoraron en una segunda redacción, con las frases y el estilo que yo pedí.

**Prompts principales.** Los seis de limpieza están en la [tabla de la Fase 1](#tabla-de-limpieza). Los otros tres son:

| Etapa | Prompt | Evidencia |
|---|---|---|
| Resumen general | "Carga pi_movies_small.csv con pandas (separador ;), ejecuta info() y head() y resume qué contiene cada grupo de columnas y dime qué problemas de calidad se ven a simple vista y cuáles podrían estar ocultos." | [Respuesta](evidencias/00_resumen_general.md) |
| Fase 2 | "Con los datos ya limpios, describe la duración de las películas: media, mediana, moda, desviación estándar, varianza, IQR y asimetría. Explica la forma de la distribución y cuánto influyen los valores extremos." | [Respuesta](evidencias/07_analisis_univariable.md) |
| Fase 3 | "Con los datos ya limpios, analiza presupuesto frente a recaudación y popularidad frente a número de votos. Calcula Pearson y Spearman, indica cuántas películas entran en cada caso y advierte qué conclusiones no se pueden sacar." | [Respuesta](evidencias/08_analisis_bivariable.md) |

**Cómo se verificaron las respuestas**

1. El cuaderno repite los cálculos desde el archivo original. Las diferencias con las respuestas son pocas y cada evidencia explica las suyas.
2. [verificacion.py](evidencias/verificacion.py), generado también con la IA, repite los cálculos sin usar pandas: 85 comprobaciones, sin diferencias.
3. Lo que no se podía saber con los datos se buscó en fuentes externas: el origen del dataset, la causa de los votos anteriores al estreno, el formato de cuatro películas atípicas, la moneda, el alcance de la recaudación y el cálculo de la popularidad.

**Qué ayudó a descubrir.** La IA encontró detalles que no se ven al abrir el archivo: los votos de `ratings` anteriores al estreno, la P latina en `Pусский`, las cuatro listas cortadas justo en el ancho máximo de su columna y que la regla de atípicos señala 11 películas, y no 10, si no se quita antes el duplicado.

**Qué no se aceptó.** Algunas propuestas de la IA se cambiaron. Estas son las principales; las demás están al final de cada evidencia:

| La IA propuso | Se decidió | Motivo |
|---|---|---|
| Imputar las 4 duraciones faltantes con la mediana | Dejarlas como faltantes | Estrecha el IQR y crea tres atípicos falsos |
| Eliminar `belongs_to_collection` | Conservarla con la etiqueta "Sin colección" | Permite distinguir qué películas pertenecen a una saga |
| Arreglar el formato de `ratings` | Eliminar la columna | Sus votos son de otras películas |
| Llamar `ingresos_usd` a la recaudación | `recaudacion_usd` | "Ingresos" se puede confundir con ganancia |

Las nueve respuestas completas, sin modificar, están en la carpeta [evidencias](evidencias/README.md).

---

## 4. Repositorio

```text
├── README.md                  Documentación completa
├── img/                       18 capturas del cuaderno y 7 gráficos
└── evidencias/
    ├── README.md              Índice de las consultas a la IA
    ├── 00_ … 08_ (.md)        Prompt, respuesta y verificación de cada consulta
    ├── eda_peliculas.ipynb    Cuaderno con el código y los resultados
    └── verificacion.py        Segundo cálculo de las cifras, sin pandas
```

Para repetir el análisis, con Python 3.12 o superior:

1. Descargue el [dataset](https://drive.google.com/file/d/1uHvGXxrcULwZM0QiKZeCpu94GGlcHhiG/view?usp=drive_link) y guárdelo como `pi_movies_small.csv` en la carpeta `evidencias`.
2. Instale las librerías: `pip install pandas==3.1.2 matplotlib==3.11.2 scipy==1.18.1 notebook`
3. Abra `eda_peliculas.ipynb` y ejecute las celdas en orden. Se crean ahí mismo `peliculas_limpias.csv` y una carpeta `img`.

El dataset y esos archivos son copias locales: no se suben al repositorio.

---

## 5. Referencias

Anthropic. (2026). *Claude* (Opus 5.6) [Modelo de lenguaje de gran tamaño]. https://claude.ai/

Banik, R. (2017a). *The movies dataset* (Versión 7) [Conjunto de datos]. Kaggle. https://www.kaggle.com/datasets/rounakbanik/the-movies-dataset

Banik, R. (2017b, 25 de octubre). *The story of film* [Cuaderno de Jupyter]. Kaggle. https://www.kaggle.com/code/rounakbanik/the-story-of-film

Box Office Mojo. (s. f.-a). *Ant-Man (2015)*. Recuperado el 26 de diciembre de 2026, de https://www.boxofficemojo.com/title/tt0478970/

Box Office Mojo. (s. f.-b). *Taxi Driver (1976)*. Recuperado el 26 de diciembre de 2026, de https://www.boxofficemojo.com/title/tt0075314/

de Jonge, E., & van der Loo, M. (2013). *An introduction to data cleaning with R* (Discussion Paper No. 2013-13). Statistics Netherlands. https://cran.r-project.org/doc/contrib/de_Jonge+van_der_Loo-Introduction_to_data_cleaning_with_R.pdf

GroupLens Research. (2023, 20 de julio). *MovieLens latest datasets (ml-latest): README*. https://files.grouplens.org/datasets/movielens/ml-latest-README.html

Harper, F. M., & Konstan, J. A. (2015). The MovieLens datasets: History and context. *ACM Transactions on Interactive Intelligent Systems*, *5*(4), Artículo 19. https://doi.org/10.1145/2827872

Hill, M. (1990, 9 de noviembre). This earthquake disaster movie is no great shakes. *The Baltimore Sun*. https://www.baltimoresun.com/1990/11/09/this-earthquake-disaster-movie-is-no-great-shakes/

Illowsky, B., & Dean, S. (2022). *Introducción a la estadística*. OpenStax. https://openstax.org/books/introducci%C3%B3n-estad%C3%ADstica/pages/1-introduccion

Iniciativa Aporta. (2024). *Guía práctica de introducción al análisis exploratorio de datos en Python*. Ministerio para la Transformación Digital y de la Función Pública; Red.es. https://datos.gob.es/es/guias-e-informes/guia-practica-de-introduccion-al-analisis-exploratorio-de-datos-en-python

International Documentary Association. (s. f.). *Shorts 1: Incident in New Baghdad, God Is the Bigger Elvis, The Tsunami and the Cherry Blossom*. Recuperado el 26 de diciembre de 2026, de https://www.documentary.org/screening/shorts-1-incident-new-baghdad-god-bigger-elvis-tsunami-and-cherry-blossom

The Movie Database. (s. f.-a). *Cambridge Spies*. Recuperado el 26 de diciembre de 2026, de https://www.themoviedb.org/tv/6200

The Movie Database. (s. f.-b). *Popularity & trending*. Recuperado el 26 de diciembre de 2026, de https://developer.themoviedb.org/docs/popularity-and-trending

The Movie Database. (s. f.-c). *Primary facts*. Recuperado el 26 de diciembre de 2026, de https://www.themoviedb.org/bible/movie

NIST/SEMATECH. (2012). *NIST/SEMATECH e-handbook of statistical methods*. National Institute of Standards and Technology. https://doi.org/10.18434/M32189

The pandas development team. (2026). *pandas documentation* (Versión 3.1.2). https://pandas.pydata.org/pandas-docs/version/3.1/

Pearson, R. K. (2006). The problem of disguised missing data. *ACM SIGKDD Explorations Newsletter*, *8*(1), 83–92. https://doi.org/10.1145/1147234.1147247

Peng, R. D., & Matsui, E. (2017). *The art of data science*. Bookdown. https://bookdown.org/rdpeng/artofdatascience/

Rahm, E., & Do, H. H. (2000). Data cleaning: Problems and current approaches. *IEEE Data Engineering Bulletin*, *23*(4), 3–13. http://sites.computer.org/debull/A00dec/A00DEC-CD.pdf

Schober, P., Boer, C., & Schwarte, L. A. (2018). Correlation coefficients: Appropriate use and interpretation. *Anesthesia & Analgesia*, *126*(5), 1763–1768. https://doi.org/10.1213/ANE.0000000000002864

Seltman, H. J. (2018). *Experimental design and analysis*. Carnegie Mellon University. https://www.stat.cmu.edu/~hseltman/309/Book/Book.pdf

van Buuren, S. (2018). *Flexible imputation of missing data* (2.ª ed.). Chapman and Hall/CRC. https://doi.org/10.1201/9780429492259

van Rossum, G., Warsaw, B., & Coghlan, A. (2001). *PEP 8 – Style guide for Python code*. Python Enhancement Proposals. https://peps.python.org/pep-0008/

Voorhees, J. (1994, 13 de noviembre). "Scarlett" at its best when removed from its source. *The Seattle Times*. https://archive.seattletimes.com/archive/19941113/1941466/scarlett-at-its-best-when-removed-from-its-source

Wickham, H., Çetinkaya-Rundel, M., & Grolemund, G. (2023). *R for data science: Import, tidy, transform, visualize, and model data* (2.ª ed.). O'Reilly Media. https://r4ds.hadley.nz/

Zhang, Z. (2016). Missing data imputation: Focusing on single imputation. *Annals of Translational Medicine*, *4*(1), Artículo 9. https://doi.org/10.3978/j.issn.2305-5839.2015.12.38
