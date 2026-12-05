# ==============================================================================
# MODULO: repositorio_sqlite.py
# Proposito: Persistencia relacional en SQLite (cero costo) protegida por roles,
#            autenticacion PBKDF2, cifrado en reposo y bitacora de auditoria.
# ==============================================================================

import sqlite3
from datetime import datetime
from modelos import Expediente
from seguridad import (
    CifradorDatosSensibles,
    SesionUsuario,
    enmascarar_dni,
    hash_password,
    verificar_password,
)
from validacion_formal import MaquinaEstadosAFD, ValidadorRegex


class RepositorioSQLite:
    """Controla autenticacion RBAC, cifrado transparente y consultas auditadas."""

    def __init__(self, db_path="expedientes_caja_v2.db", cifrador=None):
        self.db_path = db_path
        self.cifrador = cifrador or CifradorDatosSensibles()
        self._inicializar_esquema()

    def _inicializar_esquema(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS usuarios (
                    username TEXT PRIMARY KEY,
                    password_hash TEXT NOT NULL,
                    rol TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS expedientes (
                    codigo TEXT PRIMARY KEY,
                    dni_hash TEXT NOT NULL,
                    dni_cifrado TEXT NOT NULL,
                    nombre_cifrado TEXT NOT NULL,
                    tipo_tramite TEXT NOT NULL,
                    monto REAL NOT NULL,
                    prioridad INTEGER NOT NULL,
                    estado TEXT NOT NULL,
                    fecha_registro TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS auditoria_eventos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    usuario TEXT NOT NULL,
                    rol TEXT NOT NULL,
                    codigo TEXT NOT NULL,
                    accion TEXT NOT NULL,
                    detalle TEXT NOT NULL,
                    fecha_evento TEXT NOT NULL
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_dni_hash ON expedientes(dni_hash)")
            cols_aud = {fila[1] for fila in conn.execute("PRAGMA table_info(auditoria_eventos)").fetchall()}
            if "usuario" not in cols_aud:
                conn.execute("ALTER TABLE auditoria_eventos ADD COLUMN usuario TEXT NOT NULL DEFAULT 'sistema'")
            if "rol" not in cols_aud:
                conn.execute("ALTER TABLE auditoria_eventos ADD COLUMN rol TEXT NOT NULL DEFAULT 'ADMIN'")
            conn.commit()

            if conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
                usuarios_iniciales = [
                    ("admin", hash_password("AdminCaja#2026"), "ADMIN"),
                    ("plataforma", hash_password("Operador#2026"), "OPERADOR"),
                    ("auditor", hash_password("Consulta#2026"), "CONSULTA"),
                ]
                conn.executemany(
                    "INSERT INTO usuarios (username, password_hash, rol) VALUES (?, ?, ?)",
                    usuarios_iniciales,
                )
                conn.commit()

            if conn.execute("SELECT COUNT(*) FROM expedientes").fetchone()[0] == 0:
                sesion_sistema = SesionUsuario("admin", "ADMIN")
                semilla = [
                    Expediente("EXP-0001", "71458923", "QUISPE ROJAS MARIA ELENA", "RECLAMO LIBRO", 450.00, 1, "PENDIENTE"),
                    Expediente("EXP-0002", "42896514", "SANCHEZ DIAZ CARLOS ALBERTO", "REQUERIMIENTO CNA", 0.00, 3, "EN PROCESO"),
                    Expediente("EXP-0003", "73910482", "VASQUEZ TORRES LUCIA FERNANDA", "SOLICITUD EXCESO PAGO", 85.50, 2, "PENDIENTE"),
                    Expediente("EXP-0004", "18234567", "MENDOZA CHAVEZ JORGE LUIS", "RECLAMO LIBRO", 1200.00, 1, "ATENDIDO"),
                ]
                for exp in semilla:
                    self.guardar(sesion_sistema, exp, accion="CARGA_INICIAL")

    def autenticar(self, username, password):
        """Valida credenciales contra PBKDF2 y retorna una SesionUsuario."""
        with sqlite3.connect(self.db_path) as conn:
            fila = conn.execute(
                "SELECT password_hash, rol FROM usuarios WHERE username = ?",
                (username.strip().lower(),),
            ).fetchone()
        if not fila or not verificar_password(password, fila[0]):
            raise PermissionError("Usuario o contraseña incorrectos.")
        return SesionUsuario(username.strip().lower(), fila[1])

    def siguiente_codigo(self, sesion):
        sesion.exigir_permiso("registrar")
        with sqlite3.connect(self.db_path) as conn:
            filas = conn.execute("SELECT codigo FROM expedientes").fetchall()
        max_num = 0
        for (cod,) in filas:
            if ValidadorRegex.validar("CODIGO", cod):
                max_num = max(max_num, int(cod.split("-")[1]))
        return f"EXP-{max_num + 1:04d}"

    def guardar(self, sesion, exp, accion="REGISTRO"):
        sesion.exigir_permiso("registrar")
        dni_hash = self.cifrador.indice_busqueda(exp.dni)
        dni_cif = self.cifrador.cifrar(exp.dni)
        nom_cif = self.cifrador.cifrar(exp.nombre)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO expedientes
                (codigo, dni_hash, dni_cifrado, nombre_cifrado, tipo_tramite, monto, prioridad, estado, fecha_registro)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exp.codigo, dni_hash, dni_cif, nom_cif,
                    exp.tipo_tramite, exp.monto, exp.prioridad, exp.estado, exp.fecha_registro,
                ),
            )
            conn.execute(
                "INSERT INTO auditoria_eventos (usuario, rol, codigo, accion, detalle, fecha_evento) VALUES (?, ?, ?, ?, ?, ?)",
                (sesion.username, sesion.rol, exp.codigo, accion, f"Estado={exp.estado}, Prio={exp.prioridad}", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
            conn.commit()

    def listar(self, sesion, orden="prioridad", filtro=""):
        sesion.exigir_permiso("buscar")
        criterio = filtro.strip().upper()
        col_orden = "prioridad ASC, codigo ASC" if orden == "prioridad" else "codigo ASC"
        with sqlite3.connect(self.db_path) as conn:
            if criterio:
                dni_h = self.cifrador.indice_busqueda(criterio)
                cur = conn.execute(
                    f"SELECT codigo, dni_cifrado, nombre_cifrado, tipo_tramite, monto, prioridad, estado, fecha_registro "
                    f"FROM expedientes WHERE codigo LIKE ? OR dni_hash = ? ORDER BY {col_orden}",
                    (f"%{criterio}%", dni_h),
                )
            else:
                cur = conn.execute(
                    f"SELECT codigo, dni_cifrado, nombre_cifrado, tipo_tramite, monto, prioridad, estado, fecha_registro "
                    f"FROM expedientes ORDER BY {col_orden}"
                )
            resultados = []
            puede_ver_dni = sesion.tiene_permiso("ver_sensible")
            for cod, dni_c, nom_c, tipo, monto, prio, est, fecha in cur.fetchall():
                dni_real = self.cifrador.descifrar(dni_c)
                dni_visible = dni_real if puede_ver_dni else enmascarar_dni(dni_real)
                resultados.append(
                    Expediente(
                        cod,
                        dni_visible,
                        self.cifrador.descifrar(nom_c),
                        tipo,
                        monto,
                        prio,
                        est,
                        fecha,
                        validar_formato_dni=puede_ver_dni,
                    )
                )
        if orden == "nombre":
            resultados.sort(key=lambda e: e.nombre)
        return resultados

    def actualizar_estado(self, sesion, codigo, nuevo_estado):
        sesion.exigir_permiso("cambiar_estado")
        cod = codigo.strip().upper()
        siguiente = nuevo_estado.strip().upper()
        with sqlite3.connect(self.db_path) as conn:
            fila = conn.execute("SELECT estado FROM expedientes WHERE codigo = ?", (cod,)).fetchone()
            if not fila:
                raise ValueError(f"Expediente {cod} no encontrado.")
            actual = fila[0]
            if not MaquinaEstadosAFD.puede_transicionar(actual, siguiente):
                permitidos = ", ".join(MaquinaEstadosAFD.siguientes_permitidos(actual)) or "NINGUNO (estado terminal)"
                raise ValueError(f"Transicion AFD rechazada: {actual} -> {siguiente}. Permitidos: {permitidos}")
            conn.execute("UPDATE expedientes SET estado = ? WHERE codigo = ?", (siguiente, cod))
            conn.execute(
                "INSERT INTO auditoria_eventos (usuario, rol, codigo, accion, detalle, fecha_evento) VALUES (?, ?, ?, ?, ?, ?)",
                (sesion.username, sesion.rol, cod, "TRANSICION_AFD", f"{actual} -> {siguiente}", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
            conn.commit()

    def obtener_auditoria(self, sesion, limite=50):
        """Solo administradores pueden consultar la bitacora completa de base de datos."""
        sesion.exigir_permiso("ver_auditoria")
        with sqlite3.connect(self.db_path) as conn:
            return conn.execute(
                "SELECT id, usuario, rol, codigo, accion, detalle, fecha_evento "
                "FROM auditoria_eventos ORDER BY id DESC LIMIT ?",
                (limite,),
            ).fetchall()
