# -*- coding: utf-8 -*-
"""
Script de reestructuracion modular y automatizacion de commits Git.
Proyecto: Prototipo Mesa de Partes Digital - Caja Arequipa (Agencia Cajamarca)
Curso: Fundamentos de Programacion (CIIN1205P) - UPN Cajamarca
Autor: Leonardo Pereda, Anthony Jhordan

Uso:
    python reestructurar_y_commitear.py
    (Ejecutar dentro de la carpeta raiz de 'proyecto_caja_arequipa')
"""

import os
import shutil
import subprocess
import sys


VALIDACIONES_PY = '''# ==============================================================================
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
'''

PERSISTENCIA_PY = '''# ==============================================================================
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
                    f"{montos[i]:.2f}|{prioridades[i]}|{estados[i]}\\n"
                )
                archivo.write(linea)
        return True
    except IOError as error:
        print(f"\\n[ERROR DE ARCHIVO] No se pudo guardar la informacion: {error}")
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
        print(f"\\n[AVISO] Error al leer el archivo de datos: {error}")
'''

OPERACIONES_ARREGLOS_PY = '''# ==============================================================================
# MODULO: operaciones_arreglos.py
# Descripcion: Algoritmos de busqueda lineal, ordenamiento burbuja sincronizado
#              sobre 7 listas paralelas y conteo recursivo (Temas 3, 4 y 7).
# ==============================================================================

from validaciones import normalizar_texto


def intercambiar_registros(codigos, dnis, nombres, tipos, montos, prioridades, estados, i, j):
    """Intercambia simultaneamente la posicion i y j en las 7 listas paralelas."""
    codigos[i], codigos[j] = codigos[j], codigos[i]
    dnis[i], dnis[j] = dnis[j], dnis[i]
    nombres[i], nombres[j] = nombres[j], nombres[i]
    tipos[i], tipos[j] = tipos[j], tipos[i]
    montos[i], montos[j] = montos[j], montos[i]
    prioridades[i], prioridades[j] = prioridades[j], prioridades[i]
    estados[i], estados[j] = estados[j], estados[i]


def buscar_por_codigo_o_dni(codigos, dnis, criterio):
    """Realiza busqueda lineal O(n) por codigo de expediente o DNI y retorna indices."""
    clave = normalizar_texto(criterio)
    indices = []
    for i in range(len(codigos)):
        if codigos[i] == clave or dnis[i] == clave:
            indices.append(i)
    return indices


def ordenar_burbuja(codigos, dnis, nombres, tipos, montos, prioridades, estados, modo=1):
    """
    Ordena las 7 listas paralelas mediante Bubble Sort con bandera de corte anticipado.
    modo=1: Prioridad SBS ascendente (1-Alta -> 3-Baja).
    modo=2: Orden alfabetico por apellidos y nombres (A -> Z).
    """
    n = len(codigos)
    if n <= 1:
        return False

    for i in range(n - 1):
        hubo_intercambio = False
        for j in range(n - 1 - i):
            debe_intercambiar = False
            if modo == 1 and prioridades[j] > prioridades[j + 1]:
                debe_intercambiar = True
            elif modo == 2 and nombres[j] > nombres[j + 1]:
                debe_intercambiar = True

            if debe_intercambiar:
                intercambiar_registros(codigos, dnis, nombres, tipos, montos, prioridades, estados, j, j + 1)
                hubo_intercambio = True

        if not hubo_intercambio:
            break
    return True


def contar_estado_recursivo(estados, estado_objetivo, indice=0):
    """
    Cuenta de forma recursiva cuantos expedientes tienen un estado dado (Tema 7).
    Caso base: indice alcanza la longitud de la lista.
    """
    if indice >= len(estados):
        return 0
    coincide = 1 if estados[indice] == estado_objetivo else 0
    return coincide + contar_estado_recursivo(estados, estado_objetivo, indice + 1)
'''

INTERFAZ_CONSOLA_PY = '''# ==============================================================================
# MODULO: interfaz_consola.py
# Descripcion: Capa de presentacion e interaccion por consola desacoplada de la
#              logica de negocio y persistencia (Tema 6).
# ==============================================================================

from validaciones import (
    normalizar_texto,
    validar_dni,
    validar_nombre,
    validar_monto,
    obtener_nombre_prioridad,
    obtener_etiqueta_prioridad,
    generar_codigo_expediente,
)
from persistencia import guardar_en_archivo
from operaciones_arreglos import (
    buscar_por_codigo_o_dni,
    ordenar_burbuja,
    contar_estado_recursivo,
)


def mostrar_menu():
    """Imprime el menu principal de opciones en consola."""
    print("\\n" + "=" * 68)
    print("  SISTEMA DE MESA DE PARTES DIGITAL - CAJA AREQUIPA (CAJAMARCA)")
    print("  Modulo: Plataforma de Atencion al Usuario (Jr. Comercio 560)")
    print("=" * 68)
    print("  [1] Registrar nuevo expediente (Reclamo / Requerimiento / Solicitud)")
    print("  [2] Buscar expediente por Codigo o DNI (Busqueda Lineal)")
    print("  [3] Ordenar expedientes por Prioridad SBS (Ordenamiento Burbuja)")
    print("  [4] Ordenar expedientes Alfabeticamente por Cliente (Burbuja)")
    print("  [5] Mostrar bandeja completa de expedientes")
    print("  [6] Actualizar estado de un expediente (Pendiente/En Proceso/Atendido)")
    print("  [7] Salir y guardar cambios")
    print("=" * 68)


def mostrar_tabla_expedientes(codigos, dnis, nombres, tipos, montos, prioridades, estados):
    """Imprime la bandeja completa en formato tabular junto con resumen de estados."""
    total = len(codigos)
    if total == 0:
        print("\\n[AVISO] No existen expedientes registrados en el sistema.")
        return

    print("\\n" + "=" * 112)
    print(
        f"{'CODIGO':<10} | {'DNI':<9} | {'APELLIDOS Y NOMBRES':<30} | "
        f"{'TIPO TRAMITE':<22} | {'MONTO S/':>9} | {'PRIORIDAD':<10} | {'ESTADO':<10}"
    )
    print("-" * 112)
    for i in range(total):
        etiqueta = obtener_etiqueta_prioridad(prioridades[i])
        print(
            f"{codigos[i]:<10} | {dnis[i]:<9} | {nombres[i][:30]:<30} | "
            f"{tipos[i]:<22} | {montos[i]:>9.2f} | {etiqueta:<10} | {estados[i]:<10}"
        )
    print("=" * 112)
    pendientes = contar_estado_recursivo(estados, "PENDIENTE")
    en_proceso = contar_estado_recursivo(estados, "EN PROCESO")
    atendidos = contar_estado_recursivo(estados, "ATENDIDO")
    print(
        f"Total: {total} | Pendientes: {pendientes} | "
        f"En proceso: {en_proceso} | Atendidos: {atendidos}"
    )


def registrar_expediente(codigos, dnis, nombres, tipos, montos, prioridades, estados):
    """Solicita, valida y registra un nuevo expediente en memoria y archivo."""
    print("\\n" + "=" * 68)
    print("  REGISTRO DE NUEVO EXPEDIENTE - PLATAFORMA CAJA AREQUIPA")
    print("=" * 68)

    nuevo_codigo = generar_codigo_expediente(codigos)
    print(f"Codigo asignado automaticamente: {nuevo_codigo}")

    while True:
        dni = input("Ingrese DNI del cliente (8 digitos): ").strip()
        if validar_dni(dni):
            break
        print("  -> [ERROR] El DNI debe contener exactamente 8 digitos numericos.")

    while True:
        entrada_nombre = input("Ingrese Apellidos y Nombres del cliente: ")
        if validar_nombre(entrada_nombre):
            nombre = normalizar_texto(entrada_nombre)
            break
        print("  -> [ERROR] El nombre no puede estar vacio (minimo 5 caracteres).")

    print("\\nSeleccione el Tipo de Tramite observado en agencia:")
    print("  [1] RECLAMO LIBRO (Formato LR CK2 - Plazo legal 15 dias habiles)")
    print("  [2] REQUERIMIENTO CNA (Certificado de No Adeudo / Constancias)")
    print("  [3] SOLICITUD EXCESO PAGO (Formato Multiple / Devolucion o Seguro)")

    while True:
        opc_tipo = input("Opcion de tramite (1-3): ").strip()
        if opc_tipo == "1":
            tipo_tramite, prioridad_sugerida = "RECLAMO LIBRO", 1
            break
        elif opc_tipo == "2":
            tipo_tramite, prioridad_sugerida = "REQUERIMIENTO CNA", 3
            break
        elif opc_tipo == "3":
            tipo_tramite, prioridad_sugerida = "SOLICITUD EXCESO PAGO", 2
            break
        print("  -> [ERROR] Seleccione una opcion valida entre 1 y 3.")

    while True:
        es_valido, monto = validar_monto(input("Ingrese monto involucrado en S/ (0 si no aplica): "))
        if es_valido:
            break
        print("  -> [ERROR] Debe ingresar un valor numerico mayor o igual a 0.")

    print(f"\\nPrioridad sugerida segun normativa SBS: {prioridad_sugerida} (1=Alta, 2=Media, 3=Baja)")
    while True:
        entrada_prio = input(f"Presione ENTER para aceptar ({prioridad_sugerida}) o ingrese 1, 2 o 3: ").strip()
        if entrada_prio == "":
            prioridad = prioridad_sugerida
            break
        if entrada_prio in ("1", "2", "3"):
            prioridad = int(entrada_prio)
            break
        print("  -> [ERROR] La prioridad debe ser 1 (Alta), 2 (Media) o 3 (Baja).")

    codigos.append(nuevo_codigo)
    dnis.append(dni)
    nombres.append(nombre)
    tipos.append(tipo_tramite)
    montos.append(monto)
    prioridades.append(prioridad)
    estados.append("PENDIENTE")

    guardar_en_archivo(codigos, dnis, nombres, tipos, montos, prioridades, estados)
    print(f"\\n[EXITO] Expediente {nuevo_codigo} registrado y respaldado en archivo.")


def ejecutar_busqueda(codigos, dnis, nombres, tipos, montos, prioridades, estados):
    """Interfaz de busqueda lineal por codigo de expediente o DNI."""
    if len(codigos) == 0:
        print("\\n[AVISO] No hay expedientes registrados para realizar busquedas.")
        return

    print("\\n--- BUSQUEDA SECUENCIAL DE EXPEDIENTES ---")
    criterio = input("Ingrese el Codigo (ej. EXP-0001) o el DNI (8 digitos) a buscar: ")
    resultados = buscar_por_codigo_o_dni(codigos, dnis, criterio)

    print("-" * 70)
    if not resultados:
        print(f"[SIN RESULTADOS] No se encontro ningun expediente asociado a '{normalizar_texto(criterio)}'.")
        return

    for idx_num, pos in enumerate(resultados, start=1):
        print(f"Resultado #{idx_num} encontrado en posicion [{pos}]:")
        print(f"  * Codigo de Expediente : {codigos[pos]}")
        print(f"  * DNI del Cliente      : {dnis[pos]}")
        print(f"  * Titular              : {nombres[pos]}")
        print(f"  * Tipo de Tramite      : {tipos[pos]}")
        print(f"  * Monto Involucrado    : S/ {montos[pos]:.2f}")
        print(f"  * Nivel de Prioridad   : {obtener_nombre_prioridad(prioridades[pos])}")
        print(f"  * Estado Actual        : {estados[pos]}")
        print("-" * 70)
    print(f"[RESUMEN] Se localizaron {len(resultados)} coincidencia(s).")


def ejecutar_ordenamiento(codigos, dnis, nombres, tipos, montos, prioridades, estados, modo):
    """Ejecuta el ordenamiento burbuja, persiste el cambio y muestra la tabla."""
    ordenado = ordenar_burbuja(codigos, dnis, nombres, tipos, montos, prioridades, estados, modo=modo)
    if not ordenado:
        print("\\n[AVISO] Se requieren al menos 2 expedientes para ejecutar el ordenamiento.")
        return

    guardar_en_archivo(codigos, dnis, nombres, tipos, montos, prioridades, estados)
    if modo == 1:
        print("\\n[ORDENAMIENTO EXITOSO] Expedientes ordenados por PRIORIDAD (1-Alta -> 3-Baja).")
    else:
        print("\\n[ORDENAMIENTO EXITOSO] Expedientes ordenados ALFABETICAMENTE por titular (A -> Z).")
    mostrar_tabla_expedientes(codigos, dnis, nombres, tipos, montos, prioridades, estados)


def ejecutar_actualizacion_estado(codigos, dnis, nombres, tipos, montos, prioridades, estados):
    """Permite cambiar el estado de un expediente localizado por codigo."""
    codigo_buscar = normalizar_texto(input("\\nIngrese el Codigo del expediente a actualizar (ej. EXP-0001): "))
    resultados = buscar_por_codigo_o_dni(codigos, dnis, codigo_buscar)
    indice = resultados[0] if resultados and codigos[resultados[0]] == codigo_buscar else -1

    if indice == -1:
        print(f"[ERROR] El expediente '{codigo_buscar}' no existe.")
        return

    print(f"Expediente seleccionado: {codigos[indice]} - {nombres[indice]} (Estado actual: {estados[indice]})")
    print("Seleccione nuevo estado: [1] PENDIENTE  |  [2] EN PROCESO  |  [3] ATENDIDO")
    opc_est = input("Opcion (1-3): ").strip()
    mapa_estados = {"1": "PENDIENTE", "2": "EN PROCESO", "3": "ATENDIDO"}
    if opc_est not in mapa_estados:
        print("[ERROR] Opcion invalida. No se realizaron cambios.")
        return

    estados[indice] = mapa_estados[opc_est]
    guardar_en_archivo(codigos, dnis, nombres, tipos, montos, prioridades, estados)
    print(f"[EXITO] Estado del expediente {codigo_buscar} actualizado a '{estados[indice]}'.")
'''

MAIN_PY = '''# ==============================================================================
# UNIVERSIDAD PRIVADA DEL NORTE (UPN) - SEDE CAJAMARCA
# Curso: Fundamentos de Programacion (CIIN1205P)
# Docente: Ing. Frank Jhonatan Diaz Cabellos
# Estudiante: Leonardo Pereda, Anthony Jhordan (100% individual)
# Caso de Estudio: Caja Arequipa - Agencia Cajamarca (Jr. Comercio Nro. 560)
# Archivo: main.py (Orquestador principal modular)
# ==============================================================================

from persistencia import cargar_desde_archivo, guardar_en_archivo
from interfaz_consola import (
    mostrar_menu,
    mostrar_tabla_expedientes,
    registrar_expediente,
    ejecutar_busqueda,
    ejecutar_ordenamiento,
    ejecutar_actualizacion_estado,
)


def menu_principal():
    """Inicializa los 7 arreglos paralelos y ejecuta el bucle principal."""
    codigos, dnis, nombres, tipos, montos, prioridades, estados = [], [], [], [], [], [], []
    cargar_desde_archivo(codigos, dnis, nombres, tipos, montos, prioridades, estados)

    while True:
        mostrar_menu()
        opcion = input("Seleccione una opcion (1-7): ").strip()

        if opcion == "1":
            registrar_expediente(codigos, dnis, nombres, tipos, montos, prioridades, estados)
        elif opcion == "2":
            ejecutar_busqueda(codigos, dnis, nombres, tipos, montos, prioridades, estados)
        elif opcion == "3":
            ejecutar_ordenamiento(codigos, dnis, nombres, tipos, montos, prioridades, estados, modo=1)
        elif opcion == "4":
            ejecutar_ordenamiento(codigos, dnis, nombres, tipos, montos, prioridades, estados, modo=2)
        elif opcion == "5":
            mostrar_tabla_expedientes(codigos, dnis, nombres, tipos, montos, prioridades, estados)
        elif opcion == "6":
            ejecutar_actualizacion_estado(codigos, dnis, nombres, tipos, montos, prioridades, estados)
        elif opcion == "7":
            guardar_en_archivo(codigos, dnis, nombres, tipos, montos, prioridades, estados)
            print("\\n[SISTEMA CERRADO] Datos resguardados en 'expedientes_caja.txt'. Hasta pronto.")
            break
        else:
            print("\\n[ERROR] Opcion no valida. Por favor ingrese un numero entre 1 y 7.")


if __name__ == "__main__":
    menu_principal()
'''

TESTS_PY = '''# ==============================================================================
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
'''

EXPEDIENTES_LIMPIO = """EXP-0001|71458923|QUISPE ROJAS MARIA ELENA|RECLAMO LIBRO|450.00|1|PENDIENTE
EXP-0002|42896514|SANCHEZ DIAZ CARLOS ALBERTO|REQUERIMIENTO CNA|0.00|3|EN PROCESO
EXP-0003|73910482|VASQUEZ TORRES LUCIA FERNANDA|SOLICITUD EXCESO PAGO|85.50|2|PENDIENTE
EXP-0004|18234567|MENDOZA CHAVEZ JORGE LUIS|RECLAMO LIBRO|1200.00|1|ATENDIDO
"""

GITIGNORE = """__pycache__/
*.pyc
*.pyo
.vscode/
"""

README_MD = """# Prototipo de Mesa de Partes Digital - Caja Arequipa (Agencia Cajamarca)

**Curso:** Fundamentos de Programacion (`CIIN1205P`) - UPN Cajamarca  
**Docente:** Ing. Frank Jhonatan Diaz Cabellos  
**Estudiante:** Leonardo Pereda, Anthony Jhordan (100% individual)  
**Caso de Estudio:** Modulo de Recepcion de Reclamos, Requerimientos y Solicitudes Escritas (Jr. Comercio Nro. 560, Cajamarca).

## Arquitectura Modular (Tema 6)
- `main.py`: Orquestador principal y bucle de menu (7 opciones).
- `validaciones.py`: Normalizacion de cadenas, validacion de DNI/montos y generacion correlativa `EXP-XXXX`.
- `persistencia.py`: Lectura y escritura en archivo plano `expedientes_caja.txt` delimitado por `|`.
- `operaciones_arreglos.py`: Busqueda lineal `O(n)`, ordenamiento Burbuja sincronizado y conteo recursivo de estados.
- `interfaz_consola.py`: Capa de presentacion e interaccion en consola.
- `tests_prototipo.py`: Suite de pruebas automatizadas (`CP-01` a `CP-05`).
- `Sistema_Mesa_Partes_Caja_Arequipa.psc`: Pseudocodigo completo en perfil estricto UPN para PSeInt.

## Ejecucion y Pruebas
```bash
python main.py
python -m unittest tests_prototipo.py -v
```
"""

PSEINT_PSC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Sistema_Mesa_Partes_Caja_Arequipa.psc"), "r", encoding="utf-8").read() if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Sistema_Mesa_Partes_Caja_Arequipa.psc")) else ""


def ejecutar_git(repo_dir, args):
    res = subprocess.run(["git"] + args, cwd=repo_dir, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Error en git {' '.join(args)}:\\n{res.stderr}")
    return res.stdout.strip()


def escribir_archivo(repo_dir, nombre, contenido):
    ruta = os.path.join(repo_dir, nombre)
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write(contenido)


def main():
    repo_dir = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    repo_dir = os.path.abspath(repo_dir)

    if not os.path.isdir(os.path.join(repo_dir, ".git")):
        print(f"[INFO] Inicializando repositorio Git en {repo_dir}...")
        ejecutar_git(repo_dir, ["init", "-b", "main"])

    # Asegurar identidad local para que los commits no fallen si falta config global
    ejecutar_git(repo_dir, ["config", "user.name", "Anthony Leonardo Pereda"])
    ejecutar_git(repo_dir, ["config", "user.email", "anthony.leonardo@upn.pe"])

    ejecutar_git(repo_dir, ["checkout", "main"])
    rama_refactor = "refactor/arquitectura-modular"
    ramas = ejecutar_git(repo_dir, ["branch", "--list", rama_refactor])
    if ramas:
        ejecutar_git(repo_dir, ["branch", "-D", rama_refactor])
    ejecutar_git(repo_dir, ["checkout", "-b", rama_refactor])

    # Limpieza de artefactos antiguos
    pycache = os.path.join(repo_dir, "__pycache__")
    if os.path.isdir(pycache):
        shutil.rmtree(pycache)

    # Commit 1: validaciones.py + .gitignore
    escribir_archivo(repo_dir, ".gitignore", GITIGNORE)
    escribir_archivo(repo_dir, "validaciones.py", VALIDACIONES_PY)
    ejecutar_git(repo_dir, ["add", ".gitignore", "validaciones.py"])
    ejecutar_git(repo_dir, ["commit", "-m", "refactor: separar modulo de validaciones y manipulacion de cadenas"])

    # Commit 2: persistencia.py + limpieza de datos + retiro de archivo_datos.py
    escribir_archivo(repo_dir, "persistencia.py", PERSISTENCIA_PY)
    escribir_archivo(repo_dir, "expedientes_caja.txt", EXPEDIENTES_LIMPIO)
    antiguo = os.path.join(repo_dir, "archivo_datos.py")
    if os.path.exists(antiguo):
        os.remove(antiguo)
    ejecutar_git(repo_dir, ["add", "-A"])
    ejecutar_git(repo_dir, ["commit", "-m", "refactor: extraer modulo de persistencia y depurar expedientes_caja.txt"])

    # Commit 3: operaciones_arreglos.py
    escribir_archivo(repo_dir, "operaciones_arreglos.py", OPERACIONES_ARREGLOS_PY)
    ejecutar_git(repo_dir, ["add", "operaciones_arreglos.py"])
    ejecutar_git(repo_dir, ["commit", "-m", "refactor: aislar busqueda lineal, burbuja sincronizado y conteo recursivo"])

    # Commit 4: interfaz_consola.py + main.py
    escribir_archivo(repo_dir, "interfaz_consola.py", INTERFAZ_CONSOLA_PY)
    escribir_archivo(repo_dir, "main.py", MAIN_PY)
    ejecutar_git(repo_dir, ["add", "interfaz_consola.py", "main.py"])
    ejecutar_git(repo_dir, ["commit", "-m", "refactor: desacoplar interfaz de consola y simplificar main.py"])

    # Commit 5: tests_prototipo.py, README.md y PSeInt (si esta junto al script)
    escribir_archivo(repo_dir, "tests_prototipo.py", TESTS_PY)
    escribir_archivo(repo_dir, "README.md", README_MD)
    archivos_c5 = ["tests_prototipo.py", "README.md"]
    if PSEINT_PSC:
        escribir_archivo(repo_dir, "Sistema_Mesa_Partes_Caja_Arequipa.psc", PSEINT_PSC)
        archivos_c5.append("Sistema_Mesa_Partes_Caja_Arequipa.psc")
    ejecutar_git(repo_dir, ["add"] + archivos_c5)
    ejecutar_git(repo_dir, ["commit", "-m", "feat: agregar pruebas automatizadas CP-01 a CP-05 y pseudocodigo PSeInt"])

    # Fusionar en main conservando historial
    ejecutar_git(repo_dir, ["checkout", "main"])
    ejecutar_git(repo_dir, ["merge", "--no-ff", rama_refactor, "-m", "merge: integrar arquitectura modular y pruebas en rama main"])

    print("[OK] Reestructuracion y commits completados en:", repo_dir)
    print(ejecutar_git(repo_dir, ["log", "--oneline", "--graph", "-n", "12"]))


if __name__ == "__main__":
    main()