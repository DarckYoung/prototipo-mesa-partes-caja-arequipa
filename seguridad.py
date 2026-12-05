# ==============================================================================
# MODULO: seguridad.py
# Proposito: Cifrado simetrico autenticado, hashing de contraseñas con salt,
#            control de acceso basado en roles (RBAC) y enmascaramiento de datos.
# ==============================================================================

import base64
import hashlib
import hmac
import os


ROLES_PERMISOS = {
    "ADMIN": {"registrar", "buscar", "ver_sensible", "cambiar_estado", "ver_auditoria", "ver_bd_completa"},
    "OPERADOR": {"registrar", "buscar", "cambiar_estado"},
    "CONSULTA": {"buscar"},
}


class SesionUsuario:
    """Representa la sesion autenticada y sus privilegios en el sistema."""

    def __init__(self, username, rol):
        if rol not in ROLES_PERMISOS:
            raise ValueError(f"Rol no reconocido: {rol}")
        self.username = username
        self.rol = rol
        self.permisos = ROLES_PERMISOS[rol]

    def tiene_permiso(self, permiso):
        return permiso in self.permisos

    def exigir_permiso(self, permiso):
        if not self.tiene_permiso(permiso):
            raise PermissionError(
                f"Acceso denegado para rol '{self.rol}': requiere privilegio '{permiso}'."
            )


def hash_password(password, salt=None):
    """Genera salt aleatorio + hash PBKDF2-HMAC-SHA256 (cero dependencias externas)."""
    salt_bytes = salt or os.urandom(16)
    derivado = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt_bytes, 120_000, dklen=32
    )
    return base64.b64encode(salt_bytes).decode("ascii") + "$" + base64.b64encode(derivado).decode("ascii")


def verificar_password(password, almacenado):
    """Compara contraseña contra hash almacenado en tiempo constante."""
    try:
        salt_b64, hash_b64 = almacenado.split("$", 1)
        salt_bytes = base64.b64decode(salt_b64.encode("ascii"))
        esperado = hash_password(password, salt=salt_bytes)
        return hmac.compare_digest(esperado, almacenado)
    except Exception:
        return False


def enmascarar_dni(dni):
    """Oculta los primeros digitos del DNI para roles sin privilegio de lectura plena."""
    return "****" + dni[-4:] if len(dni) >= 4 else "****"


class CifradorDatosSensibles:
    """Cifrado de flujo SHA-256 en modo CTR + autenticacion HMAC-SHA256 en reposo."""

    def __init__(self, clave_maestra=None):
        secreto = clave_maestra or os.environ.get(
            "CAJA_AREQUIPA_KEY", "CajaArequipa_Cajamarca_2026_ClaveLocal"
        )
        self._clave_enc = hashlib.pbkdf2_hmac(
            "sha256", secreto.encode("utf-8"), b"salt_enc_caja_v2", 100_000, dklen=32
        )
        self._clave_mac = hashlib.pbkdf2_hmac(
            "sha256", secreto.encode("utf-8"), b"salt_mac_caja_v2", 100_000, dklen=32
        )

    def _flujo_clave(self, nonce, longitud):
        bloques = bytearray()
        contador = 0
        while len(bloques) < longitud:
            bloque = hashlib.sha256(
                self._clave_enc + nonce + contador.to_bytes(4, "big")
            ).digest()
            bloques.extend(bloque)
            contador += 1
        return bytes(bloques[:longitud])

    def cifrar(self, texto_plano):
        datos = texto_plano.encode("utf-8")
        nonce = os.urandom(16)
        flujo = self._flujo_clave(nonce, len(datos))
        cifrado = bytes(a ^ b for a, b in zip(datos, flujo))
        etiqueta = hmac.new(self._clave_mac, nonce + cifrado, hashlib.sha256).digest()
        return base64.urlsafe_b64encode(nonce + cifrado + etiqueta).decode("ascii")

    def descifrar(self, token_b64):
        bruto = base64.urlsafe_b64decode(token_b64.encode("ascii"))
        if len(bruto) < 48:
            raise ValueError("Token cifrado corrupto o truncado.")
        nonce, cifrado, etiqueta = bruto[:16], bruto[16:-32], bruto[-32:]
        esperada = hmac.new(self._clave_mac, nonce + cifrado, hashlib.sha256).digest()
        if not hmac.compare_digest(etiqueta, esperada):
            raise ValueError("Fallo de integridad: datos alterados.")
        flujo = self._flujo_clave(nonce, len(cifrado))
        return bytes(a ^ b for a, b in zip(cifrado, flujo)).decode("utf-8")

    def indice_busqueda(self, valor):
        return hmac.new(
            self._clave_mac, valor.strip().upper().encode("utf-8"), hashlib.sha256
        ).hexdigest()
