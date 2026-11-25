#!/usr/bin/env python3
"""
Sistema de Reconocimiento Facial - Módulo de Acceso
Control de acceso para residentes - Prototipo casa
Con saludo por voz, anti-spoofing básico y guardado de fotos.
"""

import face_recognition
import cv2
import os
import time
from datetime import datetime
import pyttsx3
import threading
from scipy.spatial import distance as dist
import database

# Configuración
LOGS_DIR = "logs"
PHOTOS_LOG_DIR = os.path.join(LOGS_DIR, "fotos")
TOLERANCE = 0.5
PROCESS_EVERY_N_FRAMES = 2
UNLOCK_COOLDOWN = 8
EAR_THRESHOLD = 0.25
EAR_CONSEC_FRAMES = 2

try:
    tts_engine = pyttsx3.init()
    tts_engine.setProperty('rate', 150)
    tts_engine.setProperty('volume', 0.9)
    voices = tts_engine.getProperty('voices')
    for voice in voices:
        if 'spanish' in voice.name.lower() or 'es' in voice.id.lower():
            tts_engine.setProperty('voice', voice.id)
            break
except Exception as e:
    print(f"⚠ Advertencia TTS: {e}")
    print("   El saludo por voz puede no funcionar. En Linux instala: sudo apt install espeak-ng")
    tts_engine = None

def speak(text):
    if tts_engine is None:
        return
    def _speak():
        try:
            tts_engine.say(text)
            tts_engine.runAndWait()
        except:
            pass
    threading.Thread(target=_speak, daemon=True).start()

def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    ear = (A + B) / (2.0 * C)
    return ear

def unlock_door(name):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n🔓 ACCESO CONCEDIDO - {name} - {timestamp}")
    print("   [SIMULACIÓN] Puerta desbloqueada por 5 segundos...")
    return True

def log_access(name, granted=True, confidence=None, frame=None, is_entry=True):
    os.makedirs(PHOTOS_LOG_DIR, exist_ok=True)
    now = datetime.now()
    timestamp_str = now.strftime("%Y-%m-%d_%H-%M-%S")
    photo_filename = None
    if frame is not None:
        tipo = "ingreso" if is_entry else "salida"
        safe_name = name.replace(" ", "_")
        photo_filename = f"{timestamp_str}_{safe_name}_{tipo}.jpg"
        photo_path = os.path.join(PHOTOS_LOG_DIR, photo_filename)
        cv2.imwrite(photo_path, frame)
    acceso = "concedido" if granted else "denegado"
    tipo = "ingreso" if is_entry else "salida"
    conf = round(float(confidence), 3) if confidence is not None else None
    database.log_access(name, acceso, tipo, conf, photo_filename)

def load_known_faces():
    encodings, names = database.get_all_encodings()
    if not encodings:
        print("❌ No hay residentes registrados.")
        print("   Usa el panel de administración o ejecuta: python3 enroll.py")
        return [], []
    print(f"✓ Cargados {len(set(names))} residentes")
    print(f"  Total encodings: {len(encodings)}")
    return encodings, names

def main():
    print("=" * 60)
    print("  SISTEMA DE ACCESO FACIAL - PROTOTIPO CASA")
    print("  Con saludo por voz + anti-spoofing básico")
    print("=" * 60)
    known_encodings, known_names = load_known_faces()
    if not known_encodings:
        return
    print("\nIniciando cámara...")
    print("Presiona Q para salir")
    print(f"Tolerancia: {TOLERANCE} | Cooldown: {UNLOCK_COOLDOWN}s")
    print("Anti-spoofing: requiere parpadeo para acceso\n")
    video = cv2.VideoCapture(0)
    if not video.isOpened():
        print("❌ Error: No se pudo abrir la cámara")
        return
    frame_count = 0
    last_unlock = {}
    consecutive_blinks = 0
    blink_detected = False
    last_greet = {}
    face_locations = []
    face_names = []
    face_distances = []
    while True:
        ret, frame = video.read()
        if not ret:
            break
        frame_count += 1
        display = frame.copy()
        if frame_count % PROCESS_EVERY_N_FRAMES == 0:
            small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
            rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_small)
            face_encodings = face_recognition.face_encodings(rgb_small, face_locations)
            landmarks_list = face_recognition.face_landmarks(rgb_small, face_locations)
            face_names = []
            face_distances = []
            for i, face_encoding in enumerate(face_encodings):
                matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=TOLERANCE)
                name = "Desconocido"
                distance = 1.0
                if True in matches:
                    distances = face_recognition.face_distance(known_encodings, face_encoding)
                    best_idx = distances.argmin()
                    if matches[best_idx]:
                        name = known_names[best_idx]
                        distance = distances[best_idx]
                face_names.append(name)
                face_distances.append(distance)
                if i < len(landmarks_list):
                    landmarks = landmarks_list[i]
                    left_eye = landmarks.get("left_eye", [])
                    right_eye = landmarks.get("right_eye", [])
                    if left_eye and right_eye:
                        left_ear = eye_aspect_ratio(left_eye)
                        right_ear = eye_aspect_ratio(right_eye)
                        ear = (left_ear + right_ear) / 2.0
                        if ear < EAR_THRESHOLD:
                            consecutive_blinks += 1
                        else:
                            if consecutive_blinks >= EAR_CONSEC_FRAMES:
                                blink_detected = True
                            consecutive_blinks = 0
                if name != "Desconocido":
                    now = time.time()
                    last = last_unlock.get(name, 0)
                    if now - last > UNLOCK_COOLDOWN and blink_detected:
                        unlock_door(name)
                        log_access(name, granted=True, confidence=1-distance, frame=frame, is_entry=True)
                        last_unlock[name] = now
                        blink_detected = False
                        if now - last_greet.get(name, 0) > 15:
                            speak(f"bienvenido {name}")
                            last_greet[name] = now
                else:
                    if distance < 0.65:
                        log_access("Desconocido", granted=False, confidence=1-distance, frame=frame)
        for (top, right, bottom, left), name, dist in zip(face_locations, face_names, face_distances):
            top *= 2
            right *= 2
            bottom *= 2
            left *= 2
            color = (0, 255, 0) if name != "Desconocido" else (0, 0, 255)
            cv2.rectangle(display, (left, top), (right, bottom), color, 2)
            label = name
            if name != "Desconocido":
                label += f" ({1-dist:.0%})"
            cv2.rectangle(display, (left, bottom - 40), (right, bottom), color, cv2.FILLED)
            cv2.putText(display, label, (left + 6, bottom - 10), cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
        status = "Listo - Presiona Q para salir"
        if blink_detected:
            status = "Parpadeo detectado ✓"
        cv2.putText(display, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(display, f"Residentes: {len(set(known_names))}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        cv2.imshow("Control de Acceso Facial - Casa", display)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    video.release()
    cv2.destroyAllWindows()
    print("\n✓ Sistema detenido")

if __name__ == "__main__":
    main()
