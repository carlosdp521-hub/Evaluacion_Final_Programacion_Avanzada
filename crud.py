"""
crud.py
---------------------------------
Operaciones CRUD para Vehículos, Clientes y Arriendos (versión 3.0)
Proyecto: Sistema de Gestión de Vehículos
"""

from conexion import conectar
from vehiculo import Vehiculo
from tkinter import messagebox
import logging

logger = logging.getLogger(__name__)


MENSAJE_DATOS_INVALIDOS = (
    "Verifique los datos: el año debe estar entre 1990 y el año "
    "siguiente al actual, el valor diario debe ser un número mayor "
    "o igual a 0, y los campos de texto no pueden quedar vacíos."
)


# =====================================
# INSERTAR
# =====================================

def agregar_vehiculo(
    marca, modelo, anio, combustible,
    valor_diario, observaciones, imagen, estado
):

    vehiculo = Vehiculo(
        marca, modelo, anio, combustible,
        valor_diario, observaciones, imagen, estado
    )

    if not vehiculo.es_valido():
        messagebox.showerror("Error", MENSAJE_DATOS_INVALIDOS)
        return False

    conexion = conectar()

    if conexion is None:
        return False

    cursor = None

    try:

        cursor = conexion.cursor()

        sql = """
        INSERT INTO Vehiculos
        (marca, modelo, anio, combustible, valor_diario,
         observaciones, imagen, estado)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """

        cursor.execute(sql, vehiculo.obtener_datos())

        conexion.commit()

        messagebox.showinfo("Correcto", "Vehículo registrado correctamente.")

        return True

    except Exception as error:

        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")

        return False

    finally:

        if cursor is not None:
            cursor.close()

        conexion.close()


# =====================================
# MOSTRAR
# =====================================

def mostrar_vehiculos():

    conexion = conectar()

    if conexion is None:
        return []

    cursor = None

    try:

        cursor = conexion.cursor()

        cursor.execute("""
            SELECT
                id, marca, modelo, anio, combustible,
                valor_diario, observaciones, imagen, estado
            FROM Vehiculos
            ORDER BY id
        """)

        return cursor.fetchall()

    except Exception as error:

        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")

        return []

    finally:

        if cursor is not None:
            cursor.close()

        conexion.close()


# =====================================
# ACTUALIZAR
# =====================================

def actualizar_vehiculo(
    id, marca, modelo, anio, combustible,
    valor_diario, observaciones, imagen, estado
):

    vehiculo = Vehiculo(
        marca, modelo, anio, combustible,
        valor_diario, observaciones, imagen, estado
    )

    if not vehiculo.es_valido():
        messagebox.showerror("Error", MENSAJE_DATOS_INVALIDOS)
        return False

    conexion = conectar()

    if conexion is None:
        return False

    cursor = None

    try:

        cursor = conexion.cursor()

        sql = """
        UPDATE Vehiculos
        SET
            marca=%s,
            modelo=%s,
            anio=%s,
            combustible=%s,
            valor_diario=%s,
            observaciones=%s,
            imagen=%s,
            estado=%s
        WHERE id=%s
        """

        datos = (
            marca, modelo, anio, combustible,
            valor_diario, observaciones, imagen, estado, id
        )

        cursor.execute(sql, datos)

        conexion.commit()

        if cursor.rowcount == 0:
            messagebox.showwarning(
                "Atención", "No se encontró el vehículo a actualizar."
            )
            return False

        messagebox.showinfo("Actualizado", "Vehículo actualizado correctamente.")

        return True

    except Exception as error:

        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")

        return False

    finally:

        if cursor is not None:
            cursor.close()

        conexion.close()


# =====================================
# ELIMINAR
# =====================================

def eliminar_vehiculo(id):

    conexion = conectar()

    if conexion is None:
        return False

    cursor = None

    try:

        cursor = conexion.cursor()

        cursor.execute("DELETE FROM Vehiculos WHERE id=%s", (id,))

        conexion.commit()

        if cursor.rowcount == 0:
            messagebox.showwarning(
                "Atención", "No se encontró el vehículo a eliminar."
            )
            return False

        messagebox.showinfo("Correcto", "Vehículo eliminado.")

        return True

    except Exception as error:

        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")

        return False

    finally:

        if cursor is not None:
            cursor.close()

        conexion.close()


# =====================================
# BUSCAR
# =====================================

def buscar_vehiculos(texto):

    conexion = conectar()

    if conexion is None:
        return []

    cursor = None

    try:

        cursor = conexion.cursor()

        sql = """
        SELECT
            id, marca, modelo, anio, combustible,
            valor_diario, observaciones, imagen, estado
        FROM Vehiculos
        WHERE
            marca LIKE %s
            OR modelo LIKE %s
        ORDER BY marca
        """

        parametro = "%" + texto + "%"

        cursor.execute(sql, (parametro, parametro))

        return cursor.fetchall()

    except Exception as error:

        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")

        return []

    finally:

        if cursor is not None:
            cursor.close()

        conexion.close()


# =====================================
# ESTADÍSTICAS (para los indicadores KPI)
# =====================================

def obtener_estadisticas():
    """
    Calcula los indicadores que se muestran en la parte superior:
    total de vehículos, disponibles, arrendados e ingreso diario
    (suma del valor_diario de todos los vehículos registrados,
    es decir, el ingreso potencial si todo el inventario estuviera
    arrendado en un mismo día).

    Retorna una tupla: (total, disponibles, arrendados, ingreso_diario)
    """

    conexion = conectar()

    if conexion is None:
        return (0, 0, 0, 0)

    cursor = None

    try:

        cursor = conexion.cursor()

        cursor.execute("""
            SELECT
                COUNT(*),
                SUM(CASE WHEN estado = 'Disponible' THEN 1 ELSE 0 END),
                SUM(CASE WHEN estado = 'Arrendado' THEN 1 ELSE 0 END),
                COALESCE(SUM(valor_diario), 0)
            FROM Vehiculos
        """)

        total, disponibles, arrendados, ingreso_diario = cursor.fetchone()

        return (
            total or 0,
            disponibles or 0,
            arrendados or 0,
            float(ingreso_diario or 0),
        )

    except Exception as error:

        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")

        return (0, 0, 0, 0)

    finally:

        if cursor is not None:
            cursor.close()

        conexion.close()


# =====================================
# CLIENTES
# =====================================

def listar_clientes(texto=""):
    conexion = conectar()
    if conexion is None:
        return []
    cursor = None
    try:
        cursor = conexion.cursor()
        parametro = f"%{texto}%"
        cursor.execute("""
            SELECT id, rut, nombre, telefono, email
            FROM Clientes
            WHERE rut LIKE %s OR nombre LIKE %s OR email LIKE %s
            ORDER BY nombre
        """, (parametro, parametro, parametro))
        return cursor.fetchall()
    except Exception as error:
        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")
        return []
    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()


def guardar_cliente(rut, nombre, telefono, email, cliente_id=None):
    if not rut.strip() or not nombre.strip() or not telefono.strip():
        messagebox.showwarning("Datos incompletos", "RUT, nombre y teléfono son obligatorios.")
        return False
    conexion = conectar()
    if conexion is None:
        return False
    cursor = None
    try:
        cursor = conexion.cursor()
        if cliente_id is None:
            cursor.execute("""
                INSERT INTO Clientes (rut, nombre, telefono, email)
                VALUES (%s, %s, %s, %s)
            """, (rut.strip(), nombre.strip(), telefono.strip(), email.strip()))
        else:
            cursor.execute("""
                UPDATE Clientes SET rut=%s, nombre=%s, telefono=%s, email=%s
                WHERE id=%s
            """, (rut.strip(), nombre.strip(), telefono.strip(), email.strip(), cliente_id))
        conexion.commit()
        messagebox.showinfo("Correcto", "Cliente guardado correctamente.")
        return True
    except Exception as error:
        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")
        return False
    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()


def eliminar_cliente(cliente_id):
    conexion = conectar()
    if conexion is None:
        return False
    cursor = None
    try:
        cursor = conexion.cursor()
        cursor.execute("DELETE FROM Clientes WHERE id=%s", (cliente_id,))
        conexion.commit()
        if cursor.rowcount == 0:
            messagebox.showwarning("Atención", "No se encontró el cliente.")
            return False
        messagebox.showinfo("Correcto", "Cliente eliminado.")
        return True
    except Exception as error:
        logger.exception("No fue posible eliminar el cliente.")
        messagebox.showerror("Error", "No se puede eliminar el cliente. Verifique si tiene arriendos asociados.")
        return False
    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()


# =====================================
# ARRIENDOS
# =====================================

def opciones_clientes():
    return listar_clientes()


def opciones_vehiculos_disponibles():
    conexion = conectar()
    if conexion is None:
        return []
    cursor = None
    try:
        cursor = conexion.cursor()
        cursor.execute("""
            SELECT id, marca, modelo, valor_diario FROM Vehiculos
            WHERE estado='Disponible' ORDER BY marca, modelo
        """)
        return cursor.fetchall()
    except Exception as error:
        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")
        return []
    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()


def listar_arriendos():
    conexion = conectar()
    if conexion is None:
        return []
    cursor = None
    try:
        cursor = conexion.cursor()
        cursor.execute("""
            SELECT a.id, c.nombre, CONCAT(v.marca, ' ', v.modelo),
                   a.fecha_inicio, a.fecha_termino, a.valor_diario,
                   a.total, a.estado
            FROM Arriendos a
            JOIN Clientes c ON c.id=a.cliente_id
            JOIN Vehiculos v ON v.id=a.vehiculo_id
            ORDER BY a.id DESC
        """)
        return cursor.fetchall()
    except Exception as error:
        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")
        return []
    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()


def crear_arriendo(cliente_id, vehiculo_id, fecha_inicio, fecha_termino):
    if not cliente_id or not vehiculo_id or not fecha_inicio or not fecha_termino:
        messagebox.showwarning("Datos incompletos", "Seleccione cliente, vehículo y ambas fechas.")
        return False
    conexion = conectar()
    if conexion is None:
        return False
    cursor = None
    try:
        cursor = conexion.cursor()
        cursor.execute("SELECT valor_diario, estado FROM Vehiculos WHERE id=%s FOR UPDATE", (vehiculo_id,))
        fila = cursor.fetchone()
        if fila is None or fila[1] != 'Disponible':
            messagebox.showwarning("Vehículo no disponible", "El vehículo ya no está disponible para arriendo.")
            conexion.rollback()
            return False
        cursor.execute("SELECT DATEDIFF(%s, %s)", (fecha_termino, fecha_inicio))
        dias = cursor.fetchone()[0]
        if dias is None or dias <= 0:
            messagebox.showwarning("Fechas inválidas", "La fecha de término debe ser posterior a la de inicio.")
            conexion.rollback()
            return False
        valor_diario = float(fila[0])
        cursor.execute("""
            INSERT INTO Arriendos (cliente_id, vehiculo_id, fecha_inicio, fecha_termino, valor_diario, total, estado)
            VALUES (%s, %s, %s, %s, %s, %s, 'Activo')
        """, (cliente_id, vehiculo_id, fecha_inicio, fecha_termino, valor_diario, valor_diario * dias))
        cursor.execute("UPDATE Vehiculos SET estado='Arrendado' WHERE id=%s", (vehiculo_id,))
        conexion.commit()
        messagebox.showinfo("Correcto", "Arriendo registrado correctamente.")
        return True
    except Exception as error:
        conexion.rollback()
        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")
        return False
    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()


def finalizar_arriendo(arriendo_id):
    conexion = conectar()
    if conexion is None:
        return False
    cursor = None
    try:
        cursor = conexion.cursor()
        cursor.execute("SELECT vehiculo_id, estado FROM Arriendos WHERE id=%s FOR UPDATE", (arriendo_id,))
        fila = cursor.fetchone()
        if fila is None:
            messagebox.showwarning("Atención", "No se encontró el arriendo.")
            return False
        if fila[1] != 'Activo':
            messagebox.showwarning("Atención", "Este arriendo ya fue finalizado.")
            return False
        cursor.execute("UPDATE Arriendos SET estado='Finalizado' WHERE id=%s", (arriendo_id,))
        cursor.execute("UPDATE Vehiculos SET estado='Disponible' WHERE id=%s", (fila[0],))
        conexion.commit()
        messagebox.showinfo("Correcto", "Arriendo finalizado; el vehículo ya está disponible.")
        return True
    except Exception as error:
        conexion.rollback()
        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")
        return False
    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()


def obtener_informe():
    conexion = conectar()
    if conexion is None:
        return (0, 0, 0, 0, [])
    cursor = None
    try:
        cursor = conexion.cursor()
        cursor.execute("SELECT COUNT(*) FROM Clientes")
        clientes = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM Arriendos WHERE estado='Activo'")
        activos = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM Arriendos WHERE estado='Finalizado'")
        finalizados = cursor.fetchone()[0]
        cursor.execute("SELECT COALESCE(SUM(total), 0) FROM Arriendos")
        ingresos = float(cursor.fetchone()[0])
        cursor.execute("""
            SELECT CONCAT(v.marca, ' ', v.modelo), COUNT(a.id) cantidad, COALESCE(SUM(a.total), 0) total
            FROM Vehiculos v LEFT JOIN Arriendos a ON a.vehiculo_id=v.id
            GROUP BY v.id, v.marca, v.modelo
            ORDER BY cantidad DESC, total DESC LIMIT 5
        """)
        return (clientes, activos, finalizados, ingresos, cursor.fetchall())
    except Exception as error:
        logger.exception("Error en operación de base de datos.")
        messagebox.showerror("Error", "No fue posible completar la operación. Revise los datos y la conexión e inténtelo nuevamente.")
        return (0, 0, 0, 0, [])
    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()
