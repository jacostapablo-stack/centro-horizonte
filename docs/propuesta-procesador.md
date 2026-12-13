\# Propuesta: detección de consultas repetidas en el procesador



\## 1. Problema identificado



Durante las pruebas se identificó que el procesador de Python verificaba si una consulta ya había sido procesada utilizando el identificador o nombre del archivo, pero no comparaba el contenido de la pregunta.



Esto permitía que una misma pregunta, guardada con otro nombre de archivo o identificador, pudiera volver a enviarse a n8n y procesarse nuevamente.



\## 2. Solución propuesta por Matías



Se presenta una actualización de `processor.py` que incorpora:



\- Normalización del contenido de las preguntas.

\- Comparación de preguntas independientemente del nombre del archivo.

\- Detección de consultas previamente procesadas.

\- Omisión de preguntas duplicadas para evitar nuevas llamadas a n8n.



La comparación ignora diferencias entre mayúsculas, minúsculas y espacios repetidos.



\## 3. Alcance y limitaciones



Esta implementación detecta preguntas con el mismo contenido normalizado, aunque tengan identificadores diferentes.



No detecta preguntas semánticamente equivalentes que estén redactadas de manera diferente o que presenten los mismos temas en distinto orden.



Las diferencias de categoría que aparecen ante cambios en el orden de los temas deben analizarse por separado, ya que corresponden al comportamiento del prompt y de la clasificación del modelo.



\## 4. Objetivo de la propuesta



Se comparte el código proporcionado por Matías para que Pablo y el equipo puedan revisar su implementación, evaluar su funcionamiento y decidir si corresponde incorporarlo a la rama principal del proyecto.



Esta propuesta se presenta para revisión y no implica que los cambios estén aprobados o integrados.

