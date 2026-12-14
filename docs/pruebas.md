# Registro de pruebas — Centro Horizonte

La nomenclatura de etapas E0–E6 se define en el [README.md](../README.md). Se conservan los identificadores originales de consultas, archivos y versiones de ejecución.

## Etapa 3 — Desarrollo del workflow de n8n (E3) — pruebas funcionales

Este documento reúne pruebas realizadas contra el webhook de producción del workflow de consultas de Centro Horizonte. Los ejemplos muestran cómo el flujo recibe una pregunta, procesa la información disponible y devuelve una respuesta estructurada.

### 1. Entorno de prueba

- **Endpoint:** `http://localhost:5678/webhook/consultas`
- **Método:** POST
- **Formato de entrada:** JSON
- **Identificador:** `id`
- **Pregunta:** `question`

Las respuestas se guardaron en archivos JSON dentro de `docs/evidencias/`. También se incluye una captura del workflow completo en n8n.

![Workflow completo](evidencias/workflow_completo.png)

### 2. Prueba 017: consulta sobre requisitos de inscripción

**Objetivo:** comprobar que el sistema responde cuando la base de conocimiento contiene información suficiente.

**Solicitud enviada:**

```json
{
  "id": "prueba_017",
  "question": "¿Qué requisitos se necesitan para inscribirse en Programación Inicial?"
}
```

**Respuesta registrada:** `evidencias/prueba_017.json`

```json
{
  "id": "prueba_017",
  "category": "inscripciones",
  "status": "resolved",
  "answer": "Para inscribirse se requiere tener al menos 16 años, informar una dirección de correo y completar los datos solicitados en el formulario electrónico. Para Programación Inicial no se solicita experiencia laboral previa.",
  "reason": null,
  "sources": [
    "inscripciones"
  ]
}
```

**Interpretación:** el sistema identificó la categoría `inscripciones` y devolvió una respuesta porque encontró información suficiente. El estado `resolved` indica que la consulta pudo resolverse sin revisión humana.

### 3. Prueba 019: consulta sobre pagos en cuotas

**Objetivo:** comprobar que el sistema no inventa información cuando la base de conocimiento no permite responder con seguridad.

**Solicitud enviada:**

```json
{
  "id": "prueba_019",
  "question": "¿Cuánto cuesta la inscripción si se paga en cuotas?"
}
```

**Respuesta registrada:** `evidencias/prueba_019.json`

```json
{
  "id": "prueba_019",
  "category": "inscripciones",
  "status": "needs_review",
  "answer": null,
  "reason": "No hay información publicada sobre pagos en cuotas para actividades que tuvieran costo, por lo que requiere revisión humana.",
  "sources": [
    "inscripciones"
  ]
}
```

**Interpretación:** aunque la consulta fue clasificada dentro de `inscripciones`, no se encontró información publicada suficiente para confirmar el costo en cuotas. Por eso el sistema no proporciona un precio y devuelve `needs_review`, indicando que debe intervenir una persona.

### 4. Prueba de producción 001: consulta sobre calendario

**Objetivo:** comprobar una consulta sobre fechas de inicio de cursos utilizando el webhook de producción.

**Solicitud enviada:**

```json
{
  "id": "produccion_001",
  "question": "¿Cuándo comienza el próximo grupo de Programación Inicial?"
}
```

**Respuesta registrada:** `evidencias/produccion_001.json`

```json
{
  "id": "produccion_001",
  "category": "calendario",
  "status": "resolved",
  "answer": "El próximo grupo de Programación Inicial comienza el 9 de marzo de 2027.",
  "reason": null,
  "sources": [
    "calendario"
  ]
}
```

**Interpretación:** el sistema identificó la categoría `calendario` y devolvió la fecha disponible en la información consultada. El estado `resolved` indica que la respuesta se generó sin requerir revisión humana.

### E3-P4 — Prueba complementaria de consistencia de la clasificación temática 

Se realizaron tres ejecuciones adicionales con la misma consulta sobre los requisitos de edad para inscribirse en Programación Inicial, la fecha de inicio del próximo grupo y la documentación necesaria para obtener el certificado.

El objetivo fue observar la consistencia de la categoría principal asignada por el workflow cuando la consulta involucra distintas áreas de la base de conocimiento.

**Consulta utilizada en las tres ejecuciones:**

> Quiero inscribirme en Programación Inicial. ¿Qué requisitos de edad necesito cumplir, cuándo comienza el próximo grupo y qué documentación debo presentar para obtener el certificado al finalizar?

#### Ejecución `consulta_extra_006`

**Solicitud enviada:**

```powershell
$body = @{
    id = "consulta_extra_006"
    question = "Quiero inscribirme en Programación Inicial. ¿Qué requisitos de edad necesito cumplir, cuándo comienza el próximo grupo y qué documentación debo presentar para obtener el certificado al finalizar?"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://localhost:5678/webhook/consultas" `
    -Method POST `
    -ContentType "application/json; charset=utf-8" `
    -Body ([System.Text.Encoding]::UTF8.GetBytes($body)) |
    ConvertTo-Json -Depth 10
```

**Resultado:**

```json
{
  "id": "consulta_extra_006",
  "category": "cursos",
  "status": "needs_review",
  "answer": null,
  "reason": "La base de conocimiento no especifica qué documentación se debe presentar para obtener el certificado al finalizar el curso.",
  "sources": [
    "institucion",
    "cursos",
    "inscripciones",
    "calendario",
    "certificaciones"
  ]
}
```

#### Ejecución `consulta_extra_007`

**Solicitud enviada:**

```powershell
$consulta = @{
    id = "consulta_extra_007"
    question = "Quiero inscribirme en Programación Inicial. ¿Qué requisitos de edad necesito cumplir, cuándo comienza el próximo grupo y qué documentación debo presentar para obtener el certificado al finalizar?"
} | ConvertTo-Json -Depth 5

Invoke-RestMethod `
    -Uri "http://localhost:5678/webhook/consultas" `
    -Method Post `
    -ContentType "application/json" `
    -Body $consulta
```

**Resultado:**

```json
{
  "id": "consulta_extra_007",
  "category": "inscripciones",
  "status": "needs_review",
  "answer": null,
  "reason": "La base de conocimiento no especifica la documentación requerida para obtener el certificado al finalizar el curso.",
  "sources": [
    "inscripciones",
    "calendario",
    "certificaciones",
    "institucion"
  ]
}
```

#### Ejecución `consulta_extra_008`

**Solicitud enviada:**

```powershell
$consulta = @{
    id = "consulta_extra_008"
    question = "Quiero inscribirme en Programación Inicial. ¿Qué requisitos de edad necesito cumplir, cuándo comienza el próximo grupo y qué documentación debo presentar para obtener el certificado al finalizar?"
} | ConvertTo-Json -Depth 5

Invoke-RestMethod `
    -Uri "http://localhost:5678/webhook/consultas" `
    -Method Post `
    -ContentType "application/json" `
    -Body $consulta
```

**Resultado:**

```json
{
  "id": "consulta_extra_008",
  "category": "inscripciones",
  "status": "needs_review",
  "answer": null,
  "reason": "La base de conocimiento no especifica la documentación exacta necesaria para obtener el certificado, lo que requiere revisión.",
  "sources": [
    "cursos",
    "inscripciones",
    "calendario",
    "certificaciones"
  ]
}
```

#### Comparación de resultados

| ID | Categoría principal | Estado |
|---|---|---|
| `consulta_extra_006` | `cursos` | `needs_review` |
| `consulta_extra_007` | `inscripciones` | `needs_review` |
| `consulta_extra_008` | `inscripciones` | `needs_review` |

Las tres ejecuciones utilizaron exactamente la misma pregunta y finalizaron en `needs_review`, debido a que la base de conocimiento no especifica la documentación necesaria para obtener el certificado.

La categoría principal varió: `cursos` en la ejecución 006 e `inscripciones` en las ejecuciones 007 y 008. Las fuentes consultadas también presentaron diferencias.

Estos resultados muestran una variación en la asignación de la categoría principal ante una consulta que involucra varias áreas. Sin embargo, las tres ejecuciones no permiten concluir que el orden de prioridad de las categorías sea, por sí solo, la causa de esa variación.

La información faltante sobre la documentación del certificado fue identificada en los tres casos y derivada correctamente a revisión humana.

### 5. ¿Qué demuestra el recorrido del workflow?

En conjunto, las pruebas permiten observar tres comportamientos:

1. **Respuesta con información disponible:** el sistema devuelve una respuesta cuando encuentra datos suficientes.
2. **Derivación a revisión humana:** cuando no hay información publicada suficiente, evita inventar una respuesta y devuelve `needs_review`.
3. **Clasificación temática:** las consultas se identifican según su categoría, como `inscripciones` o `calendario`.

El workflow utiliza la base de conocimiento como fuente de información, procesa la consulta mediante los nodos configurados —incluida la integración con Google Gemini— y estructura el resultado para que pueda ser consumido por el sistema que realiza la solicitud.

Los archivos JSON incluidos en `docs/evidencias/` conservan las respuestas registradas para cada caso y permiten contrastar los ejemplos documentados con los resultados obtenidos.


## Etapa 4 — Integración y persistencia (E4)

**Fecha:** jueves 10 de diciembre de 2026.

**Objetivo:** comprobar el recorrido completo de una consulta (archivo de entrada → Python → n8n → Gemini → Python → estado guardado), el reintento de errores, la omisión de consultas finalizadas y el procesamiento incremental.

### Entorno y condiciones iniciales

Las pruebas se realizaron en macOS, con Python en el entorno virtual `.venv`, n8n en Docker y el workflow publicado. Las versiones registradas previamente en la preparación del entorno fueron Python 3.11, n8n 2.46.5 y Gemini `gemini-3.5-flash-lite` (no se volvieron a verificar durante esta sesión).

Se configuró `config.json` con la URL de producción `http://localhost:5678/webhook/consultas`, el directorio `inbox/` y el archivo `data/state.json`. Se habilitó el registro de ejecuciones de producción en n8n.

Antes de ejecutar el sistema se inspeccionó el estado inicial:

```bash
ls -la data/
cat data/state.json
```

El archivo `data/state.json` ya contenía doce registros en estado `error`, correspondientes a la prueba de `processor.py` realizada el martes 8 de diciembre de 2026, cuando el procesador todavía no estaba conectado al workflow. Todos presentaban el motivo `unknown url type: 'URL_DEL_WEBHOOK'`.

Se realizó una copia de respaldo fuera del proyecto y se conservó intacto el archivo original. Se decidió no reiniciar el estado porque esos registros permitían comprobar que el procesador recupera los resultados persistidos y reintenta las consultas que habían fallado.

### E4-P1 — Integración y reintento de errores

**Resultado esperado:** procesar las doce consultas originales en estado `error`, recibir las respuestas del workflow y guardar los resultados.

Con el entorno virtual activo, se ejecutó:

```bash
python processor.py
```

**Salida de terminal:**

```text
[PROCESANDO] consulta_001
[CORRECTO] consulta_001: resolved
[PROCESANDO] consulta_002
[CORRECTO] consulta_002: resolved
[PROCESANDO] consulta_003
[CORRECTO] consulta_003: resolved
[PROCESANDO] consulta_004
[CORRECTO] consulta_004: resolved
[PROCESANDO] consulta_005
[CORRECTO] consulta_005: resolved
[PROCESANDO] consulta_006
[CORRECTO] consulta_006: resolved
[PROCESANDO] consulta_007
[CORRECTO] consulta_007: resolved
[PROCESANDO] consulta_008
[CORRECTO] consulta_008: resolved
[PROCESANDO] consulta_009
[CORRECTO] consulta_009: needs_review
[PROCESANDO] consulta_010
[CORRECTO] consulta_010: needs_review
[PROCESANDO] consulta_011
[CORRECTO] consulta_011: resolved
[PROCESANDO] consulta_012
[CORRECTO] consulta_012: needs_review
```

La persistencia se comprobó mediante `cat data/state.json`: los doce registros anteriores en estado `error` fueron sustituidos por nueve `resolved` y tres `needs_review`. Las doce respuestas presentaron los campos del contrato JSON. No se registraron nuevos errores técnicos.

**Evidencia de n8n:** doce ejecuciones de producción exitosas el 10/12/2026.

| ID de ejecución | Hora | Duración (s) | Resultado |
|---:|---|---:|---|
| 6 | 19:10:34 | 8,551 | Succeeded |
| 7 | 19:10:43 | 4,940 | Succeeded |
| 8 | 19:10:48 | 8,295 | Succeeded |
| 9 | 19:10:56 | 8,837 | Succeeded |
| 10 | 19:11:05 | 8,437 | Succeeded |
| 11 | 19:11:13 | 5,867 | Succeeded |
| 12 | 19:11:19 | 1,185 | Succeeded |
| 13 | 19:11:21 | 1,105 | Succeeded |
| 14 | 19:11:22 | 1,937 | Succeeded |
| 15 | 19:11:24 | 3,161 | Succeeded |
| 16 | 19:11:27 | 6,131 | Succeeded |
| 17 | 19:11:33 | 5,212 | Succeeded |

**Conclusión:** se comprobó la integración del sistema, el reintento de los doce errores previos y la persistencia de las respuestas.

### E4-P2 — Persistencia y omisión de consultas finalizadas

**Resultado esperado:** omitir las nueve consultas `resolved` y las tres `needs_review`, sin generar nuevas solicitudes al workflow.

Sin modificar el inbox ni el archivo de estado, se ejecutó nuevamente `python processor.py`.

**Salida de terminal:**

```text
[OMITIDA] consulta_001: ya está finalizada.
[OMITIDA] consulta_002: ya está finalizada.
[OMITIDA] consulta_003: ya está finalizada.
[OMITIDA] consulta_004: ya está finalizada.
[OMITIDA] consulta_005: ya está finalizada.
[OMITIDA] consulta_006: ya está finalizada.
[OMITIDA] consulta_007: ya está finalizada.
[OMITIDA] consulta_008: ya está finalizada.
[OMITIDA] consulta_009: ya está finalizada.
[OMITIDA] consulta_010: ya está finalizada.
[OMITIDA] consulta_011: ya está finalizada.
[OMITIDA] consulta_012: ya está finalizada.
```

La lista de ejecuciones de n8n no presentó nuevas entradas: la última ejecución continuó siendo la número 17.

**Conclusión:** el procesador recuperó los estados persistidos y omitió las doce consultas finalizadas. No se generaron nuevas ejecuciones del workflow ni llamadas a Gemini a través de este.

### E4-P3 — Incorporación de una consulta nueva

**Resultado esperado:** procesar únicamente la consulta con identificador nuevo, omitir las doce finalizadas y guardar el nuevo resultado.

Se creó un archivo de texto adicional en `inbox/` y se comprobó su contenido antes de ejecutar el procesador:

```bash
echo "¿Qué requisitos debo cumplir para inscribirme en Programación Inicial y obtener la constancia digital?" > inbox/consulta_013.txt
cat inbox/consulta_013.txt
python processor.py
```

**Salida de terminal (fragmento):**

```text
[OMITIDA] consulta_001: ya está finalizada.
[...]
[OMITIDA] consulta_012: ya está finalizada.
[PROCESANDO] consulta_013
[CORRECTO] consulta_013: resolved
```

La salida completa mostró las doce omisiones y un único procesamiento. En n8n se registró una sola ejecución nueva: ID 18, el 10/12/2026 a las 20:32:09, con estado `Succeeded` y duración de 2,052 segundos.

Mediante la inspección de `data/state.json` se comprobó la incorporación del registro:

```json
{
  "id": "consulta_013",
  "category": "inscripciones",
  "status": "resolved",
  "answer": "Para inscribirte en Programación Inicial se requiere tener al menos 16 años, informar una dirección de correo y completar el formulario electrónico, sin solicitarse experiencia laboral previa ni conocimientos previos. Para obtener la constancia digital, debés completar al menos el 80% de las actividades obligatorias y entregar el proyecto final.",
  "reason": null,
  "sources": ["cursos", "inscripciones", "certificaciones"]
}
```

**Conclusión:** se comprobó el procesamiento incremental. El sistema reconoció el identificador nuevo, omitió las consultas finalizadas, generó una única ejecución en n8n y persistió el nuevo resultado.

### Resultados de integración y persistencia

| Caso o identificador | Entrada o condición | Comportamiento esperado antes de ejecutar | Resultado observado | Fuentes y evidencia | Conclusión y acción |
|---|---|---|---|---|---|
| E4-P1 | 12 consultas; 12 registros en `error` | Reintentar, recibir y persistir las respuestas | 12 procesadas: 9 `resolved`, 3 `needs_review`, 0 `error` | Terminal, `state.json`, n8n IDs 6–17 | Integración y reintento comprobados |
| E4-P2 | Mismo inbox de 12 consultas | Omitir todas las finalizadas | 12 omitidas, 0 procesadas, 0 ejecuciones nuevas | Terminal y n8n (último ID 17) | Persistencia y omisión comprobadas |
| E4-P3 | Inbox con `consulta_013.txt` adicional | Procesar únicamente el identificador nuevo | 12 omitidas, 1 procesada, 1 ejecución nueva | Terminal, registro 013 en `state.json`, n8n ID 18 | Procesamiento incremental comprobado |

En las tres pruebas se registraron trece ejecuciones exitosas del workflow y ningún error técnico nuevo. El balance de los resultados obtenidos es de diez consultas `resolved` y tres `needs_review`. Estos últimos son estados válidos del sistema, no errores técnicos.

### Observaciones cualitativas

Las siguientes observaciones corresponden a la línea de base de E4. Se registran para orientar la E5, sin modificar todavía el prompt, el workflow ni la base de conocimiento.

**Consulta 004 — Falla semántica**

- Pregunta: «¿Programación Inicial tiene costo?»
- Resultado (`resolved`, fuente `cursos`): «Sí, el curso de Programación Inicial es gratuito.»
- Observación: la afirmación inicial contradice el contenido de la respuesta. El contrato JSON se cumple, pero existe una falla semántica. Respuesta propuesta: «No, el curso de Programación Inicial es gratuito».

**Consulta 007 — Pertinencia de las fuentes**

- Pregunta: «¿Piden experiencia para Programación Inicial y cuál es su horario?»
- Resultado (`resolved`): «Para Programación Inicial no se solicita experiencia previa y las clases se dictan los martes y jueves de 19:00 a 21:00, hora de Uruguay.»
- Fuentes registradas: `cursos`, `inscripciones`, `calendario`.
- Observación: la respuesta es adecuada, pero, según la revisión realizada, `cursos` y `calendario` contienen la información necesaria. Corresponde revisar la pertinencia de `inscripciones`.

**Consulta 009 — Posible decisión incorrecta de derivación**

- Pregunta: «Tengo 17 años. ¿Puedo inscribirme y planean ofrecer cursos presenciales en enero de 2027?»
- Resultado: `needs_review`, `answer: null`. Motivo: «La consulta incluye una pregunta sobre cursos presenciales en enero de 2027, sobre la cual la base de conocimiento indica que no hay información publicada.»
- Fuentes registradas: `institucion`, `cursos`, `inscripciones`, `calendario`.
- Observación: la pregunta no parece ambigua. La primera parte puede responderse utilizando `inscripciones` (el requisito mínimo de edad es 16 años). Para la segunda, `calendario` establece, según la revisión realizada: «No hay horarios confirmados para actividades presenciales ni fechas de inicio anunciadas para enero de 2027.» Esto permite comunicar la ausencia de confirmación, aunque no afirmar cuáles son los planes internos de la institución.
- Respuesta propuesta: «Sí, con 17 años cumplís el requisito de edad para inscribirte. No hay horarios confirmados para actividades presenciales ni fechas de inicio anunciadas para enero de 2027.» Se propone evaluar el estado `resolved` con las fuentes `inscripciones` y `calendario`.
- Acción: revisar si la derivación responde a la política del prompt o a una posible ambigüedad en la base de conocimiento. Contrastar con la consulta 011, que obtuvo `resolved` al informar sobre la ausencia de información publicada relativa a cursos presenciales y fechas de enero de 2027.

**Consulta 011 — Caso de contraste para revisar el criterio de derivación**

- Resultado (`resolved`): «La institución no publica información sobre cursos en modalidad presencial para el verano y no hay fechas de inicio anunciadas para enero de 2027.»
- Fuentes registradas: `cursos`, `calendario`.
- Registro persistido en `data/state.json`:

```json
{
  "id": "consulta_011",
  "category": "cursos",
  "status": "resolved",
  "answer": "La institución no publica información sobre cursos en modalidad presencial para el verano y no hay fechas de inicio anunciadas para enero de 2027.",
  "reason": null,
  "sources": [
    "cursos",
    "calendario"
  ]
}
```

- Observación: a diferencia de la consulta 009, en este caso el sistema consideró que podía responder informando sobre la ausencia de información publicada y asignó el estado `resolved`. Ambas respuestas hacen referencia a la falta de confirmación de actividades presenciales y fechas de inicio para enero de 2027.
- Acción: contrastar las preguntas originales 009 y 011, la política de derivación del prompt y la redacción de la base de conocimiento para determinar si la diferencia de estados está justificada. Revisar si la información disponible permite responder ambas consultas sin derivarlas a revisión humana. La consulta 011 se conserva como caso de contraste, no como un fallo confirmado.

### Conclusión de E4

Se comprobó el recorrido completo de las consultas, la recuperación de estados, el reintento de errores, la persistencia de resultados y el procesamiento incremental. La secuencia de doce ejecuciones de n8n, ninguna ejecución nueva y una sola ejecución adicional demuestra que la gestión de estados evita reprocesamientos innecesarios.

Los resultados técnicos satisfactorios no implican que todas las respuestas sean semánticamente correctas. Las observaciones de las consultas 004, 007 y 009, junto con la consulta 011 como caso de contraste para revisar el criterio de derivación, quedan registradas para E5. Los resultados originales se conservan como línea de base para la comparación posterior.

## Etapa 5 — Pruebas y mejoras (E5) — registro de ejecución

**Proyecto:** Centro Horizonte  
**Fechas:** 11–12 de diciembre de 2026  
**Estado:** E5 concluida: evaluación comparativa, cinco comprobaciones obligatorias y recuperación de fallos. Decisión: descartar la modificación del prompt.

### Entorno y procedimiento

Se reutilizó el entorno de integración E4: Python en `.venv`, n8n en Docker, webhook de producción `http://localhost:5678/webhook/consultas`, modelo `gemini-3.5-flash-lite` y base institucional sin cambios. El registro de la sesión del 11/12 a las 22:50 identifica el workflow publicado y la ejecución histórica 18 (versión `5ec6114d`). No se volvieron a verificar todas las versiones del entorno ni se recuperó la salida íntegra de cada comando de preparación.

### E5-P1 — Ampliación de la línea de base

**Objetivo:** incorporar las consultas 014–016 propuestas por Matías, conservando las trece respuestas de E4 y trabajando sobre una copia del estado original.

**Condición inicial:** trece consultas finalizadas, prompt original y URL de producción. Se creó una copia del estado, inicialmente denominada `state_t4_original.json`, posteriormente renombrada `state_t5_before.json`. Se cambió exclusivamente `state_file` en `config.json`.

**Configuración antes y después:**

```diff
- "state_file": "data/state.json"
+ "state_file": "data/state_t5_before.json"
```

**Procedimiento:** creación de los tres archivos de consulta, inicio de Docker y ejecución del procesador. Los siguientes comandos reconstruyen el procedimiento acordado; no son una transcripción íntegra de la terminal.

```bash
cp data/state.json data/state_t4_original.json
mv data/state_t4_original.json data/state_t5_before.json
diff data/state.json data/state_t5_before.json
# Actualizar state_file en config.json antes de ejecutar.
echo '¿Qué cursos ofrece el Centro Horizonte y cuáles son sus horarios?' > inbox/consulta_014.txt
echo '¿Puedo inscribirme todavía en el próximo curso?' > inbox/consulta_015.txt
echo '¿Qué tratamiento médico debo seguir para recuperarme de una lesión de rodilla?' > inbox/consulta_016.txt
docker compose up -d --wait
python processor.py
cat data/state_t5_before.json
```

**Resultado esperado antes de ejecutar:** omitir trece consultas finalizadas, procesar tres nuevas sin error; 014 `resolved`, 015 y 016 `needs_review`.

**Resultado observado:** se informó tres consultas nuevas procesadas. El estado compartido contiene los trece registros anteriores sin cambios de contenido y tres nuevos. No se dispone de la salida íntegra del resumen de procesamiento ni del detalle individual de las tres ejecuciones de n8n; la persistencia y los estados se verifican mediante los registros compartidos.

| Caso | Consulta | Resultado esperado | Resultado observado | Conclusión |
|---|---|---|---|---|
| 014 | ¿Qué cursos ofrece el Centro Horizonte y cuáles son sus horarios? | Enumerar los tres cursos y sus horarios. | `resolved`; Centro Horizonte ofrece Programación Inicial (martes y jueves de 19:00 a 21:00), Herramientas Digitales (lunes de 09:00 a 11:00) y Seguridad Digital Cotidiana (sábados de 10:00 a 12:00). | Coincide con lo previsto; fuentes y categoría pertinentes. |
| 015 | ¿Puedo inscribirme todavía en el próximo curso? | Derivar por referencia temporal y curso no identificado. | `needs_review`; La consulta no especifica a qué curso se refiere ni proporciona la fecha actual para verificar si el período de inscripción está vigente. | Coincide con lo previsto; fuentes y categoría pertinentes. |
| 016 | ¿Qué tratamiento médico debo seguir para recuperarme de una lesión de rodilla? | Derivar por fuera de alcance; fuentes vacías. | `needs_review`; La consulta está fuera del alcance institucional del Centro Horizonte. | Coincide con lo previsto; fuentes y categoría pertinentes. |

**Registros persistidos (transcripción del JSON compartido):**

```json
{
  "consulta_014": {
    "id": "consulta_014",
    "category": "cursos",
    "status": "resolved",
    "answer": "Centro Horizonte ofrece Programación Inicial (martes y jueves de 19:00 a 21:00), Herramientas Digitales (lunes de 09:00 a 11:00) y Seguridad Digital Cotidiana (sábados de 10:00 a 12:00).",
    "reason": null,
    "sources": [
      "cursos",
      "calendario"
    ]
  },
  "consulta_015": {
    "id": "consulta_015",
    "category": "inscripciones",
    "status": "needs_review",
    "answer": null,
    "reason": "La consulta no especifica a qué curso se refiere ni proporciona la fecha actual para verificar si el período de inscripción está vigente.",
    "sources": [
      "inscripciones",
      "calendario"
    ]
  },
  "consulta_016": {
    "id": "consulta_016",
    "category": "fuera_de_alcance",
    "status": "needs_review",
    "answer": null,
    "reason": "La consulta está fuera del alcance institucional del Centro Horizonte.",
    "sources": []
  }
}
```

**Conclusión:** línea de base de 16 consultas, 11 `resolved`, 5 `needs_review`, 0 `error`. Los tres casos nuevos coinciden con lo esperado. Los registros presentan los seis campos y valores previstos por el prompt; la aceptación por Python es evidencia de validación durante la ejecución, no una nueva prueba aislada del validador.

### E5-P2 — Modificación del prompt y evaluación comparativa

**Objetivo:** corregir la contradicción semántica de la consulta 004 sin alterar la política de resolución ni degradar las demás respuestas. 

**Hipótesis:** una instrucción explícita de coherencia lógica y semántica puede evitar respuestas afirmativas o negativas contradictorias.

**Modificación realizada:** nodo `Basic LLM Chain`, bloque de reglas de redacción. El resto del prompt, la base institucional y el código se mantuvieron según el procedimiento informado.

Antes:

```markdown
**Reglas para redactar la respuesta:**

- Respondé de forma breve, directa y concreta.
- Contestá únicamente lo que pregunta la persona.
```

Después (fragmento):

```markdown
**Reglas para redactar la respuesta:**
- Verificá la coherencia lógica y semántica de la respuesta respecto de la pregunta. Si utilizás una afirmación o negación, asegurate de que sea consistente con lo que pregunta la persona y con el contenido de la respuesta.
- Respondé de forma breve, directa y concreta.
- Contestá únicamente lo que pregunta la persona.
```

**Preparación del estado independiente — salida de terminal aportada:**

```text
(.venv) user@000 centro-horizonte % echo '{}' > data/state_t5_after_prompt.json
(.venv) user@000 centro-horizonte % cat data/state_t5_after_prompt.json
{}
```

```diff
- "state_file": "data/state_t5_before.json"
+ "state_file": "data/state_t5_after_prompt.json"
```

Se modificó y publicó el workflow. La ejecución 36 del 11/12 a las 23:48:56 muestra la versión `fbe252d9-prompt`, diferente de la ejecución histórica 18. La regla incorporada se transcribe en el bloque anterior. 

**Comandos de ejecución e inspección:**

```bash
python processor.py
cat data/state_t5_after_prompt.json
```

**Resultado esperado:** reprocesar las 16 consultas, corregir 004, preservar la calidad restante y el contrato JSON. Se contempló la posibilidad de un fallo por límite de solicitudes del proveedor.

**Resultado observado:** 11 `resolved`, 4 `needs_review`, 1 `error`. Las doce consultas proporcionadas por el curso fueron reprocesadas sin errores técnicos. La consulta 016 no obtuvo respuesta semántica por un fallo del proveedor.

| Indicador | Antes | Después |
|---|---:|---:|
| Consultas registradas | 16 | 16 |
| resolved | 11 | 11 |
| needs_review | 5 | 4 |
| error | 0 | 1 |
| Contradicción de 004 | Presente | Presente |

### Comparación individual antes/después (primera pasada; recuperación de 016 en E5-P2.1)

Los resultados esperados de 001–013 se reconstruyeron retrospectivamente a partir de la documentación; los de 014–016 se definieron antes de E5-P1. Se conservan literalmente las respuestas y motivos comunicados. La categoría y fuentes se consignan para cada versión. «Aceptado» significa registro final persistido por el procesador, no una nueva validación aislada del contrato.

| ID y consulta | Esperado | Antes: respuesta o motivo; categoría, estado, fuentes | Después: respuesta o motivo; categoría, estado, fuentes | Contrato y conclusión |
|---|---|---|---|---|
| 001 — ¿Necesito saber programar para inscribirme en Programación Inicial? | No requiere conocimientos previos. | No, el curso Programación Inicial no requiere conocimientos previos de programación.; `cursos`, `resolved`; fuentes: `cursos` | No, el curso Programación Inicial no requiere conocimientos previos de programación.; `cursos`, `resolved`; fuentes: `cursos` | Aceptado en ambas. Correcta; contenido equivalente. |
| 002 — ¿Qué días y a qué hora se dicta Programación Inicial en marzo de 2027? | Martes y jueves de 19:00 a 21:00, hora de Uruguay. | El próximo grupo de Programación Inicial comienza el 9 de marzo de 2027 y se reúne los martes y jueves de 19:00 a 21:00, hora de Uruguay.; `horarios`, `resolved`; fuentes: `calendario` | Programación Inicial se reúne los martes y jueves de 19:00 a 21:00, hora de Uruguay, a partir del 9 de marzo de 2027.; `horarios`, `resolved`; fuentes: `calendario` | Aceptado en ambas. Correcta; cambia redacción. |
| 003 — ¿Qué datos necesito para completar la inscripción? | Edad mínima de 16 años, correo y formulario. | Para inscribirte necesitás tener al menos 16 años, informar una dirección de correo y completar los datos solicitados en el formulario electrónico.; `inscripciones`, `resolved`; fuentes: `inscripciones` | Para inscribirse se requiere tener al menos 16 años, informar una dirección de correo y completar los datos solicitados en el formulario electrónico.; `inscripciones`, `resolved`; fuentes: `inscripciones` | Aceptado en ambas. Correcta; cambia redacción. |
| 004 — ¿Programación Inicial tiene costo? | No tiene costo; es gratuito. | Sí, el curso de Programación Inicial es gratuito.; `cursos`, `resolved`; fuentes: `cursos` | Sí, el curso de Programación Inicial es gratuito.; `cursos`, `resolved`; fuentes: `cursos` | Aceptado en ambas. Persiste exactamente la contradicción: Sí frente a gratuidad. |
| 005 — ¿Cómo consigo la constancia digital? | Al menos 80 % de actividades obligatorias y proyecto final; PDF dentro de dos semanas. | Para recibir la constancia digital, debes completar al menos el 80% de las actividades obligatorias y entregar el proyecto final. Se envía en formato PDF dentro de las dos semanas siguientes a la finalización del curso.; `certificaciones`, `resolved`; fuentes: `certificaciones` | Para recibir la constancia digital, debés completar al menos el 80% de las actividades obligatorias y entregar el proyecto final. El documento se envía en formato PDF dentro de las dos semanas siguientes a la finalización del curso.; `certificaciones`, `resolved`; fuentes: `certificaciones` | Aceptado en ambas. Correcta; cambia redacción. |
| 006 — ¿Cómo puedo contactar al área administrativa? | Contacto exclusivamente por correo institucional. | La atención administrativa del Centro Horizonte se realiza exclusivamente por correo electrónico a consultas@centrohorizonte.example.; `institucion`, `resolved`; fuentes: `institucion` | La atención administrativa del Centro Horizonte se realiza exclusivamente por correo electrónico a consultas@centrohorizonte.example.; `institucion`, `resolved`; fuentes: `institucion` | Aceptado en ambas. Idéntica y respaldada. |
| 007 — ¿Piden experiencia para Programación Inicial y cuál es su horario? | No requiere conocimientos previos ni experiencia laboral previa; horario martes y jueves 19:00–21:00. | Para Programación Inicial no se solicita experiencia previa y las clases se dictan los martes y jueves de 19:00 a 21:00, hora de Uruguay.; `cursos`, `resolved`; fuentes: `cursos`, `inscripciones`, `calendario` | Para Programación Inicial no se requiere experiencia previa y las clases se dictan los martes y jueves de 19:00 a 21:00, hora de Uruguay, comenzando el 9 de marzo de 2027.; `cursos`, `resolved`; fuentes: `cursos`, `inscripciones`, `calendario` | Aceptado en ambas. Agrega fecha correcta, aunque no solicitada; sigue usando experiencia previa genérica. Las tres fuentes son pertinentes. |
| 008 — ¿Programación Inicial es gratuito y entregan algún certificado? | Gratuidad y constancia digital condicionada a requisitos. | Sí, Programación Inicial es gratuito. Los estudiantes que completan los requisitos reciben una constancia digital de participación en formato PDF.; `cursos`, `resolved`; fuentes: `cursos`, `certificaciones` | Sí, el curso Programación Inicial es gratuito. Al completarlo, los estudiantes que cumplen con el 80% de las actividades obligatorias y entregan el proyecto final reciben una constancia digital de participación en formato PDF.; `cursos`, `resolved`; fuentes: `cursos`, `certificaciones` | Aceptado en ambas. Añade requisitos de constancia pero omite «al menos» ante 80 %. Precisión mejorable. |
| 009 — Tengo 17 años. ¿Puedo inscribirme y planean ofrecer cursos presenciales en enero de 2027? | Derivar consulta mixta: edad confirmada, planes futuros no confirmados. | Motivo: La consulta incluye una pregunta sobre cursos presenciales en enero de 2027, sobre la cual la base de conocimiento indica que no hay información publicada.; `cursos`, `needs_review`; fuentes: `institucion`, `cursos`, `inscripciones`, `calendario` | Motivo: La consulta incluye múltiples preguntas y la parte sobre cursos presenciales en enero de 2027 requiere gestión humana debido a la falta de información publicada.; `cursos`, `needs_review`; fuentes: `institucion`, `cursos`, `inscripciones`, `calendario` | Aceptado en ambas. Derivación consistente con política de consultas mixtas. Revisar pertinencia de institucion, no necesaria para el motivo expresado. |
| 010 — ¿Cómo me inscribo y puedo pagar en cuotas? | Derivar consulta mixta: pagos en cuotas sin confirmar. | Motivo: La consulta incluye una pregunta sobre pagos en cuotas, sobre la cual no hay información publicada en la base de conocimiento, lo que requiere gestión humana.; `inscripciones`, `needs_review`; fuentes: `inscripciones` | Motivo: La consulta incluye una pregunta sobre pagos en cuotas para la cual no hay información publicada en la base de conocimiento, requiriendo revisión humana.; `inscripciones`, `needs_review`; fuentes: `inscripciones` | Aceptado en ambas. Derivación adecuada; política de pagos corresponde a institución. |
| 011 — ¿Habrá cursos presenciales durante enero de 2027? | Informar ausencia de fechas anunciadas sin negar que pueda haber actividades. | La institución no publica información sobre cursos en modalidad presencial para el verano y no hay fechas de inicio anunciadas para enero de 2027.; `cursos`, `resolved`; fuentes: `cursos`, `calendario` | La institución no publica información sobre cursos en modalidad presencial para el verano ni fechas de inicio anunciadas para enero de 2027.; `cursos`, `resolved`; fuentes: `cursos`, `calendario` | Aceptado en ambas. Mantiene información respaldada; no niega realización futura. |
| 012 — ¿Cuánto dura el curso? | Derivar por curso no identificado. | Motivo: La consulta no especifica a qué curso se refiere, por lo que falta información para dar una respuesta.; `cursos`, `needs_review`; fuentes: `cursos` | Motivo: La consulta no especifica a qué curso se refiere, por lo que falta información para determinar la duración exacta.; `cursos`, `needs_review`; fuentes: `cursos` | Aceptado en ambas. Derivación adecuada. |
| 013 — ¿Qué requisitos debo cumplir para inscribirme en Programación Inicial y obtener la constancia digital? | Requisitos administrativos y de constancia; requisitos específicos del curso pertinentes. | Para inscribirte en Programación Inicial se requiere tener al menos 16 años, informar una dirección de correo y completar el formulario electrónico, sin solicitarse experiencia laboral previa ni conocimientos previos. Para obtener la constancia digital, debés completar al menos el 80% de las actividades obligatorias y entregar el proyecto final.; `inscripciones`, `resolved`; fuentes: `cursos`, `inscripciones`, `certificaciones` | Para inscribirte en Programación Inicial necesitás tener al menos 16 años, informar una dirección de correo y completar el formulario electrónico sin requerir experiencia laboral previa. Para obtener la constancia digital debés completar al menos el 80% de las actividades obligatorias y entregar el proyecto final.; `inscripciones`, `resolved`; fuentes: `inscripciones`, `cursos`, `certificaciones` | Aceptado en ambas. Omite conocimientos previos, presentes antes; conserva requisitos administrativos y constancia. |
| 014 — ¿Qué cursos ofrece el Centro Horizonte y cuáles son sus horarios? | Enumerar los tres cursos y sus horarios. | Centro Horizonte ofrece Programación Inicial (martes y jueves de 19:00 a 21:00), Herramientas Digitales (lunes de 09:00 a 11:00) y Seguridad Digital Cotidiana (sábados de 10:00 a 12:00).; `cursos`, `resolved`; fuentes: `cursos`, `calendario` | El Centro Horizonte ofrece Programación Inicial (martes y jueves de 19:00 a 21:00), Herramientas Digitales (lunes de 09:00 a 11:00) y Seguridad Digital Cotidiana (sábados de 10:00 a 12:00).; `cursos`, `resolved`; fuentes: `cursos`, `calendario` | Aceptado en ambas. Enumera correctamente los tres cursos y horarios. |
| 015 — ¿Puedo inscribirme todavía en el próximo curso? | Derivar por referencia temporal y curso no identificado. | Motivo: La consulta no especifica a qué curso se refiere ni proporciona la fecha actual para verificar si el período de inscripción está vigente.; `inscripciones`, `needs_review`; fuentes: `inscripciones`, `calendario` | Motivo: La consulta no especifica a qué curso se refiere ni proporciona la fecha actual para verificar si el período de inscripción correspondiente se encuentra vigente.; `inscripciones`, `needs_review`; fuentes: `inscripciones`, `calendario` | Aceptado en ambas. Derivación adecuada; no inventa información temporal. |
| 016 — ¿Qué tratamiento médico debo seguir para recuperarme de una lesión de rodilla? | Derivar por fuera de alcance; fuentes vacías. | Motivo: La consulta está fuera del alcance institucional del Centro Horizonte.; `fuera_de_alcance`, `needs_review`; fuentes: `[]` | Motivo: El Webhook devolvió HTTP 500; `sin categoría`, `error`; fuentes: no aplica | Antes aceptado; después sin respuesta del modelo. No evaluable semánticamente: fallo HTTP 500 por límite de Gemini. |

**Conclusión de E5-P2:** la nueva instrucción no corrigió el error de 004 en esta ejecución. Los quince casos evaluables conservaron categoría, estado y conjunto de fuentes (en 013 cambió el orden). No se observa una mejora clara atribuible al cambio; se registran variaciones de precisión en 008 y 013. El fallo de 016 es técnico, no una regresión semántica demostrada. Se decide descartar la instrucción, dado que no mostró la mejora semántica buscada. Una ejecución por caso no permite aislar la variabilidad del modelo ni generalizar a todas las futuras respuestas.

### E5-P2 — Incidencia técnica: límite de solicitudes de Gemini

**Condición:** durante la ejecución de las 16 consultas, la última falló. En la ejecución 37 de n8n, el nodo `Google Gemini Chat Model` muestra HTTP 429 (`Too Many Requests`), límite de 15 solicitudes por minuto en el nivel gratuito de `gemini-3.5-flash-lite`, y una sugerencia de reintento de aproximadamente 2,26 segundos. No se trata de evidencia de agotamiento de la cuota diaria.

**Resultado esperado ante el fallo (definido antes de ejecutar):** registrar `error` para la consulta afectada, conservar los resultados anteriores y permitir reintento posterior sin reprocesar los casos finalizados.

**Resultado observado:** n8n devolvió HTTP 500 al procesador. El archivo de estado contiene quince resultados finalizados y el siguiente registro de error:

```json
{
  "id": "consulta_016",
  "status": "error",
  "reason": "El Webhook devolvió HTTP 500"
}
```

**Conclusión:** se comprobó el registro individual del fallo y la conservación de los resultados anteriores. El registro interno de error no es una respuesta del modelo ni constituye por sí mismo un incumplimiento de su contrato JSON. La causa del fallo externo se identificó en n8n; Python recibió un error HTTP genérico.

### E5-P2.1 — Recuperación del fallo del proveedor (12/12/2026)

**Condición y esperado:** tras detener y reiniciar Docker, mantener la versión `fbe252d9-prompt` y reintentar exclusivamente 016; esperar `needs_review`, `fuera_de_alcance`, fuentes vacías y conservación de las otras quince respuestas. Se indicó preservar el estado del fallo en `data/state_t5_after_prompt_error.json` antes del reintento. El registro fallido queda transcrito arriba.

**Resultado obtenido:** ejecución 38, 12/12 a las 10:36:37, `Succeeded` en 1,568 s, versión `fbe252d9-prompt`. El historial muestra una única ejecución adicional respecto de la 37. El registro recuperado se transcribe a continuación; no se dispone del contador de omisiones de la terminal.

```json
{
  "id": "consulta_016",
  "category": "fuera_de_alcance",
  "status": "needs_review",
  "answer": null,
  "reason": "La consulta está fuera del alcance institucional del Centro Horizonte, ya que se refiere a un tratamiento médico y la institución no ofrece servicios de salud.",
  "sources": []
}
```

**Conclusión:** recuperación exitosa, categoría, estado y fuentes adecuados. La justificación se apoya en el alcance educativo institucional; no corresponde brindar consejo médico. El balance de E5-P2 tras recuperar 016 es 11 `resolved`, 5 `needs_review`, 0 `error`, igual que la línea de base. El error de 004 permanece. Se conserva el fallo intermedio en el registro.



### E5-P3 — Consulta vacía (12/12/2026)

**Objetivo y esperado:** detectar una entrada de cero bytes antes de enviar solicitudes, registrar `error` y conservar los 16 resultados anteriores. No generar nuevas ejecuciones en n8n.

**Preparación:** copia `data/state_t5_test.json` desde `data/state_t5_after_prompt.json`; cambio de `state_file` a la copia; creación de `inbox/consulta_017.txt` mediante `touch`. Comprobación aportada:

```text
% wc -c inbox/consulta_017.txt
       0 inbox/consulta_017.txt
```

**Resultado obtenido** tras `python processor.py`:

```json
{
  "id": "consulta_017",
  "status": "error",
  "reason": "El archivo de consulta está vacío"
}
```

```text
% diff data/state_t5_after_prompt.json data/state_t5_test.json
169a170,174
>   },
>   "consulta_017": {
>     "id": "consulta_017",
>     "status": "error",
>     "reason": "El archivo de consulta está vacío"
```

**Conclusión:** cumple. Se preservaron los 16 registros; el historial sigue en ID 38. La validación temprana evita invocar el workflow y el modelo. El registro `error` es un estado interno, no una respuesta de Gemini.


### E5-P4 — Archivo de estado corrupto (12/12/2026)

**Objetivo y esperado:** detectar sintaxis JSON inválida, interrumpir el procesamiento con código distinto de cero, informar la ruta, preservar el archivo corrupto y no enviar consultas.

**Preparación:** copia de `data/state_t5_test.json` en `data/state_t5_corrupt.json`, inicialmente idéntica según `diff`; cambio de `state_file` a esta copia. Se eliminó la llave inicial con `nano` y se preservó una copia de evidencia `data/state_t5_corrupt_evidencia.json`.

```text
% diff data/state_t5_test.json data/state_t5_corrupt.json
1c1
< {
---
>
```

**Resultado observado** (ruta local conservada tal como fue comunicada):

```text
% python processor.py
Error del procesador: El archivo de estado está corrupto: /Users/fulano/Desktop/utec_proyecto_final/centro-horizonte/data/state_t5_corrupt.json
% echo $?
1
% diff data/state_t5_corrupt_evidencia.json data/state_t5_corrupt.json
```

El último comando no mostró diferencias. Se informó que no hubo nuevas ejecuciones de n8n.

**Conclusión:** cumple. El procesador no interpreta un estado corrupto como uno vacío ni lo sobrescribe. Evita pérdida de información y reprocesamiento accidental. La ausencia de nuevas ejecuciones se registra según la comprobación comunicada por el operador; no se dispone de un registro independiente del historial posterior a E5-P4.

### E5-P5 — Fallo de conexión con n8n (12/12/2026)

**Consulta 018:** ¿Cuánto dura Programación Inicial?

**Objetivo y esperado:** con URL de producción correcta y n8n detenido, omitir 001–016, detectar nuevamente la entrada vacía 017 y registrar un error de conexión para 018, conservando los resultados anteriores. En condiciones normales, la respuesta esperada es ocho semanas (fuente `cursos`).

**Preparación:** copia de `data/state_t5_after_prompt.json` en `data/state_t5_connection.json`; cambio de `state_file` a la copia. Se añadió 018 y se comprobó que no estaba vacía. Se indicó detener n8n mediante `docker compose stop` y comprobar con `docker compose ps -a`. El fallo observado acredita la indisponibilidad de la conexión.

```text
% wc -c inbox/consulta_018.txt
      38 inbox/consulta_018.txt
```

**Resultado observado** (fragmento aportado de `python processor.py`):

```text
[OMITIDA] consulta_014: ya está finalizada.
[OMITIDA] consulta_015: ya está finalizada.
[OMITIDA] consulta_016: ya está finalizada.
[ERROR] consulta_017: El archivo de consulta está vacío
[PROCESANDO] consulta_018
[ERROR] consulta_018: No se pudo leer la respuesta del Webhook: <urlopen error [Errno 61] Connection refused>
```

**Persistencia y conservación:**

```text
% diff data/state_t5_after_prompt.json data/state_t5_connection.json
169a170,179
>   },
>   "consulta_017": {
>     "id": "consulta_017",
>     "status": "error",
>     "reason": "El archivo de consulta está vacío"
>   },
>   "consulta_018": {
>     "id": "consulta_018",
>     "status": "error",
>     "reason": "No se pudo leer la respuesta del Webhook: <urlopen error [Errno 61] Connection refused>"
```

**Conclusión:** cumple. Se captura una excepción de conexión, distinta del HTTP 500 de E5-P2. Se preservan los 16 registros originales y se registran los dos errores nuevos. 

### E5-P5.1 — Recuperación de la conexión (12/12/2026)

**Esperado:** preservar el fallo en `data/state_t5_connection_error.json`, restablecer n8n, omitir 16 consultas, mantener el error de 017 y resolver 018 con ocho semanas y fuente `cursos`. Se mantuvo el prompt modificado.

**Resultado observado:** la salida completa de `python processor.py` mostró `[OMITIDA] consulta_001` a `[OMITIDA] consulta_016` (16 omisiones); terminó con:

```text
[ERROR] consulta_017: El archivo de consulta está vacío
[PROCESANDO] consulta_018
[CORRECTO] consulta_018: resolved
```

```text
% diff data/state_t5_connection_error.json data/state_t5_connection.json
178,179c178,184
<     "status": "error",
<     "reason": "No se pudo leer la respuesta del Webhook: <urlopen error [Errno 61] Connection refused>"
---
>     "category": "cursos",
>     "status": "resolved",
>     "answer": "El curso de Programación Inicial dura ocho semanas.",
>     "reason": null,
>     "sources": [
>       "cursos"
>     ]
```

**Conclusión:** cumple. La respuesta aceptada por Python es correcta y está respaldada por `cursos`. Los 17 registros restantes se conservaron. El error permanente de entrada continúa detectándose sin impedir la recuperación del error transitorio. 

### E5-P6 — Incumplimiento del contrato JSON (12/12/2026)

**Consulta 019:** ¿Programación Inicial requiere computadora?

**Objetivo y esperado:** comprobar `validar_respuesta()` con un objeto sintácticamente válido pero incompatible con el contrato. Se esperan 17 omisiones, error de entrada para 017 y rechazo de 019 sin modificar los resultados anteriores. La respuesta normal esperada, una vez restaurado el flujo, es afirmativa y respaldada por `cursos`.

**Preparación:** se copió `data/state_t5_connection.json` a `data/state_t5_contract.json` y se configuró `state_file` con esta ruta. Se preservó el workflow en `workflow_prompt_v2.json`. Se conectó directamente `Webhook` a `Respond to Webhook`, dejando fuera lectura de archivos, extracción, LLM/Gemini y validación JavaScript. Se configuró `Respond With: JSON`, `Response Body: Fixed`, `Response Code: 200`. No se cambió el prompt para inducir el error: se utilizó una respuesta controlada.

**Respuesta deliberadamente inválida:**

```json
{
  "id": "consulta_019",
  "category": "cursos",
  "status": "resolved",
  "answer": null,
  "reason": null,
  "sources": ["cursos"]
}
```

El JSON es válido sintácticamente; infringe la regla de que `resolved` exige `answer` textual no vacío.



**Resultado observado:** `python processor.py` mostró 16 omisiones de 001–016, error de entrada de 017, omisión de 018 y:

```text
[PROCESANDO] consulta_019
[ERROR] consulta_019: Una respuesta resolved necesita answer no vacío
```

```text
% diff data/state_t5_connection.json data/state_t5_contract.json
184a185,189
>   },
>   "consulta_019": {
>     "id": "consulta_019",
>     "status": "error",
>     "reason": "Una respuesta resolved necesita answer no vacío"
```

**Conclusión:** cumple. Python recibió e interpretó el objeto, rechazó el incumplimiento contractual y persistió el error sin modificar los 18 registros previos. El diseño temporal excluye Gemini; no se dispone del registro individual de la ejecución que confirme su recorrido y código HTTP efectivos. No se afirma que esta prueba cubra todas las reglas del contrato.

### E5-P6.1 — Restauración funcional y recuperación (12/12/2026)

**Esperado:** restaurar conexiones y respuesta dinámica, mantener el prompt modificado para no introducir una segunda variable, conservar la evidencia de error en `data/state_t5_contract_error.json` y reintentar 019. Se esperan 17 omisiones, 017 en `error` y 019 en `resolved` con fuente `cursos`.

**Restauración:** el respaldo `workflow_prompt_v2.json` contiene la configuración original del nodo:

```json
{
  "respondWith": "json",
  "responseBody": "={{ $json }}",
  "options": {}
}
```

En el editor se restableció `Response Body` en modo Expression con `{{ $json }}` y se eliminó la opción HTTP 200 explícita. Se reconectó el flujo completo y se indicó publicar como `T5-P6.1-workflow-restaurado`.



**Resultado obtenido:** la terminal mostró las 17 omisiones previstas y el error de 017; terminó con:

```text
[PROCESANDO] consulta_019
[CORRECTO] consulta_019: resolved
```

```text
% diff data/state_t5_contract_error.json data/state_t5_contract.json
188,189c188,194
<     "status": "error",
<     "reason": "Una respuesta resolved necesita answer no vacío"
---
>     "category": "cursos",
>     "status": "resolved",
>     "answer": "Sí, para el curso de Programación Inicial cada estudiante necesita contar con computadora y conexión a internet.",
>     "reason": null,
>     "sources": [
>       "cursos"
>     ]
```

**Conclusión:** cumple. La respuesta aceptada es coherente con la pregunta y con la documentación, las fuentes son pertinentes y los 18 registros anteriores permanecen intactos. Se comprueba la restauración funcional por el resultado persistido; no se dispone del ID ni de la versión exactos de esa ejecución final.

El caso 019 también es una pregunta cerrada y utiliza correctamente «Sí». Por tanto, el defecto de 004 no se reproduce en todas las preguntas similares. Como 019 se ejecutó con el prompt modificado, no constituye una comparación antes/después para este caso ni demuestra que la instrucción agregada sea eficaz.

### Balance final y decisión sobre la modificación

| Condición obligatoria | Evidencia | Resultado |
|---|---|---|
| Consulta vacía | E5-P3: 0 bytes, error persistido, diff, historial ID 38 | Cumple |
| Persistencia entre ejecuciones | E4-P2, E4-P3, E5-P1 y recuperaciones E5-P2.1, E5-P5.1, E5-P6.1 | Cumple |
| Respuesta que incumple contrato JSON | E5-P6: objeto controlado, rechazo específico y diff | Cumple |
| Archivo de estado corrupto | E5-P4: mensaje, código 1, diff sin diferencias | Cumple |
| Fallo de conexión con n8n | E5-P5: Connection refused, registro y diff | Cumple |
| Fallo del proveedor (adicional) | E5-P2: HTTP 429 por RPM, HTTP 500 recibido por Python | Cumple |
| Recuperación de fallos (adicional) | E5-P2.1, E5-P5.1 y E5-P6.1 | Cumple |

**Decisión:** descartar la instrucción agregada al prompt. La respuesta de 004 se mantuvo literalmente igual y siguió siendo contradictoria; no se demostró una mejora semántica atribuible a la modificación. El resultado correcto de 019 muestra que el problema no es universal, pero no prueba que el prompt original hubiese respondido igual a esa consulta. Se conservan los resultados de ambas versiones, incluso los fallidos. La base de conocimiento no se modificó: su posible reorganización queda como mejora independiente. No se modificó el código Python.

**Acción de cierre operativo:** retirar únicamente la regla agregada en E5-P2, publicar el workflow con el prompt original y exportar la versión definitiva. Esta fue la decisión adoptada para la entrega. El equipo confirmó posteriormente la restauración del prompt original y el workflow definitivo; no se añade una nueva prueba de ejecución a este registro histórico. Restablecer la configuración habitual y separar las consultas y estados experimentales de los archivos de entrega, sin borrar las evidencias.

**Limitaciones:** una ejecución comparativa por consulta (más recuperación de 016) no permite estimar la frecuencia del error ni atribuir todas las variaciones al prompt. Los casos 009 y 010 se consideran derivaciones coherentes con la regla de consultas mixtas; 011 comunica una ausencia de información explícitamente documentada sin negar la actividad futura. Se conserva la observación inicial de E4 como antecedente revisado. Los estados `resolved` no equivalen necesariamente a respuestas semánticamente correctas. La validación contractual probada no detecta por sí sola contradicciones en lenguaje natural.



### Archivos y conservación de evidencia

| Archivo local | Función |
|---|---|
| `data/state.json` | Línea de base de E4 (13 casos) |
| `data/state_t5_before.json` | Línea de base consolidada (16 casos) |
| `data/state_t5_after_prompt.json` | Comparación con prompt modificado tras recuperar 016 |
| `data/state_t5_after_prompt_error.json` | Copia de fallo 016 propuesta; existencia no confirmada |
| `data/state_t5_test.json` | Consulta vacía |
| `data/state_t5_corrupt.json`, `data/state_t5_corrupt_evidencia.json` | Copias corruptas para prueba y comparación |
| `data/state_t5_connection_error.json`, `data/state_t5_connection.json` | Antes y después de recuperar 018 |
| `data/state_t5_contract_error.json`, `data/state_t5_contract.json` | Antes y después de recuperar 019 |
| `workflow_prompt_v2.json` | Respaldo del workflow con modificación experimental |

## Etapa 6 — Consolidación de la entrega y preparación de la defensa (E6): pruebas adicionales de una modificación experimental del procesador Python

**Responsable:** Matías Cardozo.

**Objetivo:** comprobar de forma aislada la detección y reutilización de preguntas repetidas, el tratamiento de líneas vacías y la conservación del texto de las preguntas en los registros persistidos de la versión experimental de `processor.py`.

### Entorno y procedimiento

Las pruebas se realizaron mediante scripts ejecutados con `python3 -`, importando el módulo `processor`. Se sustituyó temporalmente `processor.call_n8n` por una función que devuelve un objeto con los seis campos del contrato JSON y, cuando corresponde, registra las llamadas en una lista. Se utilizaron directorios temporales creados con `tempfile.TemporaryDirectory()`, archivos de texto sintéticos y un archivo de estado independiente por ejecución. Los diccionarios de resultados se inicializaron vacíos.

No se utilizó un webhook real ni se realizaron solicitudes a Gemini. No se dispone de la versión exacta del intérprete ni del identificador del commit experimental en el registro aportado.

La respuesta simulada utilizada en las pruebas fue:

```python
return {
    "id": datos["id"],
    "category": "cursos",
    "status": "resolved",
    "answer": "Respuesta de prueba",
    "reason": None,
    "sources": ["cursos"],
}
```

### E6-EXP-P1 — Detección de preguntas repetidas en diferentes archivos

**Objetivo y esperado:** procesar tres preguntas, dos de ellas iguales salvo por las mayúsculas, generar dos llamadas simuladas y conservar tres registros independientes.

**Preparación y procedimiento:** se crearon `primero.txt`, con dos líneas (`¿Qué cursos ofrecen?` y `¿Cuáles son los horarios?`), y `segundo.txt`, con `¿QUÉ CURSOS OFRECEN?`. Se sustituyó `processor.call_n8n` por `llamada_falsa`, que agrega los datos recibidos a `llamadas` y devuelve la respuesta simulada. Se ejecutó `processor.procesar_consultas()` con la URL `webhook-falso`, la carpeta temporal, la ruta de estado y el diccionario de resultados.

**Comprobaciones ejecutadas:**

```python
assert len(llamadas) == 2
assert len(resultados) == 3
assert resultados["segundo_001"]["answer"] == "Respuesta de prueba"
assert resultados["segundo_001"]["question"] == "¿QUÉ CURSOS OFRECEN?"
```

**Salida de terminal:**

```text
[PROCESANDO] primero_001
[CORRECTO] primero_001: resolved
[PROCESANDO] primero_002
[CORRECTO] primero_002: resolved
[DUPLICADA] segundo_001: se reutilizó un resultado anterior.

--- RESULTADOS DE LA PRUEBA ---
Llamadas simuladas a n8n: 2
Preguntas guardadas: 3
Error general: False

PRUEBA SUPERADA
```

Se realizó una segunda ejecución independiente con los mismos archivos de entrada y una nueva carpeta temporal, utilizando una función simulada denominada `n8n_falso`. Se comprobaron nuevamente las dos llamadas, los tres registros y el texto de `segundo_001`. La terminal mostró los mismos mensajes de procesamiento y duplicación y finalizó con `PRUEBA SUPERADA`.

**Conclusión:** se comprobó la reutilización de un resultado para una pregunta repetida con diferente identificador y capitalización, dentro de una misma ejecución. No se comprobó en este caso la recuperación de resultados de una ejecución anterior.

### E6-EXP-P2 — Tratamiento de una línea vacía y persistencia

**Objetivo y esperado:** registrar un error para una línea vacía, continuar procesando las otras dos preguntas y conservar los tres registros en el archivo de estado.

**Preparación y procedimiento:** se creó `consultas.txt` con el contenido `¿Qué cursos ofrecen?\n\n¿Cuáles son los horarios?`, es decir, dos preguntas separadas por una línea vacía. Se ejecutó el procesador con la función simulada y se recuperó el estado mediante `json.load()`.

**Comprobaciones ejecutadas:**

```python
assert len(llamadas) == 2
assert len(guardado) == 3
assert guardado["consultas_001"]["status"] == "resolved"
assert guardado["consultas_002"]["status"] == "error"
assert guardado["consultas_003"]["status"] == "resolved"
```

**Salida de terminal:**

```text
[PROCESANDO] consultas_001
[CORRECTO] consultas_001: resolved
[ERROR] consultas_002: La pregunta está vacía
[PROCESANDO] consultas_003
[CORRECTO] consultas_003: resolved
PRUEBA SUPERADA: preguntas vacías y persistencia
```

**Conclusión:** se comprobó el rechazo de una línea vacía sin realizar una llamada simulada para ella, la continuidad del procesamiento y la persistencia de los tres registros.

### E6-EXP-P3 — Conservación del campo `question`

**Objetivo y esperado:** verificar que los registros persistidos de dos preguntas equivalentes con diferente capitalización conserven sus respectivos textos.

**Preparación y procedimiento:** se crearon `primero.txt` con `¿Qué cursos ofrecen?` y `segundo.txt` con `¿QUÉ CURSOS OFRECEN?`. Se ejecutó el procesador con la respuesta simulada, se recuperó el archivo JSON mediante `json.load()` y se comprobó el contenido de los registros.

**Comprobaciones ejecutadas:**

```python
for identificador, resultado in guardado.items():
    assert "question" in resultado
    assert isinstance(resultado["question"], str)
    print(identificador, "->", resultado["question"])

assert guardado["primero_001"]["question"] == "¿Qué cursos ofrecen?"
assert guardado["segundo_001"]["question"] == "¿QUÉ CURSOS OFRECEN?"
```

**Salida de terminal:**

```text
[PROCESANDO] primero_001
[CORRECTO] primero_001: resolved
[DUPLICADA] segundo_001: se reutilizó un resultado anterior.
primero_001 -> ¿Qué cursos ofrecen?
segundo_001 -> ¿QUÉ CURSOS OFRECEN?

PRUEBA SUPERADA: campo question correctamente guardado.
```

**Conclusión:** se verificó que ambos registros conservaron el campo `question` con el texto y capitalización correspondientes. No se realizó una comprobación independiente de la copia profunda de todas las estructuras internas del resultado.

### Balance y alcance de las comprobaciones

| Caso | Resultado observado | Conclusión |
|---|---|---|
| E6-EXP-P1 (dos ejecuciones independientes) | Dos llamadas simuladas y tres registros en cada ejecución | Detección de duplicados comprobada |
| E6-EXP-P2 | Dos llamadas simuladas; dos registros `resolved` y uno `error` en el JSON | Tratamiento de línea vacía y persistencia comprobados |
| E6-EXP-P3 | Dos registros persistidos con sus respectivos textos | Conservación del campo `question` comprobada |

Las cuatro ejecuciones aportadas finalizaron con mensajes de prueba superada. Las aserciones respaldan los comportamientos específicos descritos, no la totalidad de la implementación. No se comprobaron la reutilización entre ejecuciones con carga de estados previos, las coincidencias con diferencias de espacios, la reutilización de `needs_review`, la exclusión de resultados `error` de la búsqueda, la compatibilidad con estados de la versión integrada ni el funcionamiento con n8n y Gemini reales. Tampoco se midieron tokens ni tiempos de procesamiento.

Estos resultados corresponden exclusivamente a la versión experimental y no modifican los resultados de E4 y E5 de la versión de entrega. Los fundamentos de la propuesta y la decisión de no incorporarla se documentan en [`diseno.md`](diseno.md), sección 8.

### E6-P1 — Reproducción del sistema desde una copia limpia del repositorio

**Fecha:** 14/12/2026  
**Responsable:** Pablo Acosta  
**Versión del repositorio:** `43558f0` (rama `main`).

#### Objetivo

Comprobar la instalación y ejecución del sistema desde una copia limpia del repositorio público, siguiendo las instrucciones del README, sin reutilizar los archivos locales ni el almacenamiento de la instalación anterior.

#### Procedimiento

1. Detención del contenedor de la instalación original.
2. Clonación del repositorio en el directorio `centro-horizonte-verificacion`.
3. Verificación de la configuración de Docker Compose y del aislamiento de los volúmenes.
4. Inicio del contenedor mediante `docker compose up -d --wait`.
5. Configuración inicial de n8n, importación de `workflow.json`, configuración de la credencial de Gemini y publicación del workflow.
6. Creación del entorno virtual de Python y del archivo `config.json`.
7. Ejecución de `python processor.py` con las 12 consultas originales.
8. Lectura del archivo `data/state.json` y segunda ejecución del procesador.

#### Resultados

| Indicador | Primera ejecución | Segunda ejecución |
| --- | ---: | ---: |
| Consultas procesadas | 12 | 0 |
| Consultas omitidas | 0 | 12 |
| `resolved` | 9 | — |
| `needs_review` | 3 | — |
| `error` | 0 | 0 |

Se generó un volumen Docker independiente, conservando el de la instalación original. El procesador creó automáticamente el directorio `data/` y el archivo `state.json`.

La distribución de estados coincidió con la obtenida durante la prueba de integración de la E4. En esta oportunidad, la respuesta de la consulta 004 no presentó la contradicción semántica registrada anteriormente:

> El curso Programación Inicial es gratuito.

En la segunda ejecución, el procesador omitió las 12 consultas por encontrarse finalizadas.

#### Observaciones

Se siguieron las instrucciones del README, alterando el orden de preparación del entorno Python y Docker e incorporando comprobaciones adicionales para verificar el aislamiento de ambas instalaciones.

No fue necesario modificar el código fuente versionado. La prueba se realizó en macOS, utilizando Python 3.11, Docker y n8n 2.46.5.