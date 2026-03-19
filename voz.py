import os
import sys
import uuid
import queue
import json
import subprocess
import tempfile
import winsound
from pathlib import Path
import threading

import sounddevice as sd
from vosk import Model, KaldiRecognizer


# =====================================
# ESTADO GLOBAL DE AUDIO
# =====================================

q = queue.Queue()
bloqueo_voz = threading.Lock()
escucha_habilitada = True


# =====================================
# RUTAS
# =====================================

def ruta_base_proyecto():
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


BASE_DIR = ruta_base_proyecto()

RUTA_MODELO_VOSK = BASE_DIR / "vosk-model-small-es-0.42"
RUTA_PIPER_EXE = BASE_DIR / "piper" / "piper.exe"
RUTA_PIPER_MODELO = BASE_DIR / "piper" / "es_ES-sharvard-medium.onnx"


# =====================================
# VOSK
# =====================================

model = Model(str(RUTA_MODELO_VOSK))
rec = KaldiRecognizer(model, 16000)


# =====================================
# HELPERS DE AUDIO
# =====================================

def vaciar_cola_audio():
    while not q.empty():
        try:
            q.get_nowait()
        except queue.Empty:
            break


def resetear_recognizer():
    global rec
    rec = KaldiRecognizer(model, 16000)


# =====================================
# CALLBACK DE MICROFONO
# =====================================

def callback(indata, frames, time, status):
    global escucha_habilitada

    if status:
        print("STATUS:", status)

    if not escucha_habilitada:
        return

    q.put(bytes(indata))


# =====================================
# TTS
# =====================================

def hablar(texto):
    """
    Genera un WAV temporal con Piper, lo reproduce y luego lo borra.
    Mientras habla, deshabilita temporalmente la escucha para que
    Ocho no se escuche a sí mismo.
    """
    global escucha_habilitada

    texto = (texto or "").strip()
    if not texto:
        return

    print("Asistente:", texto)

    if not RUTA_PIPER_EXE.exists():
        print(f"Error: no encontré piper.exe en {RUTA_PIPER_EXE}")
        return

    if not RUTA_PIPER_MODELO.exists():
        print(f"Error: no encontré el modelo de Piper en {RUTA_PIPER_MODELO}")
        return

    archivo_temp = Path(tempfile.gettempdir()) / f"ocho_tts_{uuid.uuid4().hex}.wav"

    with bloqueo_voz:
        escucha_habilitada = False
        vaciar_cola_audio()
        resetear_recognizer()

        try:
            comando = [
                str(RUTA_PIPER_EXE),
                "--model", str(RUTA_PIPER_MODELO),
                "--output_file", str(archivo_temp)
            ]

            subprocess.run(
                comando,
                input=texto,
                text=True,
                capture_output=True,
                check=True
            )

            if not archivo_temp.exists():
                print("Error: Piper no generó el archivo de audio.")
                return

            winsound.PlaySound(str(archivo_temp), winsound.SND_FILENAME)

        except subprocess.CalledProcessError as e:
            print("Error ejecutando Piper:")
            print("returncode:", e.returncode)
            print("stdout:", e.stdout)
            print("stderr:", e.stderr)

        except Exception as e:
            print("Error en hablar():", e)

        finally:
            try:
                if archivo_temp.exists():
                    archivo_temp.unlink()
            except Exception as e:
                print("No pude borrar el archivo temporal:", e)

            vaciar_cola_audio()
            resetear_recognizer()
            escucha_habilitada = True


# =====================================
# STT
# =====================================

def escuchar():
    with sd.RawInputStream(
        samplerate=16000,
        blocksize=8000,
        dtype="int16",
        channels=1,
        callback=callback
    ):
        print("🎤 Escuchando...")

        while True:
            data = q.get()

            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                texto = result["text"].strip().lower()

                if texto:
                    return texto