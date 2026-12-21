"""
conexion.py
Conexión MySQL para Sistema de Gestión de Vehículos.
Configura DB_HOST, DB_PORT, DB_USER, DB_PASSWORD y DB_NAME mediante variables de entorno.
"""
import logging
import os
import tkinter as tk
from tkinter import messagebox
import mysql.connector
from mysql.connector import Error

logger = logging.getLogger(__name__)
APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
DB_HOST = os.getenv("DB_HOST", "127.0.0.1").strip()
DB_USER = os.getenv("DB_USER", "root").strip()
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "AgenciaVehiculos").strip()
try:
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
except (TypeError, ValueError):
    DB_PORT = 0

def _mostrar_error_conexion():
    try:
        messagebox.showerror("Error de conexión", "No fue posible conectar con la base de datos. Verifique el servicio MySQL y la configuración.")
    except tk.TclError:
        logger.warning("No hay interfaz gráfica disponible para mostrar el error.")

def conectar():
    """Retorna una conexión MySQL o None si no se pudo conectar."""
    if APP_ENV == "production" and (not DB_USER or not DB_PASSWORD):
        logger.error("Faltan DB_USER o DB_PASSWORD en producción.")
        _mostrar_error_conexion()
        return None
    if not DB_HOST or not DB_NAME or not DB_USER or not 1 <= DB_PORT <= 65535:
        logger.error("Configuración MySQL inválida.")
        _mostrar_error_conexion()
        return None
    try:
        conexion = mysql.connector.connect(host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME, port=DB_PORT, connection_timeout=5)
        if conexion.is_connected():
            return conexion
        conexion.close()
    except (Error, OSError, ValueError):
        logger.exception("No fue posible establecer conexión con MySQL.")
        _mostrar_error_conexion()
    return None
