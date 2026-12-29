"""Ventana de Configuración."""
import tkinter as tk
import webbrowser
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
        firma = tk.Label(pie, text="Hecho por Kronoku", bg=FONDO, fg=GRIS, font=(FUENTE, 9), cursor="hand2")
        firma.pack(side="left")
        firma.bind("<Button-1>", lambda e: webbrowser.open("https://kronoku.github.io/"))
        firma.bind("<Enter>", lambda e: firma.config(fg=CELESTE))
        firma.bind("<Leave>", lambda e: firma.config(fg=GRIS))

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
        self.origenes = ["auto", *idiomas.lista_origenes()]
        self.nombres_origen = ["Detectar automáticamente", *(idiomas.DESTINOS[c] for c in self.origenes[1:])]
        if self.origen_elegido not in self.origenes:
            self.origen_elegido = "auto"

        self.codigos = idiomas.lista_destinos()
        self.destino = ttk.Combobox(tabla, state="readonly", style="Oscuro.TCombobox", font=(FUENTE, 11), height=14,
                                    values=[idiomas.DESTINOS[c] for c in self.codigos])
        self.destino.current(self.codigos.index(self.ajustes["idioma_destino"]))
        self.destino.grid(row=1, column=1, sticky="ew", pady=6)
        self.destino.bind("<<ComboboxSelected>>", lambda e: self.destino.selection_clear())
        self.buscado = ""
        self.fin_busqueda = None
        # escribir "por" salta a Portugués, con la lista abierta o cerrada
        for combo, codigos in ((self.origen, self.origenes), (self.destino, self.codigos)):
            combo.bind("<KeyPress>", lambda e, cb=combo, cs=codigos: self.buscar(e, cb, cs))
            lista = v.tk.call("ttk::combobox::PopdownWindow", combo) + ".f.l"
            en_lista = v.register(lambda letra, li=lista, cs=codigos: self.buscar_en_lista(letra, li, cs))
            v.tk.call("bind", lista, "<KeyPress>", (en_lista, "%A"))

        fila = tk.Frame(v, bg=FONDO)
        fila.pack(fill="x", pady=(8, 0))
        self.agregar = self.boton(fila, "Agregar idioma", self.al_agregar, PANEL, TEXTO)
        self.agregar.pack(side="right", anchor="n")
        self.lee = tk.Label(fila, bg=FONDO, fg=GRIS, font=(FUENTE, 10), justify="left", anchor="nw",
                            wraplength=330, height=3)
        self.lee.pack(side="left", fill="x", expand=True)
        self.descargando = None
        self.mostrar_lectores()

    def mostrar_lectores(self):
        self.instalados = idiomas.lectores()
        # se marca lo que todavía no se puede leer en esta PC
        self.origen.config(values=[
            n if idiomas.lectores_para(c, self.instalados) or c == "auto" else f"{n} (falta descargarlo)"
            for c, n in zip(self.origenes, self.nombres_origen)])
        self.origen.current(self.origenes.index(self.origen_elegido))
        if self.descargando and self.descargando not in map(idiomas.base, self.instalados):
            return  # que no se borre el aviso de la descarga
        self.descargando = None
        falta = idiomas.lector_que_falta(self.origen_elegido, self.instalados)
        nombre = idiomas.DESTINOS.get(self.origen_elegido)
        if not falta:
            leidos = ", ".join(idiomas.nombres(self.instalados)) or "ninguno todavía"
            self.lee.config(text=f"Idiomas instalados para leer: {leidos}.", fg=GRIS)
        elif idiomas.lectores_para(self.origen_elegido, self.instalados):
            self.lee.config(text=f"{nombre} ya se puede leer, pero sale mejor si descargas su lector.", fg=GRIS)
        else:
            self.lee.config(text=f"Para leer {nombre} falta descargar su lector de Windows.", fg=NARANJA)
        self.agregar.config(text="Descargar" if falta else "Agregar idioma")

    def elegir_origen(self, _=None):
        self.origen_elegido = self.origenes[self.origen.current()]
        self.origen.selection_clear()
        self.descargando = None
        self.mostrar_lectores()

    def al_agregar(self):
        falta = idiomas.lector_que_falta(self.origen_elegido, self.instalados)
        if falta:
            self.instalar(falta)
        else:
            self.menu_lectores()

    def menu_lectores(self):
        """Idiomas cuyo lector se puede descargar de Windows."""
        tiene = {idiomas.base(e) for e in self.instalados}
        menu = tk.Menu(self.win, tearoff=0, bg=PANEL, fg=TEXTO, activebackground=CELESTE,
                       activeforeground="#000000", font=(FUENTE, 10))
        for codigo in idiomas.ordenar(idiomas.LECTORES):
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

    def buscar(self, e, combo, codigos):
        if not self.escuchando and e.char and e.char.isprintable():
            indice = self.indice_buscado(e.char, codigos)
            if indice is not None:
                combo.current(indice)
                combo.event_generate("<<ComboboxSelected>>")

    def buscar_en_lista(self, letra, lista, codigos):
        if letra and letra.isprintable():
            indice = self.indice_buscado(letra, codigos)
            if indice is not None:
                tcl = self.win.tk.call
                tcl(lista, "selection", "clear", 0, "end")
                tcl(lista, "selection", "set", indice)
                tcl(lista, "activate", indice)
                tcl(lista, "see", indice)

    def indice_buscado(self, letra, codigos):
        if self.fin_busqueda:
            self.win.after_cancel(self.fin_busqueda)
        self.fin_busqueda = self.win.after(1000, self.olvidar_busqueda)
        self.buscado += idiomas.sin_acentos(letra)
        for i, codigo in enumerate(codigos):
            if idiomas.sin_acentos(idiomas.DESTINOS.get(codigo, "")).startswith(self.buscado):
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
