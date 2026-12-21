import math
import unittest
from datetime import datetime

from vehiculo import Vehiculo


class VehiculoValidationTests(unittest.TestCase):
    def crear(self, **overrides):
        data = {
            "marca": "Toyota",
            "modelo": "Corolla",
            "anio": 2022,
            "combustible": "Gasolina",
            "valor_diario": 45000,
            "observaciones": "",
            "imagen": "",
            "estado": "Disponible",
        }
        data.update(overrides)
        return Vehiculo(**data)

    def test_vehiculo_valido(self):
        self.assertTrue(self.crear().es_valido())

    def test_rechaza_campos_no_string(self):
        self.assertFalse(self.crear(marca=None).es_valido())
        self.assertFalse(self.crear(modelo=123).es_valido())

    def test_rechaza_anio_fuera_de_rango_o_invalido(self):
        self.assertFalse(self.crear(anio=1989).es_valido())
        self.assertFalse(self.crear(anio=datetime.now().year + 2).es_valido())
        self.assertFalse(self.crear(anio="dos mil").es_valido())

    def test_rechaza_valor_negativo_no_numerico_y_no_finito(self):
        for value in (-1, 'abc', float('nan'), float('inf'), -float('inf')):
            with self.subTest(value=value):
                self.assertFalse(self.crear(valor_diario=value).es_valido())

    def test_rechaza_estado_desconocido(self):
        self.assertFalse(self.crear(estado="En reparación").es_valido())

    def test_obtener_datos_normaliza_valores_validos(self):
        datos = self.crear(marca=" Toyota ", valor_diario="45000").obtener_datos()
        self.assertEqual(datos[0], "Toyota")
        self.assertEqual(datos[4], 45000.0)


if __name__ == "__main__":
    unittest.main()
