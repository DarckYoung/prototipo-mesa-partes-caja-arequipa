# ==============================================================================
# MODULO: persistencia.py
# Descripcion: Lectura y escritura persistente de expedientes en archivo plano
#              delimitado por barra vertical '|' (Tema 5).
# ==============================================================================

import os

ARCHIVO_DATOS = "expedientes_caja.txt"

DATOS_SEMILLA = [
    ("EXP-0001", "71458923", "QUISPE ROJAS MARIA ELENA", "RECLAMO LIBRO", 450.00, 1, "PENDIENTE"),
    ("EXP-0002", "42896514", "SANCHEZ DIAZ CARLOS ALBERTO", "REQUERIMIENTO CNA", 0.00, 3, "EN PROCESO"),
    ("EXP-0003", "73910482", "VASQUEZ TORRES LUCIA FERNANDA", "SOLICITUD EXCESO PAGO", 85.50, 2, "PENDIENTE"),
    ("EXP-0004", "18234567", "MENDOZA CHAVEZ JORGE LUIS", "RECLAMO LIBRO", 1200.00, 1, "ATENDIDO"),
]


def guardar_en_archivo(codigos, dnis, nombres, tipos, montos, prioridades, estados, ruta=ARCHIVO_DATOS):
    """Guarda los 7 arreglos paralelos en un archivo de texto delimitado por '|'."""
    try:
        with open(ruta, "w", encoding="utf-8") as archivo:
            for i in range(len(codigos)):
                linea = (
                    f"{codigos[i]}|{dnis[i]}|{nombres[i]}|{tipos[i]}|"
                    f"{montos[i]:.2f}|{prioridades[i]}|{estados[i]}\n"
                )
                archivo.write(linea)
        return True
    except IOError as error:
        print(f"\n[ERROR DE ARCHIVO] No se pudo guardar la informacion: {error}")
        return False


def cargar_desde_archivo(codigos, dnis, nombres, tipos, montos, prioridades, estados, ruta=ARCHIVO_DATOS):
    """Carga los expedientes desde el archivo de texto o crea los datos semilla."""
    if not os.path.exists(ruta):
        for reg in DATOS_SEMILLA:
            codigos.append(reg[0])
            dnis.append(reg[1])
            nombres.append(reg[2])
            tipos.append(reg[3])
            montos.append(reg[4])
            prioridades.append(reg[5])
            estados.append(reg[6])
        guardar_en_archivo(codigos, dnis, nombres, tipos, montos, prioridades, estados, ruta=ruta)
        return

    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea_limpia = linea.strip()
                if linea_limpia != "":
                    partes = linea_limpia.split("|")
                    if len(partes) == 7:
                        codigos.append(partes[0])
                        dnis.append(partes[1])
                        nombres.append(partes[2])
                        tipos.append(partes[3])
                        montos.append(float(partes[4]))
                        prioridades.append(int(partes[5]))
                        estados.append(partes[6])
    except (IOError, ValueError) as error:
        print(f"\n[AVISO] Error al leer el archivo de datos: {error}")
