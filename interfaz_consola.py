# ==============================================================================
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
    print("\n" + "=" * 68)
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
        print("\n[AVISO] No existen expedientes registrados en el sistema.")
        return

    print("\n" + "=" * 112)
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
    print("\n" + "=" * 68)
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

    print("\nSeleccione el Tipo de Tramite observado en agencia:")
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

    print(f"\nPrioridad sugerida segun normativa SBS: {prioridad_sugerida} (1=Alta, 2=Media, 3=Baja)")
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
    print(f"\n[EXITO] Expediente {nuevo_codigo} registrado y respaldado en archivo.")


def ejecutar_busqueda(codigos, dnis, nombres, tipos, montos, prioridades, estados):
    """Interfaz de busqueda lineal por codigo de expediente o DNI."""
    if len(codigos) == 0:
        print("\n[AVISO] No hay expedientes registrados para realizar busquedas.")
        return

    print("\n--- BUSQUEDA SECUENCIAL DE EXPEDIENTES ---")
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
        print("\n[AVISO] Se requieren al menos 2 expedientes para ejecutar el ordenamiento.")
        return

    guardar_en_archivo(codigos, dnis, nombres, tipos, montos, prioridades, estados)
    if modo == 1:
        print("\n[ORDENAMIENTO EXITOSO] Expedientes ordenados por PRIORIDAD (1-Alta -> 3-Baja).")
    else:
        print("\n[ORDENAMIENTO EXITOSO] Expedientes ordenados ALFABETICAMENTE por titular (A -> Z).")
    mostrar_tabla_expedientes(codigos, dnis, nombres, tipos, montos, prioridades, estados)


def ejecutar_actualizacion_estado(codigos, dnis, nombres, tipos, montos, prioridades, estados):
    """Permite cambiar el estado de un expediente localizado por codigo."""
    codigo_buscar = normalizar_texto(input("\nIngrese el Codigo del expediente a actualizar (ej. EXP-0001): "))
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
