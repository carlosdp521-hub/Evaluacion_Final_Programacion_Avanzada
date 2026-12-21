"""
vehiculo.py - Clase y validaciones del vehículo.
"""
import math
from datetime import datetime

ESTADOS_VALIDOS = ("Disponible", "Arrendado")

class Vehiculo:
    def __init__(self, marca, modelo, anio, combustible, valor_diario, observaciones="", imagen="", estado="Disponible"):
        self.__marca = marca
        self.__modelo = modelo
        self.__anio = anio
        self.__combustible = combustible
        self.__valor_diario = valor_diario
        self.__observaciones = observaciones
        self.__imagen = imagen
        self.__estado = estado

    def get_marca(self): return self.__marca
    def get_modelo(self): return self.__modelo
    def get_anio(self): return self.__anio
    def get_combustible(self): return self.__combustible
    def get_valor_diario(self): return self.__valor_diario
    def get_observaciones(self): return self.__observaciones
    def get_imagen(self): return self.__imagen
    def get_estado(self): return self.__estado
    def set_marca(self, valor): self.__marca = valor
    def set_modelo(self, valor): self.__modelo = valor
    def set_anio(self, valor): self.__anio = valor
    def set_combustible(self, valor): self.__combustible = valor
    def set_valor_diario(self, valor): self.__valor_diario = valor
    def set_observaciones(self, valor): self.__observaciones = valor
    def set_imagen(self, valor): self.__imagen = valor
    def set_estado(self, valor): self.__estado = valor

    def validar_anio(self):
        try:
            if isinstance(self.__anio, bool): return False
            texto = str(self.__anio).strip()
            anio = int(texto)
            if texto not in (str(anio), f"{anio}.0"): return False
        except (TypeError, ValueError, OverflowError):
            return False
        return 1990 <= anio <= datetime.now().year + 1

    @staticmethod
    def _texto_no_vacio(valor):
        return isinstance(valor, str) and bool(valor.strip())

    def validar_campos_texto(self):
        return all(self._texto_no_vacio(valor) for valor in (self.__marca, self.__modelo, self.__combustible))

    def validar_valor_diario(self):
        try:
            if isinstance(self.__valor_diario, bool): return False
            valor = float(self.__valor_diario)
        except (TypeError, ValueError, OverflowError):
            return False
        return math.isfinite(valor) and valor >= 0

    def validar_estado(self):
        return isinstance(self.__estado, str) and self.__estado in ESTADOS_VALIDOS

    def es_valido(self):
        return self.validar_anio() and self.validar_campos_texto() and self.validar_valor_diario() and self.validar_estado()

    def obtener_datos(self):
        return (self.__marca.strip(), self.__modelo.strip(), int(float(self.__anio)), self.__combustible.strip(), float(self.__valor_diario), self.__observaciones if isinstance(self.__observaciones, str) else "", self.__imagen if isinstance(self.__imagen, str) else "", self.__estado)

    def __str__(self):
        return f"{self.__marca} {self.__modelo} ({self.__anio}) - {self.__combustible} - ${self.__valor_diario}/día - {self.__estado}"
