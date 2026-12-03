# ==============================================================================
# MODULO: tests_prototipo.py
# Descripcion: Suite de pruebas automatizadas para validar los casos de prueba
#              CP-01 a CP-05 y el conteo recursivo del prototipo.
# ==============================================================================

import os
import tempfile
import unittest

from validaciones import validar_dni, normalizar_texto, validar_monto, generar_codigo_expediente
from persistencia import cargar_desde_archivo, guardar_en_archivo
from operaciones_arreglos import (
    buscar_por_codigo_o_dni,
    ordenar_burbuja,
    contar_estado_recursivo,
)


class TestMesaPartesCajaArequipa(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.ruta_prueba = os.path.join(self.temp_dir.name, "expedientes_test.txt")
        self.codigos, self.dnis, self.nombres = [], [], []
        self.tipos, self.montos, self.prioridades, self.estados = [], [], [], []
        cargar_desde_archivo(
            self.codigos, self.dnis, self.nombres, self.tipos,
            self.montos, self.prioridades, self.estados, ruta=self.ruta_prueba
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_cp01_validacion_dni_y_registro(self):
        self.assertFalse(validar_dni("7145A"))
        self.assertTrue(validar_dni("75849302"))
        self.assertEqual(normalizar_texto("  rodriguez perez ana maria "), "RODRIGUEZ PEREZ ANA MARIA")
        ok, monto = validar_monto("320.50")
        self.assertTrue(ok)
        self.assertEqual(monto, 320.50)
        self.assertEqual(generar_codigo_expediente(self.codigos), "EXP-0005")

    def test_cp02_carga_semilla_inicial(self):
        self.assertEqual(len(self.codigos), 4)
        self.assertTrue(os.path.exists(self.ruta_prueba))

    def test_cp03_busqueda_lineal_codigo_y_dni(self):
        self.assertEqual(buscar_por_codigo_o_dni(self.codigos, self.dnis, "exp-0003"), [2])
        self.assertEqual(buscar_por_codigo_o_dni(self.codigos, self.dnis, "71458923"), [0])
        self.assertEqual(buscar_por_codigo_o_dni(self.codigos, self.dnis, "99999999"), [])

    def test_cp04_ordenamiento_burbuja_sincronizado(self):
        ordenar_burbuja(
            self.codigos, self.dnis, self.nombres, self.tipos,
            self.montos, self.prioridades, self.estados, modo=1
        )
        self.assertEqual(self.prioridades, [1, 1, 2, 3])
        idx_exp2 = self.codigos.index("EXP-0002")
        self.assertEqual(self.dnis[idx_exp2], "42896514")

    def test_cp05_persistencia_y_recarga(self):
        self.codigos.append("EXP-0005")
        self.dnis.append("75849302")
        self.nombres.append("RODRIGUEZ PEREZ ANA MARIA")
        self.tipos.append("SOLICITUD EXCESO PAGO")
        self.montos.append(320.50)
        self.prioridades.append(2)
        self.estados.append("PENDIENTE")
        guardar_en_archivo(
            self.codigos, self.dnis, self.nombres, self.tipos,
            self.montos, self.prioridades, self.estados, ruta=self.ruta_prueba
        )
        c2, d2, n2, t2, m2, p2, e2 = [], [], [], [], [], [], []
        cargar_desde_archivo(c2, d2, n2, t2, m2, p2, e2, ruta=self.ruta_prueba)
        self.assertEqual(len(c2), 5)
        self.assertEqual(c2[-1], "EXP-0005")
        self.assertEqual(contar_estado_recursivo(e2, "PENDIENTE"), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
