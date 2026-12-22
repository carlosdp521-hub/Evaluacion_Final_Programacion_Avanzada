"""
conexion.py
-----------------------------
Conexión a la base de datos MySQL
Proyecto: Sistema de Gestión de Vehículos (v3.0)

Las credenciales se leen de variables de entorno para no dejarlas
escritas directamente en el código fuente (buena práctica de
seguridad). Si no existen, se usan valores por defecto pensados
para un entorno de desarrollo local.

Para configurarlas en Windows/Linux/Mac antes de ejecutar main.py:

    Windows (cmd):   set DB_PASSWORD=tu_password
    Linux/Mac:       export DB_PASSWORD=tu_password
"""

import os
import mysql.connector
from mysql.connector import Error
from tkinter import messagebox

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "AgenciaVehiculos")
try:
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
except ValueError as error:
    raise ValueError("DB_PORT debe ser un número entero entre 1 y 65535.") from error

if not 1 <= DB_PORT <= 65535:
    raise ValueError("DB_PORT debe estar entre 1 y 65535.")


def conectar():
    """
    Retorna una conexión a MySQL.
    Si ocurre un error, muestra un mensaje al usuario y devuelve None.
    """

    try:

        conexion = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            port=DB_PORT
        )

        if conexion.is_connected():
            return conexion

    except Error as error:

        messagebox.showerror(
            "Error de conexión",
            f"No fue posible conectar con MySQL.\n\n{error}"
        )

        return None
