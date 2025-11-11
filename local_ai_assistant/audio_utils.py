import vosk
import sounddevice as sd
import json
import queue
import pyttsx3
from pathlib import Path
import os
import requests
import zipfile

# --- Vosk Model Setup ---
MODEL_DIR = "vosk-model"
MODEL_NAME = "vosk-model-small-en-us-0.15"
MODEL_PATH = Path(MODEL_DIR) / MODEL_NAME
MODEL_URL = f"https://alphacephei.com/vosk/models/{MODEL_NAME}.zip"

if not MODEL_PATH.exists():
    print(f"Vosk model not found. Downloading and extracting to '{MODEL_DIR}'...")
    os.makedirs(MODEL_DIR, exist_ok=True)
    zip_path = Path(MODEL_DIR) / f"{MODEL_NAME}.zip"

    with requests.get(MODEL_URL, stream=True) as r:
        r.raise_for_status()
        with open(zip_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)

    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(MODEL_DIR)

    os.remove(zip_path)
    print("Vosk model downloaded successfully.")

vosk.SetLogLevel(-1) # Suppress verbose Vosk logging
model = vosk.Model(str(MODEL_PATH))
samplerate = int(sd.query_devices(None, 'input')['default_samplerate'])
q = queue.Queue()

def audio_callback(indata, frames, time, status):
    """This is called (from a separate thread) for each audio block."""
    if status:
        print(status, file=sys.stderr)
    q.put(bytes(indata))

# --- Core Audio Functions ---

def listen_for_wake_word(wake_word="hey computer"):
    """
    Listens continuously and returns True when the wake word is detected.
    """
    recognizer = vosk.KaldiRecognizer(model, samplerate)
    print(f"Listening for wake word: '{wake_word}'...")

    with sd.RawInputStream(samplerate=samplerate, blocksize=8000, device=None, dtype='int16', channels=1, callback=audio_callback):
        while True:
            data = q.get()
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                if wake_word in result.get("text", ""):
                    print("Wake word detected!")
                    return True

def listen_and_transcribe():
    """
    Listens for a single command and transcribes it.
    """
    recognizer = vosk.KaldiRecognizer(model, samplerate)
    print("Listening for your command...")

    with sd.RawInputStream(samplerate=samplerate, blocksize=8000, device=None, dtype='int16', channels=1, callback=audio_callback):
        while True:
            data = q.get()
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").strip()
                if text: # Stop listening once we have a complete phrase
                    print(f"You said: {text}")
                    return text

def speak(text):
    """
    Converts text to speech and plays it.
    """
    engine = pyttsx3.init()
    print(f"AI Speaking: {text}")
    engine.say(text)
    engine.runAndWait()
