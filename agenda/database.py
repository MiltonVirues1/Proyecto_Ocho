import sqlite3
import os
from datetime import datetime, timedelta


# =====================================
# RUTA SEGURA PARA LA BASE DE DATOS
# =====================================

def obtener_directorio_datos():
    """
    Devuelve una carpeta segura para guardar datos de la app.
    En Windows usa AppData/Local/Ocho.
    """
    base_dir = os.getenv("LOCALAPPDATA")

    if not base_dir:
        # Respaldo por si LOCALAPPDATA no existe
        base_dir = os.path.expanduser("~")

    carpeta_app = os.path.join(base_dir, "Ocho")
    os.makedirs(carpeta_app, exist_ok=True)

    return carpeta_app


ruta_datos = obtener_directorio_datos()
ruta_db = os.path.join(ruta_datos, "agenda.db")


# =====================================
# HELPERS GENERALES
# =====================================

def _obtener_hoy():
    return datetime.now().date()


def _obtener_hoy_str():
    return _obtener_hoy().isoformat()


def _obtener_ayer_str():
    return (_obtener_hoy() - timedelta(days=1)).isoformat()


def _obtener_columnas_tabla(nombre_tabla):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(f"PRAGMA table_info({nombre_tabla})")
    columnas_info = cursor.fetchall()

    conexion.close()
    return [columna[1] for columna in columnas_info]


# =====================================
# CREACION / MIGRACION DE BASE DE DATOS
# =====================================

def crear_base_de_datos():
    print("Ruta de la base de datos:", ruta_db)

    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    # -----------------------------
    # TABLA TAREAS
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tareas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            titulo TEXT NOT NULL,
            completada INTEGER NOT NULL DEFAULT 0
        )
    """)

    # -----------------------------
    # TABLA RECORDATORIOS
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recordatorios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            cumplido INTEGER NOT NULL DEFAULT 0
        )
    """)

    # -----------------------------
    # TABLA HABITOS
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS habitos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            hora TEXT,
            activo INTEGER NOT NULL DEFAULT 1,
            hecho_hoy INTEGER NOT NULL DEFAULT 0,
            racha INTEGER NOT NULL DEFAULT 0
        )
    """)

    conexion.commit()
    conexion.close()

    # Migración de columnas nuevas
    _migrar_tabla_habitos()


def _migrar_tabla_habitos():
    """
    Agrega columnas nuevas a habitos si la base ya existía
    y todavía no las tiene.
    """
    columnas = _obtener_columnas_tabla("habitos")

    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    if "ultima_fecha_check" not in columnas:
        cursor.execute(
            "ALTER TABLE habitos ADD COLUMN ultima_fecha_check TEXT"
        )

    if "ultimo_dia_hecho" not in columnas:
        cursor.execute(
            "ALTER TABLE habitos ADD COLUMN ultimo_dia_hecho TEXT"
        )

    if "ultima_fecha_notificacion" not in columnas:
        cursor.execute(
            "ALTER TABLE habitos ADD COLUMN ultima_fecha_notificacion TEXT"
        )

    conexion.commit()
    conexion.close()


# =====================================
# TAREAS
# =====================================

def agregar_tarea(fecha, titulo):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "INSERT INTO tareas (fecha, titulo) VALUES (?, ?)",
        (fecha, titulo)
    )

    conexion.commit()
    conexion.close()


def obtener_tareas(fecha):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT id, titulo, completada FROM tareas WHERE fecha = ?",
        (fecha,)
    )

    tareas = cursor.fetchall()
    conexion.close()
    return tareas


def borrar_tarea(id_tarea):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "DELETE FROM tareas WHERE id = ?",
        (id_tarea,)
    )

    conexion.commit()
    conexion.close()


def marcar_tarea(id_tarea, estado):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE tareas SET completada = ? WHERE id = ?",
        (estado, id_tarea)
    )

    conexion.commit()
    conexion.close()


def editar_tarea(id_tarea, nuevo_titulo):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE tareas SET titulo = ? WHERE id = ?",
        (nuevo_titulo, id_tarea)
    )

    conexion.commit()
    conexion.close()


# =====================================
# RECORDATORIOS
# =====================================

def agregar_recordatorio(titulo, fecha, hora):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "INSERT INTO recordatorios (titulo, fecha, hora) VALUES (?, ?, ?)",
        (titulo, fecha, hora)
    )

    conexion.commit()
    conexion.close()


def obtener_recordatorios_por_fecha(fecha):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT id, titulo, fecha, hora, cumplido FROM recordatorios WHERE fecha = ?",
        (fecha,)
    )

    recordatorios = cursor.fetchall()
    conexion.close()
    return recordatorios


def obtener_recordatorios_pendientes():
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT id, titulo, fecha, hora FROM recordatorios WHERE cumplido = 0"
    )

    recordatorios = cursor.fetchall()
    conexion.close()
    return recordatorios


def marcar_recordatorio_cumplido(id_recordatorio):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE recordatorios SET cumplido = 1 WHERE id = ?",
        (id_recordatorio,)
    )

    conexion.commit()
    conexion.close()


def borrar_recordatorio(id_recordatorio):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "DELETE FROM recordatorios WHERE id = ?",
        (id_recordatorio,)
    )

    conexion.commit()
    conexion.close()


def editar_recordatorio(id_recordatorio, nuevo_titulo):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE recordatorios SET titulo = ? WHERE id = ?",
        (nuevo_titulo, id_recordatorio)
    )

    conexion.commit()
    conexion.close()


# =====================================
# HABITOS
# =====================================

def agregar_habito(titulo, hora=None):
    """
    Agrega un hábito nuevo.
    """
    hoy = _obtener_hoy_str()

    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        """
        INSERT INTO habitos (
            titulo,
            hora,
            activo,
            hecho_hoy,
            racha,
            ultima_fecha_check,
            ultimo_dia_hecho,
            ultima_fecha_notificacion
        )
        VALUES (?, ?, 1, 0, 0, ?, NULL, NULL)
        """,
        (titulo, hora, hoy)
    )

    conexion.commit()
    conexion.close()


def inicializar_habitos_del_dia():
    """
    Recorre los hábitos activos y, si cambió el día, resetea hecho_hoy.
    Además corrige la racha si se perdió continuidad.
    """
    hoy = _obtener_hoy_str()
    ayer = _obtener_ayer_str()

    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT id, hecho_hoy, racha, ultima_fecha_check, ultimo_dia_hecho
        FROM habitos
        WHERE activo = 1
    """)
    habitos = cursor.fetchall()

    for habito in habitos:
        habito_id, hecho_hoy, racha, ultima_fecha_check, ultimo_dia_hecho = habito

        # Si ya fue revisado hoy, no hacemos nada
        if ultima_fecha_check == hoy:
            continue

        nueva_racha = racha

        # Si nunca fue hecho, la racha queda en 0
        if ultimo_dia_hecho is None:
            nueva_racha = 0

        # Si fue hecho hoy o ayer, la racha sigue viva
        elif ultimo_dia_hecho == hoy or ultimo_dia_hecho == ayer:
            nueva_racha = racha

        # Si fue antes de ayer, se perdió la racha
        else:
            nueva_racha = 0

        cursor.execute(
            """
            UPDATE habitos
            SET hecho_hoy = 0,
                racha = ?,
                ultima_fecha_check = ?
            WHERE id = ?
            """,
            (nueva_racha, hoy, habito_id)
        )

    conexion.commit()
    conexion.close()


def obtener_habitos():
    """
    Antes de devolver los hábitos, asegura que la lógica diaria esté actualizada.
    """
    inicializar_habitos_del_dia()

    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT id, titulo, hora, activo, hecho_hoy, racha
        FROM habitos
        WHERE activo = 1
    """)

    habitos = cursor.fetchall()
    conexion.close()
    return habitos


def borrar_habito(id_habito):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "DELETE FROM habitos WHERE id = ?",
        (id_habito,)
    )

    conexion.commit()
    conexion.close()


def editar_habito(id_habito, nuevo_titulo):
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE habitos SET titulo = ? WHERE id = ?",
        (nuevo_titulo, id_habito)
    )

    conexion.commit()
    conexion.close()


def marcar_habito_hecho(id_habito):
    """
    Marca un hábito como hecho solo una vez por día.
    """
    inicializar_habitos_del_dia()

    hoy = _obtener_hoy_str()
    ayer = _obtener_ayer_str()

    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT hecho_hoy, racha, ultimo_dia_hecho
        FROM habitos
        WHERE id = ?
        """,
        (id_habito,)
    )
    resultado = cursor.fetchone()

    if resultado is None:
        conexion.close()
        return False

    hecho_hoy, racha_actual, ultimo_dia_hecho = resultado

    # Ya fue marcado hoy
    if hecho_hoy == 1 and ultimo_dia_hecho == hoy:
        conexion.close()
        return False

    # Lógica de racha
    if ultimo_dia_hecho == ayer:
        nueva_racha = racha_actual + 1
    elif ultimo_dia_hecho == hoy:
        nueva_racha = racha_actual
    else:
        nueva_racha = 1

    cursor.execute(
        """
        UPDATE habitos
        SET hecho_hoy = 1,
            racha = ?,
            ultimo_dia_hecho = ?,
            ultima_fecha_check = ?
        WHERE id = ?
        """,
        (nueva_racha, hoy, hoy, id_habito)
    )

    conexion.commit()
    conexion.close()
    return True


def obtener_habitos_pendientes_con_hora():
    """
    Devuelve hábitos activos, no hechos hoy, que tengan hora asignada.
    """
    inicializar_habitos_del_dia()

    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT id, titulo, hora, ultima_fecha_notificacion
        FROM habitos
        WHERE activo = 1
          AND hecho_hoy = 0
          AND hora IS NOT NULL
          AND TRIM(hora) != ''
    """)

    habitos = cursor.fetchall()
    conexion.close()
    return habitos


def registrar_notificacion_habito(id_habito, fecha):
    """
    Guarda la fecha de la última notificación enviada
    para no repetir el popup una y otra vez en el mismo día.
    """
    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE habitos SET ultima_fecha_notificacion = ? WHERE id = ?",
        (fecha, id_habito)
    )

    conexion.commit()
    conexion.close()