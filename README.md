# Centro Horizonte — Sistema inteligente de gestión de consultas

Proyecto final integrador — Desarrollo con IA | UTEC

## 1. Descripción del proyecto

Centro Horizonte es una institución ficticia que recibe consultas relacionadas con su oferta educativa y su funcionamiento administrativo. El proyecto desarrolla una solución automatizada para responder consultas respaldadas por información institucional y derivar a revisión humana aquellas que no pueden resolverse de acuerdo con la política establecida.

Este proyecto final integrador es una experiencia de aprendizaje del curso Desarrollo con IA de UTEC. El punto de partida fue la consigna del proyecto y el paquete inicial proporcionado por el curso:

- `http_client.py`, `compose.yaml`, `config.example.json`, `knowledge/knowledge_base.md`, las doce consultas originales de `inbox/` y `data/.gitkeep`.
- Documentos de orientación: consigna, guía de inicio, especificación técnica, criterios de evaluación, plantillas de diseño, bitácora y pruebas, y orientaciones sobre uso responsable de IA.

Los desarrollos principales del equipo son el procesador Python (`processor.py`) y el workflow de n8n (`workflow.json`). El equipo también elaboró la documentación técnica, las consultas adicionales, las pruebas y la presentación. Este README ofrece una guía de inicio y reproducción; el [diseño](docs/diseno.md), la [bitácora](docs/bitacora.md) y el [registro de pruebas](docs/pruebas.md) amplían las decisiones, contribuciones y evidencias.

La solución busca reducir la carga de trabajo administrativo mediante la combinación de programación convencional en Python, automatización de flujos de trabajo con n8n e inteligencia artificial generativa con Gemini. Incorpora mecanismos de validación, gestión de errores y persistencia de resultados para evitar solicitudes innecesarias al modelo y permitir la recuperación ante fallos técnicos.

## 2. Integrantes del equipo

- Pablo Acosta
- Matías Cardozo
- Noelia Rodríguez

### Etapas de desarrollo

La documentación utiliza una nomenclatura común para reconstruir el proceso de aprendizaje y desarrollo. Los códigos E0–E6 identifican las etapas; los códigos como `E4-P1` identifican pruebas dentro de ellas. Los nombres históricos de archivos y registros de ejecución se conservan.

| Código | Etapa | Alcance |
|---|---|---|
| E0 | Etapa 0 — Lectura de documentos y diseño de la solución | Análisis de la consigna, requisitos y arquitectura inicial. |
| E1 | Etapa 1 — Preparación del entorno | Instalación y verificación de herramientas. |
| E2 | Etapa 2 — Desarrollo del procesador Python | Implementación y análisis de Python. |
| E3 | Etapa 3 — Desarrollo del workflow de n8n | Construcción y verificación del flujo de n8n y Gemini. |
| E4 | Etapa 4 — Integración y persistencia | Conexión de componentes y conservación de resultados. |
| E5 | Etapa 5 — Pruebas y mejoras | Evaluación semántica, pruebas técnicas y recuperación. |
| E6 | Etapa 6 — Consolidación de la entrega y preparación de la defensa | Documentación, reproducibilidad y demostración. |

## 3. Funcionamiento de la solución

### Arquitectura y responsabilidades

```mermaid
flowchart TD
    A[Consultas: inbox/*.txt] --> B[Python: processor.py]
    B <-->|Transporte HTTP / JSON: http_client.py| C[n8n en Docker]
    D[Base de conocimiento institucional] --> C
    C <-->|Contexto y respuesta| E[Gemini API]
    B <-->|Recuperación y persistencia| F[Archivo de estado local]
```

| Componente | Responsabilidad |
|---|---|
| Python (`processor.py`) | Lectura de consultas, validación, coordinación del procesamiento, gestión de estados y persistencia de resultados. |
| Python (`http_client.py`) | Comunicación HTTP con el webhook de n8n y gestión de excepciones asociadas al intercambio de datos. |
| n8n | Orquestación del workflow, lectura de la base de conocimiento, integración con Gemini y devolución de una respuesta estructurada. |
| Gemini | Interpretación semántica, clasificación de consultas y generación de respuestas o motivos de derivación según la política del prompt. |
| Docker Compose | Ejecución de n8n en un entorno con versión fijada y almacenamiento persistente. |

El procesador lee los archivos de texto de `inbox/`, recupera los estados de ejecuciones anteriores y determina qué consultas deben procesarse. Las consultas pendientes se envían al webhook de n8n mediante `call_n8n`. El workflow incorpora la información institucional como contexto para Gemini y devuelve un objeto JSON. Python valida la respuesta y guarda el resultado correspondiente a cada consulta.

La separación de responsabilidades facilita el mantenimiento de los componentes. Las operaciones deterministas se realizan mediante programación convencional, reservando el uso de inteligencia artificial para las tareas de interpretación y generación de lenguaje.

### Gestión de estados

| Estado | Significado | Comportamiento en la siguiente ejecución |
|---|---|---|
| `resolved` | Consulta clasificada como resuelta por el sistema. | Se omite. |
| `needs_review` | Consulta derivada a revisión humana. | Se omite. |
| `error` | Fallo durante el procesamiento, por ejemplo, una entrada inválida, un problema de comunicación o un incumplimiento del contrato. | Se vuelve a intentar en una ejecución posterior. |

Los estados `resolved` y `needs_review` son estados finales para el procesador. Su persistencia permite evitar nuevas solicitudes al workflow para consultas ya finalizadas. Las consultas vacías se detectan antes de invocar n8n. Los registros de error permiten recuperar el procesamiento una vez subsanada su causa.

El estado `resolved` no constituye por sí mismo una garantía de corrección semántica. La validación del contrato JSON comprueba la estructura y coherencia de los campos, pero no garantiza la veracidad ni la calidad de la respuesta en lenguaje natural.

## 4. Estructura del repositorio

| Archivo o carpeta | Función |
|---|---|
| `README.md` | Descripción e instrucciones de reproducción de la solución. |
| `processor.py` | Punto de entrada del procesador de consultas. |
| `http_client.py` | Cliente HTTP para la comunicación con n8n. |
| `compose.yaml` | Configuración de la instancia local de n8n. |
| `config.example.json` | Configuración de ejemplo sin claves. |
| `workflow.json` | Workflow exportado de n8n. |
| `knowledge/knowledge_base.md` | Base de conocimiento sintética del Centro Horizonte. |
| `inbox/consulta_*.txt` | Consultas de entrada. |
| `data/` | Directorio destinado a los archivos de ejecución local. |
| `docs/diseno.md` | Diseño y decisiones de arquitectura. |
| `docs/bitacora.md` | Registro de trabajo, decisiones, contribuciones y uso de IA. |
| `docs/pruebas.md` | Procedimientos, resultados y evidencias de las pruebas. |
| `presentacion/README.md` | Presentación e instrucciones de demostración. |

`config.json` y los archivos de estado generados durante la ejecución son de uso local. Los resultados relevantes se encuentran documentados en `docs/pruebas.md`.

Las credenciales de Gemini se configuran mediante el gestor de credenciales de n8n. El almacenamiento persistente definido en `compose.yaml` permite conservar los workflows, las credenciales y la configuración de n8n entre ejecuciones, sin necesidad de volver a configurar la instancia cada vez que se detiene el contenedor.

## 5. Requisitos

- Git, para obtener una copia del repositorio.
- Python 3.11.
- Docker en funcionamiento y Docker Compose.
- Acceso a la API de Google Gemini mediante una credencial propia y conexión a Internet.
- Un navegador para acceder a la interfaz de n8n.


El entorno utilizado en las pruebas de integración y mejoras documentadas fue macOS, con Python en un entorno virtual `.venv`, n8n 2.46.5 en Docker y el modelo `gemini-3.5-flash-lite`. La versión de n8n está fijada en `compose.yaml`.

## 6. Instalación y configuración

### 6.1. Obtener una copia del repositorio

Desde la página del repositorio en GitHub, copiar su URL de clonación. Sustituir `URL_DEL_REPOSITORIO` por esa dirección en el siguiente comando:

```bash
git clone URL_DEL_REPOSITORIO
cd centro-horizonte
```

Los comandos siguientes se ejecutan desde la carpeta principal del proyecto y utilizan la sintaxis de terminal de macOS empleada en las pruebas.

### 6.2. Preparar el entorno Python

Se utiliza un entorno virtual para aislar el intérprete y las dependencias del proyecto de otras instalaciones de Python. El procesador utiliza la biblioteca estándar, por lo que no requiere instalar paquetes externos.

```bash
python3.11 --version
python3.11 -m venv .venv
source .venv/bin/activate
```

### 6.3. Crear la configuración local

```bash
cp config.example.json config.json
```

Preparar `config.json` con los siguientes campos. Completar `webhook_url` con la Production URL que se obtiene en el paso 6.5, antes de ejecutar el procesador:

```json
{
  "webhook_url": "URL_DE_PRODUCCION_DEL_WEBHOOK",
  "inbox_dir": "inbox",
  "state_file": "data/state.json"
}
```

- `webhook_url`: dirección de producción del webhook de n8n.
- `inbox_dir`: directorio de consultas de entrada.
- `state_file`: ubicación del archivo de persistencia de resultados.

No es necesario crear manualmente el archivo de estado ni su directorio de destino. Si el archivo no existe, `cargar_estado()` devuelve un diccionario vacío en memoria. Al guardar el resultado de la primera consulta procesada, incluso si se registra un error individual, `guardar_estado()` crea el directorio de destino si es necesario y genera el archivo de estado mediante una escritura temporal en la ruta definida en `config.json`. Si el archivo existe pero está corrupto, el procesador interrumpe la ejecución e informa del error sin sobrescribirlo.

### 6.4. Iniciar n8n

Con Docker en funcionamiento, ejecutar:

```bash
docker compose up -d --wait
docker compose ps
```

Acceder a n8n desde el navegador: <http://localhost:5678>.

Si se trata de una instancia nueva, completar la configuración inicial de la cuenta local de n8n.

### 6.5. Importar y configurar el workflow

1. Crear un workflow en n8n e importar el archivo `workflow.json` del repositorio mediante la opción **Import from File**.
2. Abrir el nodo **Google Gemini Chat Model** y crear o seleccionar una credencial de Google Gemini con una clave API propia.
3. Comprobar que el modelo seleccionado corresponda al utilizado en la solución (`gemini-3.5-flash-lite`).
4. Verificar que el nodo de lectura de archivos acceda a la base de conocimiento mediante la ruta configurada en el workflow y el montaje definido en `compose.yaml`.
5. Guardar y publicar el workflow mediante **Publish**.
6. Abrir el nodo **Webhook**, seleccionar **Production URL** y copiar la dirección obtenida y asignarla a `webhook_url` en `config.json`. En el entorno local utilizado durante las pruebas, la dirección fue:

   ```text
   http://localhost:5678/webhook/consultas
   ```

7. Para reproducir las pruebas, habilitar el guardado de ejecuciones exitosas y fallidas de producción en la configuración del workflow. Los registros podrán consultarse en la pestaña **Executions**.

No utilizar la URL de pruebas (`/webhook-test/consultas`) para ejecutar el procesador. El workflow publicado recibe las solicitudes sin necesidad de pulsar **Execute workflow**.

### Diagnóstico del entorno

Durante las pruebas en macOS, Safari presentó un aviso relacionado con las cookies seguras al acceder a n8n mediante HTTP local. Se utilizó Google Chrome para continuar, sin modificar la configuración del contenedor. Si Chrome está instalado, puede abrirse desde la terminal con:

```bash
open -a "Google Chrome" http://localhost:5678
```

Si la URL de producción no responde, comprobar que Docker esté en funcionamiento, que n8n esté iniciado y que el workflow esté publicado. Ante errores del proveedor de IA, consultar el detalle de la ejecución en n8n.

## 7. Ejecución del sistema

### 7.1. Procesar las consultas

Con n8n iniciado, el workflow publicado y el entorno virtual activo, ejecutar:

```bash
python processor.py
```

El procesador lee los archivos de `inbox/`, envía las consultas pendientes al workflow y guarda los resultados en el archivo de estado configurado.

### 7.2. Consultar los resultados

```bash
cat data/state.json
```

También pueden consultarse las solicitudes recibidas por n8n en la pestaña **Executions**.

Al ejecutar nuevamente el procesador con el mismo inbox y archivo de estado, las consultas `resolved` y `needs_review` se omiten. Las consultas en estado `error` se vuelven a intentar. Para incorporar una consulta nueva, crear un archivo `.txt` con un identificador que no se haya utilizado anteriormente en `inbox/` y ejecutar nuevamente el procesador.

### 7.3. Detener el sistema
```bash
docker compose stop
```

La detención del contenedor conserva el volumen persistente de n8n y no elimina el archivo de estado del procesador.

## 8. Reproducción de las pruebas

Los procedimientos y evidencias de la Etapa 4 — Integración y persistencia (E4) y la Etapa 5 — Pruebas y mejoras (E5) se encuentran en [docs/pruebas.md](docs/pruebas.md). A continuación se propone un recorrido de reproducción acotado, basado en los casos documentados, que utiliza un directorio de entrada y un archivo de estado independientes para no modificar los resultados de otras ejecuciones.

### 8.1. Preparar un entorno de prueba independiente

Conservar la configuración habitual antes de modificarla. Utilizar nombres nuevos si los archivos o directorios de prueba ya existen.

```bash
mkdir -p data/inbox_demo
cp config.json data/config_antes_pruebas.json
cp inbox/consulta_001.txt inbox/consulta_012.txt data/inbox_demo/
```

Editar temporalmente `config.json`:

```json
{
  "webhook_url": "URL_DE_PRODUCCION_DEL_WEBHOOK",
  "inbox_dir": "data/inbox_demo",
  "state_file": "data/state_demo.json"
}
```

Conservar la URL de producción de la configuración habitual. Utilizar una ruta de estado nueva, sin resultados previos. No es necesario crear el archivo manualmente: el procesador lo generará al guardar el primer resultado. Así se evita que las consultas de demostración sean omitidas por encontrarse finalizadas.

### 8.2. Consulta resuelta y consulta derivada a revisión humana

Con el workflow publicado y la credencial configurada, ejecutar:

```bash
python processor.py
cat data/state_demo.json
```

| Consulta | Resultado esperado según las pruebas |
|---|---|
| `consulta_001`: ¿Necesito saber programar para inscribirme en Programación Inicial? | `resolved`. No requiere conocimientos previos de programación. Fuente: `cursos`. |
| `consulta_012`: ¿Cuánto dura el curso? | `needs_review`. No se identifica a qué curso se refiere la pregunta. |

Contrastar los resultados con `knowledge/knowledge_base.md` y consultar las ejecuciones correspondientes en n8n. La redacción de las respuestas puede variar entre ejecuciones.

### 8.3. Persistencia y omisión de consultas finalizadas

Sin modificar las entradas ni el archivo de estado, ejecutar nuevamente:

```bash
python processor.py
```

Comprobar que las dos consultas finalizadas se omitan y que no se generen nuevas ejecuciones en n8n. Este comportamiento fue comprobado en E4-P2.

### 8.4. Fallo técnico y recuperación

Reproducir el escenario de fallo de conexión documentado en E5-P5 y E5-P5.1. Incorporar una consulta nueva y detener n8n:

```bash
printf '%s\n' '¿Cuánto dura Programación Inicial?' > data/inbox_demo/consulta_018.txt
docker compose stop
python processor.py
cat data/state_demo.json
```

Comprobar que las consultas finalizadas se conservan y que la nueva consulta queda registrada como `error` por el fallo de conexión.

Restablecer el servicio y ejecutar nuevamente:

```bash
docker compose up -d --wait
python processor.py
cat data/state_demo.json
```

El resultado esperado es que se omitan las consultas finalizadas, se reintente `consulta_018` y se obtenga una respuesta `resolved` que indique que Programación Inicial dura ocho semanas, respaldada por `cursos`.

Una vez finalizada la demostración, restaurar la configuración habitual:

```bash
cp data/config_antes_pruebas.json config.json
```

### 8.5. Otras comprobaciones documentadas

| Comprobación | Referencia en el registro de pruebas |
|---|---|
| Integración y reintento de errores previos | E4-P1 |
| Persistencia entre ejecuciones y omisión de consultas finalizadas | E4-P2 |
| Incorporación de una consulta nueva | E4-P3 |
| Consulta vacía | E5-P3 |
| Archivo de estado corrupto | E5-P4 |
| Fallo de conexión y recuperación | E5-P5 y E5-P5.1 |
| Incumplimiento del contrato JSON y recuperación | E5-P6 y E5-P6.1 |
| Fallo del proveedor de IA y recuperación | E5-P2 y E5-P2.1 |

Para reproducir todas las pruebas, consultar los procedimientos detallados en el registro. La secuencia breve anterior es una propuesta de demostración basada en escenarios comprobados individualmente; no equivale a una prueba documentada desde una copia limpia.

El registro de pruebas contiene los procedimientos específicos, las salidas de terminal, los resultados persistidos y las evidencias disponibles. La prueba de incumplimiento contractual se realizó mediante una respuesta controlada del workflow; no es necesario alterar el workflow definitivo para realizar la demostración básica.

## 9. Resultados y limitaciones conocidas

### Resultados de las pruebas

La línea de base consolidada de E5 comprende 16 consultas: las doce originales, una consulta adicional incorporada durante E4 y tres consultas añadidas en E5.

| Resultado | Cantidad | Porcentaje |
|---|---:|---:|
| `resolved` | 11 | 68,75 % |
| `needs_review` | 5 | 31,25 % |
| `error` | 0 | 0 % |

De las once consultas clasificadas como resueltas, una presentó una falla semántica confirmada (`consulta_004`). Descontando ese caso, diez de las dieciséis consultas (62,5 %) fueron clasificadas como resueltas sin fallas semánticas confirmadas en la evaluación de la línea de base. Estos resultados corresponden exclusivamente al conjunto de consultas evaluado y no constituyen una estimación del rendimiento en un entorno real.

Las pruebas de integración y persistencia permitieron comprobar que, después de procesar doce consultas, una segunda ejecución con las mismas entradas no produjo nuevas solicitudes al workflow. Al incorporar una consulta nueva se registró una sola ejecución adicional. Esto demuestra que la recuperación de estados evita reprocesamientos y solicitudes innecesarias a Gemini.

También se comprobaron las cinco condiciones obligatorias de E5: consulta vacía, persistencia entre ejecuciones, incumplimiento del contrato JSON, archivo de estado corrupto y fallo de conexión con n8n. Adicionalmente, se registró un fallo del proveedor de IA por límite de solicitudes y su recuperación posterior.

### Limitaciones conocidas

- **Calidad semántica:** las validaciones del contrato JSON no garantizan que una respuesta sea correcta en lenguaje natural. En `consulta_004`, ante la pregunta «¿Programación Inicial tiene costo?», el sistema respondió «Sí, el curso de Programación Inicial es gratuito». La respuesta cumplía el contrato, pero presentaba una contradicción. Se probó una modificación del prompt para corregirla; la contradicción persistió y se decidió descartar el cambio. La versión definitiva conserva el prompt original.
- **Base de conocimiento:** la capacidad de respuesta está condicionada por la información institucional disponible. La ausencia de información suficiente puede requerir revisión humana.
- **Dependencia externa:** el sistema depende de la disponibilidad de Gemini, la conexión a Internet y los límites de uso de la API. Durante E5 se registró un fallo por límite de solicitudes por minuto, que pudo recuperarse en una ejecución posterior.
- **Diagnóstico de errores externos:** en el fallo del proveedor observado, Python recibió un HTTP 500 del webhook, mientras que la causa específica (HTTP 429 de Gemini) se identificó mediante el historial de ejecuciones de n8n.
- **Revisión humana:** el sistema registra las consultas derivadas, pero no implementa su gestión posterior mediante una interfaz de atención.
- **Alcance de las pruebas:** el conjunto evaluado es acotado y corresponde a una institución ficticia. Una ejecución comparativa por consulta no permite determinar la frecuencia de los errores semánticos ni aislar completamente la variabilidad del modelo.

## 10. Documentación complementaria

- [Uso responsable de IA](docs/uso_responsable_ia.md)
- [Diseño de la solución](docs/diseno.md): arquitectura y decisiones técnicas.
- [Bitácora del proyecto](docs/bitacora.md): contribuciones del equipo, decisiones y uso de IA.
- [Registro de pruebas](docs/pruebas.md): procedimientos, evidencias, resultados y conclusiones de E4 y E5, además de las pruebas del workflow.
- [Presentación y demostración](presentacion/README.md): acceso a la presentación e instrucciones de la defensa.
