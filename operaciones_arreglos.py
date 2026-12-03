# ==============================================================================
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
