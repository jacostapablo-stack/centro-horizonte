#!/usr/bin/env python3
"""Procesador de consultas del Centro Horizonte."""

# Importamos las herramientas necesarias para trabajar con JSON,
# mostrar mensajes y manejar rutas de archivos y carpetas.
import json
import sys
from pathlib import Path

# Importamos la función que se comunica con n8n
# y la excepción que informa si ocurre un error en el Webhook.
from http_client import WebhookError, call_n8n


# Categorías permitidas para clasificar las consultas.
CATEGORIAS = {
    "institucion",
    "cursos",
    "inscripciones",
    "horarios",
    "calendario",
    "certificaciones",
    "fuera_de_alcance",
}

# Fuentes de información que pueden utilizarse para responder.
FUENTES = {
    "institucion",
    "cursos",
    "inscripciones",
    "calendario",
    "certificaciones",
}

# Estados que indican que una consulta ya fue procesada.
ESTADOS_FINALES = {"resolved", "needs_review"}


def normalizar_pregunta(pregunta):
    """Prepara una pregunta para compararla con otras."""

    # Ignoramos diferencias entre mayúsculas, minúsculas
    # y espacios repetidos.
    return " ".join(pregunta.casefold().split())


def buscar_pregunta_repetida(pregunta, estados):
    """Busca si una pregunta ya fue procesada con otro identificador."""

    pregunta_normalizada = normalizar_pregunta(pregunta)

    for identificador, resultado in estados.items():

        if not isinstance(resultado, dict):
            continue

        # Solo comparamos consultas que ya fueron procesadas.
        if resultado.get("status") not in ESTADOS_FINALES:
            continue

        pregunta_guardada = resultado.get("question")

        if not isinstance(pregunta_guardada, str):
            continue

        # Comparamos el contenido y no el nombre del archivo.
        if normalizar_pregunta(pregunta_guardada) == pregunta_normalizada:
            return identificador

    return None


def cargar_configuracion(ruta_configuracion):
    """Carga y comprueba la configuración del procesador."""

    try:
        with ruta_configuracion.open("r", encoding="utf-8") as archivo:
            configuracion = json.load(archivo)

    except FileNotFoundError as exc:
        raise ValueError(
            f"No se encontró el archivo de configuración: {ruta_configuracion}"
        ) from exc

    except json.JSONDecodeError as exc:
        raise ValueError("El archivo de configuración contiene JSON inválido") from exc

    if not isinstance(configuracion, dict):
        raise ValueError("La configuración debe ser un objeto JSON")

    url_webhook = configuracion.get("webhook_url")
    carpeta_entrada = configuracion.get("inbox_dir")
    archivo_estado = configuracion.get("state_file")

    if not all(
        isinstance(valor, str) and valor.strip()
        for valor in (url_webhook, carpeta_entrada, archivo_estado)
    ):
        raise ValueError(
            "La configuración debe incluir webhook_url, inbox_dir "
            "y state_file con valores de texto no vacíos"
        )

    directorio_base = ruta_configuracion.parent

    return (
        url_webhook,
        (directorio_base / carpeta_entrada).resolve(),
        (directorio_base / archivo_estado).resolve(),
    )


def cargar_estado(ruta_estado):
    """Carga los resultados anteriores sin sobrescribir archivos corruptos."""

    if not ruta_estado.exists():
        return {}

    try:
        with ruta_estado.open("r", encoding="utf-8") as archivo:
            estados = json.load(archivo)

    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError(
            f"El archivo de estado está corrupto: {ruta_estado}"
        ) from exc

    if not isinstance(estados, dict):
        raise ValueError("El archivo de estado debe contener un objeto JSON")

    return estados


def guardar_estado(ruta_estado, estados):
    """Guarda los resultados mediante un archivo temporal."""

    ruta_estado.parent.mkdir(parents=True, exist_ok=True)

    ruta_temporal = ruta_estado.with_name(ruta_estado.name + ".tmp")

    try:
        with ruta_temporal.open("w", encoding="utf-8") as archivo:
            json.dump(estados, archivo, ensure_ascii=False, indent=2)
            archivo.write("\n")

        ruta_temporal.replace(ruta_estado)

    except OSError:
        if ruta_temporal.exists():
            ruta_temporal.unlink()
        raise


def validar_respuesta(respuesta, identificador):
    """Comprueba que la respuesta de n8n respete la especificación técnica."""

    if not isinstance(respuesta, dict):
        raise ValueError("La respuesta debe ser un objeto JSON")

    campos_requeridos = {
        "id",
        "category",
        "status",
        "answer",
        "reason",
        "sources",
    }

    if not campos_requeridos.issubset(respuesta):
        raise ValueError("La respuesta no contiene todos los campos requeridos")

    if respuesta["id"] != identificador:
        raise ValueError("El identificador de la respuesta no coincide")

    categoria = respuesta["category"]

    if not isinstance(categoria, str) or categoria not in CATEGORIAS:
        raise ValueError("La categoría recibida no es válida")

    estado = respuesta["status"]

    if not isinstance(estado, str) or estado not in ESTADOS_FINALES:
        raise ValueError("El estado recibido no es válido")

    fuentes = respuesta["sources"]

    if not isinstance(fuentes, list):
        raise ValueError("El campo sources debe ser una lista")

    if any(
        not isinstance(fuente, str) or fuente not in FUENTES
        for fuente in fuentes
    ):
        raise ValueError("La respuesta contiene fuentes no válidas")

    if len(fuentes) != len(set(fuentes)):
        raise ValueError("La lista de fuentes contiene duplicados")

    if estado == "resolved":
        respuesta_texto = respuesta["answer"]

        if not isinstance(respuesta_texto, str) or not respuesta_texto.strip():
            raise ValueError("Una respuesta resolved necesita answer no vacío")

        if respuesta["reason"] is not None:
            raise ValueError("Una respuesta resolved debe tener reason null")

        if not fuentes:
            raise ValueError("Una respuesta resolved necesita al menos una fuente")

    elif estado == "needs_review":
        motivo = respuesta["reason"]

        if respuesta["answer"] is not None:
            raise ValueError("Una respuesta needs_review debe tener answer null")

        if not isinstance(motivo, str) or not motivo.strip():
            raise ValueError(
                "Una respuesta needs_review necesita una explicación"
            )

    return respuesta


def registrar_error(estados, identificador, motivo):
    """Registra un fallo técnico sin modificar otros resultados."""

    estados[identificador] = {
        "id": identificador,
        "status": "error",
        "reason": str(motivo),
    }


def procesar_consultas(url_webhook, carpeta_entrada, ruta_estado, estados):
    """Procesa las consultas pendientes y conserva sus resultados."""

    if not carpeta_entrada.is_dir():
        raise ValueError(
            f"No existe la carpeta de consultas: {carpeta_entrada}"
        )

    archivos_consulta = sorted(carpeta_entrada.glob("*.txt"))

    if not archivos_consulta:
        print("No hay consultas para procesar.")
        return False

    hubo_errores = False

    for archivo_consulta in archivos_consulta:

        # Obtenemos el identificador a partir del nombre del archivo.
        identificador = archivo_consulta.stem

        # Buscamos si ya existe un resultado anterior para ese archivo.
        estado_anterior = estados.get(identificador, {})

        # Si ya tiene un estado final, no lo procesamos nuevamente.
        if (
            isinstance(estado_anterior, dict)
            and estado_anterior.get("status") in ESTADOS_FINALES
        ):
            print(f"[OMITIDA] {identificador}: ya está finalizada.")
            continue

        try:
            # Leemos el contenido del archivo.
            pregunta = archivo_consulta.read_text(
                encoding="utf-8"
            ).strip()

            # No enviamos consultas vacías al Webhook.
            if not pregunta:
                raise ValueError("El archivo de consulta está vacío")

            # Comprobamos si la misma pregunta ya fue procesada
            # con otro nombre de archivo.
            identificador_repetido = buscar_pregunta_repetida(
                pregunta,
                estados,
            )

            # Si encontramos una pregunta repetida, la omitimos.
            if identificador_repetido is not None:
                print(
                    f"[OMITIDA] {identificador}: "
                    f"la misma pregunta ya existe como "
                    f"{identificador_repetido}."
                )
                continue

            # Preparamos los datos con el formato que espera n8n.
            datos = {
                "id": identificador,
                "question": pregunta,
            }

            print(f"[PROCESANDO] {identificador}")

            # Enviamos la consulta al Webhook y recibimos su respuesta.
            respuesta = call_n8n(url_webhook, datos)

            # Validamos la respuesta recibida.
            respuesta_validada = validar_respuesta(
                respuesta,
                identificador,
            )

            # Guardamos también el texto original de la pregunta
            # para poder detectar duplicados en futuras ejecuciones.
            respuesta_validada["question"] = pregunta

            # Guardamos el resultado en el diccionario.
            estados[identificador] = respuesta_validada

            print(
                f"[CORRECTO] {identificador}: "
                f"{respuesta_validada['status']}"
            )

        except (OSError, UnicodeError, WebhookError, ValueError) as exc:

            # Registramos el error sin eliminar otros resultados.
            registrar_error(estados, identificador, exc)
            hubo_errores = True

            print(
                f"[ERROR] {identificador}: {exc}",
                file=sys.stderr,
            )

        # Guardamos el estado actualizado después de cada consulta.
        guardar_estado(ruta_estado, estados)

    return hubo_errores


def main():
    """Punto de entrada principal del programa."""

    directorio_proyecto = Path(__file__).resolve().parent

    ruta_configuracion = directorio_proyecto / "config.json"

    try:
        # Cargamos la configuración.
        url_webhook, carpeta_entrada, ruta_estado = cargar_configuracion(
            ruta_configuracion
        )

        # Recuperamos los resultados anteriores.
        estados = cargar_estado(ruta_estado)

        # Procesamos las consultas pendientes.
        hubo_errores = procesar_consultas(
            url_webhook,
            carpeta_entrada,
            ruta_estado,
            estados,
        )

        return 1 if hubo_errores else 0

    except (OSError, ValueError) as exc:
        print(f"Error del procesador: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
