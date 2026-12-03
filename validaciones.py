# ==============================================================================
# MODULO: validaciones.py
# Descripcion: Funciones puras de validacion, normalizacion de cadenas y
#              generacion de codigos correlativos (Temas 2, 4 y 6).
# ==============================================================================


def normalizar_texto(texto):
    """Elimina espacios extremos y convierte el texto a mayusculas."""
    return texto.strip().upper()


def validar_dni(dni_texto):
    """Verifica que el DNI tenga exactamente 8 digitos numericos."""
    dni_limpio = dni_texto.strip()
    return len(dni_limpio) == 8 and dni_limpio.isdigit()


def validar_nombre(nombre_texto):
    """Verifica que el nombre normalizado tenga al menos 5 caracteres."""
    return len(normalizar_texto(nombre_texto)) >= 5


def validar_monto(monto_texto):
    """Valida que el monto sea un numero real mayor o igual a cero."""
    try:
        valor = float(monto_texto.strip())
        if valor >= 0:
            return True, valor
        return False, 0.0
    except ValueError:
        return False, 0.0


def obtener_nombre_prioridad(nivel):
    """Convierte el nivel numerico de prioridad SBS a texto descriptivo."""
    if nivel == 1:
        return "1-ALTA (Reclamo SBS)"
    elif nivel == 2:
        return "2-MEDIA (Solicitud)"
    return "3-BAJA (Requerimiento)"


def obtener_etiqueta_prioridad(nivel):
    """Devuelve etiqueta corta de prioridad para impresion tabular."""
    if nivel == 1:
        return "1-ALTA"
    elif nivel == 2:
        return "2-MEDIA"
    return "3-BAJA"


def generar_codigo_expediente(codigos):
    """Genera el siguiente codigo correlativo EXP-XXXX sin duplicar existentes."""
    max_num = 0
    for codigo in codigos:
        if codigo.startswith("EXP-"):
            sufijo = codigo[4:]
            if sufijo.isdigit():
                num = int(sufijo)
                if num > max_num:
                    max_num = num
    return f"EXP-{max_num + 1:04d}"
