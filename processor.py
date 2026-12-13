#!/usr/bin/env python3
"""Procesador de consultas del Centro Horizonte."""

# Importamos las herramientas necesarias para trabajar con JSON,
# mostrar mensajes y manejar rutas de archivos y carpetas.
import json
import sys
from pathlib import Path
from copy import deepcopy

# Importamos la función que se comunica con n8n
# y la excepción que informa si ocurre un error en el Webhook.
from http_client import WebhookError, call_n8n


# Categorías permitidas para clasificar las consultas.
# La respuesta de n8n debe utilizar una de estas categorías.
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
# Estas fuentes deben coincidir con las secciones de la base de conocimiento.
FUENTES = {
    "institucion",
    "cursos",
    "inscripciones",
    "calendario",
    "certificaciones",
}

# Estados que indican que una consulta ya fue procesada.
# Las consultas con estos estados no deben enviarse nuevamente a n8n.
ESTADOS_FINALES = {"resolved", "needs_review"}


def cargar_configuracion(ruta_configuracion):
    """Carga y comprueba la configuración del procesador."""

    # Abrimos el archivo de configuración y leemos su contenido JSON.
    try:
        with ruta_configuracion.open("r", encoding="utf-8") as archivo:
            configuracion = json.load(archivo)

    # Informamos si el archivo de configuración no existe.
    except FileNotFoundError as exc:
        raise ValueError(
            f"No se encontró el archivo de configuración: {ruta_configuracion}"
        ) from exc

    # Informamos si el contenido del archivo no tiene un formato JSON válido.
    except json.JSONDecodeError as exc:
        raise ValueError("El archivo de configuración contiene JSON inválido") from exc

    # Comprobamos que la configuración sea un objeto JSON.
    if not isinstance(configuracion, dict):
        raise ValueError("La configuración debe ser un objeto JSON")

    # Obtenemos los tres datos necesarios para ejecutar el procesador.
    url_webhook = configuracion.get("webhook_url")
    carpeta_entrada = configuracion.get("inbox_dir")
    archivo_estado = configuracion.get("state_file")

    # Comprobamos que los tres valores existan y sean textos no vacíos.
    if not all(
        isinstance(valor, str) and valor.strip()
        for valor in (url_webhook, carpeta_entrada, archivo_estado)
    ):
        raise ValueError(
            "La configuración debe incluir webhook_url, inbox_dir "
            "y state_file con valores de texto no vacíos"
        )

    # Tomamos la carpeta donde se encuentra el archivo de configuración
    # como punto de referencia para construir las rutas del proyecto.
    directorio_base = ruta_configuracion.parent

    # Devolvemos la URL del Webhook y las rutas completas
    # de la carpeta de consultas y del archivo de estado.
    return (
        url_webhook,
        (directorio_base / carpeta_entrada).resolve(),
        (directorio_base / archivo_estado).resolve(),
    )


def cargar_estado(ruta_estado):
    """Carga los resultados anteriores sin sobrescribir archivos corruptos."""

    # Si todavía no existe un archivo de estado, comenzamos con un
    # diccionario vacío porque aún no hay resultados guardados.
    if not ruta_estado.exists():
        return {}

    # Abrimos el archivo y recuperamos los resultados anteriores.
    try:
        with ruta_estado.open("r", encoding="utf-8") as archivo:
            estados = json.load(archivo)

    # Si el archivo contiene JSON inválido o texto que no puede
    # interpretarse correctamente, informamos del problema.
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError(
            f"El archivo de estado está corrupto: {ruta_estado}"
        ) from exc

    # Comprobamos que los resultados estén almacenados en un objeto JSON.
    if not isinstance(estados, dict):
        raise ValueError("El archivo de estado debe contener un objeto JSON")

    # Devolvemos los resultados anteriores para conservarlos.
    return estados


def guardar_estado(ruta_estado, estados):
    """Guarda los resultados mediante un archivo temporal."""

    # Creamos la carpeta de destino si todavía no existe.
    ruta_estado.parent.mkdir(parents=True, exist_ok=True)

    # Creamos una ruta temporal para guardar los datos antes
    # de reemplazar el archivo de estado definitivo.
    ruta_temporal = ruta_estado.with_name(ruta_estado.name + ".tmp")

    try:
        # Escribimos todos los resultados en el archivo temporal.
        # ensure_ascii=False permite conservar correctamente los acentos
        # y otros caracteres del idioma español.
        with ruta_temporal.open("w", encoding="utf-8") as archivo:
            json.dump(estados, archivo, ensure_ascii=False, indent=2)
            archivo.write("\n")

        # Reemplazamos el archivo anterior por el temporal.
        # Esto evita dejar un archivo de estado parcialmente escrito.
        ruta_temporal.replace(ruta_estado)

    # Si ocurre un error al guardar, intentamos eliminar el temporal
    # y volvemos a informar del error.
    except OSError:
        if ruta_temporal.exists():
            ruta_temporal.unlink()
        raise


def validar_respuesta(respuesta, identificador):
    """Comprueba que la respuesta de n8n respete la especificación técnica."""

    # La respuesta recibida debe ser un objeto JSON.
    if not isinstance(respuesta, dict):
        raise ValueError("La respuesta debe ser un objeto JSON")

    # Definimos los seis campos obligatorios de la respuesta.
    campos_requeridos = {
        "id",
        "category",
        "status",
        "answer",
        "reason",
        "sources",
    }

    # Comprobamos que estén presentes todos los campos obligatorios.
    if not campos_requeridos.issubset(respuesta):
        raise ValueError("La respuesta no contiene todos los campos requeridos")

    # Verificamos que el identificador recibido coincida
    # con el identificador de la consulta enviada.
    if respuesta["id"] != identificador:
        raise ValueError("El identificador de la respuesta no coincide")

    # Comprobamos que la categoría recibida esté permitida.
    categoria = respuesta["category"]

    if not isinstance(categoria, str) or categoria not in CATEGORIAS:
        raise ValueError("La categoría recibida no es válida")

    # Comprobamos que el estado sea uno de los dos estados finales permitidos.
    estado = respuesta["status"]

    if not isinstance(estado, str) or estado not in ESTADOS_FINALES:
        raise ValueError("El estado recibido no es válido")

    # Comprobamos que las fuentes estén representadas mediante una lista.
    fuentes = respuesta["sources"]

    if not isinstance(fuentes, list):
        raise ValueError("El campo sources debe ser una lista")

    # Verificamos que todas las fuentes pertenezcan a las permitidas.
    if any(
        not isinstance(fuente, str) or fuente not in FUENTES
        for fuente in fuentes
    ):
        raise ValueError("La respuesta contiene fuentes no válidas")

    # Evitamos que una misma fuente aparezca más de una vez.
    if len(fuentes) != len(set(fuentes)):
        raise ValueError("La lista de fuentes contiene duplicados")

    # Si la consulta fue resuelta, debe tener una respuesta no vacía,
    # el motivo debe ser null y debe existir al menos una fuente.
    if estado == "resolved":
        respuesta_texto = respuesta["answer"]

        if not isinstance(respuesta_texto, str) or not respuesta_texto.strip():
            raise ValueError("Una respuesta resolved necesita answer no vacío")

        if respuesta["reason"] is not None:
            raise ValueError("Una respuesta resolved debe tener reason null")

        if not fuentes:
            raise ValueError("Una respuesta resolved necesita al menos una fuente")

    # Si la consulta necesita revisión, no debe incluir una respuesta
    # y debe explicar por qué necesita intervención.
    elif estado == "needs_review":
        motivo = respuesta["reason"]

        if respuesta["answer"] is not None:
            raise ValueError("Una respuesta needs_review debe tener answer null")

        if not isinstance(motivo, str) or not motivo.strip():
            raise ValueError(
                "Una respuesta needs_review necesita una explicación"
            )

    # Si todas las comprobaciones son correctas, devolvemos la respuesta.
    return respuesta


def registrar_error(estados, identificador, motivo):
    """Registra un fallo técnico sin modificar otros resultados."""

    # Guardamos el identificador, el estado de error y su explicación.
    # Esto permite volver a intentar procesar esta consulta posteriormente.
    estados[identificador] = {
        "id": identificador,
        "status": "error",
        "reason": str(motivo),
    }


# NUEVA FUNCIÓN: normaliza las preguntas antes de compararlas.
def normalizar_pregunta(pregunta):
    """Ignora diferencias de mayúsculas y espacios al comparar preguntas."""

    return " ".join(pregunta.casefold().split())


# NUEVA FUNCIÓN: busca una pregunta igual entre los resultados anteriores.
def buscar_pregunta_repetida(pregunta, estados):
    """Devuelve el resultado de una pregunta igual que ya fue procesada."""

    pregunta_normalizada = normalizar_pregunta(pregunta)

    for resultado in estados.values():

        # Solo comparamos resultados finalizados que tengan una pregunta guardada.
        if (
            isinstance(resultado, dict)
            and resultado.get("status") in ESTADOS_FINALES
            and isinstance(resultado.get("question"), str)
        ):
            if normalizar_pregunta(resultado["question"]) == pregunta_normalizada:
                return resultado

    return None


def procesar_consultas(url_webhook, carpeta_entrada, ruta_estado, estados):
    """Procesa las consultas pendientes y conserva sus resultados."""

    # Comprobamos que exista la carpeta donde están las consultas.
    if not carpeta_entrada.is_dir():
        raise ValueError(
            f"No existe la carpeta de consultas: {carpeta_entrada}"
        )

    # Buscamos todos los archivos de texto y los ordenamos por nombre.
    archivos_consulta = sorted(carpeta_entrada.glob("*.txt"))

    # Si no encontramos consultas, informamos y terminamos esta ejecución.
    if not archivos_consulta:
        print("No hay consultas para procesar.")
        return False

    # Esta variable permite saber si ocurrió algún error durante el proceso.
    hubo_errores = False

    # Recorremos uno por uno todos los archivos de consultas encontrados.
    for archivo_consulta in archivos_consulta:

        try:
            # Leemos el contenido del archivo como texto.
            # Cada línea del archivo representa una pregunta independiente.
            contenido = archivo_consulta.read_text(encoding="utf-8")

        # Capturamos errores de lectura o codificación del archivo.
        except (OSError, UnicodeError) as exc:
            identificador = f"{archivo_consulta.stem}_001"
            registrar_error(estados, identificador, exc)
            hubo_errores = True
            guardar_estado(ruta_estado, estados)

            print(
                f"[ERROR] {identificador}: {exc}",
                file=sys.stderr,
            )
            continue

        # Separamos el contenido en líneas para procesar cada pregunta.
        preguntas = contenido.splitlines()

        # Si el archivo está vacío, generamos una pregunta vacía
        # para registrar el error correspondiente.
        if not preguntas:
            preguntas = [""]

        # Procesamos cada línea como una consulta independiente.
        for numero_linea, pregunta_original in enumerate(preguntas, start=1):

            # Creamos un identificador con el nombre del archivo
            # y el número de línea de la pregunta.
            # Por ejemplo: consultas.txt -> consultas_001.
            identificador = f"{archivo_consulta.stem}_{numero_linea:03d}"

            # Buscamos si ya existe un resultado anterior para ese identificador.
            estado_anterior = estados.get(identificador, {})

            # Si la consulta ya tiene un estado final, no la procesamos nuevamente.
            # Los estados error no se incluyen porque deben poder reintentarse.
            if (
                isinstance(estado_anterior, dict)
                and estado_anterior.get("status") in ESTADOS_FINALES
            ):
                print(f"[OMITIDA] {identificador}: ya está finalizada.")
                continue

            try:
                # Eliminamos los espacios y saltos de línea innecesarios
                # de los extremos de la pregunta.
                pregunta = pregunta_original.strip()

                # No enviamos consultas vacías al Webhook.
                if not pregunta:
                    raise ValueError("La pregunta está vacía")

                # Buscamos si la misma pregunta ya fue procesada,
                # aunque se encuentre guardada con otro identificador.
                resultado_anterior = buscar_pregunta_repetida(
                    pregunta,
                    estados,
                )

                if resultado_anterior is not None:

                    # Copiamos el resultado anterior sin modificar el original.
                    resultado_copiado = deepcopy(resultado_anterior)

                    # Actualizamos el identificador y el texto de la pregunta.
                    resultado_copiado["id"] = identificador
                    resultado_copiado["question"] = pregunta

                    # Guardamos el resultado reutilizado sin llamar a n8n.
                    estados[identificador] = resultado_copiado

                    print(
                        f"[DUPLICADA] {identificador}: "
                        "se reutilizó un resultado anterior."
                    )

                else:
                    # Preparamos los datos con el formato que espera n8n.
                    datos = {
                        "id": identificador,
                        "question": pregunta,
                    }

                    # Informamos qué consulta estamos procesando.
                    print(f"[PROCESANDO] {identificador}")

                    # Enviamos la consulta al Webhook y recibimos su respuesta.
                    respuesta = call_n8n(url_webhook, datos)

                    # Comprobamos que la respuesta recibida cumpla las reglas
                    # establecidas en la especificación técnica.
                    respuesta_validada = validar_respuesta(
                        respuesta,
                        identificador,
                    )

                    # Guardamos también el texto de la pregunta
                    # para poder detectar duplicados en futuras ejecuciones.
                    respuesta_validada["question"] = pregunta

                    # Si la respuesta es válida, la guardamos en el diccionario.
                    estados[identificador] = respuesta_validada

                    # Informamos que el procesamiento terminó correctamente.
                    print(
                        f"[CORRECTO] {identificador}: "
                        f"{respuesta_validada['status']}"
                    )

            # Capturamos errores de lectura, codificación, comunicación
            # con n8n o validación de la respuesta.
            except (OSError, UnicodeError, WebhookError, ValueError) as exc:

                # Registramos el error sin eliminar los resultados de otras consultas.
                registrar_error(estados, identificador, exc)
                hubo_errores = True

                # Mostramos el error por la salida estándar de errores.
                print(
                    f"[ERROR] {identificador}: {exc}",
                    file=sys.stderr,
                )

            # Después de procesar cada pregunta, guardamos el estado actualizado.
            # Así se conservan los resultados aunque otra pregunta falle después.
            guardar_estado(ruta_estado, estados)

    # Devolvemos True si ocurrió algún error y False si no hubo errores.
    return hubo_errores


def main():
    """Punto de entrada principal del programa."""

    # Obtenemos la ubicación de la carpeta donde está processor.py.
    directorio_proyecto = Path(__file__).resolve().parent

    # Construimos la ruta del archivo de configuración del proyecto.
    ruta_configuracion = directorio_proyecto / "config.json"

    try:
        # Cargamos la configuración y obtenemos la URL del Webhook,
        # la carpeta de consultas y la ruta del archivo de estado.
        url_webhook, carpeta_entrada, ruta_estado = cargar_configuracion(
            ruta_configuracion
        )

        # Recuperamos los resultados guardados en ejecuciones anteriores.
        estados = cargar_estado(ruta_estado)

        # Procesamos las consultas pendientes utilizando la configuración
        # y los resultados anteriores.
        hubo_errores = procesar_consultas(
            url_webhook,
            carpeta_entrada,
            ruta_estado,
            estados,
        )

        # Devolvemos 1 si hubo errores o 0 si el proceso terminó correctamente.
        return 1 if hubo_errores else 0

    # Capturamos errores generales de configuración, archivos o persistencia.
    except (OSError, ValueError) as exc:
        print(f"Error del procesador: {exc}", file=sys.stderr)
        return 1


# Esta condición permite ejecutar main() únicamente cuando
# processor.py se ejecuta directamente, y no cuando se importa desde otro archivo.
if __name__ == "__main__":
    sys.exit(main())
