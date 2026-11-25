#!/usr/bin/env python3
"""
Base de datos local SQLite para el sistema de reconocimiento facial.
Almacena residentes (con encodings) y logs de acceso.
100% local, sin internet. Compatible Windows y Linux.
"""

import sqlite3
import os
import pickle
import numpy as np
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "acceso.db")

def get_connection():
    """Retorna una conexión a la base de datos"""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Crea las tablas si no existen"""
    conn = get_connection()
    c = conn.cursor()
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS residentes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            encoding BLOB NOT NULL,
            fecha_registro TEXT NOT NULL
        )
    """)
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS accesos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            nombre TEXT NOT NULL,
            acceso TEXT NOT NULL,
            tipo TEXT NOT NULL,
            confianza REAL,
            foto TEXT
        )
    """)
    
    conn.commit()
    conn.close()

def add_encoding(nombre, encoding):
    conn = get_connection()
    c = conn.cursor()
    encoding_blob = pickle.dumps(encoding)
    fecha = datetime.now().isoformat()
    c.execute(
        "INSERT INTO residentes (nombre, encoding, fecha_registro) VALUES (?, ?, ?)",
        (nombre, encoding_blob, fecha)
    )
    conn.commit()
    conn.close()

def get_all_encodings():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT nombre, encoding FROM residentes")
    rows = c.fetchall()
    conn.close()
    
    encodings = []
    names = []
    for row in rows:
        encodings.append(pickle.loads(row["encoding"]))
        names.append(row["nombre"])
    return encodings, names

def get_residents():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT nombre, COUNT(*) as cantidad 
        FROM residentes 
        GROUP BY nombre 
        ORDER BY nombre
    """)
    rows = c.fetchall()
    conn.close()
    return [(row["nombre"], row["cantidad"]) for row in rows]

def remove_resident(nombre):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM residentes WHERE nombre = ?", (nombre,))
    conn.commit()
    deleted = c.rowcount
    conn.close()
    return deleted

def log_access(nombre, acceso, tipo="ingreso", confianza=None, foto=None):
    conn = get_connection()
    c = conn.cursor()
    timestamp = datetime.now().isoformat()
    c.execute("""
        INSERT INTO accesos (timestamp, nombre, acceso, tipo, confianza, foto)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (timestamp, nombre, acceso, tipo, confianza, foto))
    conn.commit()
    conn.close()

def get_logs(limit=100):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT timestamp, nombre, acceso, tipo, confianza, foto 
        FROM accesos 
        ORDER BY id DESC 
        LIMIT ?
    """, (limit,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

init_db()
