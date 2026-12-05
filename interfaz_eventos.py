# ==============================================================================
# MODULO: interfaz_eventos.py
# Proposito: Interfaz grafica dirigida por eventos (tkinter/ttk) con control
#            de sesion RBAC, validacion regex en tiempo real y flujo AFD.
# ==============================================================================

import tkinter as tk
from tkinter import messagebox, ttk
from modelos import Expediente
from repositorio_sqlite import RepositorioSQLite
from validacion_formal import MaquinaEstadosAFD, ValidadorRegex


class LoginFrame(ttk.Frame):
    """Pantalla inicial de autenticacion por roles."""

    def __init__(self, root, repo, on_login_ok):
        super().__init__(root, padding=30)
        self.repo = repo
        self.on_login_ok = on_login_ok
        self.pack(expand=True)
        self._construir()

    def _construir(self):
        ttk.Label(self, text="Mesa de Partes Digital v2.0 - Caja Arequipa", font=("Segoe UI", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 12))
        ttk.Label(self, text="Acceso restringido a base de datos cifrada", foreground="#475569").grid(row=1, column=0, columnspan=2, pady=(0, 16))

        ttk.Label(self, text="Usuario:").grid(row=2, column=0, sticky="e", padx=6, pady=4)
        self.var_user = tk.StringVar(value="admin")
        ttk.Entry(self, textvariable=self.var_user, width=24).grid(row=2, column=1, pady=4)

        ttk.Label(self, text="Contraseña:").grid(row=3, column=0, sticky="e", padx=6, pady=4)
        self.var_pass = tk.StringVar()
        ent_p = ttk.Entry(self, textvariable=self.var_pass, show="*", width=24)
        ent_p.grid(row=3, column=1, pady=4)
        ent_p.bind("<Return>", lambda _e: self._intentar_login())

        ttk.Button(self, text="Iniciar Sesion", command=self._intentar_login).grid(row=4, column=0, columnspan=2, pady=14)
        ttk.Label(self, text="Roles: admin | plataforma | auditor", foreground="#64748B", font=("Segoe UI", 9)).grid(row=5, column=0, columnspan=2)

    def _intentar_login(self):
        try:
            sesion = self.repo.autenticar(self.var_user.get(), self.var_pass.get())
            self.destroy()
            self.on_login_ok(sesion)
        except PermissionError as exc:
            messagebox.showerror("Autenticacion", str(exc))


class MesaPartesApp:
    """Vista principal por eventos sujeta a permisos del rol autenticado."""

    def __init__(self, root, repo, sesion):
        self.root = root
        self.repo = repo
        self.sesion = sesion
        self.orden_actual = "prioridad"
        self.root.title(f"Mesa de Partes v2.0 - Usuario: {sesion.username} ({sesion.rol})")
        self._construir_ui()
        self._refrescar_tabla()

    def _construir_ui(self):
        top = ttk.Frame(self.root, padding=(12, 6))
        top.pack(fill="x")
        ttk.Label(top, text=f"Sesion activa: {self.sesion.username} | Rol: {self.sesion.rol}", font=("Segoe UI", 10, "bold")).pack(side="left")
        if self.sesion.tiene_permiso("ver_auditoria"):
            ttk.Button(top, text="Ver Auditoria BD (Admin)", command=self._on_ver_auditoria).pack(side="right", padx=4)

        if self.sesion.tiene_permiso("registrar"):
            marco = ttk.LabelFrame(self.root, text="Registro con Validacion Regex en Tiempo Real", padding=10)
            marco.pack(fill="x", padx=12, pady=6)

            ttk.Label(marco, text="DNI (8 digitos):").grid(row=0, column=0, sticky="w", padx=4)
            self.var_dni = tk.StringVar()
            ent_dni = ttk.Entry(marco, textvariable=self.var_dni, width=14)
            ent_dni.grid(row=0, column=1, padx=4)
            ent_dni.bind("<KeyRelease>", self._on_validar_dni)

            self.lbl_regex = ttk.Label(marco, text="Regex: Esperando...", foreground="#64748B")
            self.lbl_regex.grid(row=0, column=2, sticky="w", padx=6)

            ttk.Label(marco, text="Apellidos y Nombres:").grid(row=0, column=3, sticky="w", padx=4)
            self.var_nombre = tk.StringVar()
            ttk.Entry(marco, textvariable=self.var_nombre, width=32).grid(row=0, column=4, padx=4)

            ttk.Label(marco, text="Tipo:").grid(row=1, column=0, sticky="w", padx=4, pady=6)
            self.var_tipo = tk.StringVar(value="RECLAMO LIBRO")
            ttk.Combobox(
                marco, textvariable=self.var_tipo,
                values=["RECLAMO LIBRO", "SOLICITUD EXCESO PAGO", "REQUERIMIENTO CNA"],
                state="readonly", width=24,
            ).grid(row=1, column=1, columnspan=2, sticky="w", padx=4)

            ttk.Label(marco, text="Monto S/:").grid(row=1, column=3, sticky="w", padx=4)
            self.var_monto = tk.StringVar(value="0.00")
            ttk.Entry(marco, textvariable=self.var_monto, width=12).grid(row=1, column=4, sticky="w", padx=4)
            ttk.Button(marco, text="Registrar Expediente", command=self._on_registrar).grid(row=1, column=5, padx=8)

        barra = ttk.Frame(self.root, padding=(12, 4))
        barra.pack(fill="x")
        ttk.Label(barra, text="Buscar (Codigo o DNI):").pack(side="left")
        self.var_filtro = tk.StringVar()
        ent_f = ttk.Entry(barra, textvariable=self.var_filtro, width=22)
        ent_f.pack(side="left", padx=6)
        ent_f.bind("<KeyRelease>", lambda _e: self._refrescar_tabla())

        ttk.Button(barra, text="Ordenar Prioridad SBS", command=lambda: self._on_ordenar("prioridad")).pack(side="left", padx=4)
        ttk.Button(barra, text="Ordenar Alfabetico", command=lambda: self._on_ordenar("nombre")).pack(side="left", padx=4)
        if self.sesion.tiene_permiso("cambiar_estado"):
            ttk.Button(barra, text="Pasar a EN PROCESO", command=lambda: self._on_transicionar("EN PROCESO")).pack(side="right", padx=4)
            ttk.Button(barra, text="Marcar ATENDIDO", command=lambda: self._on_transicionar("ATENDIDO")).pack(side="right", padx=4)

        cols = ("codigo", "dni", "nombre", "tipo", "monto", "prioridad", "estado", "fecha")
        self.tree = ttk.Treeview(self.root, columns=cols, show="headings", height=15)
        for c, tit, w in [
            ("codigo", "Codigo", 90), ("dni", "DNI", 85), ("nombre", "Apellidos y Nombres", 220),
            ("tipo", "Tipo de Tramite", 165), ("monto", "Monto S/", 80), ("prioridad", "Prioridad SBS", 95),
            ("estado", "Estado (AFD)", 100), ("fecha", "Fecha Registro", 120),
        ]:
            self.tree.heading(c, text=tit)
            self.tree.column(c, width=w, anchor="center" if c in ("codigo", "dni", "monto", "prioridad", "estado") else "w")
        self.tree.pack(fill="both", expand=True, padx=12, pady=8)

    def _on_validar_dni(self, _event=None):
        if ValidadorRegex.validar("DNI", self.var_dni.get()):
            self.lbl_regex.config(text="Regex: Valido (8 digitos)", foreground="#15803D")
        else:
            self.lbl_regex.config(text="Regex: Incompleto/Invalido", foreground="#B91C1C")

    def _on_registrar(self):
        try:
            codigo = self.repo.siguiente_codigo(self.sesion)
            exp = Expediente(
                codigo=codigo, dni=self.var_dni.get(), nombre=self.var_nombre.get(),
                tipo_tramite=self.var_tipo.get(), monto=float(self.var_monto.get()),
            )
            self.repo.guardar(self.sesion, exp)
            self.var_dni.set("")
            self.var_nombre.set("")
            self.var_monto.set("0.00")
            self._on_validar_dni()
            self._refrescar_tabla()
            messagebox.showinfo("Exito", f"Expediente {codigo} cifrado y registrado.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _on_ordenar(self, modo):
        self.orden_actual = modo
        self._refrescar_tabla()

    def _on_transicionar(self, destino):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Seleccione un expediente.")
            return
        cod = self.tree.item(sel[0], "values")[0]
        try:
            self.repo.actualizar_estado(self.sesion, cod, destino)
            self._refrescar_tabla()
        except Exception as exc:
            messagebox.showerror("Control AFD", str(exc))

    def _on_ver_auditoria(self):
        try:
            filas = self.repo.obtener_auditoria(self.sesion)
            win = tk.Toplevel(self.root)
            win.title("Bitacora de Auditoria (Solo Administrador)")
            win.geometry("760x360")
            txt = tk.Text(win, wrap="none", font=("Consolas", 9))
            txt.pack(fill="both", expand=True, padx=10, pady=10)
            for f in filas:
                txt.insert("end", f"[{f[6]}] {f[1]} ({f[2]}) | {f[3]} | {f[4]} | {f[5]}\n")
            txt.config(state="disabled")
        except PermissionError as exc:
            messagebox.showerror("Permisos", str(exc))

    def _refrescar_tabla(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for exp in self.repo.listar(self.sesion, orden=self.orden_actual, filtro=self.var_filtro.get()):
            self.tree.insert(
                "", "end",
                values=(
                    exp.codigo, exp.dni, exp.nombre, exp.tipo_tramite,
                    f"{exp.monto:.2f}", exp.etiqueta_prioridad(), exp.estado, exp.fecha_registro,
                ),
            )
