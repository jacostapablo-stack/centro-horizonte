
#!/usr/bin/env python3
"""Procesador de consultas del Centro Horizonte."""

import json
import sys
from pathlib import Path

from http_client import WebhookError, call_n8n


CATEGORIAS = {
    "institucion",
    "cursos",
    "inscripciones",
    "horarios",
    "calendario",
    "certificaciones",
    "fuera_de_alcance",
}

FUENTES = {
    "institucion",
    "cursos",
    "inscripciones",
    "calendario",
    "certificaciones",
}

ESTADOS_FINALES = {"resolved", "needs_review"}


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
        identificador = archivo_consulta.stem
        estado_anterior = estados.get(identificador, {})

        if (
            isinstance(estado_anterior, dict)
            and estado_anterior.get("status") in ESTADOS_FINALES
        ):
            print(f"[OMITIDA] {identificador}: ya está finalizada.")
            continue

        try:
            pregunta = archivo_consulta.read_text(
                encoding="utf-8"
            ).strip()

            if not pregunta:
                raise ValueError("El archivo de consulta está vacío")

            datos = {
                "id": identificador,
                "question": pregunta,
            }

            print(f"[PROCESANDO] {identificador}")

            respuesta = call_n8n(url_webhook, datos)
            respuesta_validada = validar_respuesta(respuesta, identificador)

            estados[identificador] = respuesta_validada

            print(
                f"[CORRECTO] {identificador}: "
                f"{respuesta_validada['status']}"
            )

        except (OSError, UnicodeError, WebhookError, ValueError) as exc:
            registrar_error(estados, identificador, exc)
            hubo_errores = True

            print(
                f"[ERROR] {identificador}: {exc}",
                file=sys.stderr,
            )

        guardar_estado(ruta_estado, estados)

    return hubo_errores


def main():
    """Punto de entrada principal del programa."""
    directorio_proyecto = Path(__file__).resolve().parent
    ruta_configuracion = directorio_proyecto / "config.json"

    try:
        url_webhook, carpeta_entrada, ruta_estado = cargar_configuracion(
            ruta_configuracion
        )

        estados = cargar_estado(ruta_estado)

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
