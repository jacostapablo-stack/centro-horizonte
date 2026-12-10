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