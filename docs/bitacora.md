# Bitácora – Proyecto Final Centro Horizonte

## Integrantes del equipo

- Pablo Acosta.
- Matías Cardozo.
- Noelia Rodríguez.

**Fecha de entrega:** martes 15 de diciembre de 2026.

## 03/12/2026 – Organización inicial, análisis y diseño

### Organización del equipo

Se coordinaron los horarios de trabajo y se establecieron las metas de la primera semana. Se definió una distribución inicial de responsabilidades que contempla la disponibilidad de los integrantes y la posibilidad de aprovechar los conocimientos de cada uno durante las diferentes etapas del proyecto.

### Distribución inicial de responsabilidades

| Responsable | Actividad |
|---|---|
| Pablo Acosta | Creación del repositorio y comienzo de la tarea 1: preparación y verificación del entorno. |
| Matías Cardozo | Tarea 2: desarrollo del procesador Python (`processor.py`). |
| Noelia Rodríguez | Incorporación prevista al desarrollo del workflow de n8n (tarea 3, pendiente de confirmar según su consigna específica). |
| Todo el equipo | Elaboración y revisión del documento de diseño y mantenimiento de la bitácora. |

La distribución podrá actualizarse durante el desarrollo. Se procurará que todos los integrantes comprendan el funcionamiento de los componentes y las decisiones adoptadas.

### Actividades realizadas

- Análisis de la consigna general.
- Revisión de la documentación técnica e institucional proporcionada.
- Definición de las responsabilidades de Python, n8n y Gemini.
- Elaboración del recorrido de los datos.
- Análisis de la política de estados.
- Coordinación inicial del equipo.

### Decisiones iniciales de diseño

- **Python:** adquisición, validación, procesamiento técnico y persistencia.
- **n8n:** recepción, contextualización, integración y devolución.
- **Gemini:** interpretación, clasificación, evaluación y elaboración.
- Diferenciación entre los estados funcionales (`resolved` y `needs_review`) y los fallos técnicos (`error`).
- Adquisición de consultas mediante archivos de texto, descartando la alternativa de ingreso interactivo mediante `input()`, por no corresponder al alcance de la consigna.

### Uso de inteligencia artificial

Pablo Acosta utilizó ChatGPT como herramienta de apoyo para analizar los requisitos, comprender conceptos técnicos, discutir alternativas y elaborar el diseño inicial.

Se contrastaron las propuestas con la especificación técnica. Por ejemplo, se descartó la entrada interactiva mediante `input()` porque la consigna establece la lectura de archivos de texto. También se discutió la conveniencia de separar la validación técnica de Python de la interpretación semántica de Gemini, evitando restricciones de caracteres no exigidas por la especificación.

### Objetivo de la semana 1

Completar para el martes 8 de diciembre de 2026:

- Tarea 0: analizar el problema y diseñar la solución.
- Tarea 1: preparar y verificar el entorno.
- Tarea 2: desarrollar el procesador Python.

### Próximos pasos

- Confirmar la lectura de las doce consultas originales de `inbox/`.
- Consolidar `docs/diseno.md`.
- Crear el repositorio.
- Preparar y verificar el entorno.
- Desarrollar el procesador Python.

**Estado del registro:** diseño conceptual y organización inicial. Las tareas de implementación y las pruebas todavía no se registran como realizadas.
