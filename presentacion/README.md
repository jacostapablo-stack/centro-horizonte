# Centro Horizonte

**Proyecto final — Desarrollo con IA | UTEC**

Matías Cardozo · Noelia Rodríguez · Pablo Acosta

**Presentación:** [Centro_Horizonte_presentacion.pptx](Centro_Horizonte_presentacion.pptx)

## 1. Problema y solución

- Asistir al personal administrativo en la gestión de consultas institucionales.
- Generar respuestas estructuradas a partir de una base de conocimiento.
- Identificar consultas que requieren revisión humana y gestionar fallos técnicos.

```mermaid
flowchart LR
    A[inbox] --> B[Python]
    B -->|HTTP / JSON| C[n8n]
    D[Base de conocimiento] --> C
    C <--> E[Gemini]
    C -->|JSON| F[Python: validación y persistencia]
    F --> G[Revisión humana]
```

## 2. Matías Cardozo — Procesamiento y trabajo en equipo

- Desarrollo de `processor.py`: lectura, validación y persistencia de consultas.
- Distribución de responsabilidades y colaboración ante dificultades.
- Limitaciones en la coordinación de horarios y la comprensión compartida del sistema.
- Aprendizaje: dividir tareas no sustituye la revisión colectiva.
- Mejora experimental: detectar preguntas iguales con identificadores diferentes y reutilizar resultados. Ejemplo: «¿Qué cursos ofrecen?» y «¿QUÉ CURSOS OFRECEN?». En pruebas aisladas, tres preguntas generaron dos llamadas simuladas y tres registros. No se incorporó a la versión de entrega por falta de tiempo para completar la evaluación y garantizar la comprensión colectiva. Véanse [diseño, sección 8](../docs/diseno.md) y [pruebas experimentales de E6](../docs/pruebas.md).

## 3. Noelia Rodríguez — Workflow e IA

- Implementación del flujo en n8n y construcción del prompt con apoyo de IA.
- Procesamiento de la salida de Gemini mediante JavaScript y contrato JSON.
- Dificultad técnica: ejecuciones canceladas por el límite de tiempo.
- Dificultad semántica: clasificación variable y respuestas parciales ante consultas mixtas.
- Pruebas complementarias: tres ejecuciones con categorías (`cursos`, `inscripciones`, `inscripciones`), con el mismo estado `needs_review`.
- Aprendizaje: una ejecución exitosa no garantiza una interpretación correcta.

## 4. Pablo Acosta — Diseño, integración y evaluación

- **Eficiencia:** recuperación de estados por identificador; omisión de `resolved` y `needs_review`; reintento de `error`. Menos solicitudes redundantes al modelo.
- **Modularidad:** separación de responsabilidades entre Python, n8n y Gemini.
- **Reproducibilidad:** Docker, versión fijada de n8n y persistencia mediante volúmenes.
- **Resultados:** más del 60 % de las consultas recibió `resolved`. No equivale a una medición de exactitud ni de ahorro de trabajo.
- **Limitaciones:** contradicción semántica del caso 004; seguridad no evaluada de forma concluyente; revisión humana de todos los resultados.

## 5. Instrucciones para la demostración

### Preparación

Desde la raíz de `centro-horizonte`, seguir la instalación y configuración del [README principal](../README.md): Python 3.11, entorno `.venv`, Docker, workflow importado y publicado, credencial propia de Gemini y Production URL en `config.json`. Habilitar el registro de ejecuciones exitosas y fallidas en n8n.

Para preservar los resultados habituales, utilizar una carpeta de entrada y un estado exclusivos de la demostración. Los siguientes pasos constituyen una secuencia propuesta a partir de los procedimientos documentados; no se afirma que se haya ensayado completa.

Comprobar que `data/config_antes_demo.json`, `data/inbox_demo` y `data/state_demo.json` no existan antes de continuar. Si existen, elegir otras rutas nuevas y ajustar los comandos y la configuración; no sobrescribir resultados previos.

```bash
source .venv/bin/activate
docker compose up -d --wait
cp config.json data/config_antes_demo.json
mkdir -p data/inbox_demo
```

Editar `config.json` conservando la Production URL real y cambiando únicamente:

```json
{
  "inbox_dir": "data/inbox_demo",
  "state_file": "data/state_demo.json"
}
```

El fragmento anterior indica los dos campos a modificar, no sustituye el objeto completo de configuración. El estado se crea automáticamente al guardar el primer resultado.

### Demostración 1 — Consulta resuelta con información respaldada

```bash
printf '%s\n' '¿Cómo puedo contactar al área administrativa?' > data/inbox_demo/demo_001.txt
python processor.py
cat data/state_demo.json
```

Mostrar el registro `demo_001`, la ejecución de n8n y la sección `institucion` de la base de conocimiento. Resultado esperado: `resolved`, respuesta que indique atención exclusivamente por correo a `consultas@centrohorizonte.example`, `reason: null` y fuente `institucion`. Contrastar el contenido con la fuente; la redacción puede variar.

### Demostración 2 — Consulta derivada a revisión humana

```bash
printf '%s\n' 'Quiero inscribirme en Programación Inicial. ¿Qué requisitos de edad necesito cumplir, cuándo comienza el próximo grupo y qué documentación debo presentar para obtener el certificado al finalizar?' > data/inbox_demo/demo_002.txt
python processor.py
cat data/state_demo.json
```

Mostrar la omisión de `demo_001` y el nuevo registro `demo_002`. Resultado esperado: `needs_review`, `answer: null` y motivo que identifique la falta de información sobre la documentación para obtener el certificado. La categoría y las fuentes pueden variar, como se observó en E3-P4. Contrastar con la base de conocimiento.

### Demostración 3 — Fallo técnico y recuperación

```bash
printf '%s\n' '¿Cuánto dura Programación Inicial?' > data/inbox_demo/demo_003.txt
docker compose stop
python processor.py
cat data/state_demo.json
```

Resultado esperado: las dos consultas finalizadas se omiten y `demo_003` queda en `error` por fallo de conexión. Los resultados anteriores se conservan. Restablecer n8n y repetir:

```bash
docker compose up -d --wait
python processor.py
cat data/state_demo.json
```

Resultado esperado: se omiten las dos primeras consultas y se reintenta `demo_003`, que debería quedar `resolved` con una duración de ocho semanas y fuente `cursos`. Mostrar el registro recuperado y la nueva ejecución en n8n. La redacción exacta puede variar. Este comportamiento está respaldado por E5-P5 y E5-P5.1.

### Restablecimiento

```bash
cp data/config_antes_demo.json config.json
docker compose stop
```

Conservar localmente los archivos de demostración y no publicarlos en el repositorio. Si se repite la demostración, utilizar un estado nuevo y rutas de respaldo que no sobrescriban archivos existentes.

## 6. Conclusiones

- La IA se utiliza para la interpretación semántica; la programación convencional, para las tareas deterministas.
- El sistema asiste al personal administrativo: no responde directamente al público.
- Próximas mejoras: consistencia de clasificación, evaluación semántica, seguridad y detección de preguntas repetidas.

**Documentación:** [Diseño](../docs/diseno.md) · [Pruebas](../docs/pruebas.md) · [Bitácora](../docs/bitacora.md) · [Uso responsable de IA](../docs/uso_responsable_ia.md) · [README](../README.md)
