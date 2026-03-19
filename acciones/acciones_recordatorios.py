from datetime import datetime
from agenda.database import (
    obtener_recordatorios_pendientes,
    marcar_recordatorio_cumplido
)

def revisar_recordatorios():
    ahora = datetime.now()

    recordatorios = obtener_recordatorios_pendientes()

    for recordatorio in recordatorios:
        recordatorio_id, titulo, fecha, hora = recordatorio

        fecha_hora_texto = f"{fecha} {hora}"
        fecha_hora_recordatorio = datetime.strptime(fecha_hora_texto, "%Y-%m-%d %H:%M")

        if fecha_hora_recordatorio <= ahora:
            marcar_recordatorio_cumplido(recordatorio_id)
            return f"Recordatorio: {titulo}"

    return None