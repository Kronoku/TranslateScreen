"""Ventana de Configuración."""
import tkinter as tk

import atajos

FONDO, PANEL, TEXTO, GRIS = "#0b0b0d", "#1a1a1e", "#f2efe6", "#a5a29a"
NARANJA, CELESTE = "#fc5e03", "#03adfc"
FUENTE = "Segoe UI"


class Configuracion:
    """Mientras está abierta el atajo queda en pausa, para poder pulsarlo sin que se active."""

    def __init__(self, root, ajustes, escuchador, al_guardar, al_cerrar, imagen=None):
        self.ajustes = ajustes
        self.escuchador = escuchador
        self.al_guardar = al_guardar
        self.al_cerrar = al_cerrar
        self.atajo = ajustes["atajo"]
        self.escuchando = False
        self.espera = None
        escuchador.aplicar(None)

        v = self.win = tk.Toplevel(root, bg=FONDO, padx=28, pady=24)
        v.title("TranslateScreen · Configuración")
        v.resizable(False, False)
        v.protocol("WM_DELETE_WINDOW", self.cerrar)
        if imagen:
            v.iconphoto(False, imagen)

        self.activo = tk.BooleanVar(v, ajustes["atajo_activo"])
        tk.Checkbutton(v, text="Activar con teclas o botón del mouse", variable=self.activo,
                       command=self.refrescar, bg=FONDO, fg=TEXTO, selectcolor=PANEL,
                       activebackground=FONDO, activeforeground=TEXTO, bd=0, highlightthickness=0,
                       font=(FUENTE, 12, "bold")).pack(anchor="w")

        fila = tk.Frame(v, bg=FONDO)
        fila.pack(fill="x", pady=(14, 8))
        self.campo = tk.Label(fila, bg=PANEL, fg=TEXTO, font=(FUENTE, 11), width=38, pady=10,
                              highlightthickness=1)
        self.campo.pack(side="left")
        self.cambiar = self.boton(fila, "Cambiar", self.alternar_escucha, PANEL, TEXTO)
        self.cambiar.pack(side="left", padx=(10, 0), fill="y")

        self.nota = tk.Label(v, bg=FONDO, font=(FUENTE, 10), justify="left", anchor="nw",
                             wraplength=460, height=4)
        self.nota.pack(fill="x")

        pie = tk.Frame(v, bg=FONDO)
        pie.pack(fill="x", pady=(10, 0))
        self.boton(pie, "Guardar", self.guardar, CELESTE, "#000000").pack(side="right")
        self.boton(pie, "Cancelar", self.cerrar, FONDO, GRIS).pack(side="right", padx=8)

        v.bind("<KeyPress>", self.al_teclear)
        self.refrescar()
        v.update_idletasks()
        v.geometry(f"+{(v.winfo_screenwidth() - v.winfo_reqwidth()) // 2}"
                   f"+{(v.winfo_screenheight() - v.winfo_reqheight()) // 3}")
        self.mostrar()

    @staticmethod
    def boton(padre, texto, accion, fondo, letra):
        # takefocus=0: que Espacio o Enter no pulsen el botón mientras se elige el atajo
        return tk.Button(padre, text=texto, command=accion, bg=fondo, fg=letra, takefocus=0,
                         activebackground=letra, activeforeground=fondo, disabledforeground="#5c5a55",
                         relief="flat", bd=0, padx=18, pady=7, font=(FUENTE, 10, "bold"))

    def mostrar(self):
        self.win.deiconify()
        self.win.lift()
        self.win.focus_force()

    def refrescar(self, error=None):
        """Pone la ventana de acuerdo con el estado actual."""
        activo = self.activo.get()
        if not activo and self.escuchando:
            self.escuchando = False
            self.escuchador.capturar_mouse(False)
        if self.escuchando:
            campo, nota = "Pulsa las teclas o el botón…", (
                "Puedes combinar Ctrl, Alt, Shift o Win con una tecla, o usar el botón central, los "
                "laterales o la rueda hacia los lados. Esc cancela.")
        elif activo:
            campo, nota = atajos.nombre(self.atajo), (
                "¿Tu mouse tiene más botones (como el Logitech G502)? Los que no se detecten aquí, "
                "asígnales esta misma combinación en el programa del mouse (G HUB).")
            if self.atajo["tipo"] == "mouse":
                nota = "Mientras TranslateScreen esté abierto, ese atajo no hará su función normal."
        else:
            campo, nota = "Sin atajo", (
                "Solo se activará desde el robot que está junto al reloj: clic y luego «Activar».")
        borde = NARANJA if self.escuchando else "#34343a"
        self.campo.config(text=campo, fg=TEXTO if activo else GRIS,
                          highlightbackground=borde, highlightcolor=borde)
        self.cambiar.config(text="Cancelar" if self.escuchando else "Cambiar",
                            state="normal" if activo else "disabled")
        self.nota.config(text=error or nota, fg=NARANJA if error else GRIS)

    def alternar_escucha(self):
        self.escuchando = not self.escuchando
        logrado = self.escuchador.capturar_mouse(self.escuchando)
        self.refrescar(None if logrado else "Windows no permitió escuchar el mouse. Puedes usar teclas.")
        self.win.focus_force()
        if self.espera:
            self.win.after_cancel(self.espera)
        self.espera = self.win.after(6000, self.sin_deteccion) if self.escuchando else None

    def sin_deteccion(self):
        self.espera = None
        if self.escuchando:
            self.refrescar("¿Pulsaste un botón y no pasó nada? El programa del mouse no lo envía como botón normal. "
                           "Asígnale ahí (en Logitech, G HUB) una combinación como Ctrl + Alt + F9 y púlsalo aquí.")

    def al_teclear(self, e):
        if not self.escuchando:
            if e.keysym == "Escape":
                self.cerrar()
            return None
        if e.keycode in atajos.TECLAS_IGNORADAS:
            return "break"
        mods = atajos.mods_pulsados()
        if e.keysym == "Escape" and not mods:
            self.alternar_escucha()
        else:
            self.proponer({"tipo": "tecla", "mods": mods, "codigo": e.keycode})
        return "break"

    def proponer(self, atajo):
        """Llega un atajo elegido, del teclado o del mouse."""
        if not self.escuchando:
            return
        error = atajos.problema(atajo)
        if error is None:
            self.atajo = atajo
            self.escuchando = False
            self.escuchador.capturar_mouse(False)
        self.refrescar(error)

    def guardar(self):
        if self.escuchando:
            self.alternar_escucha()
        activo = self.activo.get()
        if activo and not self.escuchador.aplicar(self.atajo):
            self.escuchador.aplicar(None)
            self.refrescar("Windows u otro programa ya usa esa combinación. Elige otra.")
            return
        try:
            self.al_guardar({**self.ajustes, "atajo_activo": activo, "atajo": self.atajo})
        except OSError as err:
            self.refrescar(f"No se pudo guardar la configuración: {err}")
            return
        self.cerrar()

    def cerrar(self):
        if self.espera:
            self.win.after_cancel(self.espera)
        self.win.destroy()
        self.al_cerrar()
