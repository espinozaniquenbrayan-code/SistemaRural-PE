"""Pruebas automatizadas del sistema de citas (CP01 a CP16).

Se ejecutan con:  python -m pytest -v
Usan un archivo temporal para no tocar el citas.txt real.
"""
import builtins
import importlib
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import sistema_rural


def escribir(sistema_funcion, entradas):
    """Ejecuta un método simulando lo que el usuario escribe y devuelve lo que se imprimió."""
    salida = io.StringIO()
    with patch.object(builtins, "input", side_effect=entradas), redirect_stdout(salida):
        sistema_funcion()
    return salida.getvalue()


class PruebasCitas(unittest.TestCase):
    def setUp(self):
        importlib.reload(sistema_rural)
        self.carpeta = tempfile.TemporaryDirectory()
        self.archivo = os.path.join(self.carpeta.name, "citas.txt")
        sistema_rural.ARCHIVO_DATOS = self.archivo
        self.sistema = sistema_rural.SistemaCitas()

    def tearDown(self):
        self.carpeta.cleanup()

    # --- utilidades ---
    def registrar(self, dni="12345678", codigo="CIT-001", telefono="999888777",
                  fecha="25/11/2026", paciente="Ana Prueba"):
        return escribir(self.sistema.registrar_cita,
                        [paciente, dni, telefono, "Pediatría", fecha, codigo])

    def citas(self):
        return self.sistema._SistemaCitas__citas

    def codigos(self):
        return [c.obtener_codigo() for c in self.citas()]

    # --- CP01 a CP05: registro ---
    def test_cp01_dni_valido_registra_la_cita(self):
        self.registrar()
        self.assertEqual(len(self.citas()), 1)
        self.assertEqual(self.citas()[0].obtener_estado(), "Pendiente")

    def test_cp02_dni_con_letras_es_rechazado(self):
        self.registrar(dni="12345ABC")
        self.assertEqual(len(self.citas()), 0)

    def test_cp03_dni_de_longitud_incorrecta_es_rechazado(self):
        self.registrar(dni="1234567")
        self.assertEqual(len(self.citas()), 0)

    def test_cp04_campo_vacio_es_rechazado(self):
        self.registrar(paciente="")
        self.assertEqual(len(self.citas()), 0)

    def test_cp05_codigo_repetido_es_rechazado(self):
        self.registrar(codigo="CIT-001")
        self.registrar(dni="87654321", codigo="cit-001")
        self.assertEqual(len(self.citas()), 1)

    # --- CP06 a CP08: buscar, estado y orden ---
    def test_cp06_buscar_cita_existente_y_no_existente(self):
        self.registrar(codigo="CIT-001")
        encontrada = escribir(self.sistema.buscar_cita, ["CIT-001"])
        no_encontrada = escribir(self.sistema.buscar_cita, ["CIT-999"])
        self.assertIn("Cita encontrada", encontrada)
        self.assertIn("No se encontro", no_encontrada)

    def test_cp07_cambiar_estado_a_atendida(self):
        self.registrar()
        escribir(self.sistema.actualizar_estado, ["CIT-001", "Atendida"])
        self.assertEqual(self.citas()[0].obtener_estado(), "Atendida")

    def test_cp08_ordenar_por_codigo(self):
        self.registrar(dni="11111111", codigo="CIT-002")
        self.registrar(dni="22222222", codigo="CIT-001")
        escribir(self.sistema.ordenar_citas, [])
        self.assertEqual(self.codigos(), ["CIT-001", "CIT-002"])

    # --- CP09 a CP12: archivo, capacidad y encapsulamiento ---
    def test_cp09_guardar_y_recuperar_datos(self):
        self.registrar()
        otro = sistema_rural.SistemaCitas()
        self.assertEqual([c.obtener_codigo() for c in otro._SistemaCitas__citas], ["CIT-001"])

    def test_cp10_archivo_danado_no_rompe_el_programa(self):
        with open(self.archivo, "w", encoding="utf-8") as f:
            f.write("esto no es un archivo valido\n")
        otro = sistema_rural.SistemaCitas()
        self.assertEqual(otro._SistemaCitas__citas, [])

    def test_cp11_capacidad_maxima(self):
        sistema_rural.MAX = 2
        self.registrar(dni="11111111", codigo="CIT-001")
        self.registrar(dni="22222222", codigo="CIT-002")
        salida = self.registrar(dni="33333333", codigo="CIT-003")
        self.assertEqual(len(self.citas()), 2)
        self.assertIn("Capacidad", salida)

    def test_cp12_atributos_privados(self):
        self.registrar()
        cita = self.citas()[0]
        self.assertFalse(hasattr(cita, "dni"))
        self.assertFalse(hasattr(cita, "estado"))
        self.assertEqual(cita.obtener_dni(), "12345678")

    # --- CP13 a CP16: validaciones que el prototipo todavía NO tiene ---
    def test_cp13_fecha_imposible_debe_ser_rechazada(self):
        self.registrar(fecha="32/13/2026")
        self.assertEqual(len(self.citas()), 0)

    def test_cp14_orden_numerico_de_codigos(self):
        self.registrar(dni="11111111", codigo="CIT-10")
        self.registrar(dni="22222222", codigo="CIT-2")
        escribir(self.sistema.ordenar_citas, [])
        self.assertEqual(self.codigos(), ["CIT-2", "CIT-10"])

    def test_cp15_estado_no_valido_debe_ser_rechazado(self):
        self.registrar()
        escribir(self.sistema.actualizar_estado, ["CIT-001", "xyz"])
        self.assertEqual(self.citas()[0].obtener_estado(), "Pendiente")

    def test_cp16_telefono_con_letras_debe_ser_rechazado(self):
        self.registrar(telefono="abc")
        self.assertEqual(len(self.citas()), 0)


if __name__ == "__main__":
    unittest.main()
