# ==============================================================================
# MODULO: modelos.py
# Proposito: Entidad de dominio encapsulada bajo modelo sistemico E-P-S.
# ==============================================================================

from datetime import datetime
from validacion_formal import ValidadorRegex, MaquinaEstadosAFD


class Expediente:
    """Entidad de tramite documentario con validacion declarativa y AFD de estado."""

    PRIORIDADES_NEGOCIO = {
        "RECLAMO LIBRO": 1,
        "SOLICITUD EXCESO PAGO": 2,
        "REQUERIMIENTO CNA": 3,
    }

    def __init__(
        self,
        codigo,
        dni,
        nombre,
        tipo_tramite,
        monto,
        prioridad=None,
        estado="PENDIENTE",
        fecha_registro=None,
        validar_formato_dni=True,
    ):
        if not ValidadorRegex.validar("CODIGO", codigo):
            raise ValueError(f"Codigo invalido (formato esperado EXP-0000): {codigo}")
        if validar_formato_dni and not ValidadorRegex.validar("DNI", dni):
            raise ValueError(f"DNI invalido (se requieren 8 digitos): {dni}")
        if not ValidadorRegex.validar("NOMBRE", nombre):
            raise ValueError("Nombre invalido (solo letras y espacios, minimo 5 caracteres).")
        if float(monto) < 0:
            raise ValueError("El monto involucrado no puede ser negativo.")

        estado_norm = estado.strip().upper()
        if estado_norm not in MaquinaEstadosAFD.TRANSICIONES:
            raise ValueError(f"Estado no permitido: {estado}")

        self.codigo = codigo.strip().upper()
        self.dni = dni.strip()
        self.nombre = nombre.strip().upper()
        self.tipo_tramite = tipo_tramite.strip().upper()
        self.monto = float(monto)
        self.prioridad = (
            int(prioridad)
            if prioridad is not None
            else self.PRIORIDADES_NEGOCIO.get(self.tipo_tramite, 3)
        )
        self.estado = estado_norm
        self.fecha_registro = fecha_registro or datetime.now().strftime("%Y-%m-%d %H:%M")

    def etiqueta_prioridad(self):
        return {1: "1-ALTA", 2: "2-MEDIA", 3: "3-BAJA"}.get(self.prioridad, "3-BAJA")
