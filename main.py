# ==============================================================================
# ARCHIVO: main.py
# Proposito: Punto de entrada v2.0 con autenticacion RBAC antes de acceder a BD.
# ==============================================================================

import tkinter as tk
from interfaz_eventos import LoginFrame, MesaPartesApp
from repositorio_sqlite import RepositorioSQLite


def main():
    root = tk.Tk()
    root.title("Mesa de Partes Digital v2.0 - Caja Arequipa")
    root.geometry("1020x620")
    repo = RepositorioSQLite()
    LoginFrame(root, repo, lambda sesion: MesaPartesApp(root, repo, sesion))
    root.mainloop()


if __name__ == "__main__":
    main()
