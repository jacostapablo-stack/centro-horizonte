# Diseño de la solución – Centro Horizonte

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

Queda pendiente confirmar si se proporcionará a Gemini la base de conocimiento completa o una selección de sus secciones. También queda pendiente confirmar la revisión de las doce consultas originales de `inbox/`.

Los ejemplos de este documento son ilustrativos y se basan en la documentación institucional; no constituyen pruebas ejecutadas. El diseño podrá actualizarse durante el desarrollo para reflejar las decisiones del equipo y los resultados comprobados.

## Referencia técnica

El contrato JSON y la política de estados se encuentran definidos en la
[especificación técnica del proyecto](../especificacion_tecnica.md).
