"""
Main del asistente
- Escucha voz
- Interpreta comandos
- Maneja conversaciones
- Notificaciones
- Wake word: "ocho"
- Reposo SOLO manual con "hibernar"
"""

from voz import hablar, escuchar
from vocabulario import COMANDOS
from agenda.database import crear_base_de_datos

import conversacion.conversacion_agenda as conversacion_agenda
import conversacion.conversacion_recordatorios as conversacion_recordatorios
import conversacion.conversacion_habitos as conversacion_habitos

from acciones.acciones_notificaciones import revisar_eventos
from notificaciones import mostrar_notificacion

import time
import threading


# =====================================
# CONFIGURACION DE ACTIVACION POR VOZ
# =====================================

WAKE_WORD = "ocho"
modo_activo = False


# =====================================
# HELPERS DE ESTADO
# =====================================

def activar_modo_activo():
    global modo_activo
    modo_activo = True
    print(">>> Ocho ACTIVADO")


def activar_modo_reposo():
    global modo_activo
    modo_activo = False
    print(">>> Ocho en REPOSO")


# =====================================
# BUCLE DE NOTIFICACIONES
# =====================================

def bucle_notificaciones():
    while True:
        try:
            eventos = revisar_eventos()

            for evento in eventos:
                mostrar_notificacion(
                    titulo=evento["titulo_popup"],
                    mensaje=evento["mensaje_popup"],
                    hablar_callback=hablar,
                    texto_voz=evento["mensaje_voz"],
                    duracion_ms=10000
                )

        except Exception as e:
            print("Error en bucle_notificaciones:", e)

        time.sleep(5)


# =====================================
# PROCESAMIENTO DE TEXTO EN MODO ACTIVO
# =====================================

def procesar_texto_activo(texto):
    """
    Procesa el texto normalmente cuando Ocho ya está despierto.
    """
    # ---------------------------------
    # Conversaciones en curso
    # ---------------------------------

    if conversacion_agenda.estado_conversacion is not None:
        respuesta = conversacion_agenda.manejar_conversacion(texto)

        if respuesta:
            hablar(respuesta)

        return True

    if conversacion_recordatorios.estado_conversacion is not None:
        respuesta = conversacion_recordatorios.manejar_conversacion(texto)

        if respuesta:
            hablar(respuesta)

        return True

    if conversacion_habitos.estado_conversacion is not None:
        respuesta = conversacion_habitos.manejar_conversacion(texto)

        if respuesta:
            hablar(respuesta)

        return True

    # ---------------------------------
    # Iniciar flujos de agenda
    # ---------------------------------

    if "agregar tarea" in texto:
        respuesta = conversacion_agenda.iniciar_agregar_tarea()
        hablar(respuesta)
        return True

    if "completar tarea" in texto or "marcar tarea" in texto:
        respuesta = conversacion_agenda.iniciar_completar_tarea()
        hablar(respuesta)
        return True

    if "borrar tarea" in texto or "eliminar tarea" in texto:
        respuesta = conversacion_agenda.iniciar_borrar_tarea()
        hablar(respuesta)
        return True

    # ---------------------------------
    # Iniciar flujos de recordatorios
    # ---------------------------------

    if "agregar recordatorio" in texto:
        respuesta = conversacion_recordatorios.iniciar_agregar_recordatorio()
        hablar(respuesta)
        return True

    if "leer recordatorios" in texto or "ver recordatorios" in texto:
        respuesta = conversacion_recordatorios.iniciar_leer_recordatorios()
        hablar(respuesta)
        return True

    if "borrar recordatorio" in texto or "eliminar recordatorio" in texto:
        respuesta = conversacion_recordatorios.iniciar_borrar_recordatorio()
        hablar(respuesta)
        return True

    if "editar recordatorio" in texto:
        respuesta = conversacion_recordatorios.iniciar_editar_recordatorio()
        hablar(respuesta)
        return True

    # ---------------------------------
    # Iniciar flujos de hábitos
    # ---------------------------------

    if "agregar habito" in texto or "agregar hábito" in texto:
        respuesta = conversacion_habitos.iniciar_agregar_habito()
        hablar(respuesta)
        return True

    if (
        "leer habitos" in texto
        or "leer hábitos" in texto
        or "ver habitos" in texto
        or "ver hábitos" in texto
    ):
        respuesta = conversacion_habitos.iniciar_leer_habitos()
        hablar(respuesta)
        return True

    if (
        "marcar habito" in texto
        or "marcar hábito" in texto
        or "completar habito" in texto
        or "completar hábito" in texto
    ):
        respuesta = conversacion_habitos.iniciar_marcar_habito()
        hablar(respuesta)
        return True

    if (
        "borrar habito" in texto
        or "borrar hábito" in texto
        or "eliminar habito" in texto
        or "eliminar hábito" in texto
    ):
        respuesta = conversacion_habitos.iniciar_borrar_habito()
        hablar(respuesta)
        return True

    if "editar habito" in texto or "editar hábito" in texto:
        respuesta = conversacion_habitos.iniciar_editar_habito()
        hablar(respuesta)
        return True

    # ---------------------------------
    # Comandos normales
    # ---------------------------------

    for comando, funcion in COMANDOS.items():
        if comando in texto:
            respuesta = funcion()

            if respuesta:
                hablar(respuesta)

            return True

    return False


# =====================================
# MAIN
# =====================================

def main():
    saludo = "Hola soy ocho, un gusto. Qué necesitás?"
    print("MAIN INICIADO")
    hablar(saludo)
    activar_modo_activo()

    while True:
        try:
            print("ANTES DE ESCUCHAR")
            texto = escuchar()
            print("DESPUES DE ESCUCHAR:", texto)

            if not texto:
                continue

            texto = texto.strip().lower()
            print("Texto:", texto)
            print("Estado actual modo_activo =", modo_activo)

            # ---------------------------------
            # MODO REPOSO
            # ---------------------------------
            if not modo_activo:
                if WAKE_WORD in texto:
                    activar_modo_activo()
                    hablar("Sí, te escucho")
                else:
                    print("Modo reposo: ignorando texto.")
                continue

            # ---------------------------------
            # MODO ACTIVO
            # ---------------------------------

            if "hibernar" in texto:
                activar_modo_reposo()
                hablar("Entrando en reposo")
                continue

            procesado = procesar_texto_activo(texto)

            if not procesado:
                hablar("No entendí ese comando.")

        except Exception as e:
            print("Error dentro de main():", e)
            # No cambiar modo_activo acá.
            # Si falla algo, queremos que Ocho siga en el mismo estado.


# =====================================
# ARRANQUE
# =====================================

if __name__ == "__main__":
    crear_base_de_datos()

    hilo = threading.Thread(target=bucle_notificaciones, daemon=True)
    hilo.start()

    main()