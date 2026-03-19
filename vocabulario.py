from acciones.acciones_agenda import abrir_agenda, leer_tareas_hoy

def tareas_hoy():
    return leer_tareas_hoy()

COMANDOS = {
    "agenda": abrir_agenda,
    "abrir agenda": abrir_agenda,
    "tarea de hoy": leer_tareas_hoy,
    "tareas de hoy": leer_tareas_hoy,
}