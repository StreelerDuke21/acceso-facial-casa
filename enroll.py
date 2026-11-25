#!/usr/bin/env python3
"""
Sistema de Reconocimiento Facial - Módulo de Registro (Enrollment)
Para control de acceso residencial - Prototipo casa

Uso: python3 enroll.py
"""

import face_recognition
import cv2
import os
from datetime import datetime
import database

# Configuración
PHOTOS_DIR = os.path.join("data", "fotos")
NUM_PHOTOS = 5  # Número de fotos a capturar por persona

def capture_face(name):
    """Captura múltiples fotos de una persona y extrae encodings"""
    print(f"\n📸 Registrando a: {name}")
    print(f"Se capturarán {NUM_PHOTOS} fotos.")
    print("Instrucciones:")
    print("  - Mira a la cámara")
    print("  - Presiona ESPACIO para capturar cada foto")
    print("  - Presiona Q para cancelar")
    print("  - Varía ligeramente la posición/iluminación entre fotos")
    
    video = cv2.VideoCapture(0)
    if not video.isOpened():
        print("❌ Error: No se pudo abrir la cámara")
        return []
    
    encodings = []
    photos_captured = 0
    person_dir = os.path.join(PHOTOS_DIR, name.replace(" ", "_"))
    os.makedirs(person_dir, exist_ok=True)
    
    while photos_captured < NUM_PHOTOS:
        ret, frame = video.read()
        if not ret:
            break
            
        display = frame.copy()
        cv2.putText(display, f"Fotos: {photos_captured}/{NUM_PHOTOS}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(display, "ESPACIO = capturar | Q = cancelar", (10, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.imshow("Registro Facial", display)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord(' '):
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            
            if len(face_locations) == 1:
                face_encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]
                encodings.append(face_encoding)
                
                photo_path = os.path.join(person_dir, f"{photos_captured+1}.jpg")
                cv2.imwrite(photo_path, frame)
                
                photos_captured += 1
                print(f"  ✓ Foto {photos_captured} capturada")
            elif len(face_locations) == 0:
                print("  ⚠ No se detectó ninguna cara")
            else:
                print("  ⚠ Se detectaron múltiples caras. Solo una persona a la vez.")
                
        elif key == ord('q'):
            print("❌ Registro cancelado")
            break
    
    video.release()
    cv2.destroyAllWindows()
    
    return encodings

def main():
    print("=" * 50)
    print("  SISTEMA DE REGISTRO FACIAL - CONTROL DE ACCESO")
    print("  (Base de datos local SQLite)")
    print("=" * 50)
    
    while True:
        name = input("\nNombre del residente (o 'salir' para terminar): ").strip()
        if name.lower() in ['salir', 'exit', 'q']:
            break
        if not name:
            continue
        
        residents = database.get_residents()
        existing = [r[0] for r in residents]
        if name in existing:
            resp = input(f"'{name}' ya está registrado. ¿Agregar más fotos? (s/n): ")
            if resp.lower() != 's':
                continue
        
        encodings = capture_face(name)
        
        if encodings:
            for enc in encodings:
                database.add_encoding(name, enc)
            print(f"✓ {name} registrado con {len(encodings)} encodings")
        else:
            print(f"⚠ No se capturaron encodings para {name}")
    
    print("\n✓ Registro finalizado")
    residents = database.get_residents()
    print(f"Total de personas registradas: {len(residents)}")

if __name__ == "__main__":
    main()
