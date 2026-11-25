#!/usr/bin/env python3
"""
Panel de Administración - Sistema de Reconocimiento Facial
Gestionar residentes, ver logs y fotos de acceso.
Usa base de datos local SQLite.
"""

from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
import os
import face_recognition
from datetime import datetime
from werkzeug.utils import secure_filename
import database

app = Flask(__name__)
app.secret_key = "acceso-facial-casa-2026"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGS_DIR = os.path.join(BASE_DIR, "logs")
PHOTOS_LOG_DIR = os.path.join(LOGS_DIR, "fotos")
PHOTOS_DIR = os.path.join(BASE_DIR, "data", "fotos")
os.makedirs(PHOTOS_LOG_DIR, exist_ok=True)
os.makedirs(PHOTOS_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def index():
    residents = database.get_residents()
    recent_logs = database.get_logs(20)
    return render_template("index.html", residents=residents, logs=recent_logs)

@app.route("/residents")
def residents():
    res = database.get_residents()
    return render_template("residents.html", residents=res)

@app.route("/remove/<name>")
def remove_resident(name):
    deleted = database.remove_resident(name)
    flash(f"Residente '{name}' eliminado ({deleted} encodings)", "success")
    return redirect(url_for("residents"))

@app.route("/add", methods=["GET", "POST"])
def add_resident():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("Nombre requerido", "error")
            return redirect(url_for("add_resident"))
        
        files = request.files.getlist("photos")
        count = 0
        person_dir = os.path.join(PHOTOS_DIR, name.replace(" ", "_"))
        os.makedirs(person_dir, exist_ok=True)
        
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                path = os.path.join(person_dir, f"{count+1}_{filename}")
                file.save(path)
                
                image = face_recognition.load_image_file(path)
                locs = face_recognition.face_locations(image)
                if len(locs) == 1:
                    enc = face_recognition.face_encodings(image, locs)[0]
                    database.add_encoding(name, enc)
                    count += 1
        
        if count > 0:
            flash(f"{name} agregado con {count} fotos", "success")
        else:
            flash("No se detectaron caras válidas en las fotos", "error")
        
        return redirect(url_for("residents"))
    
    return render_template("add.html")

@app.route("/logs")
def logs():
    all_logs = database.get_logs(200)
    return render_template("logs.html", logs=all_logs)

@app.route("/fotos/<filename>")
def serve_photo(filename):
    return send_from_directory(PHOTOS_LOG_DIR, filename)

if __name__ == "__main__":
    print("Panel de administración iniciado en http://127.0.0.1:5000")
    print("Base de datos: data/acceso.db")
    app.run(host="0.0.0.0", port=5000, debug=True)
