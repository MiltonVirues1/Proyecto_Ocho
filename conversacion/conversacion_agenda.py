from agenda.database import (
    agregar_tarea,
    obtener_tareas,
    borrar_tarea,
    marcar_tarea
)

from datetime import datetime


# =====================================
# ESTADO GLOBAL DE CONVERSACION
# =====================================

estado_conversacion = None
datos_temporales = {}
tareas_en_contexto = []


# =====================================
# TRADUCTOR BASICO DE NUMEROS
# =====================================

NUMEROS = {
    "uno": 1,
    "dos": 2,
    "tres": 3,
    "cuatro": 4,
    "cinco": 5,
    "seis": 6,
    "siete": 7,
    "ocho": 8,
    "nueve": 9,
    "diez": 10,
    "once": 11,
    "doce": 12,
    "trece": 13,
    "catorce": 14,
    "quince": 15,
    "dieciseis": 16,
    "dieciséis": 16,
    "diecisiete": 17,
    "dieciocho": 18,
    "diecinueve": 19,
    "veinte": 20,
    "veintiuno": 21,
    "veintidos": 22,
    "veintidós": 22,
    "veintitres": 23,
    "veintitrés": 23,
    "veinticuatro": 24,
    "veinticinco": 25,
    "veintiseis": 26,
    "veintiséis": 26,
    "veintisiete": 27,
    "veintiocho": 28,
    "veintinueve": 29,
    "treinta": 30,
    "treinta y uno": 31
}


def convertir_a_numero(texto):
    texto = texto.strip().lower()

    if texto.isdigit():
        return int(texto)

    return NUMEROS.get(texto)


# =====================================
# FUNCIONES AUXILIARES
# =====================================

def limpiar_estado():
    global estado_conversacion, datos_temporales, tareas_en_contexto
    estado_conversacion = None
    datos_temporales = {}
    tareas_en_contexto = []


def construir_fecha_actual_con_mes_y_dia(mes, dia):
    anio = datetime.now().year
    return f"{anio}-{mes}-{dia}"


def leer_tareas_en_lista(tareas):
    if not tareas:
        return "No hay tareas para esa fecha."

    partes = [f"Encontré {len(tareas)} tareas."]
    pendientes = 0

    for numero, tarea in enumerate(tareas, start=1):
        _, titulo, completada = tarea
        partes.append(f"Tarea {numero}: {titulo}.")
        if completada == 0:
            pendientes += 1

    partes.append(f"Quedan {pendientes} tareas pendientes.")
    return " ".join(partes)


def cargar_tareas_de_fecha_en_contexto(mes, dia):
    global tareas_en_contexto

    fecha = construir_fecha_actual_con_mes_y_dia(mes, dia)
    tareas = obtener_tareas(fecha)
    tareas_en_contexto = tareas

    return tareas


# =====================================
# INICIO DE FLUJOS
# =====================================

def iniciar_agregar_tarea():
    global estado_conversacion, datos_temporales, tareas_en_contexto

    estado_conversacion = "agregar_esperando_mes"
    datos_temporales = {}
    tareas_en_contexto = []

    return "Decime el mes."


def iniciar_completar_tarea():
    global estado_conversacion, datos_temporales, tareas_en_contexto

    estado_conversacion = "completar_esperando_mes"
    datos_temporales = {}
    tareas_en_contexto = []

    return "Decime el mes de la tarea que querés completar."


def iniciar_borrar_tarea():
    global estado_conversacion, datos_temporales, tareas_en_contexto

    estado_conversacion = "borrar_esperando_mes"
    datos_temporales = {}
    tareas_en_contexto = []

    return "Decime el mes de la tarea que querés borrar."


# =====================================
# MANEJO DE CONVERSACION
# =====================================

def manejar_conversacion(texto):
    global estado_conversacion, datos_temporales, tareas_en_contexto

    texto = texto.strip().lower()

    # ---------------------------------
    # AGREGAR TAREA
    # ---------------------------------

    if estado_conversacion == "agregar_esperando_mes":
        mes_num = convertir_a_numero(texto)

        if mes_num is None:
            return "No entendí el mes. Decímelo de nuevo."

        if mes_num < 1 or mes_num > 12:
            return "El mes tiene que estar entre uno y doce."

        datos_temporales["mes"] = str(mes_num).zfill(2)
        estado_conversacion = "agregar_esperando_dia"
        return "Decime el día."

    elif estado_conversacion == "agregar_esperando_dia":
        dia_num = convertir_a_numero(texto)

        if dia_num is None:
            return "No entendí el día. Decímelo de nuevo."

        if dia_num < 1 or dia_num > 31:
            return "El día tiene que estar entre uno y treinta y uno."

        datos_temporales["dia"] = str(dia_num).zfill(2)
        estado_conversacion = "agregar_esperando_titulo"
        return "Decime el nombre de la tarea."

    elif estado_conversacion == "agregar_esperando_titulo":
        datos_temporales["titulo"] = texto
        estado_conversacion = "agregar_esperando_confirmacion"
        return f'Entendí: {texto}. ¿Está bien?'

    elif estado_conversacion == "agregar_esperando_confirmacion":
        if texto in ["si", "sí", "correcto", "esta bien", "está bien"]:
            fecha = construir_fecha_actual_con_mes_y_dia(
                datos_temporales["mes"],
                datos_temporales["dia"]
            )
            titulo = datos_temporales["titulo"]

            agregar_tarea(fecha, titulo)
            limpiar_estado()
            return "Tarea agregada correctamente."

        elif texto in ["no", "incorrecto", "esta mal", "está mal"]:
            estado_conversacion = "agregar_esperando_titulo"
            return "Decime de nuevo el nombre de la tarea."

        else:
            return "Respondeme si o no."

    # ---------------------------------
    # COMPLETAR TAREA
    # ---------------------------------

    elif estado_conversacion == "completar_esperando_mes":
        mes_num = convertir_a_numero(texto)

        if mes_num is None:
            return "No entendí el mes. Decímelo de nuevo."

        if mes_num < 1 or mes_num > 12:
            return "El mes tiene que estar entre uno y doce."

        datos_temporales["mes"] = str(mes_num).zfill(2)
        estado_conversacion = "completar_esperando_dia"
        return "Decime el día."

    elif estado_conversacion == "completar_esperando_dia":
        dia_num = convertir_a_numero(texto)

        if dia_num is None:
            return "No entendí el día. Decímelo de nuevo."

        if dia_num < 1 or dia_num > 31:
            return "El día tiene que estar entre uno y treinta y uno."

        datos_temporales["dia"] = str(dia_num).zfill(2)

        tareas = cargar_tareas_de_fecha_en_contexto(
            datos_temporales["mes"],
            datos_temporales["dia"]
        )

        if not tareas:
            limpiar_estado()
            return "No encontré tareas para esa fecha."

        estado_conversacion = "completar_esperando_numero"
        lectura = leer_tareas_en_lista(tareas)
        return lectura + " Decime qué número de tarea querés marcar como completada."

    elif estado_conversacion == "completar_esperando_numero":
        numero = convertir_a_numero(texto)

        if numero is None:
            return "No entendí el número de tarea. Decímelo de nuevo."

        if numero < 1 or numero > len(tareas_en_contexto):
            return "Ese número de tarea no existe. Decímelo de nuevo."

        tarea_elegida = tareas_en_contexto[numero - 1]
        tarea_id, titulo, completada = tarea_elegida

        marcar_tarea(tarea_id, 1)
        limpiar_estado()
        return f"La tarea {numero}, {titulo}, fue marcada como completada."

    # ---------------------------------
    # BORRAR TAREA
    # ---------------------------------

    elif estado_conversacion == "borrar_esperando_mes":
        mes_num = convertir_a_numero(texto)

        if mes_num is None:
            return "No entendí el mes. Decímelo de nuevo."

        if mes_num < 1 or mes_num > 12:
            return "El mes tiene que estar entre uno y doce."

        datos_temporales["mes"] = str(mes_num).zfill(2)
        estado_conversacion = "borrar_esperando_dia"
        return "Decime el día."

    elif estado_conversacion == "borrar_esperando_dia":
        dia_num = convertir_a_numero(texto)

        if dia_num is None:
            return "No entendí el día. Decímelo de nuevo."

        if dia_num < 1 or dia_num > 31:
            return "El día tiene que estar entre uno y treinta y uno."

        datos_temporales["dia"] = str(dia_num).zfill(2)

        tareas = cargar_tareas_de_fecha_en_contexto(
            datos_temporales["mes"],
            datos_temporales["dia"]
        )

        if not tareas:
            limpiar_estado()
            return "No encontré tareas para esa fecha."

        estado_conversacion = "borrar_esperando_numero"
        lectura = leer_tareas_en_lista(tareas)
        return lectura + " Decime qué número de tarea querés borrar."

    elif estado_conversacion == "borrar_esperando_numero":
        numero = convertir_a_numero(texto)

        if numero is None:
            return "No entendí el número de tarea. Decímelo de nuevo."

        if numero < 1 or numero > len(tareas_en_contexto):
            return "Ese número de tarea no existe. Decímelo de nuevo."

        tarea_elegida = tareas_en_contexto[numero - 1]
        tarea_id, titulo, completada = tarea_elegida

        borrar_tarea(tarea_id)
        limpiar_estado()
        return f"La tarea {numero}, {titulo}, fue borrada correctamente."

    return None
