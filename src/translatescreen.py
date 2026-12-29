"""TranslateScreen: traduce lo que marques en la pantalla. Vive en la bandeja de Windows."""
import ctypes
import queue
import sys
import tempfile
import tkinter as tk
import traceback
from pathlib import Path
from tkinter import messagebox

import ajustes as archivo_ajustes
import atajos
import idiomas

NOMBRE = "TranslateScreen"
RECURSOS = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)) / "recursos"


def ya_esta_abierto():
    """Un mutex con nombre detecta otra copia; Windows lo libera al cerrar el programa."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.restype = ctypes.c_void_p
    kernel32.CreateMutexW(None, False, NOMBRE + "_unica_copia")
    return ctypes.get_last_error() == 183  # ERROR_ALREADY_EXISTS


def crear_icono(avisar, al_iniciar):
    import pystray
    from PIL import Image

    class Icono(pystray.Icon):
        def _on_notify(self, wparam, lparam):
            # pystray solo abre el menú con clic derecho: que el izquierdo haga lo mismo
            super()._on_notify(wparam, 0x0205 if lparam == 0x0202 else lparam)

    def opcion(texto, pedido):
        return pystray.MenuItem(texto, lambda: avisar(pedido, None))

    menu = pystray.Menu(opcion("Activar", "menu"),
                        opcion("Configuración", "configurar"),
                        pystray.Menu.SEPARATOR,
                        opcion("Cerrar", "cerrar"))
    icono = Icono(NOMBRE, Image.open(RECURSOS / "robot-bandeja.png"), NOMBRE, menu)
    icono.run_detached(setup=al_iniciar)
    return icono


class Programa:
    def __init__(self):
        self.pedidos = queue.Queue()  # los otros hilos piden aquí; solo este hilo toca ventanas
        self.primera_vez = not archivo_ajustes.ARCHIVO.exists()
        self.ajustes = archivo_ajustes.cargar()
        self.config = None
        self.root = tk.Tk()
        self.root.withdraw()
        self.imagen = tk.PhotoImage(master=self.root, file=str(RECURSOS / "robot-bandeja.png"))
        self.escuchador = atajos.Escuchador(self.avisar)
        self.escuchador.start()
        self.icono = crear_icono(self.avisar, self.icono_listo)
        if self.primera_vez:
            archivo_ajustes.guardar(self.ajustes)
        if not self.usar_atajo():
            self.configurar()
            self.config.refrescar("Otro programa ya usa este atajo. Elige otro o desactívalo.")
        self.revisar()

    def avisar(self, pedido, dato):
        self.pedidos.put((pedido, dato))

    def icono_listo(self, icono):
        icono.visible = True
        if self.primera_vez:
            icono.notify("Estoy en la flechita ^ junto al reloj. Haz clic en el robot para empezar.", NOMBRE)

    def usar_atajo(self):
        """Pone en marcha el atajo guardado y lo muestra al pasar el mouse sobre el ícono."""
        activo = self.ajustes["atajo_activo"]
        logrado = self.escuchador.aplicar(self.ajustes["atajo"] if activo else None)
        self.icono.title = f"{NOMBRE} · {atajos.nombre(self.ajustes['atajo'])}" if activo and logrado else NOMBRE
        return logrado

    def configurar(self):
        import ventana
        if self.config:
            self.config.mostrar()
            return
        self.config = ventana.Configuracion(self.root, self.ajustes, self.escuchador,
                                            self.guardar, self.config_cerrada, self.imagen)

    def guardar(self, nuevos):
        archivo_ajustes.guardar(nuevos)
        self.ajustes = nuevos

    def config_cerrada(self):
        self.config = None
        self.usar_atajo()

    def activar(self):
        import captura
        try:
            captura.capturar(self.root, self.ajustes, self.captura_cerrada)
            # el atajo del mouse vigila cada movimiento: en pausa mientras se traduce, para no trabar el puntero
            if captura.abierta and self.ajustes["atajo"]["tipo"] == "mouse":
                self.escuchador.aplicar(None)
        except Exception as err:
            messagebox.showerror(NOMBRE, f"No se pudo capturar la pantalla: {err}")

    def captura_cerrada(self):
        if not self.config and self.ajustes["atajo_activo"] and self.ajustes["atajo"]["tipo"] == "mouse":
            self.escuchador.aplicar(self.ajustes["atajo"])

    def revisar(self):
        while not self.pedidos.empty():
            pedido, dato = self.pedidos.get()
            if pedido == "atajo":
                self.activar()
            elif pedido == "menu":
                self.root.after(300, self.activar)  # que el menú alcance a desaparecer de la captura
            elif pedido == "configurar":
                self.configurar()
            elif pedido == "capturado" and self.config:
                self.config.proponer(dato)
            elif pedido == "cerrar":
                self.icono.stop()
                self.root.destroy()
                return
        self.root.after(50, self.revisar)


def comprobar():
    """Lo usa GitHub al compilar: revisa que el .exe trae todas sus piezas."""
    try:
        import captura, pystray, ventana, winocr  # noqa: E401, F401
        from PIL import Image
        Image.open(RECURSOS / "robot-bandeja.png").load()
        tk.Tk().destroy()
        try:
            idiomas.consultar_lectores()
        except OSError:
            pass  # este Windows no trae OCR; lo que se revisa es que el programa sepa preguntar
        escuchador = atajos.Escuchador(lambda *_: None)
        escuchador.start()
        return 0 if escuchador.capturar_mouse(True) and escuchador.aplicar(None) else 2
    except Exception:  # sin consola: el detalle queda en un archivo
        (Path(tempfile.gettempdir()) / "translatescreen-error.txt").write_text(traceback.format_exc(), "utf-8")
        return 1


def main():
    if "--comprobar" in sys.argv:
        sys.exit(comprobar())
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # coordenadas reales con escalado
    if ya_esta_abierto():
        ctypes.windll.user32.MessageBoxW(
            None, "TranslateScreen ya está abierto.\nBusca el robot en la flechita ^ junto al reloj.", NOMBRE, 0x40)
        return
    Programa().root.mainloop()


if __name__ == "__main__":
    main()
