import googletrans
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import speech_recognition as sr
from googletrans import Translator
import random

words_by_level = {
    "facil": ["gato", "perro", "manzana", "leche", "casa"],
    "medio": ["banano", "escuela", "amigo", "ventana", "amarillo"],
    "dificil": ["tecnologia", "universidad", "informacion", "pronunciacion", "imaginacion"]
}

# Puntos por nivel
points = {
    "facil": 10,
    "medio": 15,
    "dificil": 20
}

# Puntaje acumulado
total_score = 0

# Contador de aciertos
correct_answers = 0

# Loop para múltiples rondas
while True:
    palabra = input("Elige un nivel de dificultad (facil, medio, dificil): ")
    if palabra not in words_by_level:
        print("Nivel no válido. Intenta de nuevo.")
        continue
    
    word = random.choice(words_by_level[palabra])
    print(f"Tu palabra es: {word}")

    Translator = googletrans.Translator()
    translated = Translator.translate(word, dest="en")
    if palabra == "facil":
        print(f"Di la traducción al inglés: {translated.text}")

    duration = 5  # segundos de grabación
    sample_rate = 44100

    if palabra == "facil":
        print(f"Habla ahora (di la traducción al inglés: {translated.text})...")
    else:
        print("Habla ahora...")
    recording = sd.rec(
      int(duration * sample_rate), # el número de muestras a grabar
      samplerate=sample_rate,      # tasa de muestreo
      channels=1,                  # 1 significa grabación mono
      dtype="int16")               # tipo de datos para las muestras grabadas
    sd.wait()  # esperando a que termine la grabación

    wav.write("output.wav", sample_rate, recording)
    print("Grabación completa, ahora reconociendo...")

    recognizer = sr.Recognizer()
    with sr.AudioFile("output.wav") as source:
        audio = recognizer.record(source)

        try:
            text = recognizer.recognize_google(audio, language="en")
            print("Dijiste:", text)

            # Comparar con la traducción al inglés (ignorando mayúsculas)
            if text.lower() == translated.text.lower():
                total_score += points[palabra]
                correct_answers += 1
                print(f"¡Correcto! Has traducido correctamente '{word}' al inglés. Puntaje ganado: {points[palabra]}")
            else:
                print(f"Incorrecto. La traducción correcta de '{word}' era: {translated.text}")

        except sr.UnknownValueError:             # - si Google no pudo entender el habla debido a ruido o silencio
            print("No se pudo reconocer el habla.")
        except sr.RequestError as e:             # - si no hay conexión a Internet o la API no está disponible
            print(f"Error del servicio: {e}")
    
    print(f"Puntaje total acumulado: {total_score}")
    
    # Preguntar si quiere jugar otra ronda
    otra = input("¿Quieres jugar otra ronda? (sí/no): ").lower()
    if otra != "sí" and otra != "si":
        break

print(f"Total de puntos acumulados: {total_score}")
print(f"Total de aciertos: {correct_answers}")