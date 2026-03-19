import subprocess
import os
import sys
from datetime import date
from agenda.database import obtener_tareas

def abrir_agenda():
    try:
        if getattr(sys, "frozen", False):
            # Estamos dentro de Ocho.exe
            carpeta_ocho = os.path.dirname(sys.executable)
            carpeta_dist = os.path.dirname(carpeta_ocho)

            ruta_agenda_exe = os.path.join(carpeta_dist, "Agenda", "Agenda.exe")

            print("Buscando agenda en:", ruta_agenda_exe)

            if os.path.exists(ruta_agenda_exe):
                subprocess.Popen([ruta_agenda_exe])
                return "Abriendo agenda"
            else:
                return "No encontré agenda_ui.exe"

        else:
            # Modo desarrollo
            ruta_script = os.path.abspath(
                os.path.join(os.path.dirname(__file__), "..", "agenda", "agenda_ui.py")
            )
            subprocess.Popen([sys.executable, ruta_script])
            return "Abriendo agenda"

    except Exception as e:
        print("Error al abrir agenda:", e)
        return "Hubo un problema al abrir la agenda."

def leer_tareas_hoy():
    hoy = date.today().strftime("%Y-%m-%d")
    tareas = obtener_tareas(hoy)

    if not tareas:
        return "No tenés tareas para hoy"

    pendientes = 0
    partes = [f"Tenés {len(tareas)} tareas para hoy."]

    for numero, tarea in enumerate(tareas, start=1):
        _, titulo, completada = tarea
        partes.append(f"Tarea {numero}: {titulo}.")
        if completada == 0:
            pendientes += 1

    partes.append(f"Quedan {pendientes} tareas pendientes.")
    return " ".join(partes)
