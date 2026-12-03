# Prototipo de Mesa de Partes Digital - Caja Arequipa (Agencia Cajamarca)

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
