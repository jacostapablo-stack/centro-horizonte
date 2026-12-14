## Uso responsable de IA

### Datos

Gemini utiliza la base de conocimiento, el prompt y la consulta como contexto, sin entrenar el modelo. Se identificaron vacíos sobre la oferta y el calendario de cursos y oportunidades de mejora en la organización de los requisitos previos, distribuidos entre `cursos` e `inscripciones`.

No se observaron sesgos evidentes. Quedan pendientes pruebas específicas sobre nacionalidad, raza y género, y evaluar la consistencia de la clasificación. El prompt establece reglas de derivación ante información insuficiente.

### Herramientas y procesos

Se utilizó ChatGPT para explorar alternativas, elaborar borradores de prompts y documentación, comprender el código y consultar fuentes externas. Los conocimientos adquiridos durante el curso permitieron contrastar sus propuestas. El diálogo en lenguaje natural constituyó una fortaleza del desarrollo.

Se descartaron cambios que no mejoraban la eficiencia o cuya comprensión por todo el equipo no pudo garantizarse en los tiempos disponibles. Las decisiones y evidencias se registran en este documento y en [pruebas.md](pruebas.md).

### Seguridad y privacidad

El sistema trabaja con información ficticia. Se envían a Gemini la base de conocimiento, el prompt y la consulta con su identificador. Los resultados se almacenan localmente en `data/state.json` y las credenciales se gestionan mediante n8n. Se revisó manualmente la documentación y se eliminaron capturas y salidas de terminal que podían exponer información sensible. Queda pendiente evaluar la seguridad del flujo con datos reales.

### Funcionalidades y limitaciones

En las pruebas, más del 60 % de las consultas recibió el estado `resolved`. Sin embargo, la contradicción semántica de la consulta 004 ([pruebas.md](pruebas.md#e5-p2--modificación-del-prompt-y-evaluación-comparativa)) demuestra que este estado no garantiza una respuesta correcta. El sistema asiste al personal administrativo, sin responder directamente al público. Todos los resultados requieren revisión humana.
