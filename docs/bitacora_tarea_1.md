## 04–05/12/2026 – Tarea 1: preparación y verificación del entorno

**Responsable:** Pablo Acosta.

Se preparó el entorno local siguiendo `guia_de_inicio.md`, utilizando el Compose original del starter sin modificar su configuración.

### 1. Verificación de requisitos e instalación de Python

Se comprobó el funcionamiento de Docker y Docker Compose. Se detectó que el intérprete de Python disponible inicialmente era la versión 3.9, inferior a la requerida. Se instaló Python 3.11 mediante Homebrew, sin sustituir el intérprete original de Apple.

```bash
python3 --version
which -a python3
brew --version
brew info python@3.11
brew list --versions python@3.11
brew install python@3.11
python3.11 --version
```

La primera tentativa de instalación no se completó. Se revisó la solicitud de confirmación de Homebrew, comprobando que correspondía a Python y sus dependencias, y se autorizó la instalación.

**Resultado:** Python 3.11.18 instalado y verificado. No se instalaron bibliotecas externas de Python.

### 2. Creación e inicio del contenedor de n8n

Desde el directorio `centro-horizonte` se ejecutó:

```bash
docker compose up -d --wait
docker compose ps
```

Se descargó la imagen `docker.n8n.io/n8nio/n8n:2.46.5` y se creó e inició el contenedor correctamente, con estado `healthy`.

### 3. Configuración de n8n y credencial de Gemini

Se accedió mediante el navegador a `http://localhost:5678`, se creó la cuenta local y se configuró la credencial `Google Gemini(PaLM) API` con una clave individual de Google AI Studio.

**Resultado:** prueba de conexión exitosa. La clave se incorporó mediante el gestor de credenciales de n8n, sin incluirla en el código, el prompt, las capturas, la configuración del procesador ni el repositorio.

### 4. Hallazgo técnico: cuotas gratuitas de Gemini

Se consultaron los límites de frecuencia por modelo en Google AI Studio. El modelo previsto, `gemini-3.5-flash-lite`, figura con las siguientes cuotas gratuitas:

| Indicador | Límite |
|---|---:|
| Solicitudes por minuto (RPM) | 15 |
| Tokens por minuto (TPM) | 250.000 |
| Solicitudes por día (RPD) | 20 |

El límite diario constituye un condicionante para la planificación de las pruebas. Si se realiza una solicitud por consulta, procesar las doce consultas originales consume el 60 % de la cuota diaria y deja ocho solicitudes disponibles. Comparar los resultados antes y después de una mejora mediante dos ejecuciones completas requeriría al menos 24 solicitudes, superando el límite diario.

Se deberá distribuir la ejecución de las pruebas entre distintos períodos de cuota para mantener el uso gratuito. La cuota asignada y la conexión exitosa de la credencial son verificaciones preliminares; todavía no se ha comprobado una solicitud efectiva al modelo específico. Si el modelo no estuviera disponible, se consultará al mentor antes de sustituirlo.

### 5. Verificación de la versión de n8n

```bash
docker compose exec n8n n8n --version
```

Resultado:

```text
2.46.5
```

La versión ejecutada coincide con la exigida por la consigna.

### 6. Verificación de la documentación institucional y del montaje de solo lectura

```bash
docker compose exec n8n ls -l /files/knowledge/knowledge_base.md
```

Resultado:

```text
-rw-rw-r-- 1 node node 3020 Nov 6 11:48 /files/knowledge/knowledge_base.md
```

Se comprobó la disponibilidad de la base de conocimiento dentro del contenedor. Dado que los permisos mostrados por `ls` no demuestran por sí solos que el montaje sea de solo lectura, se inspeccionó adicionalmente la configuración efectiva del contenedor:

```bash
docker inspect centro-horizonte-n8n-1 --format '{{json .Mounts}}' | python3.11 -m json.tool
```

Valores observados para la comprobación del montaje:

```json
{
  "Mode": "ro",
  "RW": false
}
```

Estos valores indican un montaje de solo lectura. La comprobación se realizó sin intentar escribir en la documentación ni modificar la configuración del starter.

### Uso de inteligencia artificial

Se utilizó ChatGPT para interpretar los comandos, analizar el problema de instalación de Python y comprender las verificaciones del entorno. Se contrastaron las indicaciones con la guía y los resultados de la terminal. Se distinguió entre comprobar la presencia del archivo y verificar los permisos del montaje, así como entre validar la credencial de Gemini y comprobar una solicitud efectiva al modelo.

### Balance de la tarea

| Requisito | Resultado |
|---|---|
| Python 3.11 o posterior | Verificado: 3.11.18 |
| Docker y Docker Compose | Verificados |
| Compose original | Utilizado sin modificaciones |
| Contenedor n8n | Healthy |
| Versión de n8n | Verificada: 2.46.5 |
| Acceso a n8n local | Verificado |
| Credencial de Gemini | Conexión exitosa |
| Cuotas gratuitas del modelo | Verificadas |
| Documentación institucional | Disponible dentro del contenedor |
| Montaje de solo lectura | Inspeccionado: `Mode: ro`, `RW: false` |

Se completaron las verificaciones de la guía de inicio. Queda pendiente realizar una solicitud efectiva al modelo durante el desarrollo y planificar las pruebas teniendo en cuenta las cuotas observadas.
