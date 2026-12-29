"""Marcar un área de la pantalla y mostrar la traducción encima. Esc o clic derecho: cerrar."""
import ctypes
import json
import tkinter as tk
from tkinter import messagebox
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from PIL import Image, ImageGrab, ImageStat, ImageTk

import idiomas

CELESTE = "#03adfc"
abierta = False
ultimo_lector = None


def leer_con(img, etiqueta):
    import winocr
    return winocr.recognize_pil_sync(img, etiqueta)["lines"]


def leer_texto(img, origen="auto"):
    """Lee con el idioma elegido o, en "auto", con todos los instalados y se queda con la lectura más lógica."""
    global ultimo_lector
    lecturas, error = {}, None
    etiquetas = [e for e in idiomas.lectores() if origen in ("auto", idiomas.base(e))]
    if origen != "auto" and not etiquetas:
        raise ValueError(f"Windows no tiene el lector de texto (OCR) de {idiomas.DESTINOS[origen]}.\n\n"
                         "En Configuración, pulsa «Agregar idioma» o elige «Detectar automáticamente».")
    for etiqueta in etiquetas:
        try:
            lecturas[etiqueta] = leer_con(img, etiqueta)
        except Exception as err:  # si un lector falla, los demás todavía sirven
            error = err
    if not lecturas:
        raise ValueError("Windows no tiene ningún lector de texto (OCR) disponible.\n\n"
                         "Agrega uno en Configuración > Agregar idioma." + (f"\n\nDetalle: {error}" if error else ""))
    mejor = idiomas.elegir({e: "\n".join(ln["text"] for ln in lineas) for e, lineas in lecturas.items()},
                           ultimo_lector)
    if mejor is None:
        return []
    ultimo_lector = mejor
    return lecturas[mejor]


def bloques(img, origen="auto"):
    """OCR y agrupado de líneas contiguas en párrafos: [texto, x1, y1, x2, y2, alto]."""
    grande = img.resize((img.width * 2, img.height * 2), Image.LANCZOS)
    lineas = []
    for ln in leer_texto(grande, origen):
        r = [w["bounding_rect"] for w in ln["words"]]
        lineas.append([ln["text"],
                       min(p["x"] for p in r) / 2, min(p["y"] for p in r) / 2,
                       max(p["x"] + p["width"] for p in r) / 2,
                       max(p["y"] + p["height"] for p in r) / 2])
    res = []
    for t, x1, y1, x2, y2 in sorted(lineas, key=lambda l: l[2]):
        h = y2 - y1
        for b in res:
            if -0.5 * h < y1 - b[4] < 0.7 * h and min(abs(x1 - b[1]), abs(x2 - b[3])) < 2 * h and 0.6 < h / b[5] < 1.6:
                b[0] += " " + t
                b[1], b[3], b[4] = min(b[1], x1), max(b[3], x2), y2
                break
        else:
            res.append([t, x1, y1, x2, y2, h])
    for b in res:
        b[0] = idiomas.limpiar(b[0])
    return res


def traducir(textos, destino, origen="auto"):
    """Una sola petición para todos los párrafos (uno por línea)."""
    q = urlencode({"client": "gtx", "sl": origen, "tl": destino, "dt": "t"})
    pet = Request("https://translate.googleapis.com/translate_a/single?" + q,
                  data=urlencode({"q": "\n".join(textos)}).encode(),
                  headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urlopen(pet, timeout=15) as resp:
            partes = json.load(resp)[0]
    except (URLError, TimeoutError) as err:
        raise ValueError(f"No se pudo traducir. Revisa tu conexión a internet.\n\nDetalle: {err}") from err
    return "".join(p[0] for p in partes if p[0]).split("\n")


def capturar(root, ajustes):
    global abierta
    if abierta:
        return
    metrica = ctypes.windll.user32.GetSystemMetrics
    vx, vy = metrica(76), metrica(77)  # origen con varios monitores
    foto = ImageGrab.grab(all_screens=True).convert("RGB")

    win = tk.Toplevel(root)
    abierta = True
    win.overrideredirect(True)
    win.geometry(f"{foto.width}x{foto.height}+{vx}+{vy}")
    win.attributes("-topmost", True)
    c = tk.Canvas(win, highlightthickness=0, cursor="crosshair")
    c.pack(fill="both", expand=True)
    c.foto = ImageTk.PhotoImage(foto)
    c.create_image(0, 0, image=c.foto, anchor="nw")
    # indicador de modo selección: borde y etiqueta
    c.create_rectangle(2, 2, foto.width - 3, foto.height - 3, outline=CELESTE, width=4)
    px = root.winfo_screenwidth() // 2 - vx
    aviso = c.create_text(px, 24 - vy, text="TranslateScreen activo · Arrastra para traducir · Esc para salir",
                          fill="white", font=("Segoe UI", -18, "bold"))
    c.tag_raise(aviso, c.create_rectangle(c.bbox(aviso), fill="#0b0b0d", outline="#0b0b0d", width=12))
    inicio = []

    def cerrar(_=None):
        global abierta
        abierta = False
        win.destroy()

    def presionar(e):
        inicio[:] = [e.x, e.y]
        c.delete("sel", "trad")

    def arrastrar(e):
        if inicio:
            c.delete("sel")
            c.create_rectangle(*inicio, e.x, e.y, outline=CELESTE, width=2, tags="sel")

    def soltar(e):
        if not inicio:
            return
        x1, x2 = sorted((inicio[0], e.x))
        y1, y2 = sorted((inicio[1], e.y))
        if x2 - x1 < 10 or y2 - y1 < 10:
            return
        area = foto.crop((x1, y1, x2, y2))
        c.config(cursor="watch")
        win.update()
        if not abierta:  # se cerró con Esc justo antes de traducir
            return
        try:
            mostrar(area, x1, y1)
        except Exception as err:
            messagebox.showerror("TranslateScreen", str(err), parent=win)
        c.config(cursor="crosshair")

    def mostrar(area, x1, y1):
        encontrados = bloques(area, ajustes["idioma_origen"])
        if not encontrados:
            raise ValueError("No se detectó texto en esa área.\n\nSi sí hay texto, puede que a Windows le falte ese "
                             "idioma: mira Configuración > Agregar idioma.")
        derecha = ajustes["idioma_destino"] in idiomas.DERECHA_A_IZQUIERDA
        traducciones = traducir([b[0] for b in encontrados], ajustes["idioma_destino"], ajustes["idioma_origen"])
        for (_, bx1, by1, bx2, by2, h), trad in zip(encontrados, traducciones):
            muestra = area.crop((int(bx1), int(by1), int(bx2) + 1, int(by2) + 1))
            fondo = tuple(int(v) for v in ImageStat.Stat(muestra).median)
            letra = "black" if sum(fondo) > 380 else "white"
            tam = max(int(h), 11)
            item = c.create_text(x1 + (bx2 if derecha else bx1), y1 + by1, text=trad, fill=letra,
                                 anchor="ne" if derecha else "nw", justify="right" if derecha else "left",
                                 width=bx2 - bx1 + 8, font=("Segoe UI", -tam), tags="trad")
            while tam > 11 and c.bbox(item)[3] - c.bbox(item)[1] > by2 - by1 + 6:
                tam -= 1
                c.itemconfig(item, font=("Segoe UI", -tam))
            a, b, d, f = c.bbox(item)
            caja = c.create_rectangle(min(a, x1 + bx1) - 2, min(b, y1 + by1) - 2,
                                      max(d, x1 + bx2) + 2, max(f, y1 + by2) + 2,
                                      fill="#%02x%02x%02x" % fondo, outline="", tags="trad")
            c.tag_lower(caja, item)

    c.bind("<ButtonPress-1>", presionar)
    c.bind("<B1-Motion>", arrastrar)
    c.bind("<ButtonRelease-1>", soltar)
    c.bind("<Button-3>", cerrar)
    win.bind("<Escape>", cerrar)
    win.focus_force()
