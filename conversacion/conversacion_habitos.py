from agenda.database import (
    agregar_habito,
    obtener_habitos,
    borrar_habito,
    editar_habito,
    marcar_habito_hecho
)

# =====================================
# ESTADO GLOBAL DE CONVERSACION
# =====================================

estado_conversacion = None
datos_temporales = {}
habitos_en_contexto = []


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
    "veinte": 20
}


def convertir_a_numero(texto):
    """
    Convierte texto tipo 'uno', 'dos', '3', etc. a entero.
    """
    texto = texto.strip().lower()

    if texto.isdigit():
        return int(texto)

    return NUMEROS.get(texto)


# =====================================
# FUNCIONES AUXILIARES
# =====================================

def limpiar_estado():
    """
    Resetea por completo el estado conversacional del módulo hábitos.
    """
    global estado_conversacion, datos_temporales, habitos_en_contexto
    estado_conversacion = None
    datos_temporales = {}
    habitos_en_contexto = []


def leer_habitos_en_lista(habitos):
    """
    Convierte la lista de hábitos en una frase legible para voz.
    """
    if not habitos:
        return "No hay hábitos cargados."

    partes = [f"Tenés {len(habitos)} hábitos."]
    hechos = 0

    for numero, habito in enumerate(habitos, start=1):
        _, titulo, hora, activo, hecho_hoy, racha = habito

        if hora:
            partes.append(f"Hábito {numero}: {titulo}, a las {hora}.")
        else:
            partes.append(f"Hábito {numero}: {titulo}.")

        if hecho_hoy == 1:
            hechos += 1

    partes.append(f"Hoy completaste {hechos} de {len(habitos)} hábitos.")
    return " ".join(partes)


def cargar_habitos_en_contexto():
    """
    Carga hábitos desde base de datos y los guarda en contexto
    para poder elegir luego por número.
    """
    global habitos_en_contexto

    habitos = obtener_habitos()
    habitos_en_contexto = habitos

    return habitos


def es_confirmacion_positiva(texto):
    """
    Detecta respuestas afirmativas simples.
    """
    return texto in ["si", "sí", "correcto", "esta bien", "está bien"]


def es_confirmacion_negativa(texto):
    """
    Detecta respuestas negativas simples.
    """
    return texto in ["no", "incorrecto", "esta mal", "está mal"]


# =====================================
# INICIO DE FLUJOS
# =====================================

def iniciar_agregar_habito():
    """
    Inicia el flujo para agregar un hábito.
    """
    global estado_conversacion, datos_temporales, habitos_en_contexto

    estado_conversacion = "agregar_habito_esperando_titulo"
    datos_temporales = {}
    habitos_en_contexto = []

    return "Decime el nombre del hábito."


def iniciar_leer_habitos():
    """
    Lee los hábitos actuales sin iniciar una conversación larga.
    """
    limpiar_estado()
    habitos = cargar_habitos_en_contexto()
    return leer_habitos_en_lista(habitos)


def iniciar_marcar_habito():
    """
    Inicia el flujo para marcar un hábito como hecho.
    """
    global estado_conversacion

    habitos = cargar_habitos_en_contexto()

    if not habitos:
        limpiar_estado()
        return "No hay hábitos cargados."

    estado_conversacion = "marcar_habito_esperando_numero"
    lectura = leer_habitos_en_lista(habitos)
    return lectura + " Decime qué número de hábito querés marcar como hecho."


def iniciar_borrar_habito():
    """
    Inicia el flujo para borrar un hábito.
    """
    global estado_conversacion

    habitos = cargar_habitos_en_contexto()

    if not habitos:
        limpiar_estado()
        return "No hay hábitos cargados."

    estado_conversacion = "borrar_habito_esperando_numero"
    lectura = leer_habitos_en_lista(habitos)
    return lectura + " Decime qué número de hábito querés borrar."


def iniciar_editar_habito():
    """
    Inicia el flujo para editar el título de un hábito.
    """
    global estado_conversacion

    habitos = cargar_habitos_en_contexto()

    if not habitos:
        limpiar_estado()
        return "No hay hábitos cargados."

    estado_conversacion = "editar_habito_esperando_numero"
    lectura = leer_habitos_en_lista(habitos)
    return lectura + " Decime qué número de hábito querés editar."


# =====================================
# MANEJO DE CONVERSACION
# =====================================

def manejar_conversacion(texto):
    """
    Maneja todo el flujo conversacional de hábitos.
    """
    global estado_conversacion, datos_temporales, habitos_en_contexto

    texto = texto.strip().lower()

    # ---------------------------------
    # AGREGAR HABITO
    # ---------------------------------

    if estado_conversacion == "agregar_habito_esperando_titulo":
        datos_temporales["titulo"] = texto
        estado_conversacion = "agregar_habito_esperando_hora"
        return "Decime la hora del hábito, o decí sin hora."

    elif estado_conversacion == "agregar_habito_esperando_hora":
        if texto in ["sin hora", "no tiene hora", "ninguna", "sin", "no"]:
            datos_temporales["hora"] = None
            estado_conversacion = "agregar_habito_esperando_confirmacion"
            return f"Entendí: {datos_temporales['titulo']}, sin hora. ¿Está bien?"

        # Por ahora se guarda la hora como texto literal.
        # Más adelante se puede mejorar con parser de hora natural.
        datos_temporales["hora"] = texto
        estado_conversacion = "agregar_habito_esperando_confirmacion"
        return f"Entendí: {datos_temporales['titulo']}, a las {texto}. ¿Está bien?"

    elif estado_conversacion == "agregar_habito_esperando_confirmacion":
        if es_confirmacion_positiva(texto):
            agregar_habito(
                datos_temporales["titulo"],
                datos_temporales["hora"]
            )
            limpiar_estado()
            return "Hábito agregado correctamente."

        elif es_confirmacion_negativa(texto):
            estado_conversacion = "agregar_habito_esperando_titulo"
            return "Decime de nuevo el nombre del hábito."

        else:
            return "Respondeme si o no."

    # ---------------------------------
    # MARCAR HABITO
    # ---------------------------------

    elif estado_conversacion == "marcar_habito_esperando_numero":
        numero = convertir_a_numero(texto)

        if numero is None:
            return "No entendí el número. Decímelo de nuevo."

        if numero < 1 or numero > len(habitos_en_contexto):
            return "Ese número de hábito no existe. Decímelo de nuevo."

        habito_elegido = habitos_en_contexto[numero - 1]
        habito_id, titulo, hora, activo, hecho_hoy, racha = habito_elegido

        marcar_habito_hecho(habito_id)
        limpiar_estado()
        return f"El hábito {numero}, {titulo}, fue marcado como hecho."

    # ---------------------------------
    # BORRAR HABITO
    # ---------------------------------

    elif estado_conversacion == "borrar_habito_esperando_numero":
        numero = convertir_a_numero(texto)

        if numero is None:
            return "No entendí el número. Decímelo de nuevo."

        if numero < 1 or numero > len(habitos_en_contexto):
            return "Ese número de hábito no existe. Decímelo de nuevo."

        habito_elegido = habitos_en_contexto[numero - 1]
        habito_id, titulo, hora, activo, hecho_hoy, racha = habito_elegido

        borrar_habito(habito_id)
        limpiar_estado()
        return f"El hábito {numero}, {titulo}, fue borrado correctamente."

    # ---------------------------------
    # EDITAR HABITO
    # ---------------------------------

    elif estado_conversacion == "editar_habito_esperando_numero":
        numero = convertir_a_numero(texto)

        if numero is None:
            return "No entendí el número. Decímelo de nuevo."

        if numero < 1 or numero > len(habitos_en_contexto):
            return "Ese número de hábito no existe. Decímelo de nuevo."

        habito_elegido = habitos_en_contexto[numero - 1]
        habito_id, titulo, hora, activo, hecho_hoy, racha = habito_elegido

        datos_temporales["id_habito"] = habito_id
        datos_temporales["titulo_anterior"] = titulo

        estado_conversacion = "editar_habito_esperando_nuevo_titulo"
        return f"Decime el nuevo nombre para el hábito {titulo}."

    elif estado_conversacion == "editar_habito_esperando_nuevo_titulo":
        datos_temporales["nuevo_titulo"] = texto
        estado_conversacion = "editar_habito_esperando_confirmacion"
        return f"Entendí: {texto}. ¿Está bien?"

    elif estado_conversacion == "editar_habito_esperando_confirmacion":
        if es_confirmacion_positiva(texto):
            editar_habito(
                datos_temporales["id_habito"],
                datos_temporales["nuevo_titulo"]
            )
            limpiar_estado()
            return "Hábito editado correctamente."

        elif es_confirmacion_negativa(texto):
            estado_conversacion = "editar_habito_esperando_nuevo_titulo"
            return "Decime de nuevo el nuevo nombre del hábito."

        else:
            return "Respondeme si o no."

    return None