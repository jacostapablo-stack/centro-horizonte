# Sistema inteligente de gestión de consultas — starter

Este paquete prepara el entorno de trabajo del Centro Horizonte, una institución ficticia. El equipo construirá el procesador Python y el workflow de n8n que utiliza Gemini para responder consultas con evidencia o derivarlas a revisión humana.

## Por dónde empezar

1. Consulten la consigna oficial y las tareas del proyecto en la plataforma.
2. Consulten los [criterios de evaluación](criterios_evaluacion.md).
3. Comiencen con las tareas de la plataforma y registren las decisiones del equipo. En «Preparar y verificar el entorno», sigan la [guía de inicio](guia_de_inicio.md).
4. Durante el diseño, la implementación y las pruebas, consulten la [especificación técnica](especificacion_tecnica.md).

La plataforma presenta el proyecto y sus tareas. La especificación define el intercambio de datos y los estados; la guía explica cómo preparar y comprobar las herramientas. Este README se actualizará para explicar cómo funciona y cómo se reproduce la solución del equipo.

## Qué incluye el paquete

| Archivo o carpeta | Función |
|---|---|
| `compose.yaml` | Instancia local de n8n con versión fijada y volumen persistente |
| `knowledge/knowledge_base.md` | Documentación sintética del Centro Horizonte |
| `inbox/consulta_*.txt` | Doce consultas públicas de entrada |
| `http_client.py` | Función `call_n8n` para el transporte HTTP |
| `config.example.json` | Configuración local de ejemplo, sin claves |
| `data/.gitkeep` | Carpeta para los archivos de ejecución locales |
| `plantillas/` | Modelos vacíos de diseño, bitácora y pruebas |
| `guia_de_inicio.md` | Preparación, verificaciones del entorno y diagnóstico |
| `especificacion_tecnica.md` | Contrato JSON y política de estados requeridos para implementar y probar |
| `criterios_evaluacion.md` | Rúbrica pública y evidencias evaluadas |

El equipo desarrollará `processor.py` y `workflow.json` siguiendo la consigna de la plataforma y la especificación técnica.

Pueden usar las plantillas de `plantillas/` para crear los documentos de `docs/` al comenzar el primer hito. Si ya escribieron sus documentos, conserven ese trabajo. Las plantillas no son evidencias de trabajo hasta que el equipo las complete.

## Documentación de la solución del equipo

Durante el proyecto, reemplacen esta sección con información concreta:

- Nombre del equipo e integrantes.
- Qué construyeron y cómo recorre el sistema una consulta.
- Cómo configurar e importar el workflow, seleccionar la credencial y ejecutar el procesador desde una copia limpia. Pueden enlazar la guía común para la instalación.
- Cómo reproducir las pruebas y dónde consultar sus evidencias.
- Decisiones, resultados y limitaciones, con enlaces a `docs/diseno.md`, `docs/bitacora.md` y `docs/pruebas.md`.
- Presentación y demostración en `presentacion/README.md`.

Antes de entregar, el README debe describir su solución y contener comandos que hayan comprobado.

## Ejecución del procesador Python

El archivo `processor.py` es el punto de entrada del procesador de consultas del Centro Horizonte.

Su función es leer las consultas de la carpeta `inbox/`, enviarlas al Webhook de n8n mediante `call_n8n` y guardar los resultados en un archivo JSON para conservar los estados entre ejecuciones.

### Requisitos

Para ejecutar el procesador se necesitan:

- Python 3.11
- `processor.py`.
- `http_client.py`.
- `config.json`.
- Una carpeta `inbox/` con los archivos de consultas `.txt`.
- El Webhook de n8n disponible.

### Configuración

Crear `config.json` a partir de `config.example.json` y configurar los siguientes valores:

- `webhook_url`: dirección del Webhook de n8n.
- `inbox_dir`: carpeta que contiene las consultas.
- `state_file`: ubicación del archivo donde se guardan los resultados.

Ejemplo de configuración:

```json
{
  "webhook_url": "URL_DEL_WEBHOOK",
  "inbox_dir": "inbox",
  "state_file": "data/state.json"
}
```

### Ejecución

Desde la carpeta principal del proyecto, ejecutar:

```bash
python3.11 processor.py
```

### Gestión de resultados

El procesador conserva los resultados en un archivo JSON.

- `resolved`: consulta resuelta correctamente.
- `needs_review`: consulta derivada a revisión humana.
- `error`: error técnico que permite volver a intentar la consulta en una ejecución posterior.

Las consultas finalizadas no se envían nuevamente a n8n. Las consultas con errores pueden reintentarse en otra ejecución.



## Conexión y ejecución del sistema completo

Una vez preparado el entorno según la [guía de inicio](guia_de_inicio.md), e implementados el procesador Python y el workflow de n8n con su credencial de Gemini configurada, seguir estos pasos desde la carpeta principal del proyecto.

### 1. Iniciar n8n

Con Docker en funcionamiento, ejecutar:

```bash
docker compose up -d --wait
docker compose ps
```

Acceder a n8n desde el navegador: http://localhost:5678.

**Observación para macOS:** durante las pruebas, Safari presentó un aviso relacionado con las cookies seguras al acceder a n8n mediante HTTP local. Se utilizó Google Chrome para continuar, sin modificar la configuración del contenedor. Si Chrome está instalado, puede abrirse desde la terminal con:

```bash
open -a "Google Chrome" http://localhost:5678
```

### 2. Publicar el workflow y conectar Python

Abrir el workflow en n8n, publicarlo mediante **Publish** y seleccionar **Production URL** en el nodo Webhook. En la instancia local utilizada, la dirección de producción es:

```text
http://localhost:5678/webhook/consultas
```

Asignar esta dirección al campo `webhook_url` de `config.json`, conservando los demás parámetros de configuración del procesador. No utilizar la URL de pruebas (`/webhook-test/consultas`). El workflow publicado recibe las solicitudes sin necesidad de pulsar **Execute workflow**.

Para reproducir las pruebas, habilitar el guardado de ejecuciones exitosas y fallidas de producción en la configuración del workflow. Así podrán consultarse en la pestaña **Executions**.

### 3. Ejecutar el sistema integrado

Activar el entorno virtual previamente creado y ejecutar el procesador:

```bash
source .venv/bin/activate
python processor.py
```

Python lee los archivos de `inbox/`, envía las consultas pendientes a n8n, recibe las respuestas del workflow que utiliza Gemini y guarda los resultados en `data/state.json`.

### 4. Comprobar los resultados

Consultar el archivo de estado:

```bash
cat data/state.json
```

Verificar las solicitudes recibidas en **Executions** de n8n. Ejecutar nuevamente `python processor.py` con el mismo inbox para comprobar que las consultas finalizadas se omiten y las que tienen estado `error`, si existen, se reintentan.

Para comprobar el procesamiento incremental, agregar un archivo `.txt` con un identificador nuevo en `inbox/` y volver a ejecutar el procesador. El procedimiento, los resultados y las observaciones de las pruebas de integración se encuentran en [docs/pruebas.md](docs/pruebas.md).

### 5. Detener el sistema

Al finalizar, ejecutar:

```bash
deactivate
docker compose stop
```

La detención del contenedor conserva el volumen persistente de n8n y no elimina el archivo de estado del procesador.
