# ==============================================================================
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
            print("\n[SISTEMA CERRADO] Datos resguardados en 'expedientes_caja.txt'. Hasta pronto.")
            break
        else:
            print("\n[ERROR] Opcion no valida. Por favor ingrese un numero entre 1 y 7.")


if __name__ == "__main__":
    menu_principal()
