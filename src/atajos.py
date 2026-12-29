"""Atajo global: una combinación de teclas o un botón del mouse.

Las teclas usan RegisterHotKey: Windows solo avisa cuando se pulsa esa combinación, así que
el programa nunca ve lo demás que se escribe. Los botones del mouse necesitan un "hook",
que se instala únicamente si el atajo elegido es del mouse o mientras se elige uno.

Un atajo es un dict: {"tipo": "tecla", "mods": ["ctrl", "alt"], "codigo": 109}
                  o {"tipo": "mouse", "mods": [], "codigo": "x1"}
"""
import ctypes
import queue
import sys
import threading

# nombre interno: (texto, valor para RegisterHotKey, teclas virtuales)
MODS = {
    "ctrl": ("Ctrl", 0x0002, (0x11,)),
    "alt": ("Alt", 0x0001, (0x12,)),
    "shift": ("Shift", 0x0004, (0x10,)),
    "win": ("Win", 0x0008, (0x5B, 0x5C)),
}
TECLAS_MOD = {0x10, 0x11, 0x12, 0x5B, 0x5C, *range(0xA0, 0xA6)}
TECLAS_IGNORADAS = TECLAS_MOD | {0, 0x14, 0x90, 0xE5}  # bloqueos e IME

BOTONES = {
    "central": "Botón central del mouse",
    "x1": "Botón lateral 1 del mouse (atrás)",
    "x2": "Botón lateral 2 del mouse (adelante)",
    "inclinar_izq": "Rueda del mouse hacia la izquierda",
    "inclinar_der": "Rueda del mouse hacia la derecha",
}

NOMBRES = {
    0x08: "Retroceso", 0x09: "Tab", 0x0C: "Num 5 (sin Bloq Num)", 0x0D: "Enter", 0x13: "Pausa",
    0x1B: "Esc", 0x20: "Espacio", 0x21: "Re Pág", 0x22: "Av Pág", 0x23: "Fin", 0x24: "Inicio",
    0x25: "←", 0x26: "↑", 0x27: "→", 0x28: "↓", 0x2C: "Impr Pant", 0x2D: "Insert", 0x2E: "Supr",
    0x5D: "Menú", 0x6A: "Num *", 0x6B: "Num +", 0x6D: "Num -", 0x6E: "Num .", 0x6F: "Num /",
    0x91: "Bloq Despl", 0xA6: "Navegador: atrás", 0xA7: "Navegador: adelante",
    **{0x60 + n: f"Num {n}" for n in range(10)},
    **{0x6F + n: f"F{n}" for n in range(1, 25)},
}
# teclas que no escriben nada: se pueden usar solas
SOLAS = {0x13, 0x91, *range(0x70, 0x88), *range(0xA6, 0xB8)}  # incluye multimedia y navegador


def nombre_tecla(vk):
    if vk in NOMBRES:
        return NOMBRES[vk]
    if 0x30 <= vk <= 0x39 or 0x41 <= vk <= 0x5A:
        return chr(vk)
    if sys.platform == "win32":  # símbolos: dependen de la distribución del teclado
        letra = ctypes.windll.user32.MapVirtualKeyW(vk, 2) & 0xFFFF
        if letra > 32:
            return chr(letra).upper()
    return f"Tecla {vk}"


def nombre(atajo):
    final = BOTONES[atajo["codigo"]] if atajo["tipo"] == "mouse" else nombre_tecla(atajo["codigo"])
    return " + ".join([MODS[m][0] for m in MODS if m in atajo["mods"]] + [final])


def problema(atajo):
    """None si el atajo sirve; si no, el motivo para mostrarlo."""
    if (not isinstance(atajo, dict) or not isinstance(atajo.get("mods"), list)
            or not all(isinstance(m, str) and m in MODS for m in atajo["mods"])):
        return "Atajo no válido."
    tipo, codigo = atajo.get("tipo"), atajo.get("codigo")
    if tipo == "mouse":
        return None if isinstance(codigo, str) and codigo in BOTONES else "Ese botón no se puede usar."
    if tipo != "tecla" or type(codigo) is not int or not 0 < codigo < 0xFF or codigo in TECLAS_IGNORADAS:
        return "Atajo no válido."
    if not set(atajo["mods"]) - {"shift"} and codigo not in SOLAS:
        return "Agrega Ctrl, Alt o Win: esa tecla sola se usa para escribir."
    return None


def boton_de(mensaje, datos):
    """Traduce un mensaje del mouse a (botón, estado): True bajó, False subió, None giro."""
    alto = (datos >> 16) & 0xFFFF
    if mensaje in (0x0207, 0x0208):  # WM_MBUTTONDOWN / UP
        return "central", mensaje == 0x0207
    if mensaje in (0x020B, 0x020C) and alto in (1, 2):  # WM_XBUTTONDOWN / UP
        return f"x{alto}", mensaje == 0x020B
    if mensaje == 0x020E and alto:  # WM_MOUSEHWHEEL
        return ("inclinar_izq" if alto & 0x8000 else "inclinar_der"), None
    return None


def mods_pulsados():
    estado = ctypes.windll.user32.GetAsyncKeyState
    return [m for m, (_, _, vks) in MODS.items() if any(estado(vk) & 0x8000 for vk in vks)]


class Mouse:
    """Decide qué hacer con cada botón (sin tocar Windows, para poder probarlo)."""

    def __init__(self, avisar, mods=mods_pulsados):
        self.avisar = avisar
        self.mods = mods
        self.atajo = None
        self.capturando = False
        self.retenidos = set()

    def procesar(self, boton, estado):
        """True si el evento es nuestro y no debe llegar a los demás programas."""
        if estado is False:
            if boton in self.retenidos:
                self.retenidos.discard(boton)
                return True
            return False
        mods = self.mods()
        if self.capturando:
            self.capturando = False
            self.avisar("capturado", {"tipo": "mouse", "mods": mods, "codigo": boton})
        elif self.atajo and self.atajo["codigo"] == boton and set(self.atajo["mods"]) == set(mods):
            self.avisar("atajo", None)
        else:
            return False
        if estado:
            self.retenidos.add(boton)
        return True


if sys.platform == "win32":
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    LRESULT = ctypes.c_ssize_t
    HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)

    class MSLLHOOKSTRUCT(ctypes.Structure):
        _fields_ = [("pt", wintypes.POINT), ("mouseData", wintypes.DWORD), ("flags", wintypes.DWORD),
                    ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]

    user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wintypes.HINSTANCE, wintypes.DWORD]
    user32.SetWindowsHookExW.restype = wintypes.HHOOK
    user32.UnhookWindowsHookEx.argtypes = [wintypes.HHOOK]
    user32.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
    user32.CallNextHookEx.restype = LRESULT
    user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
    user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
    user32.PeekMessageW.argtypes = [*user32.GetMessageW.argtypes, wintypes.UINT]
    user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.SetTimer.argtypes = [wintypes.HWND, ctypes.c_size_t, wintypes.UINT, ctypes.c_void_p]
    user32.SetTimer.restype = ctypes.c_size_t
    kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    kernel32.GetModuleHandleW.restype = wintypes.HMODULE

WM_HOTKEY, WM_TIMER, WM_ORDEN = 0x0312, 0x0113, 0x8000
WM_MOUSEMOVE, WH_MOUSE_LL, MOD_NOREPEAT = 0x0200, 14, 0x4000


class Escuchador(threading.Thread):
    """Hilo dueño del atajo: Windows exige registrarlo y recibirlo en el mismo hilo.

    avisar("atajo", None) al pulsarlo; avisar("capturado", atajo) al elegir un botón.
    """

    def __init__(self, avisar):
        super().__init__(daemon=True)
        self.mouse = Mouse(avisar)
        self._avisar = avisar
        self._ordenes = queue.Queue()
        self._listo = threading.Event()
        self._id_hilo = None
        self._registrado = False
        self._hook = None

    def start(self):
        super().start()
        self._listo.wait()

    def aplicar(self, atajo):
        """Usa este atajo (None = ninguno). False si Windows no lo permite."""
        return self._pedir(lambda: self._aplicar(atajo))

    def capturar_mouse(self, activo):
        """Mientras esté activo, el próximo botón del mouse se avisa como "capturado"."""
        return self._pedir(lambda: self._capturar(activo))

    # --- desde aquí todo corre dentro del hilo ---

    def _pedir(self, funcion):
        respuesta = queue.Queue()
        self._ordenes.put((funcion, respuesta))
        user32.PostThreadMessageW(self._id_hilo, WM_ORDEN, 0, 0)
        try:
            return respuesta.get(timeout=3)
        except queue.Empty:
            return False

    def _aplicar(self, atajo):
        if self._registrado:
            user32.UnregisterHotKey(None, 1)
            self._registrado = False
        self.mouse.capturando = False
        self.mouse.atajo = atajo if atajo and atajo["tipo"] == "mouse" else None
        if atajo and atajo["tipo"] == "tecla":
            mods = MOD_NOREPEAT
            for m in atajo["mods"]:
                mods |= MODS[m][1]
            self._registrado = bool(user32.RegisterHotKey(None, 1, mods, atajo["codigo"]))
        self._poner_hook()
        if not atajo:
            return True
        return self._registrado if atajo["tipo"] == "tecla" else bool(self._hook)

    def _capturar(self, activo):
        self.mouse.capturando = activo
        # al terminar se conserva el hook: falta retener el "subir" del botón recién pulsado
        if activo:
            self._poner_hook()
        return bool(self._hook) or not activo

    def _poner_hook(self):
        if self._hook:
            user32.UnhookWindowsHookEx(self._hook)
            self._hook = None
        if self.mouse.atajo or self.mouse.capturando:
            self._hook = user32.SetWindowsHookExW(WH_MOUSE_LL, self._funcion,
                                                  kernel32.GetModuleHandleW(None), 0)

    def _al_mouse(self, codigo, mensaje, puntero):
        if codigo == 0 and mensaje != WM_MOUSEMOVE:
            boton = boton_de(mensaje, MSLLHOOKSTRUCT.from_address(puntero).mouseData)
            if boton and self.mouse.procesar(*boton):
                return 1
        return user32.CallNextHookEx(None, codigo, mensaje, puntero)

    def run(self):
        self._funcion = HOOKPROC(self._al_mouse)  # guardarla: Windows no evita que se libere
        self._id_hilo = kernel32.GetCurrentThreadId()
        msg = wintypes.MSG()
        user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)  # crea la cola de mensajes
        # Windows quita en silencio los hooks que alguna vez tardaron: se renueva cada minuto
        user32.SetTimer(None, 0, 60_000, None)
        self._listo.set()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == WM_HOTKEY:
                self._avisar("atajo", None)
            elif msg.message == WM_TIMER and self._hook:
                self._poner_hook()
            while not self._ordenes.empty():
                funcion, respuesta = self._ordenes.get()
                respuesta.put(funcion())
