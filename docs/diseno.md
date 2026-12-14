# Diseño de la solución – Centro Horizonte

Los apartados 1–5 corresponden a Etapa 0 — Lectura de documentos y diseño de la solución (E0). El apartado 6 documenta Etapa 2 — Desarrollo del procesador Python (E2) y el apartado 7, Etapa 3 — Desarrollo del workflow de n8n (E3). Se conserva el carácter histórico del diseño inicial; los resultados posteriores de E4 y E5 se documentan en [pruebas.md](pruebas.md). La nomenclatura común se define en el [README.md](../README.md).

## 1. Problema y alcance

Centro Horizonte es una institución educativa ficticia que recibe consultas sobre cursos, inscripciones, horarios y constancias. El objetivo es desarrollar un prototipo que permita responder consultas fundamentadas en la documentación institucional o derivarlas a revisión humana cuando no puedan resolverse.

La solución integrará Python, n8n y Gemini. Las consultas ingresarán mediante archivos de texto y los resultados se conservarán localmente en formato JSON. Se utilizarán exclusivamente datos sintéticos y la base de conocimiento institucional como fuente de información. No se incorporará una interfaz gráfica ni funcionalidades ajenas a la consigna.

## 2. Responsabilidades de cada componente

### Python: adquisición, validación, procesamiento y persistencia

- **Adquisición:** leer los archivos de texto de la carpeta `inbox/` e identificar cada consulta mediante el nombre de su archivo, sin la extensión `.txt`.
- **Validación:** comprobar la validez técnica de los datos de entrada y verificar que la respuesta recibida de n8n cumpla con el contrato JSON establecido.
- **Procesamiento:** identificar las consultas pendientes, enviarlas a n8n mediante HTTP utilizando `call_n8n`, recibir los resultados y gestionar los fallos técnicos.
- **Persistencia:** almacenar los resultados en un diccionario indexado por identificador y conservarlos en un archivo JSON, evitando reprocesar consultas finalizadas y permitiendo reintentar aquellas que presentaron errores.

Python se encargará del procesamiento técnico de las consultas, no de su interpretación semántica.

### n8n: recepción, contextualización, integración y devolución

- **Recepción:** recibir mediante un webhook las consultas enviadas por Python en formato JSON.
- **Contextualización:** acceder a la base de conocimiento institucional y preparar la documentación, la consulta y las instrucciones que recibirá Gemini.
- **Integración:** realizar la solicitud a Gemini, coordinar la ejecución del workflow y recibir el resultado generado por el modelo.
- **Devolución:** estructurar el resultado y devolverlo a Python mediante una respuesta HTTP, respetando el contrato JSON establecido.

La responsabilidad fundamental de n8n será la orquestación del proceso y la coordinación del intercambio de información entre los componentes.

### Gemini: interpretación, clasificación, evaluación y elaboración

- **Interpretación:** comprender la consulta recibida, identificar la intención del usuario y reconocer las diferentes preguntas que pueda contener.
- **Clasificación:** determinar la categoría temática principal utilizando las categorías establecidas en la especificación técnica.
- **Evaluación:** contrastar la consulta con la documentación institucional, identificar las fuentes pertinentes y determinar si existe información suficiente para responderla en su totalidad o si requiere intervención humana.
- **Elaboración:** generar una respuesta fundamentada (`resolved`) o justificar su derivación a revisión humana (`needs_review`), identificando las fuentes utilizadas y respetando el contrato JSON.

Gemini utilizará exclusivamente la información proporcionada por la base de conocimiento institucional, sin inventar datos ni recurrir a conocimientos externos. No será responsable de la persistencia ni del registro de fallos técnicos.

## 3. Recorrido de una consulta

Python leerá los archivos de texto de la carpeta `inbox/`, identificará cada consulta mediante el nombre del archivo, comprobará su estado previo y validará los datos de entrada. Si la consulta está pendiente de procesamiento, la enviará a n8n mediante una solicitud HTTP con un objeto JSON que contiene `id` y `question`.

n8n recibirá la consulta mediante un webhook, accederá a la base de conocimiento institucional (`knowledge/knowledge_base.md`) y preparará el contexto y las instrucciones que proporcionará a Gemini.

Gemini interpretará, clasificará y evaluará la consulta utilizando exclusivamente la documentación institucional. Elaborará una respuesta fundamentada o justificará su derivación a revisión humana.

n8n recibirá el resultado, lo estructurará conforme al contrato JSON (`id`, `category`, `status`, `answer`, `reason`, `sources`) y lo devolverá a Python.

Finalmente, Python validará el resultado recibido, gestionará los posibles fallos técnicos y actualizará el diccionario de resultados, conservándolo en un archivo JSON local.

En las siguientes ejecuciones, Python consultará los resultados almacenados para evitar el reprocesamiento de consultas finalizadas y volver a intentar aquellas que hayan presentado errores técnicos.

## 4. Aplicación de la política de estados

El sistema distinguirá dos estados funcionales, `resolved` y `needs_review`, determinados a partir de la evaluación de Gemini, y un estado técnico, `error`, gestionado por Python.

### 4.1. Consulta que puede responderse con la documentación

**Estado: `resolved`.**

Cuando todas las partes relevantes de la consulta puedan responderse con información explícita de la documentación y no requieran intervención humana, Gemini elaborará una respuesta fundamentada e identificará las fuentes utilizadas.

- `answer`: respuesta fundamentada no vacía.
- `reason`: `null`.
- `sources`: al menos una fuente válida que respalde las afirmaciones.

Python almacenará el resultado y no volverá a enviar la consulta en futuras ejecuciones.

**Ejemplo:** ¿Cuánto dura Programación Inicial? La documentación establece que dura ocho semanas. Fuente: `cursos`.

### 4.2. Consulta ambigua o sin información suficiente

**Estado: `needs_review`.**

Cuando la consulta sea ambigua, carezca de información suficiente, esté fuera del alcance institucional o requiera una actuación humana, Gemini justificará su derivación a revisión humana, sin inventar información.

- `answer`: `null`.
- `reason`: explicación no vacía de la derivación.
- `sources`: fuentes que justifican la derivación; puede ser una lista vacía si la consulta no guarda relación con la base.

Python almacenará el resultado y no volverá a enviar la consulta en futuras ejecuciones.

**Ejemplo:** ¿Habrá cursos presenciales durante el verano? No existe información publicada que permita confirmar o descartar su realización. Fuente: `cursos`.

La ausencia de información no equivale a una negación. Una negación explícita sobre un tema institucional dentro del alcance sí puede permitir resolver una consulta.

### 4.3. Consulta con varias preguntas, de las cuales solo algunas pueden responderse

**Estado: `needs_review`.**

Gemini evaluará todas las partes de la consulta. Si alguna no puede resolverse con la documentación disponible o requiere intervención humana, se derivará la consulta en su totalidad. Se identificará la categoría temática principal y se justificará su elección en consultas con varios temas.

- `answer`: `null`.
- `reason`: explicación de qué parte impide la resolución completa.
- `sources`: fuentes pertinentes que justifican la derivación.

Python conservará el resultado como finalizado a efectos del procesamiento automático, aunque requiera revisión humana.

**Ejemplo:** ¿Cuánto dura Programación Inicial y habrá cursos presenciales durante el verano? La primera pregunta puede responderse, pero la segunda no. Corresponde derivar el conjunto. Fuente: `cursos`.

### 4.4. Fallo técnico durante el procesamiento

**Estado: `error`.**

Cuando se produzca un fallo técnico durante la lectura, comunicación, procesamiento o validación de los datos, Python gestionará la excepción y registrará el identificador de la consulta y un motivo útil, conservando los resultados anteriores.

Las consultas con estado `error` volverán a intentarse en una ejecución posterior, sin ciclos de reintentos ilimitados.

**Ejemplo:** Python intenta enviar una consulta a n8n, pero el servicio no está disponible.

Si el archivo de persistencia está corrupto, Python informará del error sin sobrescribirlo silenciosamente.

### Resumen

| Estado | Naturaleza | Responsable | Finalizado para el procesamiento automático | Reintento en otra ejecución |
| --- | --- | --- | --- | --- |
| `resolved` | Funcional | Gemini | Sí | No |
| `needs_review` | Funcional | Gemini | Sí | No |
| `error` | Técnica | Python | No | Sí |

## 5. Decisiones y aspectos pendientes

Se mantendrá la entrada mediante archivos de texto, descartando el ingreso interactivo con `input()` por no corresponder al alcance de la consigna. Se distinguirá la validación técnica en Python de la interpretación semántica en Gemini.


Los ejemplos de este documento son ilustrativos y se basan en la documentación institucional; no constituyen pruebas ejecutadas. Para la evaluación posterior de consultas sobre actividades presenciales y consultas mixtas, consultar las conclusiones de E5 en [pruebas.md](pruebas.md).

## Referencia técnica

El contrato JSON y la política de estados se encuentran definidos en la
[especificación técnica del proyecto](../especificacion_tecnica.md).
## 6. Etapa 2 — Desarrollo del procesador Python (E2) — diseño e implementación

El archivo `processor.py` implementa las responsabilidades de adquisición, validación, procesamiento y persistencia definidas en el diseño de Centro Horizonte. Su función es gestionar técnicamente las consultas y sus resultados, sin asumir la interpretación semántica que corresponde a Gemini ni la orquestación que corresponde a n8n.

Esta sección documenta la implementación a partir de la lectura del código fuente y su relación con la especificación técnica. Los fragmentos reproducen el código examinado; en algunos casos se elimina la indentación exterior para facilitar su lectura. Las justificaciones explican la utilidad técnica de las decisiones observadas.

### 6.1. Modularidad y separación de responsabilidades

Se organizaron las operaciones en siete funciones, cada una con una responsabilidad diferenciada. Esta estructura permite estudiar y probar los componentes de forma aislada, reutilizarlos y localizar los fallos sin concentrar toda la lógica en una única función.

| Función | Líneas | Responsabilidad |
| --- | --- | --- |
| `cargar_configuracion()` | 43–90 | Leer y validar la configuración. |
| `cargar_estado()` | 93–118 | Recuperar resultados anteriores. |
| `guardar_estado()` | 121–148 | Persistir los resultados. |
| `validar_respuesta()` | 151–234 | Comprobar el contrato JSON. |
| `registrar_error()` | 237–246 | Registrar fallos técnicos por consulta. |
| `procesar_consultas()` | 249–343 | Coordinar el procesamiento individual. |
| `main()` | 346–380 | Coordinar la ejecución general. |

La separación se observa en las llamadas que realiza `main()`; cada función recibe los objetos necesarios para cumplir su tarea:

Fragmento de `processor.py`, líneas 358–372:

```python
url_webhook, carpeta_entrada, ruta_estado = cargar_configuracion(
    ruta_configuracion
)

# Recuperamos los resultados guardados en ejecuciones anteriores.
estados = cargar_estado(ruta_estado)

# Procesamos las consultas pendientes utilizando la configuración
# y los resultados anteriores.
hubo_errores = procesar_consultas(
    url_webhook,
    carpeta_entrada,
    ruta_estado,
    estados,
)
```

La comunicación HTTP se delega al módulo `http_client.py`, suministrado con el proyecto. El procesador utiliza su función de comunicación y la excepción específica del webhook, en lugar de implementar nuevamente el cliente HTTP.

Fragmento de `processor.py`, líneas 7–13:

```python
import json
import sys
from pathlib import Path

# Importamos la función que se comunica con n8n
# y la excepción que informa si ocurre un error en el Webhook.
from http_client import WebhookError, call_n8n
```

`json`, `sys` y `pathlib` pertenecen a la biblioteca estándar. El primero permite convertir datos entre JSON y objetos Python; el segundo facilita la comunicación del resultado de la ejecución y los errores; `Path` representa y manipula rutas mediante objetos. Los comentarios y las cadenas de documentación de las funciones explicitan sus responsabilidades.

### 6.2. Configuración externa y portabilidad: `cargar_configuracion()`

La configuración se mantiene separada del código. `main()` localiza `config.json` a partir de la ubicación del propio procesador, en vez de depender del directorio desde el que se ejecute el comando.

Fragmento de `processor.py`, líneas 350–353:

```python
directorio_proyecto = Path(__file__).resolve().parent

# Construimos la ruta del archivo de configuración del proyecto.
ruta_configuracion = directorio_proyecto / "config.json"
```

El objeto `Path` permite representar la ruta y obtener su directorio padre. La apertura en modo lectura con UTF-8 y el uso de `with` permiten leer el archivo y cerrar automáticamente el recurso al abandonar el bloque, incluso ante una excepción.

Fragmento de `processor.py`, líneas 47–59:

```python
try:
    with ruta_configuracion.open("r", encoding="utf-8") as archivo:
        configuracion = json.load(archivo)

# Informamos si el archivo de configuración no existe.
except FileNotFoundError as exc:
    raise ValueError(
        f"No se encontró el archivo de configuración: {ruta_configuracion}"
    ) from exc

# Informamos si el contenido del archivo no tiene un formato JSON válido.
except json.JSONDecodeError as exc:
    raise ValueError("El archivo de configuración contiene JSON inválido") from exc
```

`json.load()` deserializa el contenido en un objeto Python. Se distinguen los errores por archivo inexistente y por JSON inválido; `raise ... from exc` encadena la nueva excepción con su causa original. El procesador comprueba luego que la configuración sea un diccionario y recupera las tres claves necesarias mediante `.get()`, que devuelve `None` si la clave no está presente.

Fragmento de `processor.py`, líneas 62–78:

```python
if not isinstance(configuracion, dict):
    raise ValueError("La configuración debe ser un objeto JSON")

# Obtenemos los tres datos necesarios para ejecutar el procesador.
url_webhook = configuracion.get("webhook_url")
carpeta_entrada = configuracion.get("inbox_dir")
archivo_estado = configuracion.get("state_file")

# Comprobamos que los tres valores existan y sean textos no vacíos.
if not all(
    isinstance(valor, str) and valor.strip()
    for valor in (url_webhook, carpeta_entrada, archivo_estado)
):
    raise ValueError(
        "La configuración debe incluir webhook_url, inbox_dir "
        "y state_file con valores de texto no vacíos"
    )
```

La expresión generadora recorre los tres valores y `all()` comprueba que todos satisfagan la condición. El operador `and` utiliza evaluación de cortocircuito: si el valor no es una cadena, no se ejecuta `.strip()`. Así se rechazan valores ausentes, tipos incorrectos y cadenas vacías o compuestas únicamente por espacios.

Finalmente, la función devuelve una tupla de tres elementos que `main()` desempaqueta en variables independientes. Las rutas relativas se resuelven tomando como referencia el directorio del archivo de configuración.

Fragmento de `processor.py`, líneas 82–90:

```python
directorio_base = ruta_configuracion.parent

# Devolvemos la URL del Webhook y las rutas completas
# de la carpeta de consultas y del archivo de estado.
return (
    url_webhook,
    (directorio_base / carpeta_entrada).resolve(),
    (directorio_base / archivo_estado).resolve(),
)
```

Esta decisión facilita la reproducción del proyecto en distintos equipos. La comprobación no valida por sí sola la sintaxis de la URL, los permisos ni la existencia de todos los recursos; tampoco elimina los espacios de los valores devueltos.

### 6.3. Recuperación del estado: `cargar_estado()`

La persistencia permite conservar información entre ejecuciones. Cuando todavía no existe el archivo de estado, la función devuelve un diccionario vacío en memoria, sin crear físicamente un archivo.

Fragmento de `processor.py`, líneas 98–104:

```python
if not ruta_estado.exists():
    return {}

# Abrimos el archivo y recuperamos los resultados anteriores.
try:
    with ruta_estado.open("r", encoding="utf-8") as archivo:
        estados = json.load(archivo)
```

Cuando existe, se recuperan los resultados mediante `json.load()`. Un JSON inválido o un texto que no pueda decodificarse como UTF-8 se trata como un error visible. Se comprueba además que el objeto recuperado sea un diccionario.

Fragmento de `processor.py`, líneas 108–118:

```python
except (json.JSONDecodeError, UnicodeDecodeError) as exc:
    raise ValueError(
        f"El archivo de estado está corrupto: {ruta_estado}"
    ) from exc

# Comprobamos que los resultados estén almacenados en un objeto JSON.
if not isinstance(estados, dict):
    raise ValueError("El archivo de estado debe contener un objeto JSON")

# Devolvemos los resultados anteriores para conservarlos.
return estados
```

La excepción interrumpe la inicialización en `main()` antes de llamar a `procesar_consultas()`, por lo que el archivo corrupto no se sobrescribe silenciosamente. La validación alcanza la estructura general del diccionario, no la validez individual de todos los registros almacenados.

### 6.4. Persistencia y escritura atómica: `guardar_estado()`

El procesador conserva los resultados en un diccionario indexado por identificador. Para escribirlos, primero garantiza la existencia del directorio de destino y construye una ruta temporal en el mismo directorio que el archivo definitivo.

Fragmento de `processor.py`, líneas 125–129:

```python
ruta_estado.parent.mkdir(parents=True, exist_ok=True)

# Creamos una ruta temporal para guardar los datos antes
# de reemplazar el archivo de estado definitivo.
ruta_temporal = ruta_estado.with_name(ruta_estado.name + ".tmp")
```

`parents=True` permite crear directorios superiores necesarios; `exist_ok=True` evita un error si el directorio ya existe. Esta operación es idempotente respecto de la existencia del directorio. La propiedad `.name` devuelve el nombre como cadena y `.with_name()` construye otro objeto `Path` sin crear todavía el archivo.

La escritura se realiza en el temporal, no sobre el archivo definitivo:

Fragmento de `processor.py`, líneas 131–148:

```python
try:
    # Escribimos todos los resultados en el archivo temporal.
    # ensure_ascii=False permite conservar correctamente los acentos
    # y otros caracteres del idioma español.
    with ruta_temporal.open("w", encoding="utf-8") as archivo:
        json.dump(estados, archivo, ensure_ascii=False, indent=2)
        archivo.write("\n")

    # Reemplazamos el archivo anterior por el temporal.
    # Esto evita dejar un archivo de estado parcialmente escrito.
    ruta_temporal.replace(ruta_estado)

# Si ocurre un error al guardar, intentamos eliminar el temporal
# y volvemos a informar del error.
except OSError:
    if ruta_temporal.exists():
        ruta_temporal.unlink()
    raise
```

El modo `w` crea o trunca el archivo temporal. `json.dump()` serializa el diccionario; `ensure_ascii=False` conserva caracteres como tildes sin escaparlos e `indent=2` facilita la lectura. El salto de línea final es una convención de formato. Una vez cerrado el temporal, `.replace()` sustituye el archivo definitivo.

Por ejemplo, si el archivo configurado se llama `state.json`, se escribe primero `state.json.tmp`. El estado anterior permanece intacto mientras se prepara el nuevo. En un sistema de archivos que admite el reemplazo atómico, un reemplazo exitoso evita exponer una versión parcialmente escrita del archivo definitivo. La atomicidad corresponde al reemplazo, no a `json.dump()`.

Ante un `OSError` durante la escritura o el reemplazo, se intenta eliminar el temporal mediante `.unlink()` y se relanza la excepción original con `raise` sin argumentos. La función no devuelve un resultado explícito: su propósito es modificar el sistema de archivos, un efecto secundario intencional. Si termina normalmente, devuelve `None`.

La implementación no garantiza durabilidad frente a cortes de energía, no utiliza `fsync()` ni coordina escritores simultáneos. Si la limpieza del temporal también falla, puede propagarse esa nueva excepción. Estas son limitaciones identificadas por lectura, no fallos reproducidos experimentalmente.

### 6.5. Validación estructural del contrato: `validar_respuesta()`

Los valores permitidos por la especificación técnica se representan mediante conjuntos. Se emplean nombres en mayúsculas por convención para identificar constantes; Python no impide modificarlas. Los conjuntos permiten expresar directamente las comprobaciones de pertenencia.

Fragmento de `processor.py`, líneas 18–40:

```python
CATEGORIAS = {
    "institucion",
    "cursos",
    "inscripciones",
    "horarios",
    "calendario",
    "certificaciones",
    "fuera_de_alcance",
}

# Fuentes de información que pueden utilizarse para responder.
# Estas fuentes deben coincidir con las secciones de la base de conocimiento.
FUENTES = {
    "institucion",
    "cursos",
    "inscripciones",
    "calendario",
    "certificaciones",
}

# Estados que indican que una consulta ya fue procesada.
# Las consultas con estos estados no deben enviarse nuevamente a n8n.
ESTADOS_FINALES = {"resolved", "needs_review"}
```

La separación de categorías, fuentes y estados evita confundir el tema de la consulta con la sección documental que fundamenta la respuesta. También diferencia los estados funcionales de n8n del estado técnico `error`, gestionado por Python.

#### Estructura y campos obligatorios

La respuesta debe ser un diccionario con las seis claves requeridas.

Fragmento de `processor.py`, líneas 155–170:

```python
if not isinstance(respuesta, dict):
    raise ValueError("La respuesta debe ser un objeto JSON")

# Definimos los seis campos obligatorios de la respuesta.
campos_requeridos = {
    "id",
    "category",
    "status",
    "answer",
    "reason",
    "sources",
}

# Comprobamos que estén presentes todos los campos obligatorios.
if not campos_requeridos.issubset(respuesta):
    raise ValueError("La respuesta no contiene todos los campos requeridos")
```

El conjunto local `campos_requeridos` se compara con las claves del diccionario mediante `.issubset()`. Este método comprueba que estén presentes todos los campos obligatorios, sin exigir que sean los únicos ni comprobar todavía sus valores.

#### Identificador, categoría y estado

Se contrasta el identificador devuelto con el enviado originalmente para evitar asociar una respuesta con otra consulta.

Fragmento de `processor.py`, líneas 174–187:

```python
if respuesta["id"] != identificador:
    raise ValueError("El identificador de la respuesta no coincide")

# Comprobamos que la categoría recibida esté permitida.
categoria = respuesta["category"]

if not isinstance(categoria, str) or categoria not in CATEGORIAS:
    raise ValueError("La categoría recibida no es válida")

# Comprobamos que el estado sea uno de los dos estados finales permitidos.
estado = respuesta["status"]

if not isinstance(estado, str) or estado not in ESTADOS_FINALES:
    raise ValueError("El estado recibido no es válido")
```

`!=` compara desigualdad de valores. Los operadores `is` e `is not`, utilizados más adelante para `None`, comprueban identidad. La combinación de `isinstance()` y pertenencia garantiza que categoría y estado sean cadenas admitidas. El cortocircuito de `or` evita comprobar pertenencia cuando el tipo ya es inválido, lo que también evita intentar buscar objetos no hashables, como listas, en un conjunto.

#### Fuentes documentales

Se exige una lista de identificadores válidos y sin duplicados.

Fragmento de `processor.py`, líneas 190–204:

```python
fuentes = respuesta["sources"]

if not isinstance(fuentes, list):
    raise ValueError("El campo sources debe ser una lista")

# Verificamos que todas las fuentes pertenezcan a las permitidas.
if any(
    not isinstance(fuente, str) or fuente not in FUENTES
    for fuente in fuentes
):
    raise ValueError("La respuesta contiene fuentes no válidas")

# Evitamos que una misma fuente aparezca más de una vez.
if len(fuentes) != len(set(fuentes)):
    raise ValueError("La lista de fuentes contiene duplicados")
```

`any()` devuelve verdadero cuando al menos un elemento de la expresión generadora se evalúa como verdadero; por tanto, basta una fuente inválida para rechazar la respuesta. Para detectar duplicados se compara la longitud original con la longitud del conjunto construido a partir de la lista. Por ejemplo, `['cursos', 'cursos']` tiene longitud 2, pero su conversión a conjunto tiene longitud 1.

#### Coherencia entre campos según el estado

La validación no se limita a comprobar campos aislados: exige combinaciones coherentes con la política de estados.

Fragmento de `processor.py`, líneas 208–234:

```python
if estado == "resolved":
    respuesta_texto = respuesta["answer"]

    if not isinstance(respuesta_texto, str) or not respuesta_texto.strip():
        raise ValueError("Una respuesta resolved necesita answer no vacío")

    if respuesta["reason"] is not None:
        raise ValueError("Una respuesta resolved debe tener reason null")

    if not fuentes:
        raise ValueError("Una respuesta resolved necesita al menos una fuente")

# Si la consulta necesita revisión, no debe incluir una respuesta
# y debe explicar por qué necesita intervención.
elif estado == "needs_review":
    motivo = respuesta["reason"]

    if respuesta["answer"] is not None:
        raise ValueError("Una respuesta needs_review debe tener answer null")

    if not isinstance(motivo, str) or not motivo.strip():
        raise ValueError(
            "Una respuesta needs_review necesita una explicación"
        )

# Si todas las comprobaciones son correctas, devolvemos la respuesta.
return respuesta
```

Para `resolved` se exige una respuesta textual no vacía, motivo `None` y al menos una fuente. Para `needs_review` se exige una respuesta `None` y un motivo textual no vacío. `None` corresponde a `null` en JSON. Si las comprobaciones se superan, se devuelve el mismo diccionario sin modificarlo.

**Alcance de la validación:** el código admite fuentes vacías para cualquier `needs_review`, aunque la especificación reserva esa posibilidad a consultas sin relación con la base. Tampoco comprueba la pertinencia de las fuentes, la veracidad de las afirmaciones ni que se hayan atendido todas las partes de una consulta. Estas comprobaciones semánticas corresponden a la evaluación del resultado generado por Gemini durante las pruebas del equipo.

### 6.6. Registro de errores: `registrar_error()`

Se distingue un fallo técnico de una decisión funcional de derivación. La función siguiente actualiza únicamente la entrada correspondiente a la consulta afectada:

Fragmento de `processor.py`, líneas 237–246:

```python
def registrar_error(estados, identificador, motivo):
    """Registra un fallo técnico sin modificar otros resultados."""

    # Guardamos el identificador, el estado de error y su explicación.
    # Esto permite volver a intentar procesar esta consulta posteriormente.
    estados[identificador] = {
        "id": identificador,
        "status": "error",
        "reason": str(motivo),
    }
```

El identificador funciona como clave del diccionario y también queda incluido en el registro. `str(motivo)` transforma la excepción o motivo recibido en texto almacenable como JSON. Los demás registros no se reemplazan. Como el diccionario es mutable, la función modifica el objeto recibido sin necesidad de devolverlo explícitamente. La persistencia física corresponde a `guardar_estado()`.

### 6.7. Procesamiento secuencial: `procesar_consultas()`

Esta función integra los mecanismos anteriores. Recibe la URL del webhook, la carpeta de entrada, la ruta de persistencia y el diccionario de estados.

#### Adquisición de archivos

Se mantiene la entrada mediante archivos de texto, conforme a la consigna, sin incorporar una interfaz de ingreso interactiva.

Fragmento de `processor.py`, líneas 249–264:

```python
def procesar_consultas(url_webhook, carpeta_entrada, ruta_estado, estados):
    """Procesa las consultas pendientes y conserva sus resultados."""

    # Comprobamos que exista la carpeta donde están las consultas.
    if not carpeta_entrada.is_dir():
        raise ValueError(
            f"No existe la carpeta de consultas: {carpeta_entrada}"
        )

    # Buscamos todos los archivos de texto y los ordenamos por nombre.
    archivos_consulta = sorted(carpeta_entrada.glob("*.txt"))

    # Si no encontramos consultas, informamos y terminamos esta ejecución.
    if not archivos_consulta:
        print("No hay consultas para procesar.")
        return False
```

`.is_dir()` comprueba la existencia de un directorio; `.glob("*.txt")` identifica rutas coincidentes con el patrón y `sorted()` establece un orden de procesamiento por nombre. Si la lista está vacía, se informa y se devuelve `False`, indicando que no hubo errores de procesamiento.

#### Identificación y prevención del reprocesamiento

Cada consulta se identifica mediante el nombre del archivo sin extensión. Los resultados anteriores determinan si debe enviarse nuevamente.

Fragmento de `processor.py`, líneas 267–286:

```python
hubo_errores = False

# Recorremos uno por uno todos los archivos de consultas encontrados.
for archivo_consulta in archivos_consulta:

    # Obtenemos el identificador a partir del nombre del archivo.
    # Por ejemplo, consulta_001.txt tendrá como identificador consulta_001.
    identificador = archivo_consulta.stem

    # Buscamos si ya existe un resultado anterior para esa consulta.
    estado_anterior = estados.get(identificador, {})

    # Si la consulta ya tiene un estado final, no la enviamos nuevamente.
    # Los estados error no se incluyen aquí porque deben poder reintentarse.
    if (
        isinstance(estado_anterior, dict)
        and estado_anterior.get("status") in ESTADOS_FINALES
    ):
        print(f"[OMITIDA] {identificador}: ya está finalizada.")
        continue
```

`.stem` obtiene el identificador y `.get()` recupera su registro previo o un diccionario vacío. `continue` pasa a la siguiente iteración cuando el estado pertenece a `ESTADOS_FINALES`. Esto evita nuevas llamadas para consultas `resolved` y `needs_review`, mientras que las consultas en `error` se intentan de nuevo en otra ejecución. No hay un bucle de reintentos ilimitado.

La identidad depende del nombre de archivo, no del contenido: cambiar el texto de una consulta finalizada manteniendo el identificador no provoca un nuevo procesamiento. Por ello la especificación indica utilizar un identificador nuevo para cada nueva prueba.

#### Lectura, intercambio con n8n y validación

El contenido se lee en UTF-8 y se eliminan espacios y saltos de línea de los extremos mediante `.strip()`. Las consultas vacías se rechazan antes del envío.

Fragmento de `processor.py`, líneas 288–316:

```python
try:
    # Leemos el contenido del archivo como texto y eliminamos
    # los espacios y saltos de línea innecesarios de los extremos.
    pregunta = archivo_consulta.read_text(
        encoding="utf-8"
    ).strip()

    # No enviamos consultas vacías al Webhook.
    if not pregunta:
        raise ValueError("El archivo de consulta está vacío")

    # Preparamos los datos con el formato que espera n8n.
    datos = {
        "id": identificador,
        "question": pregunta,
    }

    # Informamos qué consulta estamos procesando.
    print(f"[PROCESANDO] {identificador}")

    # Enviamos la consulta al Webhook y recibimos su respuesta.
    respuesta = call_n8n(url_webhook, datos)

    # Comprobamos que la respuesta recibida cumpla las reglas
    # establecidas en la especificación técnica.
    respuesta_validada = validar_respuesta(respuesta, identificador)

    # Si la respuesta es válida, la guardamos en el diccionario.
    estados[identificador] = respuesta_validada
```

El diccionario `datos` contiene exclusivamente `id` y `question`, de acuerdo con el contrato de entrada. `call_n8n()` encapsula la comunicación con el webhook. El resultado se somete a `validar_respuesta()` antes de incorporarse al diccionario de estados.

#### Tratamiento de fallos y guardado por consulta

Se capturan las excepciones de lectura, codificación, comunicación y validación previstas en el bloque de procesamiento.

Fragmento de `processor.py`, líneas 326–343:

```python
    except (OSError, UnicodeError, WebhookError, ValueError) as exc:

        # Registramos el error sin eliminar los resultados de otras consultas.
        registrar_error(estados, identificador, exc)
        hubo_errores = True

        # Mostramos el error por la salida estándar de errores.
        print(
            f"[ERROR] {identificador}: {exc}",
            file=sys.stderr,
        )

    # Después de procesar cada consulta, guardamos el estado actualizado.
    # Así se conservan los resultados aunque otra consulta falle después.
    guardar_estado(ruta_estado, estados)

# Devolvemos True si ocurrió algún error y False si no hubo errores.
return hubo_errores
```

`registrar_error()` registra el fallo, `hubo_errores` conserva la información de que al menos una consulta falló y `sys.stderr` separa los mensajes de error de la salida ordinaria.

La llamada a `guardar_estado()` está fuera del bloque `except` pero dentro del bucle. Así se intenta persistir tanto un resultado válido como un error capturado antes de pasar a la consulta siguiente. Una consulta omitida mediante `continue` no llega a este guardado. Si la persistencia falla, la excepción se propaga a `main()` y se interrumpe la ejecución: no se continúa procesando como si el resultado hubiera quedado guardado.

### 6.8. Coordinación y punto de entrada: `main()`

La función principal establece el orden de ejecución: localizar la configuración, cargarla, recuperar los estados y procesar las consultas pendientes.

Fragmento de `processor.py`, líneas 346–380:

```python
def main():
    """Punto de entrada principal del programa."""

    # Obtenemos la ubicación de la carpeta donde está processor.py.
    directorio_proyecto = Path(__file__).resolve().parent

    # Construimos la ruta del archivo de configuración del proyecto.
    ruta_configuracion = directorio_proyecto / "config.json"

    try:
        # Cargamos la configuración y obtenemos la URL del Webhook,
        # la carpeta de consultas y la ruta del archivo de estado.
        url_webhook, carpeta_entrada, ruta_estado = cargar_configuracion(
            ruta_configuracion
        )

        # Recuperamos los resultados guardados en ejecuciones anteriores.
        estados = cargar_estado(ruta_estado)

        # Procesamos las consultas pendientes utilizando la configuración
        # y los resultados anteriores.
        hubo_errores = procesar_consultas(
            url_webhook,
            carpeta_entrada,
            ruta_estado,
            estados,
        )

        # Devolvemos 1 si hubo errores o 0 si el proceso terminó correctamente.
        return 1 if hubo_errores else 0

    # Capturamos errores generales de configuración, archivos o persistencia.
    except (OSError, ValueError) as exc:
        print(f"Error del procesador: {exc}", file=sys.stderr)
        return 1
```

Las funciones devuelven valores que son utilizados por las siguientes etapas. La expresión condicional `return 1 if hubo_errores else 0` transforma el indicador booleano en un código de salida. `0` significa que no se detectaron errores de ejecución y `1` indica un fallo técnico; un resultado funcional `needs_review` no constituye por sí mismo un error.

El tratamiento de `OSError` y `ValueError` en `main()` permite informar de fallos generales, como los de configuración o persistencia.

El punto de entrada distingue la ejecución directa de la importación del módulo:

Fragmento de `processor.py`, líneas 385–386:

```python
if __name__ == "__main__":
    sys.exit(main())
```

Cuando el archivo se ejecuta directamente, `__name__` vale `"__main__"` y `sys.exit()` comunica el código devuelto por `main()` al sistema operativo. Cuando se importa el módulo, la condición no se cumple y sus funciones pueden utilizarse de manera aislada, sin iniciar automáticamente el procesamiento de las consultas.

### 6.9. Síntesis de las decisiones y aspectos a comprobar

La implementación combina modularidad, configuración externa, validación defensiva, procesamiento secuencial y persistencia local. Cada decisión se vincula con una exigencia del diseño o de la especificación técnica, como resume la siguiente tabla.

| Decisión | Evidencia en el código | Finalidad |
| --- | --- | --- |
| Separación de responsabilidades | Funciones diferenciadas; líneas 358–372 | Facilitar mantenimiento y pruebas aisladas. |
| Configuración independiente | `.get()`, `all()`, `Path`; líneas 66–90 y 350–353 | Reproducir el entorno sin rutas particulares codificadas. |
| Validación defensiva | `isinstance()`, `issubset()`, `any()`, `raise`; líneas 151–234 | Rechazar respuestas estructuralmente inválidas. |
| Conservación de estados finales | `ESTADOS_FINALES` y `continue`; líneas 40 y 281–286 | Evitar solicitudes repetidas. |
| Recuperación de fallos técnicos | `registrar_error()`; líneas 237–246 y 326–330 | Permitir nuevos intentos en otra ejecución. |
| Protección de resultados previos | Archivo temporal y `.replace()`; líneas 125–148 | Reducir el riesgo de escrituras parciales. |
| Persistencia incremental | `guardar_estado()`; línea 340 | Conservar el avance después de cada consulta procesada. |
| Comunicación de errores | `sys.stderr`, `return 1`, `sys.exit()`; líneas 333–336 y 374–386 | Hacer visibles los fallos de ejecución. |

La Etapa 5 — Pruebas y mejoras (E5) deberá contrastar este comportamiento previsto con resultados observables: procesamiento de las consultas originales, omisión de estados finales, incorporación de nuevas consultas, reintento de errores, rechazo de entradas vacías o respuestas inválidas, conservación de archivos de estado corruptos y recuperación ante fallos de conexión.

Como observaciones adicionales de lectura, la comprobación del estado anterior en las líneas 281–284 se realiza antes del bloque `try` por consulta y presupone que el valor `status` almacenado es apto para una consulta de pertenencia al conjunto. Un registro mal formado podría incumplir ese supuesto. Asimismo, el mensaje `[CORRECTO]` se imprime antes de guardar físicamente el resultado (líneas 319–340), por lo que no prueba por sí solo que la persistencia haya tenido éxito.

Estas observaciones no implican modificaciones del código ni resultados de pruebas. La evidencia experimental y los ajustes que eventualmente se justifiquen deberán documentarse en `docs/pruebas.md` y en la bitácora del proyecto.

---

## 7. Etapa 3 — Desarrollo del workflow de n8n (E3)

**Nombre en n8n:** `My workflow`

### 7.1. Objetivo y arquitectura

Se desarrolló un workflow en n8n para recibir consultas institucionales, contrastarlas con la base de conocimiento del Centro Horizonte y generar respuestas estructuradas.

El flujo está compuesto por los siguientes nodos:

1. **Webhook:** recibe las consultas mediante la ruta `consultas`.
2. **Read/Write Files from Disk:** lee el archivo institucional `knowledge_base.md`.
3. **Extract from File:** extrae el contenido del archivo para utilizarlo en el procesamiento.
4. **Basic LLM Chain:** construye la consulta al modelo a partir de la pregunta y el contenido institucional.
5. **Google Gemini Chat Model:** utiliza Gemini 3.5 Flash Lite para interpretar la consulta y elaborar la respuesta.
6. **Code in JavaScript:** verifica y procesa la estructura de la respuesta.
7. **Respond to Webhook:** devuelve el resultado al sistema que realizó la solicitud.

### 7.2. Uso de la base de conocimiento

El workflow utiliza `knowledge_base.md` como fuente de información institucional. El contenido extraído se incorpora al contexto enviado al modelo.

Las respuestas deben basarse exclusivamente en la información proporcionada por esta fuente. No se deben inventar fechas, requisitos, costos, actividades ni servicios que no estén respaldados por la documentación.

### 7.3. Criterios de clasificación y derivación

Se definieron dos estados principales:

- `resolved`: se utiliza cuando la información necesaria está explícitamente respaldada por la base de conocimiento y no requiere intervención humana.
- `needs_review`: se utiliza cuando falta información, existe ambigüedad, la consulta está fuera del alcance institucional documentado o se necesita una intervención humana.

Cuando una consulta contiene varios puntos y alguno requiere revisión, se deriva la consulta completa mediante `needs_review`.

La ausencia de información publicada no se interpreta como una confirmación negativa sobre una actividad o servicio. Si un dato no está documentado, debe indicarse que requiere revisión, sin afirmar que la actividad o el servicio no existe.

### 7.4. Contrato de respuesta

El workflow genera una respuesta en formato JSON con seis campos:

- `id`: identificador de la consulta.
- `status`: estado de resolución (`resolved` o `needs_review`).
- `category`: categoría institucional correspondiente.
- `answer`: respuesta destinada al usuario.
- `reason`: motivo de la resolución o de la derivación.
- `sources`: fuentes institucionales utilizadas.

Las categorías contempladas son `institucion`, `cursos`, `inscripciones`, `horarios`, `calendario`, `certificaciones` y `fuera_de_alcance`.

El nodo JavaScript verifica la estructura de la respuesta antes de devolverla mediante el Webhook.

### 7.5. Pruebas funcionales realizadas

Se realizaron pruebas mediante solicitudes HTTP al Webhook:

- **Prueba `prueba_017`:** consulta sobre los requisitos para inscribirse en Programación Inicial. Resultado: `resolved`, categoría `inscripciones`. La respuesta informó los requisitos documentados en la base de conocimiento.
- **Prueba `prueba_019`:** consulta sobre el costo de inscripción en cuotas. Resultado: `needs_review`, categoría `inscripciones`, debido a que no se encontró información publicada que permitiera responder.
- **Prueba `produccion_001`:** consulta sobre la fecha de inicio de Programación Inicial, enviada al endpoint de producción. Resultado: `resolved`, categoría `calendario`. La respuesta indicó el 9 de marzo de 2027.

Estas pruebas permitieron verificar tanto la resolución de consultas respaldadas por la documentación como la derivación de consultas que requieren revisión humana.

### 7.6. Evidencias detalladas

Para facilitar la revisión del funcionamiento del workflow, se documentaron las solicitudes y respuestas completas de las pruebas realizadas.

El detalle de cada caso, junto con su interpretación, se encuentra en [`pruebas.md`](pruebas.md).

También se incluye la captura del recorrido completo del workflow en n8n y los archivos JSON con las respuestas registradas:

- [Prueba 017](evidencias/prueba_017.json)
- [Prueba 019](evidencias/prueba_019.json)
- [Prueba de producción 001](evidencias/produccion_001.json)
- [Captura del workflow completo](evidencias/workflow_completo.png)
## 8. Propuesta experimental de reutilización de resultados de consultas repetidas

### 8.1. Identificación del problema

La versión integrada del procesador Python evita volver a enviar a n8n las consultas cuyo identificador se encuentra asociado a un estado final (`resolved` o `needs_review`). Sin embargo, cuando dos archivos con identificadores diferentes contienen la misma pregunta, este mecanismo no permite reconocer la coincidencia y reutilizar el resultado anterior.

La detección de preguntas repetidas constituye una oportunidad de mejora para reducir las solicitudes innecesarias a n8n y Gemini mediante el aprovechamiento de los resultados persistidos.

### 8.2. Solución propuesta

Matías Cardozo desarrolló una versión experimental de `processor.py` que incorpora la comparación del contenido de las preguntas. La propuesta incluye el almacenamiento del texto de la consulta en el campo `question` del registro local y la incorporación de dos funciones.

```python
def normalizar_pregunta(pregunta):
    """Ignora diferencias de mayúsculas y espacios al comparar preguntas."""
    return " ".join(pregunta.casefold().split())
```

La función utiliza `casefold()` para comparar sin distinguir mayúsculas y minúsculas, `split()` para separar el texto y `join()` para reconstruirlo con un único espacio entre palabras. La comparación conserva las diferencias de puntuación y redacción; no busca equivalencias semánticas.

```python
def buscar_pregunta_repetida(pregunta, estados):
    """Devuelve el resultado de una pregunta igual que ya fue procesada."""
    pregunta_normalizada = normalizar_pregunta(pregunta)

    for resultado in estados.values():
        if (
            isinstance(resultado, dict)
            and resultado.get("status") in ESTADOS_FINALES
            and isinstance(resultado.get("question"), str)
        ):
            if normalizar_pregunta(resultado["question"]) == pregunta_normalizada:
                return resultado
    return None
```

La función busca coincidencias entre los resultados con estados finales y excluye los registros en estado `error`. Según la implementación descrita, cuando encuentra una coincidencia, utiliza `deepcopy()` para copiar el resultado anterior, asignarle el nuevo identificador y conservar el texto de la nueva pregunta. Si no encuentra coincidencias, se mantiene la comunicación habitual con n8n.

La versión experimental también modifica el mecanismo de adquisición: considera cada línea de un archivo de texto como una consulta independiente y combina el nombre del archivo con el número de línea para identificarla. Por ejemplo, `consultas.txt` genera identificadores como `consultas_001` y `consultas_002`.

La detección de coincidencias mediante programación convencional podría reducir las solicitudes al proveedor de IA sin requerir nuevas operaciones del modelo. Las comprobaciones aisladas de esta propuesta se documentan en [`pruebas.md`](pruebas.md), en el apartado de pruebas adicionales de E6.

### 8.3. Aspectos pendientes y decisión sobre su incorporación

El cambio de identificación requiere evaluar la compatibilidad con los estados persistidos de la versión integrada, cuyos identificadores corresponden al nombre del archivo y cuyos registros no incluyen `question`. También requiere considerar la correspondencia entre identificadores y preguntas cuando se modifica el orden de las líneas de un archivo.

La reutilización de resultados plantea, además, la necesidad de evaluar su vigencia ante cambios en la base de conocimiento y la posibilidad de reproducir errores semánticos de respuestas anteriores. Una alternativa de diseño consiste en estudiar la detección de duplicados independientemente del cambio de adquisición, conservando una consulta por archivo y los identificadores originales.

Durante la Etapa 6 — Consolidación de la entrega y preparación de la defensa (E6), se decidió no incorporar la modificación experimental a la versión definitiva. Aunque las pruebas aisladas aportadas por Matías muestran resultados satisfactorios, el tiempo disponible antes de la entrega no permitió completar la revisión colectiva del código, asegurar que los demás integrantes comprendieran las modificaciones ni realizar las comprobaciones de integración y regresión necesarias.

Se mantiene la versión previamente integrada, probada y documentada. La propuesta se conserva como una línea de mejora futura, cuya incorporación requiere verificar su adecuación a la especificación técnica, evaluar sus efectos sobre la persistencia y asegurar la comprensión de la implementación por parte de todo el equipo.
