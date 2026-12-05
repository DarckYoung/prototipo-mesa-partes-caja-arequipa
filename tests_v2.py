# ==============================================================================
# MODULO: tests_v2.py
# Proposito: Pruebas unitarias de validacion regex, AFD de estados, cifrado,
#            control de acceso por roles (RBAC) y SQLite cifrado.
# ==============================================================================

import os
import sqlite3
import tempfile
import unittest

from modelos import Expediente
from repositorio_sqlite import RepositorioSQLite
from seguridad import CifradorDatosSensibles
from validacion_formal import MaquinaEstadosAFD, ValidadorRegex


class TestArquitecturaV2(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "test_caja_v2.db")
        self.cifrador = CifradorDatosSensibles("clave_prueba_segura")
        self.repo = RepositorioSQLite(db_path=self.db_path, cifrador=self.cifrador)

    def tearDown(self):
        self.tmp.cleanup()

    def test_01_regex_y_afd_estados(self):
        self.assertTrue(ValidadorRegex.validar("DNI", "75849302"))
        self.assertFalse(ValidadorRegex.validar("DNI", "7145A"))
        self.assertTrue(ValidadorRegex.validar("CODIGO", "EXP-0005"))
        self.assertTrue(ValidadorRegex.validar("NOMBRE", "RODRIGUEZ PEREZ ANA MARIA"))
        self.assertTrue(MaquinaEstadosAFD.puede_transicionar("PENDIENTE", "EN PROCESO"))
        self.assertFalse(MaquinaEstadosAFD.puede_transicionar("ATENDIDO", "PENDIENTE"))

    def test_02_rbac_autenticacion_y_permisos(self):
        admin = self.repo.autenticar("admin", "AdminCaja#2026")
        operador = self.repo.autenticar("plataforma", "Operador#2026")
        consulta = self.repo.autenticar("auditor", "Consulta#2026")

        with self.assertRaises(PermissionError):
            self.repo.autenticar("admin", "ClaveIncorrecta")

        # Solo ADMIN ve DNI sin enmascarar y auditoria
        self.assertEqual(self.repo.listar(admin, filtro="EXP-0001")[0].dni, "71458923")
        self.assertEqual(self.repo.listar(operador, filtro="EXP-0001")[0].dni, "****8923")
        self.assertTrue(len(self.repo.obtener_auditoria(admin)) >= 4)

        with self.assertRaises(PermissionError):
            self.repo.obtener_auditoria(operador)
        with self.assertRaises(PermissionError):
            self.repo.actualizar_estado(consulta, "EXP-0001", "ATENDIDO")

    def test_03_sqlite_cifrado_y_flujo_afd(self):
        admin = self.repo.autenticar("admin", "AdminCaja#2026")
        cod = self.repo.siguiente_codigo(admin)
        self.assertEqual(cod, "EXP-0005")
        exp = Expediente(cod, "75849302", "RODRIGUEZ PEREZ ANA MARIA", "SOLICITUD EXCESO PAGO", 320.50)
        self.repo.guardar(admin, exp)

        with sqlite3.connect(self.db_path) as conn:
            fila = conn.execute(
                "SELECT dni_cifrado, nombre_cifrado FROM expedientes WHERE codigo = ?", ("EXP-0005",)
            ).fetchone()
            self.assertNotEqual(fila[0], "75849302")
            self.assertNotEqual(fila[1], "RODRIGUEZ PEREZ ANA MARIA")

        self.repo.actualizar_estado(admin, "EXP-0005", "EN PROCESO")
        self.repo.actualizar_estado(admin, "EXP-0005", "ATENDIDO")
        with self.assertRaises(ValueError):
            self.repo.actualizar_estado(admin, "EXP-0005", "PENDIENTE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
