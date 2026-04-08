"""
Juego de Traducción al Inglés con Reconocimiento de Voz
Interfaz educativa para practicar traducciones del español al inglés
"""
import googletrans
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import speech_recognition as sr
from googletrans import Translator
import random
import os
import sys
from datetime import datetime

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

# Contador por nivel
correct_by_level = {"facil": 0, "medio": 0, "dificil": 0}
total_by_level = {"facil": 0, "medio": 0, "dificil": 0}

# Archivo de audio temporal
AUDIO_FILE = "output.wav"


def clean_audio_file():
    """Elimina el archivo de audio temporal si existe."""
    if os.path.exists(AUDIO_FILE):
        try:
            os.remove(AUDIO_FILE)
        except Exception as e:
            print(f"Advertencia: No se pudo eliminar el archivo temporal: {e}")


def get_valid_level():
    """Obtiene un nivel válido del usuario."""
    while True:
        nivel = input("\nElige un nivel de dificultad (facil, medio, dificil): ").lower().strip()
        if nivel in words_by_level:
            return nivel
        print("❌ Nivel no válido. Intenta de nuevo.")


def record_audio(duration=5, sample_rate=44100):
    """Graba audio del micrófono."""
    try:
        print(f"\n🎤 Habla ahora ({duration} segundos)...")
        recording = sd.rec(
            int(duration * sample_rate),
            samplerate=sample_rate,
            channels=1,
            dtype="int16"
        )
        sd.wait()
        wav.write(AUDIO_FILE, sample_rate, recording)
        return True
    except Exception as e:
        print(f"❌ Error al grabar audio: {e}")
        return False


def recognize_speech():
    """Reconoce el habla del archivo de audio."""
    try:
        recognizer = sr.Recognizer()
        with sr.AudioFile(AUDIO_FILE) as source:
            audio = recognizer.record(source)
        text = recognizer.recognize_google(audio, language="en")
        return text.strip()
    except sr.UnknownValueError:
        return None
    except sr.RequestError as e:
        print(f"⚠️  Error del servicio de reconocimiento: {e}")
        return None


def show_statistics():
    """Muestra estadísticas detalladas del juego."""
    print("\n" + "="*50)
    print("📊 ESTADÍSTICAS FINALES DEL JUEGO")
    print("="*50)
    print(f"Puntaje Total: {total_score} puntos")
    print(f"Respuestas Correctas: {correct_answers} de {sum(total_by_level.values())}")
    accuracy = (correct_answers / sum(total_by_level.values()) * 100) if sum(total_by_level.values()) > 0 else 0
    print(f"Precisión General: {accuracy:.1f}%")
    
    print("\n📈 Por Nivel de Dificultad:")
    for level in ["facil", "medio", "dificil"]:
        total = total_by_level[level]
        correct = correct_by_level[level]
        if total > 0:
            level_accuracy = (correct / total * 100)
            print(f"  • {level.upper()}: {correct}/{total} ({level_accuracy:.1f}%)")
    print("="*50 + "\n")


# Loop para múltiples rondas
try:
    print("\n🎮 ¡Bienvenido al Juego de Traducción al Inglés!")
    print("Aprende inglés traduciendo palabras en español.\n")
    
    while True:
        nivel = get_valid_level()
        
        word = random.choice(words_by_level[nivel])
        print(f"\n📝 Tu palabra es: '{word}'")
        
        translator = googletrans.Translator()
        translated = translator.translate(word, dest="en")
        english_word = translated.text
        
        print(f"💡 Pista: Traduce '{word}' al inglés")
        
        # Grabar audio
        if not record_audio():
            print("Saltando ronda por error en grabación...")
            continue
        
        # Reconocer habla
        recognized_text = recognize_speech()
        
        if recognized_text is None:
            print("❌ No se pudo reconocer lo que dijiste. Intenta de nuevo.")
        else:
            print(f"🔊 Dijiste: '{recognized_text}'")
            
            # Comparar respuestas
            if recognized_text.lower() == english_word.lower():
                score_gained = points[nivel]
                total_score += score_gained
                correct_answers += 1
                correct_by_level[nivel] += 1
                print(f"✅ ¡Correcto! La traducción de '{word}' es '{english_word}'")
                print(f"   +{score_gained} puntos | Puntuación total: {total_score}")
            else:
                print(f"❌ Incorrecto. La respuesta correcta era: '{english_word}'")
        
        # Actualizar contador por nivel
        total_by_level[nivel] += 1
        
        # Limpiar archivo de audio
        clean_audio_file()
        
        # Preguntar por otra ronda
        otra = input("\n¿Quieres jugar otra ronda? (sí/no): ").lower().strip()
        if otra not in ["sí", "si", "yes", "y"]:
            break

except KeyboardInterrupt:
    print("\n\n⚠️  Juego interrumpido por el usuario.")
except Exception as e:
    print(f"\n❌ Error inesperado: {e}")
finally:
    # Mostrar estadísticas antes de salir
    if total_by_level["facil"] > 0 or total_by_level["medio"] > 0 or total_by_level["dificil"] > 0:
        show_statistics()
    
    # Limpiar archivo de audio
    clean_audio_file()
    print("Gracias por jugar. ¡Hasta luego! 👋")
