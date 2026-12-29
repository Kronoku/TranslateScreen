"""Ventana de Configuración."""
import tkinter as tk
from tkinter import ttk

import atajos
import idiomas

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

        self.crear_idiomas(v)
        tk.Frame(v, bg="#34343a", height=1).pack(fill="x", pady=20)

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
        v.bind("<FocusIn>", lambda e: e.widget is v and self.mostrar_lectores())
        self.refrescar()
        v.update_idletasks()
        v.geometry(f"+{(v.winfo_screenwidth() - v.winfo_reqwidth()) // 2}"
                   f"+{(v.winfo_screenheight() - v.winfo_reqheight()) // 3}")
        self.mostrar()

    def crear_idiomas(self, v):
        estilo = ttk.Style(v)
        estilo.theme_use("clam")  # el tema de Windows no deja cambiar los colores
        estilo.configure("Oscuro.TCombobox", fieldbackground=PANEL, background=PANEL, foreground=TEXTO,
                         arrowcolor=TEXTO, bordercolor="#34343a", lightcolor=PANEL, darkcolor=PANEL, padding=8, arrowsize=18)
        estilo.map("Oscuro.TCombobox", fieldbackground=[("readonly", PANEL)], foreground=[("readonly", TEXTO)],
                   selectbackground=[("readonly", PANEL)], selectforeground=[("readonly", TEXTO)],
                   bordercolor=[("focus", CELESTE)])
        for opcion, valor in (("background", PANEL), ("foreground", TEXTO), ("selectBackground", CELESTE),
                              ("selectForeground", "#000000"), ("font", f"{{{FUENTE}}} 11")):
            v.option_add(f"*TCombobox*Listbox.{opcion}", valor)

        tabla = tk.Frame(v, bg=FONDO)
        tabla.pack(fill="x")
        tabla.columnconfigure(1, weight=1)
        for fila, texto in enumerate(("Traducir de", "Traducir a")):
            tk.Label(tabla, text=texto, bg=FONDO, fg=TEXTO, font=(FUENTE, 11, "bold")).grid(
                row=fila, column=0, sticky="w", padx=(0, 18), pady=6)
        self.origen = ttk.Combobox(tabla, state="readonly", style="Oscuro.TCombobox", font=(FUENTE, 11), height=14)
        self.origen.grid(row=0, column=1, sticky="ew", pady=6)
        self.origen.bind("<<ComboboxSelected>>", self.elegir_origen)
        self.origen_elegido = self.ajustes["idioma_origen"]

        self.codigos = idiomas.lista_destinos()
        self.destino = ttk.Combobox(tabla, state="readonly", style="Oscuro.TCombobox", font=(FUENTE, 11), height=14,
                                    values=[idiomas.DESTINOS[c] for c in self.codigos])
        self.destino.current(self.codigos.index(self.ajustes["idioma_destino"]))
        self.destino.grid(row=1, column=1, sticky="ew", pady=6)
        self.destino.bind("<<ComboboxSelected>>", lambda e: self.destino.selection_clear())
        self.buscado = ""
        self.fin_busqueda = None
        # escribir "por" salta a Portugués, con la lista abierta o cerrada
        self.destino.bind("<KeyPress>", lambda e: self.buscar(e, None))
        lista = v.tk.call("ttk::combobox::PopdownWindow", self.destino) + ".f.l"
        v.tk.call("bind", lista, "<KeyPress>", (v.register(self.buscar_en_lista), "%A", lista))

        fila = tk.Frame(v, bg=FONDO)
        fila.pack(fill="x", pady=(8, 0))
        self.agregar = self.boton(fila, "Agregar idioma", self.menu_lectores, PANEL, TEXTO)
        self.agregar.pack(side="right", anchor="n")
        self.lee = tk.Label(fila, bg=FONDO, fg=GRIS, font=(FUENTE, 10), justify="left", anchor="nw",
                            wraplength=330, height=3)
        self.lee.pack(side="left", fill="x", expand=True)
        self.descargando = None
        self.mostrar_lectores()

    def mostrar_lectores(self):
        self.instalados = idiomas.lectores()
        self.mostrar_origenes()
        if self.descargando and self.descargando not in map(idiomas.base, self.instalados):
            return  # que no se borre el aviso de la descarga
        self.descargando = None
        leidos = ", ".join(idiomas.nombres(self.instalados)) or "ninguno todavía"
        self.lee.config(text=f"Idiomas que esta PC puede leer: {leidos}.", fg=GRIS)

    def mostrar_origenes(self):
        """Solo los idiomas que Windows puede leer, más el elegido aunque ya no esté."""
        codigos = {idiomas.base(e) for e in self.instalados} & set(idiomas.DESTINOS)
        textos = {c: idiomas.DESTINOS[c] for c in codigos}
        if self.origen_elegido != "auto" and self.origen_elegido not in codigos:
            textos[self.origen_elegido] = idiomas.DESTINOS[self.origen_elegido] + " (falta agregarlo)"
        self.origenes = ["auto", *sorted(textos, key=lambda c: idiomas.sin_acentos(textos[c]))]
        self.origen.config(values=[textos.get(c, "Detectar automáticamente") for c in self.origenes])
        self.origen.current(self.origenes.index(self.origen_elegido))

    def elegir_origen(self, _=None):
        self.origen_elegido = self.origenes[self.origen.current()]
        self.origen.selection_clear()

    def menu_lectores(self):
        """Idiomas cuyo lector se puede descargar de Windows."""
        tiene = {idiomas.base(e) for e in self.instalados}
        menu = tk.Menu(self.win, tearoff=0, bg=PANEL, fg=TEXTO, activebackground=CELESTE,
                       activeforeground="#000000", font=(FUENTE, 10))
        for codigo in idiomas.LECTORES:
            if codigo not in tiene:
                menu.add_command(label=idiomas.DESTINOS[codigo], command=lambda c=codigo: self.instalar(c))
        if menu.index("end") is None:
            menu.add_command(label="Ya están todos", state="disabled")
        menu.tk_popup(self.agregar.winfo_rootx(), self.agregar.winfo_rooty() + self.agregar.winfo_height())

    def instalar(self, codigo):
        if idiomas.instalar_lector(codigo):
            self.descargando = codigo
            texto = (f"Descargando {idiomas.DESTINOS[codigo]} en la otra ventana. Al terminar, "
                     "cierra y vuelve a abrir TranslateScreen.")
        else:
            texto = "No se agregó: Windows necesita permiso de administrador para descargarlo."
        self.lee.config(text=texto, fg=NARANJA)

    def buscar(self, e, _):
        if not self.escuchando and e.char and e.char.isprintable():
            indice = self.indice_buscado(e.char)
            if indice is not None:
                self.destino.current(indice)

    def buscar_en_lista(self, letra, lista):
        if letra and letra.isprintable():
            indice = self.indice_buscado(letra)
            if indice is not None:
                tcl = self.win.tk.call
                tcl(lista, "selection", "clear", 0, "end")
                tcl(lista, "selection", "set", indice)
                tcl(lista, "activate", indice)
                tcl(lista, "see", indice)

    def indice_buscado(self, letra):
        if self.fin_busqueda:
            self.win.after_cancel(self.fin_busqueda)
        self.fin_busqueda = self.win.after(1000, self.olvidar_busqueda)
        self.buscado += idiomas.sin_acentos(letra)
        for i, codigo in enumerate(self.codigos):
            if idiomas.sin_acentos(idiomas.DESTINOS[codigo]).startswith(self.buscado):
                return i
        return None

    def olvidar_busqueda(self):
        self.fin_busqueda = None
        self.buscado = ""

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
            self.al_guardar({**self.ajustes, "atajo_activo": activo, "atajo": self.atajo,
                             "idioma_origen": self.origen_elegido,
                             "idioma_destino": self.codigos[self.destino.current()]})
        except OSError as err:
            self.refrescar(f"No se pudo guardar la configuración: {err}")
            return
        self.cerrar()

    def cerrar(self):
        for pendiente in (self.espera, self.fin_busqueda):
            if pendiente:
                self.win.after_cancel(pendiente)
        self.win.destroy()
        self.al_cerrar()
