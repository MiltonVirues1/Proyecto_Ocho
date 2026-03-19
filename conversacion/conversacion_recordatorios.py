from datetime import datetime
from agenda.database import (
    agregar_recordatorio,
    obtener_recordatorios_por_fecha,
    borrar_recordatorio,
    editar_recordatorio
)

estado_conversacion = None
datos_temporales = {}
recordatorios_en_contexto = []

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
HORAS = {
    "cero": 0,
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
    "veintitrés": 23
}

MINUTOS = {
    "cero": 0,
    "cinco": 5,
    "diez": 10,
    "quince": 15,
    "veinte": 20,
    "veinticinco": 25,
    "treinta": 30,
    "treinta y cinco": 35,
    "cuarenta": 40,
    "cuarenta y cinco": 45,
    "cincuenta": 50,
    "cincuenta y cinco": 55
}


def parsear_hora(texto):
    texto = texto.strip().lower()

    # Caso 1: formato 18:30
    if ":" in texto:
        try:
            hora, minuto = texto.split(":")
            hora = int(hora)
            minuto = int(minuto)

            if 0 <= hora <= 23 and 0 <= minuto <= 59:
                return f"{hora:02d}:{minuto:02d}"
        except:
            return None

    # Caso 2: "ocho y media"
    if texto.endswith(" y media"):
        base = texto.replace(" y media", "").strip()
        if base in HORAS:
            return f"{HORAS[base]:02d}:30"

    # Caso 3: "ocho" → 08:00
    if texto in HORAS:
        return f"{HORAS[texto]:02d}:00"

    # Caso 4: "ocho treinta" / "veinte treinta"
    partes = texto.split()
    if len(partes) >= 2:
        hora_txt = partes[0]
        minuto_txt = " ".join(partes[1:])

        if hora_txt in HORAS and minuto_txt in MINUTOS:
            return f"{HORAS[hora_txt]:02d}:{MINUTOS[minuto_txt]:02d}"

    return None

def validar_hora(texto):
    try:
        hora, minuto = texto.split(":")
        hora = int(hora)
        minuto = int(minuto)

        if 0 <= hora <= 23 and 0 <= minuto <= 59:
            return True

    except:
        pass

    return False

def convertir_a_numero(texto):
    texto = texto.strip().lower()

    if texto.isdigit():
        return int(texto)

    return NUMEROS.get(texto)


def limpiar_estado():
    global estado_conversacion, datos_temporales, recordatorios_en_contexto
    estado_conversacion = None
    datos_temporales = {}
    recordatorios_en_contexto = []


def construir_fecha_actual_con_mes_y_dia(mes, dia):
    anio = datetime.now().year
    return f"{anio}-{mes}-{dia}"


def leer_recordatorios_en_lista(recordatorios):
    if not recordatorios:
        return "No hay recordatorios para esa fecha."

    partes = [f"Encontré {len(recordatorios)} recordatorios."]

    for numero, recordatorio in enumerate(recordatorios, start=1):
        _, titulo, fecha, hora, cumplido = recordatorio
        partes.append(f"Recordatorio {numero}: {titulo}, a las {hora}.")

    return " ".join(partes)


def cargar_recordatorios_de_fecha_en_contexto(mes, dia):
    global recordatorios_en_contexto

    fecha = construir_fecha_actual_con_mes_y_dia(mes, dia)
    recordatorios = obtener_recordatorios_por_fecha(fecha)
    recordatorios_en_contexto = recordatorios

    return recordatorios


# -----------------------------
# INICIO DE FLUJOS
# -----------------------------

def iniciar_agregar_recordatorio():
    global estado_conversacion, datos_temporales, recordatorios_en_contexto

    estado_conversacion = "agregar_recordatorio_esperando_mes"
    datos_temporales = {}
    recordatorios_en_contexto = []

    return "Decime el mes del recordatorio."


def iniciar_leer_recordatorios():
    global estado_conversacion, datos_temporales, recordatorios_en_contexto

    estado_conversacion = "leer_recordatorio_esperando_mes"
    datos_temporales = {}
    recordatorios_en_contexto = []

    return "Decime el mes de los recordatorios que querés leer."


def iniciar_borrar_recordatorio():
    global estado_conversacion, datos_temporales, recordatorios_en_contexto

    estado_conversacion = "borrar_recordatorio_esperando_mes"
    datos_temporales = {}
    recordatorios_en_contexto = []

    return "Decime el mes del recordatorio que querés borrar."


def iniciar_editar_recordatorio():
    global estado_conversacion, datos_temporales, recordatorios_en_contexto

    estado_conversacion = "editar_recordatorio_esperando_mes"
    datos_temporales = {}
    recordatorios_en_contexto = []

    return "Decime el mes del recordatorio que querés editar."


# -----------------------------
# MANEJO DE CONVERSACION
# -----------------------------

def manejar_conversacion(texto):
    global estado_conversacion, datos_temporales, recordatorios_en_contexto

    texto = texto.strip().lower()

    # =====================================
    # AGREGAR RECORDATORIO
    # =====================================

    if estado_conversacion == "agregar_recordatorio_esperando_mes":
        mes_num = convertir_a_numero(texto)

        if mes_num is None:
            return "No entendí el mes. Decímelo de nuevo."

        if mes_num < 1 or mes_num > 12:
            return "El mes tiene que estar entre uno y doce."

        datos_temporales["mes"] = str(mes_num).zfill(2)
        estado_conversacion = "agregar_recordatorio_esperando_dia"
        return "Decime el día."

    elif estado_conversacion == "agregar_recordatorio_esperando_dia":
        dia_num = convertir_a_numero(texto)

        if dia_num is None:
            return "No entendí el día. Decímelo de nuevo."

        if dia_num < 1 or dia_num > 31:
            return "El día tiene que estar entre uno y treinta y uno."

        datos_temporales["dia"] = str(dia_num).zfill(2)
        estado_conversacion = "agregar_recordatorio_esperando_hora"
        return "Decime la hora en formato veinticuatro horas. Por ejemplo, 18:30."

    elif estado_conversacion == "agregar_recordatorio_esperando_hora":
        hora_parseada = parsear_hora(texto)

        if hora_parseada is None:
            return "No entendí la hora. Podés decirme por ejemplo ocho, ocho y media, o dieciocho treinta."
        datos_temporales["hora"] = hora_parseada
        estado_conversacion = "agregar_recordatorio_esperando_titulo"
        return "Decime el nombre del recordatorio."

    elif estado_conversacion == "agregar_recordatorio_esperando_titulo":
        datos_temporales["titulo"] = texto
        estado_conversacion = "agregar_recordatorio_esperando_confirmacion"
        return f"Entendí: {texto}, a las {datos_temporales['hora']}. ¿Está bien?"

    elif estado_conversacion == "agregar_recordatorio_esperando_confirmacion":
        if texto in ["si", "sí", "correcto", "esta bien", "está bien"]:
            fecha = construir_fecha_actual_con_mes_y_dia(
                datos_temporales["mes"],
                datos_temporales["dia"]
            )

            agregar_recordatorio(
                datos_temporales["titulo"],
                fecha,
                datos_temporales["hora"]
            )

            limpiar_estado()
            return "Recordatorio agregado correctamente."

        elif texto in ["no", "incorrecto", "esta mal", "está mal"]:
            estado_conversacion = "agregar_recordatorio_esperando_titulo"
            return "Decime de nuevo el nombre del recordatorio."

        else:
            return "Respondeme si o no."

    # =====================================
    # LEER RECORDATORIOS
    # =====================================

    elif estado_conversacion == "leer_recordatorio_esperando_mes":
        mes_num = convertir_a_numero(texto)

        if mes_num is None:
            return "No entendí el mes. Decímelo de nuevo."

        if mes_num < 1 or mes_num > 12:
            return "El mes tiene que estar entre uno y doce."

        datos_temporales["mes"] = str(mes_num).zfill(2)
        estado_conversacion = "leer_recordatorio_esperando_dia"
        return "Decime el día."

    elif estado_conversacion == "leer_recordatorio_esperando_dia":
        dia_num = convertir_a_numero(texto)

        if dia_num is None:
            return "No entendí el día. Decímelo de nuevo."

        if dia_num < 1 or dia_num > 31:
            return "El día tiene que estar entre uno y treinta y uno."

        datos_temporales["dia"] = str(dia_num).zfill(2)

        recordatorios = cargar_recordatorios_de_fecha_en_contexto(
            datos_temporales["mes"],
            datos_temporales["dia"]
        )

        respuesta = leer_recordatorios_en_lista(recordatorios)
        limpiar_estado()
        return respuesta

    # =====================================
    # BORRAR RECORDATORIO
    # =====================================

    elif estado_conversacion == "borrar_recordatorio_esperando_mes":
        mes_num = convertir_a_numero(texto)

        if mes_num is None:
            return "No entendí el mes. Decímelo de nuevo."

        if mes_num < 1 or mes_num > 12:
            return "El mes tiene que estar entre uno y doce."

        datos_temporales["mes"] = str(mes_num).zfill(2)
        estado_conversacion = "borrar_recordatorio_esperando_dia"
        return "Decime el día."

    elif estado_conversacion == "borrar_recordatorio_esperando_dia":
        dia_num = convertir_a_numero(texto)

        if dia_num is None:
            return "No entendí el día. Decímelo de nuevo."

        if dia_num < 1 or dia_num > 31:
            return "El día tiene que estar entre uno y treinta y uno."

        datos_temporales["dia"] = str(dia_num).zfill(2)

        recordatorios = cargar_recordatorios_de_fecha_en_contexto(
            datos_temporales["mes"],
            datos_temporales["dia"]
        )

        if not recordatorios:
            limpiar_estado()
            return "No encontré recordatorios para esa fecha."

        estado_conversacion = "borrar_recordatorio_esperando_numero"
        lectura = leer_recordatorios_en_lista(recordatorios)
        return lectura + " Decime qué número de recordatorio querés borrar."

    elif estado_conversacion == "borrar_recordatorio_esperando_numero":
        numero = convertir_a_numero(texto)

        if numero is None:
            return "No entendí el número. Decímelo de nuevo."

        if numero < 1 or numero > len(recordatorios_en_contexto):
            return "Ese número de recordatorio no existe. Decímelo de nuevo."

        recordatorio_elegido = recordatorios_en_contexto[numero - 1]
        recordatorio_id, titulo, fecha, hora, cumplido = recordatorio_elegido

        borrar_recordatorio(recordatorio_id)
        limpiar_estado()
        return f"El recordatorio {numero}, {titulo}, fue borrado correctamente."

    # =====================================
    # EDITAR RECORDATORIO
    # =====================================

    elif estado_conversacion == "editar_recordatorio_esperando_mes":
        mes_num = convertir_a_numero(texto)

        if mes_num is None:
            return "No entendí el mes. Decímelo de nuevo."

        if mes_num < 1 or mes_num > 12:
            return "El mes tiene que estar entre uno y doce."

        datos_temporales["mes"] = str(mes_num).zfill(2)
        estado_conversacion = "editar_recordatorio_esperando_dia"
        return "Decime el día."

    elif estado_conversacion == "editar_recordatorio_esperando_dia":
        dia_num = convertir_a_numero(texto)

        if dia_num is None:
            return "No entendí el día. Decímelo de nuevo."

        if dia_num < 1 or dia_num > 31:
            return "El día tiene que estar entre uno y treinta y uno."

        datos_temporales["dia"] = str(dia_num).zfill(2)

        recordatorios = cargar_recordatorios_de_fecha_en_contexto(
            datos_temporales["mes"],
            datos_temporales["dia"]
        )

        if not recordatorios:
            limpiar_estado()
            return "No encontré recordatorios para esa fecha."

        estado_conversacion = "editar_recordatorio_esperando_numero"
        lectura = leer_recordatorios_en_lista(recordatorios)
        return lectura + " Decime qué número de recordatorio querés editar."

    elif estado_conversacion == "editar_recordatorio_esperando_numero":
        numero = convertir_a_numero(texto)

        if numero is None:
            return "No entendí el número. Decímelo de nuevo."

        if numero < 1 or numero > len(recordatorios_en_contexto):
            return "Ese número de recordatorio no existe. Decímelo de nuevo."

        datos_temporales["numero_recordatorio"] = numero
        estado_conversacion = "editar_recordatorio_esperando_nuevo_titulo"
        return "Decime el nuevo nombre del recordatorio."

    elif estado_conversacion == "editar_recordatorio_esperando_nuevo_titulo":
        datos_temporales["nuevo_titulo"] = texto
        estado_conversacion = "editar_recordatorio_esperando_confirmacion"
        return f"Entendí: {texto}. ¿Está bien?"

    elif estado_conversacion == "editar_recordatorio_esperando_confirmacion":
        if texto in ["si", "sí", "correcto", "esta bien", "está bien"]:
            numero = datos_temporales["numero_recordatorio"]
            recordatorio_elegido = recordatorios_en_contexto[numero - 1]
            recordatorio_id, titulo, fecha, hora, cumplido = recordatorio_elegido

            editar_recordatorio(recordatorio_id, datos_temporales["nuevo_titulo"])
            limpiar_estado()
            return "Recordatorio editado correctamente."

        elif texto in ["no", "incorrecto", "esta mal", "está mal"]:
            estado_conversacion = "editar_recordatorio_esperando_nuevo_titulo"
            return "Decime de nuevo el nuevo nombre del recordatorio."

        else:
            return "Respondeme si o no."

    return None