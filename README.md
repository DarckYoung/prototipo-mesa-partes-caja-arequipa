# Mesa de Partes Digital v2.0 - Caja Arequipa (Agencia Cajamarca)

Arquitectura modular escalable a costo cero orientada a resolver las observaciones de seguridad, validacion formal y trazabilidad:

- `validacion_formal.py`: Reglas `re.compile` declarativas y Maquina de Estados Finitos (AFD) para el ciclo de vida del expediente.
- `seguridad.py`: Cifrado autenticado (`PBKDF2-HMAC-SHA256` + flujo CTR + HMAC), hash de contraseñas y control de acceso por roles (RBAC).
- `modelos.py`: Entidad `Expediente` bajo enfoque sistemico E-P-S.
- `repositorio_sqlite.py`: Persistencia en SQLite cifrado (`expedientes_caja_v2.db`) y bitacora de auditoria exclusiva para administradores.
- `interfaz_eventos.py`: Login RBAC e interfaz grafica por eventos (`tkinter`/`ttk`).
- `tests_v2.py`: Pruebas unitarias de regex, AFD, RBAC, cifrado y SQLite.

## Credenciales iniciales de prueba (cambiar en produccion)
- **ADMIN:** `admin` / `AdminCaja#2026` (acceso total, DNI completo y auditoria de BD)
- **OPERADOR:** `plataforma` / `Operador#2026` (registro, busqueda y cambio de estado; DNI enmascarado)
- **CONSULTA:** `auditor` / `Consulta#2026` (solo lectura con DNI enmascarado)

## Ejecucion y Pruebas
```bash
python main.py
python -m unittest tests_v2.py -v
```
