# Evidencias de pruebas del workflow

Este documento reúne pruebas realizadas contra el webhook de producción del workflow de consultas de Centro Horizonte. Los ejemplos muestran cómo el flujo recibe una pregunta, procesa la información disponible y devuelve una respuesta estructurada.

## 1. Entorno de prueba

- **Endpoint:** `http://localhost:5678/webhook/consultas`
- **Método:** POST
- **Formato de entrada:** JSON
- **Identificador:** `id`
- **Pregunta:** `question`

Las respuestas se guardaron en archivos JSON dentro de `docs/evidencias/`. También se incluye una captura del workflow completo en n8n.

![Workflow completo](evidencias/workflow_completo.png)

## 2. Prueba 017: consulta sobre requisitos de inscripción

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

## 3. Prueba 019: consulta sobre pagos en cuotas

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

## 4. Prueba de producción 001: consulta sobre calendario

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

## 5. ¿Qué demuestra el recorrido del workflow?

En conjunto, las pruebas permiten observar tres comportamientos:

1. **Respuesta con información disponible:** el sistema devuelve una respuesta cuando encuentra datos suficientes.
2. **Derivación a revisión humana:** cuando no hay información publicada suficiente, evita inventar una respuesta y devuelve `needs_review`.
3. **Clasificación temática:** las consultas se identifican según su categoría, como `inscripciones` o `calendario`.

El workflow utiliza la base de conocimiento como fuente de información, procesa la consulta mediante los nodos configurados —incluida la integración con Google Gemini— y estructura el resultado para que pueda ser consumido por el sistema que realiza la solicitud.

Los archivos JSON incluidos en `docs/evidencias/` conservan las respuestas registradas para cada caso y permiten contrastar los ejemplos documentados con los resultados obtenidos.


## Integración y persistencia — T4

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

### Prueba 1 — Integración y reintento de errores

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

### Prueba 2 — Segunda ejecución con el mismo inbox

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

### Prueba 3 — Incorporación de una consulta nueva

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
| T4-P1 | 12 consultas; 12 registros en `error` | Reintentar, recibir y persistir las respuestas | 12 procesadas: 9 `resolved`, 3 `needs_review`, 0 `error` | Terminal, `state.json`, n8n IDs 6–17 | Integración y reintento comprobados |
| T4-P2 | Mismo inbox de 12 consultas | Omitir todas las finalizadas | 12 omitidas, 0 procesadas, 0 ejecuciones nuevas | Terminal y n8n (último ID 17) | Persistencia y omisión comprobadas |
| T4-P3 | Inbox con `consulta_013.txt` adicional | Procesar únicamente el identificador nuevo | 12 omitidas, 1 procesada, 1 ejecución nueva | Terminal, registro 013 en `state.json`, n8n ID 18 | Procesamiento incremental comprobado |

En las tres pruebas se registraron trece ejecuciones exitosas del workflow y ningún error técnico nuevo. El balance de los resultados obtenidos es de diez consultas `resolved` y tres `needs_review`. Estos últimos son estados válidos del sistema, no errores técnicos.

### Observaciones cualitativas

Las siguientes observaciones corresponden a la línea de base de T4. Se registran para orientar la etapa de mejora, sin modificar todavía el prompt, el workflow ni la base de conocimiento.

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

### Conclusión de T4

Se comprobó el recorrido completo de las consultas, la recuperación de estados, el reintento de errores, la persistencia de resultados y el procesamiento incremental. La secuencia de doce ejecuciones de n8n, ninguna ejecución nueva y una sola ejecución adicional demuestra que la gestión de estados evita reprocesamientos innecesarios.

Los resultados técnicos satisfactorios no implican que todas las respuestas sean semánticamente correctas. Las observaciones de las consultas 004, 007 y 009, junto con la consulta 011 como caso de contraste para revisar el criterio de derivación, quedan registradas para T5. Los resultados originales se conservan como línea de base para la comparación posterior.
