import customtkinter as ctk
from tkcalendar import Calendar

# Importamos todas las funciones que usa la UI
from database import (
    crear_base_de_datos,
    agregar_tarea,
    obtener_tareas,
    borrar_tarea,
    marcar_tarea,
    editar_tarea,
    agregar_habito,
    obtener_habitos,
    borrar_habito,
    editar_habito,
    marcar_habito_hecho
)

# =========================================================
# FUNCIONES DE TAREAS
# =========================================================

def editar_tarea_ui(id_tarea, titulo_actual):
    """
    Abre una ventana pequeña para editar el nombre de una tarea.
    """
    ventana = ctk.CTkToplevel()
    ventana.title("Editar tarea")
    ventana.geometry("300x120")

    entrada = ctk.CTkEntry(ventana, width=250)
    entrada.insert(0, titulo_actual)
    entrada.pack(pady=10)

    def guardar():
        nuevo_titulo = entrada.get().strip()
        if nuevo_titulo:
            editar_tarea(id_tarea, nuevo_titulo)
            ventana.destroy()
            cargar_tareas_del_dia()

    boton_guardar = ctk.CTkButton(
        ventana,
        text="Guardar",
        command=guardar
    )
    boton_guardar.pack(pady=5)


def eliminar_tarea_ui(id_tarea):
    """
    Borra una tarea y refresca la lista visual.
    """
    borrar_tarea(id_tarea)
    cargar_tareas_del_dia()


def cambiar_estado(id_tarea, checkbox):
    """
    Marca o desmarca una tarea como completada.
    """
    estado = 1 if checkbox.get() == 1 else 0
    marcar_tarea(id_tarea, estado)
    cargar_tareas_del_dia()


def cargar_tareas_del_dia():
    """
    Carga en la UI todas las tareas correspondientes al día seleccionado
    en el calendario.
    """
    fecha = calendario.get_date()

    # Primero limpiamos visualmente la lista anterior
    for widget in lista_tareas.winfo_children():
        widget.destroy()

    tareas = obtener_tareas(fecha)

    pendientes = [t for t in tareas if t[2] == 0]

    # Si no hay pendientes, mostramos un mensaje
    if not pendientes:
        etiqueta = ctk.CTkLabel(lista_tareas, text="Sin tareas pendientes")
        etiqueta.pack(pady=5)

    # Recorremos todas las tareas del día
    for tarea in tareas:
        tarea_id, titulo, completada = tarea

        frame_tarea = ctk.CTkFrame(lista_tareas)
        frame_tarea.pack(fill="x", padx=10, pady=5)

        # Checkbox para marcar completa/incompleta
        checkbox = ctk.CTkCheckBox(frame_tarea, text=titulo)
        checkbox.configure(
            command=lambda id=tarea_id, cb=checkbox: cambiar_estado(id, cb)
        )
        checkbox.pack(side="left", padx=10)

        if completada == 1:
            checkbox.select()

        # Botón editar
        boton_editar = ctk.CTkButton(
            frame_tarea,
            text="Editar",
            width=60,
            command=lambda id=tarea_id, t=titulo: editar_tarea_ui(id, t)
        )
        boton_editar.pack(side="right", padx=5)

        # Botón borrar
        boton_borrar = ctk.CTkButton(
            frame_tarea,
            text="X",
            width=30,
            command=lambda id=tarea_id: eliminar_tarea_ui(id)
        )
        boton_borrar.pack(side="right", padx=5)


def agregar_tarea_ui():
    """
    Toma el texto del input y crea una tarea para la fecha seleccionada.
    """
    fecha = calendario.get_date()
    titulo = entrada_tarea.get().strip()

    if titulo:
        agregar_tarea(fecha, titulo)
        entrada_tarea.delete(0, "end")
        cargar_tareas_del_dia()


# =========================================================
# FUNCIONES DE HÁBITOS
# =========================================================

def cargar_habitos():
    """
    Carga todos los hábitos activos en la UI.
    """
    for widget in lista_habitos.winfo_children():
        widget.destroy()

    habitos = obtener_habitos()

    if not habitos:
        etiqueta = ctk.CTkLabel(lista_habitos, text="No hay hábitos cargados")
        etiqueta.pack(pady=5)

        etiqueta_contador_habitos.configure(
            text="Hábitos completados hoy: 0/0"
        )
        return

    hechos = 0

    for habito in habitos:
        habito_id, titulo, hora, activo, hecho_hoy, racha = habito

        frame_habito = ctk.CTkFrame(lista_habitos)
        frame_habito.pack(fill="x", padx=10, pady=5)

        # Texto visible del hábito
        texto = titulo
        if hora:
            texto += f" ({hora})"

        # Checkbox para marcar hábito como hecho hoy
        checkbox = ctk.CTkCheckBox(
            frame_habito,
            text=texto,
            command=lambda id_h=habito_id: marcar_habito_ui(id_h)
        )
        checkbox.pack(side="left", padx=10)

        if hecho_hoy == 1:
            checkbox.select()
            hechos += 1

        # Mostramos la racha al lado
        etiqueta_racha = ctk.CTkLabel(
            frame_habito,
            text=f"Racha: {racha}"
        )
        etiqueta_racha.pack(side="left", padx=10)

        # Botón editar hábito
        boton_editar = ctk.CTkButton(
            frame_habito,
            text="Editar",
            width=60,
            command=lambda id_h=habito_id, t=titulo: editar_habito_ui(id_h, t)
        )
        boton_editar.pack(side="right", padx=5)

        # Botón borrar hábito
        boton_borrar = ctk.CTkButton(
            frame_habito,
            text="X",
            width=30,
            command=lambda id_h=habito_id: borrar_habito_ui(id_h)
        )
        boton_borrar.pack(side="right", padx=5)

    # Actualizamos contador visual
    etiqueta_contador_habitos.configure(
        text=f"Hábitos completados hoy: {hechos}/{len(habitos)}"
    )


def agregar_habito_ui():
    """
    Agrega un hábito usando los inputs de nombre y hora opcional.
    """
    titulo = entrada_habito.get().strip()
    hora = entrada_hora_habito.get().strip()

    if not titulo:
        return

    if hora == "":
        hora = None

    agregar_habito(titulo, hora)
    entrada_habito.delete(0, "end")
    entrada_hora_habito.delete(0, "end")
    cargar_habitos()


def marcar_habito_ui(id_habito):
    """
    Marca un hábito como hecho hoy.
    """
    marcar_habito_hecho(id_habito)
    cargar_habitos()


def borrar_habito_ui(id_habito):
    """
    Borra un hábito y refresca la lista.
    """
    borrar_habito(id_habito)
    cargar_habitos()


def editar_habito_ui(id_habito, titulo_actual):
    """
    Ventana para editar el nombre de un hábito.
    """
    ventana = ctk.CTkToplevel()
    ventana.title("Editar hábito")
    ventana.geometry("320x140")

    entrada = ctk.CTkEntry(ventana, width=250)
    entrada.insert(0, titulo_actual)
    entrada.pack(pady=15)

    def guardar():
        nuevo_titulo = entrada.get().strip()
        if nuevo_titulo:
            editar_habito(id_habito, nuevo_titulo)
            ventana.destroy()
            cargar_habitos()

    boton_guardar = ctk.CTkButton(
        ventana,
        text="Guardar",
        command=guardar
    )
    boton_guardar.pack(pady=10)


# =========================================================
# CONFIGURACIÓN INICIAL DE LA APP
# =========================================================

crear_base_de_datos()

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Agenda")
app.geometry("1400x700")

# En la ventana principal usamos SOLO grid.
# Acá definimos 3 columnas:
# 0 = calendario
# 1 = tareas
# 2 = hábitos
app.grid_columnconfigure(0, weight=1)
app.grid_columnconfigure(1, weight=2)
app.grid_columnconfigure(2, weight=2)
app.grid_rowconfigure(0, weight=1)
app.grid_rowconfigure(1, weight=0)

# =========================================================
# PANEL IZQUIERDO: CALENDARIO
# =========================================================

frame_calendario = ctk.CTkFrame(app)
frame_calendario.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

titulo_cal = ctk.CTkLabel(
    frame_calendario,
    text="Calendario",
    font=("Arial", 22, "bold")
)
titulo_cal.pack(pady=10)

calendario = Calendar(
    frame_calendario,
    selectmode="day",
    date_pattern="yyyy-mm-dd"
)
calendario.pack(padx=10, pady=10, fill="both", expand=True)

# Cada vez que se cambia el día, se recargan las tareas
calendario.bind("<<CalendarSelected>>", lambda event: cargar_tareas_del_dia())

# =========================================================
# PANEL CENTRAL: TAREAS
# =========================================================

frame_tareas = ctk.CTkFrame(app)
frame_tareas.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")

titulo_tareas = ctk.CTkLabel(
    frame_tareas,
    text="Tareas del día",
    font=("Arial", 22, "bold")
)
titulo_tareas.pack(pady=10)

lista_tareas = ctk.CTkScrollableFrame(
    frame_tareas,
    label_text="Sin tareas todavía"
)
lista_tareas.pack(padx=10, pady=10, fill="both", expand=True)

# =========================================================
# PANEL DERECHO: HÁBITOS
# =========================================================

frame_habitos = ctk.CTkFrame(app)
frame_habitos.grid(row=0, column=2, padx=15, pady=15, sticky="nsew")

titulo_habitos = ctk.CTkLabel(
    frame_habitos,
    text="Hábitos",
    font=("Arial", 20, "bold")
)
titulo_habitos.pack(pady=10)

etiqueta_contador_habitos = ctk.CTkLabel(
    frame_habitos,
    text="Hábitos completados hoy: 0/0"
)
etiqueta_contador_habitos.pack(pady=5)

frame_agregar_habito = ctk.CTkFrame(frame_habitos)
frame_agregar_habito.pack(fill="x", padx=10, pady=10)

entrada_habito = ctk.CTkEntry(
    frame_agregar_habito,
    placeholder_text="Nombre del hábito"
)
entrada_habito.pack(fill="x", padx=10, pady=5)

entrada_hora_habito = ctk.CTkEntry(
    frame_agregar_habito,
    placeholder_text="Hora opcional (ej: 08:00)"
)
entrada_hora_habito.pack(fill="x", padx=10, pady=5)

boton_agregar_habito = ctk.CTkButton(
    frame_agregar_habito,
    text="Agregar hábito",
    command=agregar_habito_ui
)
boton_agregar_habito.pack(pady=10)

lista_habitos = ctk.CTkScrollableFrame(frame_habitos)
lista_habitos.pack(fill="both", expand=True, padx=10, pady=10)

# =========================================================
# PANEL INFERIOR: AGREGAR TAREAS
# =========================================================

frame_agregar = ctk.CTkFrame(app)
frame_agregar.grid(row=1, column=0, columnspan=3, padx=15, pady=(0, 15), sticky="ew")

frame_agregar.grid_columnconfigure(0, weight=1)

entrada_tarea = ctk.CTkEntry(
    frame_agregar,
    placeholder_text="Escribí una tarea..."
)
entrada_tarea.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

boton_agregar = ctk.CTkButton(
    frame_agregar,
    text="Agregar tarea",
    command=agregar_tarea_ui
)
boton_agregar.grid(row=0, column=1, padx=10, pady=10)

# =========================================================
# CARGA INICIAL
# =========================================================

cargar_tareas_del_dia()
cargar_habitos()

app.mainloop()