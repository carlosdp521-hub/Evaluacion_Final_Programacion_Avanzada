import unittest
from datetime import datetime

from vehiculo import Vehiculo


class VehiculoValidationTests(unittest.TestCase):
    def make_vehicle(self, **overrides):
        values = {
            "marca": "Toyota",
            "modelo": "Corolla",
            "anio": 2022,
            "combustible": "Gasolina",
            "valor_diario": 45000,
            "observaciones": "",
            "imagen": "",
            "estado": "Disponible",
        }
        values.update(overrides)
        return Vehiculo(**values)

    def test_valid_vehicle_is_accepted(self):
        self.assertTrue(self.make_vehicle().es_valido())

    def test_year_must_be_within_supported_range(self):
        current_year = datetime.now().year
        self.assertFalse(self.make_vehicle(anio=1989).validar_anio())
        self.assertFalse(self.make_vehicle(anio=current_year + 2).validar_anio())
        self.assertFalse(self.make_vehicle(anio="no-es-un-año").validar_anio())

    def test_required_text_fields_reject_blank_and_none(self):
        self.assertFalse(self.make_vehicle(marca="   ").validar_campos_texto())
        self.assertFalse(self.make_vehicle(modelo=None).validar_campos_texto())
        self.assertFalse(self.make_vehicle(combustible="").validar_campos_texto())

    def test_daily_rate_must_be_finite_and_non_negative(self):
        for value in (-1, "invalid", float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                self.assertFalse(self.make_vehicle(valor_diario=value).validar_valor_diario())

        self.assertTrue(self.make_vehicle(valor_diario=0).validar_valor_diario())
        self.assertTrue(self.make_vehicle(valor_diario="45000.50").validar_valor_diario())

    def test_state_must_be_supported(self):
        self.assertTrue(self.make_vehicle(estado="Disponible").validar_estado())
        self.assertTrue(self.make_vehicle(estado="Arrendado").validar_estado())
        self.assertFalse(self.make_vehicle(estado="En reparación").validar_estado())


if __name__ == "__main__":
    unittest.main()
