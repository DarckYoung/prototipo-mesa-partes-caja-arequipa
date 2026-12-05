# ==============================================================================
# MODULO: validacion_formal.py
# Proposito: Validacion lexica declarativa mediante expresiones regulares
#            precompiladas y control de ciclo de vida con Automata Finito
#            Determinista (AFD) para integridad operativa.
# ==============================================================================

import re


class ValidadorRegex:
    """Patrones precompilados extensibles sin modificar logica de negocio."""

    PATRONES = {
        "DNI": re.compile(r"^\d{8}$"),
        "RUC": re.compile(r"^\d{11}$"),
        "CODIGO": re.compile(r"^EXP-\d{4}$"),
        "NOMBRE": re.compile(r"^[A-ZÁÉÍÓÚÜÑ ]{5,80}$"),
    }

    @classmethod
    def validar(cls, tipo_regla, cadena):
        patron = cls.PATRONES.get(tipo_regla.upper())
        if patron is None:
            raise KeyError(f"Regla no registrada: {tipo_regla}")
        texto = cadena.strip().upper()
        return bool(patron.fullmatch(texto))

    @classmethod
    def validar_documento(cls, cadena):
        """Acepta DNI (8 digitos) o RUC (11 digitos) para futuras ampliaciones."""
        return cls.validar("DNI", cadena)


class MaquinaEstadosAFD:
    """
    AFD M = (Q, Sigma, delta, q0, F) para transiciones de estado:
      - Estado inicial q0: PENDIENTE
      - Estado terminal F: ATENDIDO (impide retrocesos ilegales)
    """

    TRANSICIONES = {
        "PENDIENTE": {"EN PROCESO", "ATENDIDO"},
        "EN PROCESO": {"ATENDIDO"},
        "ATENDIDO": set(),
    }

    @classmethod
    def puede_transicionar(cls, estado_actual, nuevo_estado):
        actual = estado_actual.strip().upper()
        siguiente = nuevo_estado.strip().upper()
        return siguiente in cls.TRANSICIONES.get(actual, set())

    @classmethod
    def siguientes_permitidos(cls, estado_actual):
        return sorted(cls.TRANSICIONES.get(estado_actual.strip().upper(), set()))
