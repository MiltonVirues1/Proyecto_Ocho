from win11toast import notify


def mostrar_notificacion(titulo, mensaje, hablar_callback=None, texto_voz=None, duracion_ms=None):
    try:
        notify(
            title=titulo,
            body=mensaje,
            audio='ms-winsoundevent:Notification.Default'
        )
    except Exception as e:
        print("Error mostrando notificación nativa:", e)

    if hablar_callback and texto_voz:
        try:
            hablar_callback(texto_voz)
        except Exception as e:
            print("Error al reproducir voz:", e)