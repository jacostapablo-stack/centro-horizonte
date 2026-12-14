# Bitácora del equipo – Proyecto Final Centro Horizonte

## Integrantes y acuerdos

- Pablo Acosta.
- Matías Cardozo.
- Noelia Rodríguez.

**Fecha de entrega prevista por el equipo:** sábado 12 de diciembre de 2026 (fecha oficial: martes 15 de diciembre de 2026).

Se coordinaron los horarios de trabajo y se establecieron las metas de la primera semana. Se definió una distribución inicial de responsabilidades que contempla la disponibilidad de los integrantes y la posibilidad de aprovechar los conocimientos de cada uno durante las diferentes etapas del proyecto.

### Distribución inicial de responsabilidades

| Responsable | Actividad |
|---|---|
| Pablo Acosta | Creación del repositorio y comienzo de la Etapa 1 — Preparación del entorno (E1). |
| Matías Cardozo | Etapa 2 — Desarrollo del procesador Python (E2) (`processor.py`). |
| Noelia Rodríguez | Incorporación prevista a la Etapa 3 — Desarrollo del workflow de n8n (E3). |
| Todo el equipo | Elaboración y revisión del documento de diseño y mantenimiento de la bitácora. |

La distribución podrá actualizarse durante el desarrollo. Se procurará que todos los integrantes comprendan el funcionamiento de los componentes y las decisiones adoptadas.

Se utilizará un único documento de bitácora, con una entrada por sesión relevante, identificada por fecha y etapa. Se mantendrá el formato de ocho campos de la plantilla y se procurará que todos los integrantes comprendan el trabajo de sus pares.

## Registro de trabajo

Las etapas y sus códigos E0–E6 siguen la clasificación definida en el [README.md](../README.md). Las entradas mantienen su cronología y las decisiones registradas en cada sesión.

### 01/12/2026 – Etapa 0 — Lectura de documentos y diseño de la solución (E0) — organización inicial

#### Fecha y participantes

1 de diciembre de 2026. Pablo Acosta, Matías Cardozo y Noelia Rodríguez (primera reunión del equipo).

#### Propósito de la sesión

Organizar el equipo, analizar la consigna y definir el diseño inicial y las metas de la primera semana.

#### Cambios realizados y evidencia asociada

- Análisis de la consigna general.
- Revisión de la documentación técnica e institucional proporcionada.
- Definición de las responsabilidades de Python, n8n y Gemini.
- Elaboración del recorrido de los datos.
- Análisis de la política de estados.
- Coordinación inicial del equipo.

La distribución inicial de responsabilidades se recoge en el apartado Integrantes y acuerdos.

#### Decisiones y motivos

- **Python:** adquisición, validación, procesamiento técnico y persistencia.
- **n8n:** recepción, contextualización, integración y devolución.
- **Gemini:** interpretación, clasificación, evaluación y elaboración.
- Diferenciación entre los estados funcionales (`resolved` y `needs_review`) y los fallos técnicos (`error`).
- Adquisición de consultas mediante archivos de texto, descartando la alternativa de ingreso interactivo mediante `input()`, por no corresponder al alcance de la consigna.

#### Dificultades y cómo se investigaron

Se analizaron alternativas de adquisición de consultas y los límites de responsabilidad de cada componente mediante la revisión de la especificación técnica.

#### Uso de IA o ayuda externa y cómo se verificó

Pablo Acosta utilizó ChatGPT como herramienta de apoyo para analizar los requisitos, comprender conceptos técnicos, discutir alternativas y elaborar el diseño inicial.

Se contrastaron las propuestas con la especificación técnica. Por ejemplo, se descartó la entrada interactiva mediante `input()` porque la consigna establece la lectura de archivos de texto. También se discutió la conveniencia de separar la validación técnica de Python de la interpretación semántica de Gemini, evitando restricciones de caracteres no exigidas por la especificación.

#### Material generado que se corrigió o descartó y motivo

Se descartó la alternativa de ingreso interactivo mediante `input()` por no ajustarse a la consigna. Se discutieron restricciones de caracteres no exigidas por la especificación.

#### Próximos pasos y responsables

**Objetivo de la semana 1**

Completar para el martes 8 de diciembre de 2026:

- Etapa 0 — Lectura de documentos y diseño de la solución (E0).
- Etapa 1 — Preparación del entorno (E1).
- Etapa 2 — Desarrollo del procesador Python (E2).


---

### 04–05/12/2026 – Etapa 1 — Preparación del entorno (E1)

#### Fecha y participantes

4 y 5 de diciembre de 2026. Responsable: Pablo Acosta.

#### Propósito de la sesión

Se preparó el entorno local siguiendo `guia_de_inicio.md`, utilizando el Compose original del starter sin modificar su configuración.

#### Cambios realizados y evidencia asociada

##### 1. Verificación de requisitos e instalación de Python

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


**Resultado:** Python 3.11.18 instalado y verificado. No se instalaron bibliotecas externas de Python.

##### 2. Creación e inicio del contenedor de n8n

Desde el directorio `centro-horizonte` se ejecutó:

```bash
docker compose up -d --wait
docker compose ps
```

Se descargó la imagen `docker.n8n.io/n8nio/n8n:2.46.5` y se creó e inició el contenedor correctamente, con estado `healthy`.

##### 3. Configuración de n8n y credencial de Gemini

Se accedió mediante el navegador a `http://localhost:5678`, se creó la cuenta local y se configuró la credencial `Google Gemini(PaLM) API` con una clave individual de Google AI Studio.

**Resultado:** prueba de conexión exitosa. La clave se incorporó mediante el gestor de credenciales de n8n, sin incluirla en el código, el prompt, las capturas, la configuración del procesador ni el repositorio.

##### 4. Hallazgo técnico: cuotas gratuitas de Gemini

Se consultaron los límites de frecuencia por modelo en Google AI Studio. El modelo previsto, `gemini-3.5-flash-lite`, figura con las siguientes cuotas gratuitas:

| Indicador | Límite |
|---|---:|
| Solicitudes por minuto (RPM) | 15 |
| Tokens por minuto (TPM) | 250.000 |
| Solicitudes por día (RPD) | 20 |

El límite diario constituye un condicionante para la planificación de las pruebas. Si se realiza una solicitud por consulta, procesar las doce consultas originales consume el 60 % de la cuota diaria y deja ocho solicitudes disponibles. Comparar los resultados antes y después de una mejora mediante dos ejecuciones completas requeriría al menos 24 solicitudes, superando el límite diario.

Se deberá distribuir la ejecución de las pruebas entre distintos períodos de cuota para mantener el uso gratuito. La cuota asignada y la conexión exitosa de la credencial son verificaciones preliminares; todavía no se ha comprobado una solicitud efectiva al modelo específico. Si el modelo no estuviera disponible, se consultará al mentor antes de sustituirlo.

##### 5. Verificación de la versión de n8n

```bash
docker compose exec n8n n8n --version
```

Resultado:

```text
2.46.5
```

La versión ejecutada coincide con la exigida por la consigna.

##### 6. Verificación de la documentación institucional y del montaje de solo lectura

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

##### Balance de la etapa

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

#### Decisiones y motivos

Se instaló Python 3.11 mediante Homebrew sin sustituir el intérprete original de Apple. Se mantuvo el Compose original y se utilizó el gestor de credenciales de n8n para evitar incluir la clave en los archivos del proyecto. Las cuotas observadas condicionan la distribución temporal de las pruebas.

#### Dificultades y cómo se investigaron

La primera tentativa de instalación de Python no se completó; se revisó y autorizó la solicitud de confirmación de Homebrew. Se inspeccionó el montaje efectivo del contenedor porque `ls` no demuestra por sí solo el carácter de solo lectura. Se consultaron los límites de Gemini en Google AI Studio.

#### Uso de IA o ayuda externa y cómo se verificó

Se utilizó ChatGPT para interpretar los comandos, analizar el problema de instalación de Python y comprender las verificaciones del entorno. Se contrastaron las indicaciones con la guía y los resultados de la terminal. Se distinguió entre comprobar la presencia del archivo y verificar los permisos del montaje, así como entre validar la credencial de Gemini y comprobar una solicitud efectiva al modelo.

#### Material generado que se corrigió o descartó y motivo

Se corrigió la interpretación de la verificación del montaje: la presencia y los permisos del archivo no bastaban para demostrar que el montaje era de solo lectura. No se registran otros materiales descartados en esta sesión.

#### Próximos pasos y responsables

Se completaron las verificaciones de la guía de inicio. Queda pendiente realizar una solicitud efectiva al modelo durante el desarrollo y planificar las pruebas teniendo en cuenta las cuotas observadas.

Pablo: continuar las verificaciones del entorno cuando corresponda. Equipo: distribuir las pruebas conforme a las cuotas observadas.

---

### 06/12/2026 – Coordinación y planificación de la segunda semana (E2 y E3)

#### Fecha y participantes

6 de diciembre de 2026. Pablo Acosta, Matías Cardozo y Noelia Rodríguez. Coordinación a través de Discord.

#### Propósito de la sesión

Organizar la segunda semana de trabajo y establecer los hitos de desarrollo, integración, pruebas y entrega.

#### Cambios realizados y evidencia asociada

- Coordinación del equipo a través de Discord para organizar la segunda semana de trabajo, establecer objetivos y definir los plazos de integración, pruebas y entrega.
- Matías entrega una primera implementación de `processor.py`, con una estructura modular y abundantes comentarios que documentan las funciones y operaciones realizadas.
- Pablo comienza un proceso de lectura y análisis del código con asistencia de ChatGPT, orientado a comprender su funcionamiento, identificar las decisiones técnicas adoptadas y elaborar un borrador para incorporar al documento de diseño.
- Noelia avanza en el desarrollo del workflow de n8n, correspondiente a la E3.

#### Decisiones y motivos

Se propuso finalizar anticipadamente el proyecto para reservar una jornada de preparación colectiva de la presentación oral.

##### Calendario de trabajo para la segunda semana

Se elaboró y compartió a través de Discord la siguiente propuesta de cronograma:

**Propuesta de cronograma – Centro Horizonte**

La meta es terminar y entregar el proyecto el domingo 13/12 y dedicar el lunes 14 a preparar y practicar colectivamente la presentación oral.

**Calendario e hitos**

- **Domingo 6 y lunes 7:** comenzar el workflow de n8n y avanzar en `processor.py`.
- **Martes 8:** finalizar el procesador Python y el workflow (E2 y E3).
- **Miércoles 9 y jueves 10:** integración, pruebas y correcciones (E4 y E5).
- **Viernes 11:** consolidar la entrega (E6).
- **Sábado 12:** margen para resolver dificultades pendientes.
- **Domingo 13:** revisión final y entrega anticipada.
- **Lunes 14:** reunión del equipo, preparación y ensayo de la presentación oral.
- **Martes 15:** fecha oficial de entrega.

Es importante mantener actualizada la bitácora durante todo el proceso y que los tres comprendamos el funcionamiento integral del proyecto.

#### Dificultades y cómo se investigaron

No se registran dificultades técnicas específicas de esta sesión.

#### Uso de IA o ayuda externa y cómo se verificó

Se utilizó ChatGPT como herramienta de asistencia para la planificación del trabajo colectivo y el estudio del código Python. Se inició un análisis detallado de las funciones, las estructuras de datos, los métodos utilizados y las decisiones de implementación, con el objetivo de fortalecer la comprensión del programa y preparar su documentación técnica.

El análisis se apoyó en la lectura de `processor.py`; las pruebas experimentales quedan pendientes.

#### Material generado que se corrigió o descartó y motivo

No se registran materiales corregidos o descartados en esta sesión.

#### Próximos pasos y responsables

Matías: continuar la E2. Noelia: continuar la E3. Pablo: avanzar en la lectura del procesador y el borrador de diseño. Equipo: seguir el cronograma propuesto.

---

### 07/12/2026 – E2 y E3 — Análisis del procesador y consolidación de la documentación

#### Fecha y participantes

7 de diciembre de 2026. Pablo Acosta (análisis y documentación); Noelia Rodríguez (avance del workflow). Se estudió el código desarrollado por Matías Cardozo.

#### Propósito de la sesión

Comprender el funcionamiento integral de `processor.py` y fundamentar las decisiones técnicas en el documento de diseño, mientras avanza el workflow.

#### Cambios realizados y evidencia asociada

- Se continúa el análisis de `processor.py`, recorriendo la totalidad del código y estudiando las responsabilidades de cada función.
- Pablo consolida, con asistencia de ChatGPT, el borrador de documentación técnica sobre el diseño y la implementación del procesador desarrollado por Matías.
- Noelia continúa avanzando en la construcción del workflow de n8n.

##### Documentación del procesador Python

El análisis del código permitió identificar y fundamentar las principales características de la implementación:

- Modularidad y separación de responsabilidades.
- Utilización de la biblioteca estándar de Python.
- Gestión de rutas mediante la clase `Path`.
- Configuración externa y portabilidad.
- Serialización y deserialización de datos JSON.
- Validación estructural del contrato de comunicación entre Python y n8n.
- Gestión de estados y persistencia de resultados.
- Escritura atómica mediante archivos temporales.
- Programación defensiva, manejo y propagación de excepciones.
- Control del flujo de ejecución y prevención del reprocesamiento innecesario de consultas finalizadas.

Se elaboró una sección en formato Markdown para incorporar a `docs/diseno.md`. Cada decisión técnica se fundamentó mediante fragmentos del código fuente, referencias a sus líneas y explicaciones de su funcionamiento, ventajas y limitaciones.

Durante la madrugada del martes 8/12, la incorporación del documento se realizó mediante comandos de terminal, utilizando `cat` y el operador de redirección `>>`. Se verificó mediante Git la incorporación de 607 líneas, sin eliminar contenido preexistente.

#### Decisiones y motivos

Se decidió documentar cada función y decisión técnica mediante fragmentos del código fuente, referencias a líneas y explicaciones de su funcionamiento, ventajas y limitaciones. Se distinguió el análisis estático de las pruebas experimentales.

#### Dificultades y cómo se investigaron

Se estudiaron los conceptos de programación necesarios para comprender el código mediante preguntas, ejemplos y lectura detallada. No se registran fallos de ejecución comprobados en esta sesión.

#### Uso de IA o ayuda externa y cómo se verificó

ChatGPT se utilizó como herramienta de apoyo para la lectura comprensiva del código, la explicación de conceptos de programación y la elaboración de documentación técnica.

El trabajo no se limitó a generar una descripción automatizada del programa, sino que consistió en un proceso iterativo de estudio, formulación de preguntas, análisis de ejemplos y discusión de las decisiones técnicas presentes en la implementación.

Este proceso permitió ampliar la comprensión del código desarrollado por otro integrante del equipo, favoreciendo la apropiación colectiva del proyecto y la preparación de su defensa oral.

La comprobación documental se realizó contrastando las explicaciones con el código fuente; la incorporación se verificó mediante `git diff --stat -- docs/diseno.md`.

#### Material generado que se corrigió o descartó y motivo

Se amplió el borrador descriptivo inicial para respaldar cada aspecto, función y decisión con ejemplos de código. No se registran otros materiales descartados.

#### Próximos pasos y responsables

- Completar el desarrollo del workflow de n8n.
- Realizar pruebas aisladas del procesador Python.
- Verificar experimentalmente los comportamientos identificados durante el análisis del código.
- Avanzar hacia la integración de Python, n8n y Gemini, conforme al cronograma establecido.

Las conclusiones técnicas documentadas hasta el momento se fundamentan en el análisis estático del código. Su comprobación experimental queda pendiente para las etapas de integración y pruebas.

Noelia: completar el workflow. Pablo y Matías: avanzar en las pruebas del procesador. Equipo: integración y pruebas conforme al cronograma.

---

### 08/12/2026 – E2 y E3 — Encuentro presencial: pruebas del procesador y coordinación

#### Fecha y participantes

8 de diciembre de 2026. Matías Cardozo, Noelia Rodríguez y Pablo Acosta. Encuentro presencial en clase.

#### Propósito de la sesión

Probar el procesador Python, avanzar en el workflow y ajustar el calendario de trabajo.

#### Cambios realizados y evidencia asociada

- Se ejecutó `processor.py` y se constató que procesa las doce consultas originales de `inbox/`, devolviendo el estado `error` debido a que todavía no estaba conectado al workflow.
- Se generó `data.json` con los resultados de las doce consultas en estado `error`.
- Se avanzó en las correcciones del workflow de n8n.

#### Decisiones y motivos

Se ajustó el calendario de trabajo. Se estimó que sería posible adelantar la entrega al sábado 12 de diciembre y dedicar el domingo 13 y el lunes 14 al repaso de conceptos y a la preparación de la defensa oral.

#### Dificultades y cómo se investigaron

La prueba del procesador permitió identificar el fallo de comunicación con el workflow, todavía pendiente de integración.

#### Uso de IA o ayuda externa y cómo se verificó

No se dispone de un registro específico para esta sesión.

#### Material generado que se corrigió o descartó y motivo

Se avanzó en las correcciones del workflow, sin un detalle específico de los cambios en este registro.

#### Próximos pasos y responsables

Equipo: completar el workflow, realizar la integración y verificar el funcionamiento del sistema.

---

### 08/12/2026 – Etapa 3 — Desarrollo del workflow de n8n (E3) — implementación y verificación

#### Fecha y participantes

8 de diciembre de 2026. Noelia Rodríguez (desarrollo, configuración y pruebas del workflow).

#### Propósito de la sesión

Implementar y verificar un flujo de atención de consultas institucionales en n8n, utilizando la base de conocimiento del Centro Horizonte y un modelo Gemini.

#### Cambios realizados y evidencia asociada

- Se construyó el workflow `My workflow` con un Webhook en la ruta `consultas`, lectura de `knowledge_base.md`, extracción del contenido, procesamiento mediante `Basic LLM Chain` y `Google Gemini Chat Model`, validación mediante JavaScript y respuesta al Webhook.
- Se configuró Gemini 3.5 Flash Lite. Durante las pruebas iniciales, el tiempo máximo de ejecución del workflow estaba configurado en un segundo.
- Se publicó el workflow y se comprobó el endpoint de producción `http://localhost:5678/webhook/consultas`.
- **Prueba `prueba_017`:** consulta sobre los requisitos para inscribirse en Programación Inicial. Resultado: `resolved`, categoría `inscripciones`. La respuesta informó los requisitos documentados: edad mínima de 16 años, correo electrónico y formulario electrónico; no se requiere experiencia laboral previa.
- **Prueba `prueba_019`:** consulta sobre el costo de inscripción en cuotas. Resultado: `needs_review`, categoría `inscripciones`, debido a que no se encontró información publicada que permitiera responder.
- **Prueba `produccion_001`:** consulta sobre la fecha de inicio de Programación Inicial, enviada al endpoint de producción. Resultado: `resolved`, categoría `calendario`. La respuesta indicó que el próximo grupo comienza el 9 de marzo de 2027.

#### Decisiones y motivos

Se estableció el uso exclusivo de `knowledge_base.md` como fuente de información. Las consultas solo se consideran resueltas cuando están respaldadas por información explícita. La falta de información publicada se deriva a revisión humana y no se interpreta como confirmación negativa. En consultas con varios puntos, si alguno requiere revisión, se deriva la consulta completa.

#### Dificultades y cómo se investigaron

Durante las pruebas realizadas en clase se detectaron ejecuciones abortadas (`AbortError`), debido a que el tiempo máximo de ejecución del workflow estaba configurado en un segundo. Posteriormente, se aumentó este límite a un minuto, tras lo cual el workflow volvió a ejecutarse correctamente y las pruebas pudieron continuar con normalidad.

#### Uso de IA o ayuda externa y cómo se verificó

Se utilizó ChatGPT como apoyo para revisar el prompt, estructurar los criterios de clasificación y documentar el flujo. Las respuestas se verificaron mediante solicitudes HTTP de prueba y comparación con la información disponible en la base de conocimiento.

#### Material generado que se corrigió o descartó y motivo

Se generó el archivo `workflow.json` mediante la exportación del workflow de n8n para su revisión e incorporación al repositorio.

#### Próximos pasos y responsables

- Revisar el workflow y la documentación mediante Pull Request.
- Integrar el workflow con el procesador Python y verificar el contrato de comunicación.
- Completar pruebas de integración y documentar los resultados.

Noelia: desarrollo y pruebas del workflow. Pablo: revisión del diseño y documentación. Equipo: integración y validación conjunta.

---

### 09/12/2026 – Etapa 3 — Desarrollo del workflow de n8n (E3) — pruebas del workflow desarrollado por Noelia

#### Fecha y participantes

9 de diciembre de 2026. Pablo Acosta.

#### Propósito de la sesión

Verificar el funcionamiento del workflow desarrollado por Noelia antes de integrarlo con el procesador Python.

#### Cambios realizados y evidencia asociada

- Se realizaron solicitudes HTTP mediante `curl` al endpoint de prueba `http://localhost:5678/webhook-test/consultas`.
- Se utilizó la consulta `prueba_001`: «¿Cómo puedo contactar al área administrativa?».
- **Prueba 1:** respuesta HTTP 200 con los datos recibidos por el Webhook, sin la respuesta institucional esperada.
- **Prueba 2:** respuesta HTTP 200 con un JSON parcial, utilizando la misma consulta.
- **Prueba 3:** se obtuvo una respuesta JSON válida, comprobada mediante `python3.11 -m json.tool`, con categoría `institucion`, estado `resolved`, `reason: null` y `sources: ["institucion"]`. La respuesta indicó que la atención administrativa se realiza exclusivamente por correo electrónico a `consultas@centrohorizonte.example`.

#### Decisiones y motivos

Se realizaron pruebas aisladas del workflow antes de conectarlo al procesador, para distinguir los problemas del flujo de los posibles fallos de integración.

#### Dificultades y cómo se investigaron

Se obtuvo inicialmente un error HTTP 404 porque el Webhook de prueba no estaba registrado. Las dos primeras pruebas no devolvieron la respuesta esperada porque se estaba ejecutando únicamente el nodo Webhook, no el workflow completo. Se corrigió la forma de ejecución y en la tercera prueba se obtuvo un JSON válido.

#### Uso de IA o ayuda externa y cómo se verificó

Se utilizó ChatGPT para interpretar las respuestas HTTP, analizar el comportamiento del workflow y formular hipótesis sobre la respuesta de Gemini. La verificación se realizó mediante las solicitudes HTTP y la comprobación del JSON obtenido.

#### Material generado que se corrigió o descartó y motivo

La respuesta parcial de la segunda prueba no se consideró suficiente para verificar el contrato de comunicación.

#### Próximos pasos y responsables

Pablo: conectar `processor.py` al endpoint de producción y realizar las pruebas de integración.

---

### 10/12/2026 – Etapa 4 — Integración y persistencia (E4)

#### Fecha y participantes

10 de diciembre de 2026. Pablo Acosta.

#### Propósito de la sesión

Integrar el procesador Python con el workflow de n8n y verificar el procesamiento de las consultas y la persistencia de los resultados.

#### Cambios realizados y evidencia asociada

- Se integró `processor.py` con el workflow de n8n utilizando la URL de producción `http://localhost:5678/webhook/consultas`.
- Se comprobó que el procesador reprocesaba las consultas en estado `error` utilizando el archivo `data.json` generado en las pruebas del martes 8.
- Se verificó que las respuestas respetaban el contrato JSON y que, al ejecutar nuevamente el procesador, se omitían las consultas ya finalizadas.
- Se agregó una nueva consulta a `inbox/` y se comprobó que se procesaba e incorporaba a `data.json` sin enviar nuevamente las demás consultas.
- Se documentaron las pruebas de integración y persistencia en `docs/pruebas.md`.
- Se fusionaron los cambios de Noelia: incorporación del workflow al repositorio, documentación de respaldo en `docs/diseno.md` y entrada en la bitácora.
- Matías entregó las pruebas correspondientes a la Etapa 5 — Pruebas y mejoras (E5).

#### Decisiones y motivos

Se verificó que la persistencia permite recuperar los estados de las consultas y evitar solicitudes innecesarias a n8n y Gemini.

#### Dificultades y cómo se investigaron

Se identificó la `consulta_011` como caso de contraste para revisar el criterio de derivación en E5, no como fallo confirmado.

#### Uso de IA o ayuda externa y cómo se verificó

Se utilizó ChatGPT como apoyo para interpretar los resultados, estudiar el cliente HTTP y elaborar la documentación de las pruebas. Las comprobaciones se realizaron mediante las ejecuciones del procesador, los resultados persistidos y el registro de ejecuciones de n8n.

#### Material generado que se corrigió o descartó y motivo

Se registró la respuesta de `consulta_011` como caso de contraste pendiente de evaluación en E5. No se modificó en esta sesión.

#### Próximos pasos y responsables

Equipo: avanzar a la Etapa 5 — Pruebas y mejoras (E5).

---

### 11/12/2026 – Etapa 5 — Pruebas y mejoras (E5) — diseño de pruebas y evaluación del prompt

#### Fecha y participantes

11 de diciembre de 2026. Pablo Acosta, incorporando los casos de prueba propuestos por Matías Cardozo.

#### Propósito de la sesión

Diseñar las pruebas de la E5, consolidar la línea de base y evaluar una modificación del prompt a partir de los problemas detectados durante la integración.

#### Cambios realizados y evidencia asociada

- Reconstrucción documental de las trece consultas procesadas durante la E4 y contraste con la base de conocimiento.
- Incorporación de tres consultas propias propuestas por Matías, definiendo previamente los resultados esperados.
- Consolidación de una línea de base de dieciséis consultas: once `resolved` y cinco `needs_review`.
- Incorporación de una instrucción de coherencia lógica y semántica al prompt y nueva ejecución del paquete completo.
- Registro de resultados, archivos JSON, salidas de terminal y capturas de n8n.

#### Decisiones y motivos

Se decidió modificar exclusivamente el prompt para evaluar su efecto sobre la contradicción semántica identificada en la consulta 004. Se mantuvieron constantes los demás componentes del sistema y se utilizaron archivos de estado independientes.

#### Dificultades y cómo se investigaron

La modificación no corrigió la respuesta de la consulta 004. Durante el procesamiento de la consulta 016 se superó el límite de solicitudes por minuto de Gemini, provocando un error HTTP 429 que n8n trasladó a Python como HTTP 500.

#### Uso de IA o ayuda externa y cómo se verificó

Se utilizó ChatGPT para diseñar las pruebas, analizar el prompt y comparar los resultados. Las observaciones se contrastaron con la documentación institucional, los archivos de estado y las ejecuciones de n8n.

#### Material generado que se corrigió o descartó y motivo

Se revisaron las observaciones iniciales sobre las consultas 007, 009 y 011, reconsiderando la pertinencia de las fuentes y la aplicación de la política de derivación.

#### Próximos pasos y responsables

Pablo: comprobar la recuperación de la consulta 016, completar las pruebas técnicas obligatorias y consolidar el registro de resultados.

---

### 12/12/2026 – Etapa 5 — Pruebas y mejoras (E5) — robustez y cierre de la evaluación

#### Fecha y participantes

12 de diciembre de 2026. 

#### Propósito de la sesión

Completar las comprobaciones técnicas de la E5, evaluar los mecanismos de recuperación del sistema y consolidar las conclusiones experimentales.

#### Cambios realizados y evidencia asociada

- Recuperación exitosa de la consulta 016 tras el fallo del proveedor de IA.
- Comprobación del comportamiento ante una consulta vacía y un archivo de estado corrupto.
- Comprobación del fallo de conexión con n8n y recuperación tras reiniciar el contenedor.
- Modificación temporal del workflow para generar una respuesta que incumpliera el contrato JSON, sin intervención de Gemini.
- Restauración funcional del workflow y recuperación de la consulta afectada.
- Consolidación del informe de la E5 para incorporar a `docs/pruebas.md`, incluyendo comandos, resultados, comparaciones y capturas.

#### Decisiones y motivos

Se decidió descartar la modificación experimental del prompt porque no demostró mejorar la coherencia semántica de la consulta 004. Se conservaron las versiones experimentales y los resultados fallidos como evidencia.

Las pruebas técnicas se realizaron sobre copias de los archivos de estado, preservando los resultados anteriores.

#### Dificultades y cómo se investigaron

Se provocaron deliberadamente distintos fallos para evaluar los mecanismos de validación, persistencia y recuperación. Las comprobaciones se realizaron mediante salidas de terminal, comparaciones con `diff` y registros de ejecución de n8n.

#### Uso de IA o ayuda externa y cómo se verificó

Se utilizó ChatGPT como asistencia para diseñar las condiciones de prueba, interpretar las excepciones y sistematizar los resultados. Las conclusiones se respaldaron con evidencia experimental.

#### Material generado que se corrigió o descartó y motivo

Se descartó la instrucción adicional incorporada al prompt por no demostrar la mejora esperada. Se conservaron las evidencias de la modificación y su evaluación.

#### Próximos pasos y responsables

Equipo: avanzar a la Etapa 6 — Consolidación de la entrega y preparación de la defensa (E6): consolidar la documentación definitiva, revisar los requisitos de entrega y preparar la presentación y demostración del sistema.
---

### 13/12/2026 – E6: Consolidación de la documentación y preparación de la defensa

#### Fecha y participantes

13 de diciembre de 2026. Pablo Acosta, Matías Cardozo y Noelia Rodríguez. Reunión mediante llamada grupal de WhatsApp.

#### Propósito de la sesión

Consolidar la documentación final, evaluar colectivamente el proceso de desarrollo y establecer los criterios para la presentación oral y las actividades pendientes antes de la entrega.

#### Cambios realizados y evidencia asociada

- Consolidación de la documentación final del proyecto.
- Lectura, discusión y redacción colectiva del documento `uso_responsable_ia.md`.
- Evaluación general del proceso de desarrollo para estructurar la presentación.
- Evaluación de la propuesta experimental de Matías para detectar preguntas repetidas y reutilizar resultados anteriores sin realizar nuevas solicitudes a n8n.

#### Decisiones y motivos

Se propone estructurar la presentación a partir de la experiencia de cada integrante durante el desarrollo del proyecto. Se acuerda adoptar este criterio y establecer la siguiente distribución de las intervenciones:

- **Matías:** apertura de la presentación, repaso de los acuerdos iniciales y de las diferentes etapas del proceso de desarrollo.
- **Noelia:** exposición de los aspectos vinculados al desarrollo del workflow de n8n.
- **Pablo:** exposición de los aspectos vinculados a la documentación, la integración y las pruebas del sistema.

#### Dificultades

El tiempo disponible antes de la entrega constituyó una limitación para completar la evaluación de la propuesta experimental y garantizar la comprensión de las modificaciones por parte de todos los integrantes.

#### Uso de IA o ayuda externa y cómo se verificó

Se realizó una evaluación colectiva del uso de herramientas de inteligencia artificial durante el desarrollo del proyecto.

Las reflexiones sobre el tratamiento de los datos, las herramientas y procesos utilizados, la seguridad, la privacidad y las limitaciones de la solución se incorporaron al documento [uso_responsable_ia.md](uso_responsable_ia.md).

#### Material generado que se corrigió o descartó y motivo

Se acordó no incorporar definitivamente la modificación experimental para detectar preguntas repetidas y reutilizar resultados anteriores.

Aunque la propuesta cuenta con pruebas aisladas satisfactorias, el tiempo disponible no permitió completar su evaluación integral ni garantizar la comprensión colectiva del código agregado.

Se decidió conservar la documentación de la propuesta y las pruebas realizadas como parte del proceso de desarrollo y como perspectiva de mejora.

#### Próximos pasos y responsables

Todo el equipo:

- Continuar trabajando en la presentación de acuerdo con los criterios definidos.
- Completar la consolidación de la documentación.
- Realizar una prueba de reproducción del sistema desde una copia limpia del repositorio.
- Realizar la entrega el lunes 14 de diciembre de 2026, a las 12:00 horas.
