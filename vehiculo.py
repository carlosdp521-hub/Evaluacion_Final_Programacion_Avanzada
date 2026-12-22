"""
vehiculo.py
---------------------------------
Clase Vehiculo (versión 3.0)
Proyecto: Sistema de Gestión de Vehículos
"""

from datetime import datetime
import math

ESTADOS_VALIDOS = ("Disponible", "Arrendado")


class Vehiculo:

    def __init__(
        self,
        marca,
        modelo,
        anio,
        combustible,
        valor_diario,
        observaciones="",
        imagen="",
        estado="Disponible",
    ):

        self.__marca = marca
        self.__modelo = modelo
        self.__anio = anio
        self.__combustible = combustible
        self.__valor_diario = valor_diario
        self.__observaciones = observaciones
        self.__imagen = imagen
        self.__estado = estado

    # ===========================
    # GETTERS
    # ===========================

    def get_marca(self):
        return self.__marca

    def get_modelo(self):
        return self.__modelo

    def get_anio(self):
        return self.__anio

    def get_combustible(self):
        return self.__combustible

    def get_valor_diario(self):
        return self.__valor_diario

    def get_observaciones(self):
        return self.__observaciones

    def get_imagen(self):
        return self.__imagen

    def get_estado(self):
        return self.__estado

    # ===========================
    # SETTERS
    # ===========================

    def set_marca(self, marca):
        self.__marca = marca

    def set_modelo(self, modelo):
        self.__modelo = modelo

    def set_anio(self, anio):
        self.__anio = anio

    def set_combustible(self, combustible):
        self.__combustible = combustible

    def set_valor_diario(self, valor_diario):
        self.__valor_diario = valor_diario

    def set_observaciones(self, observaciones):
        self.__observaciones = observaciones

    def set_imagen(self, imagen):
        self.__imagen = imagen

    def set_estado(self, estado):
        self.__estado = estado

    # ===========================
    # VALIDAR AÑO
    # ===========================

    def validar_anio(self):

        anio_actual = datetime.now().year

        try:
            anio_num = int(self.__anio)
        except (TypeError, ValueError):
            return False

        return 1990 <= anio_num <= anio_actual + 1

    # ===========================
    # VALIDAR CAMPOS DE TEXTO
    # ===========================

    def validar_campos_texto(self):
        """
        Verifica que marca, modelo y combustible no estén vacíos
        (ni sean solo espacios en blanco).
        """

        return all(
            isinstance(value, str) and bool(value.strip())
            for value in (self.__marca, self.__modelo, self.__combustible)
        )

    # ===========================
    # VALIDAR VALOR DIARIO
    # ===========================

    def validar_valor_diario(self):
        """
        El valor diario de arriendo debe ser un número mayor o
        igual a cero.
        """

        try:
            valor = float(self.__valor_diario)
        except (TypeError, ValueError):
            return False

        return math.isfinite(valor) and valor >= 0

    # ===========================
    # VALIDAR ESTADO
    # ===========================

    def validar_estado(self):
        return self.__estado in ESTADOS_VALIDOS

    # ===========================
    # VALIDAR VEHÍCULO COMPLETO
    # ===========================

    def es_valido(self):
        """
        Validación completa antes de insertar/actualizar en la BD.
        """

        return (
            self.validar_anio() and
            self.validar_campos_texto() and
            self.validar_valor_diario() and
            self.validar_estado()
        )

    # ===========================
    # RETORNAR DATOS
    # ===========================

    def obtener_datos(self):

        return (
            self.__marca,
            self.__modelo,
            self.__anio,
            self.__combustible,
            self.__valor_diario,
            self.__observaciones,
            self.__imagen,
            self.__estado,
        )

    # ===========================
    # MOSTRAR OBJETO
    # ===========================

    def __str__(self):

        return (
            f"{self.__marca} "
            f"{self.__modelo} "
            f"({self.__anio}) - "
            f"{self.__combustible} - "
            f"${self.__valor_diario}/día - "
            f"{self.__estado}"
        )
