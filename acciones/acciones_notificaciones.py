from datetime import datetime

from agenda.database import (
    obtener_recordatorios_pendientes,
    marcar_recordatorio_cumplido,
    obtener_habitos_pendientes_con_hora,
    registrar_notificacion_habito
)


def _ahora_fecha():
    return datetime.now().strftime("%Y-%m-%d")


def _ahora_hora_minuto():
    return datetime.now().strftime("%H:%M")


def revisar_eventos():
    """
    Devuelve una lista de eventos que deben notificarse ahora.
    Cada evento viene como dict:
    {
        "tipo": "recordatorio" o "habito",
        "titulo_popup": "...",
        "mensaje_popup": "...",
        "mensaje_voz": "..."
    }
    """
    eventos = []

    hoy = _ahora_fecha()
    hora_actual = _ahora_hora_minuto()

    # =====================================
    # RECORDATORIOS
    # =====================================
    recordatorios = obtener_recordatorios_pendientes()

    for recordatorio in recordatorios:
        recordatorio_id, titulo, fecha, hora = recordatorio

        if fecha == hoy and hora == hora_actual:
            eventos.append({
                "tipo": "recordatorio",
                "titulo_popup": "Recordatorio",
                "mensaje_popup": f"Es hora de: {titulo}",
                "mensaje_voz": f"Recordatorio. Es hora de {titulo}"
            })

            # Se marca como cumplido para que no vuelva a salir
            marcar_recordatorio_cumplido(recordatorio_id)

    # =====================================
    # HABITOS CON HORA
    # =====================================
    habitos = obtener_habitos_pendientes_con_hora()

    for habito in habitos:
        habito_id, titulo, hora, ultima_fecha_notificacion = habito

        if hora == hora_actual and ultima_fecha_notificacion != hoy:
            eventos.append({
                "tipo": "habito",
                "titulo_popup": "Hábito",
                "mensaje_popup": f"Es hora del hábito: {titulo}",
                "mensaje_voz": f"Es hora del hábito {titulo}"
            })

            # Se registra que hoy ya fue notificado
            registrar_notificacion_habito(habito_id, hoy)

    return eventos