"""Marcar un área de la pantalla y mostrar la traducción encima. Esc o clic derecho: cerrar."""
import asyncio
import ctypes
import json
import queue
import threading
import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from PIL import Image, ImageChops, ImageGrab, ImageStat, ImageTk

import idiomas
from bloques import agrupar

CELESTE = "#03adfc"
GRANDE = 500_000  # píxeles: desde aquí se detecta el idioma sin ampliar, para no tardar
abierta = False
ultimo_lector = None


def leer_con(img, etiqueta):
    """Renglones que ve un lector de Windows: [(texto, función que da sus palabras)]."""
    import winocr

    async def leer():
        return await winocr.recognize_pil(img, etiqueta)

    def palabras(renglon):
        for p in renglon.words:
            r = p.bounding_rect
            yield p.text, r.x, r.y, r.width, r.height

    # las palabras se piden solo a la lectura elegida: recorrerlas es lo lento
    return [(r.text, lambda r=r: list(palabras(r))) for r in asyncio.run(leer()).lines]


def ampliar(img):
    """Al doble se lee mejor la letra chica, sin pasar del máximo que acepta Windows."""
    veces = min(2, idiomas.lado_maximo() / max(img.size))
    return img.resize((int(img.width * veces), int(img.height * veces)), Image.BICUBIC).convert("RGBA"), veces


def leer_texto(img, origen="auto"):
    """Renglones del área, cada uno como lista de palabras (texto, x, y, ancho, alto)."""
    global ultimo_lector
    instalados = idiomas.lectores()
    etiquetas = idiomas.lectores_para(origen, instalados)
    if not etiquetas:
        falta = "ningún idioma" if origen == "auto" else idiomas.DESTINOS[origen]
        raise ValueError(f"A Windows le falta el lector de texto (OCR) de {falta}.\n\n"
                         "Descárgalo en Configuración, junto a los idiomas.")

    def leer_varios(imagen):
        lecturas, error = {}, None
        for etiqueta in etiquetas:
            try:
                lecturas[etiqueta] = leer_con(imagen, etiqueta)
            except Exception as err:  # si un lector falla, los demás todavía sirven
                error = err
        if not lecturas:
            raise ValueError(f"El lector de texto de Windows falló.\n\nDetalle: {error}")
        mejor = idiomas.elegir({e: "\n".join(t for t, _ in r) for e, r in lecturas.items()}, ultimo_lector)
        return mejor, lecturas.get(mejor, [])

    if len(etiquetas) > 1 and img.width * img.height > GRANDE:
        mejor, _ = leer_varios(img.convert("RGBA"))
        if mejor:
            etiquetas = [mejor]
    grande, veces = ampliar(img)
    mejor, renglones = leer_varios(grande)
    ultimo_lector = mejor or ultimo_lector
    return [[(t, *(v / veces for v in caja)) for t, *caja in palabras()] for _, palabras in renglones]


def pedir_traduccion(textos, destino, origen):
    q = urlencode({"client": "gtx", "sl": origen, "tl": destino, "dt": "t"})
    pet = Request("https://translate.googleapis.com/translate_a/single?" + q,
                  data=urlencode({"q": "\n".join(textos)}).encode(),
                  headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urlopen(pet, timeout=15) as resp:
            partes = json.load(resp)[0]
    except (URLError, TimeoutError) as err:
        raise ValueError(f"No se pudo traducir. Revisa tu conexión a internet.\n\nDetalle: {err}") from err
    return [t.strip() for t in "".join(p[0] for p in partes if p[0]).split("\n")]


def traducir(textos, destino, origen="auto"):
    """Una petición con un texto por línea; solo se parte si es demasiado largo para Google."""
    res, lote = [], []
    for texto in textos:
        if lote and sum(map(len, lote)) + len(texto) > 4000:
            res += pedir_traduccion(lote, destino, origen)
            lote = []
        lote.append(texto)
    return res + pedir_traduccion(lote, destino, origen)


def procesar(area, ajustes):
    """Todo lo lento: leer y traducir. Corre en otro hilo para que la pantalla no se congele."""
    origen = ajustes["idioma_origen"]
    encontrados = agrupar(leer_texto(area, origen))
    if not encontrados:
        raise ValueError("No se detectó texto en esa área.\n\nSi sí hay texto, puede que a Windows le falte ese "
                         "idioma: mira Configuración > Agregar idioma.")
    traducciones = traducir([b.texto for b in encontrados], ajustes["idioma_destino"], origen)
    # lo que queda igual (nombres, marcas) no se toca: se ve mejor el original
    return [(b, t) for b, t in zip(encontrados, traducciones) if t and t.lower() != b.texto.strip().lower()]


def diferencia(img, color):
    return ImageChops.difference(img, Image.new("RGB", img.size, color)).convert("L")


def colores_de(area, b):
    """Color del fondo y de la letra: lo más común y lo que más se aleja de ello."""
    muestra = area.crop((int(b.x1), int(b.y1), int(b.x2) + 1, int(b.y2) + 1))
    veces, fondo = max(muestra.getcolors(muestra.width * muestra.height))
    if veces < 0.15 * muestra.width * muestra.height:  # foto o degradado: no hay un color que domine
        fondo = tuple(int(v) for v in ImageStat.Stat(muestra).median)
    lejos = diferencia(muestra, fondo)
    maximo = lejos.getextrema()[1]
    if maximo < 60:  # poco contraste: mejor asegurar que se lea
        return fondo, (0, 0, 0) if sum(fondo) > 380 else (255, 255, 255)
    letra = ImageStat.Stat(muestra, lejos.point(lambda v: 255 if v > 0.75 * maximo else 0)).median
    return fondo, tuple(int(v) for v in letra)


def hexa(color):
    return "#%02x%02x%02x" % color


def espacio_libre(area, b, fondo, derecha):
    """Píxeles vacíos al lado del texto, hasta el borde, ícono o texto más cercano."""
    y1, y2 = max(0, int(b.y1)), min(area.height, int(b.y2) + 1)
    franja = (0, y1, max(0, int(b.x1) - 2), y2) if derecha else (min(area.width, int(b.x2) + 3), y1, area.width, y2)
    ancho = franja[2] - franja[0]
    if ancho <= 0 or y2 <= y1:
        return 0
    franja = area.crop(franja)
    caja = diferencia(franja, fondo).point(lambda v: 255 if v > 12 else 0).getbbox()
    if caja is None:
        return ancho
    return max(0, (ancho - caja[2] if derecha else caja[0]) - 4)


class Dibujante:
    """Escribe las traducciones sobre el lienzo, apoyadas en la misma línea que el original."""

    def __init__(self, lienzo):
        self.lienzo = lienzo
        self.fuentes = {}

    def fuente(self, tam):
        if tam not in self.fuentes:
            f = tkfont.Font(self.lienzo, family="Segoe UI", size=-tam)
            self.fuentes[tam] = f, f.metrics("ascent"), f.metrics("linespace")
        return self.fuentes[tam]

    def dibujar(self, area, x0, y0, resultados, derecha):
        for b, texto in resultados:
            fondo, letra = colores_de(area, b)
            ancho = b.x2 - b.x1 + espacio_libre(area, b, fondo, derecha)
            tam, ajuste = self.medida(b, texto, ancho)
            fuente, sube, _ = self.fuente(tam)
            y = b.base - sube
            item = self.lienzo.create_text(
                x0 + (b.x2 if derecha else b.x1), y0 + y, text=texto, font=fuente, width=ajuste,
                anchor="ne" if derecha else "nw", justify="right" if derecha else "left",
                fill=hexa(letra), tags=("trad", "letras"))
            tx1, _, tx2, ty2 = self.lienzo.bbox(item)
            abajo = y0 + b.y2 + 1
            if ajuste:
                abajo = max(abajo, ty2)
            caja = self.lienzo.create_rectangle(
                min(tx1, x0 + b.x1 - 1), y0 + b.y1 - 1, max(tx2, x0 + b.x2 + 1), abajo,
                fill=hexa(fondo), outline="", tags="trad")
            self.lienzo.tag_lower(caja, "letras")  # todos los fondos quedan debajo de todas las letras

    def medida(self, b, texto, ancho):
        """Tamaño de letra y ancho para partir renglones (0 = un solo renglón)."""
        ideal = max(9, round(b.letra))
        minimo = min(ideal, max(9, round(b.letra * 0.75)))
        if b.renglones == 1:
            for tam in range(ideal, minimo - 1, -1):
                if self.fuente(tam)[0].measure(texto) <= ancho:
                    return tam, 0
        alto = b.y2 - b.y1 + 0.5 * b.letra
        for tam in range(ideal, minimo - 1, -1):
            fuente, _, linea = self.fuente(tam)
            # nunca más angosto que la palabra más larga, para no partirla
            ajuste = max(b.x2 - b.x1 if b.renglones > 1 else ancho, *map(fuente.measure, texto.split()))
            if fuente.measure(texto) / ajuste * 1.1 * linea <= alto or tam == minimo:
                return tam, int(ajuste) + 2


def capturar(root, ajustes, al_cerrar=lambda: None):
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
    listo = "TranslateScreen activo · Arrastra para traducir · Esc para salir"
    aviso = c.create_text(px, 24 - vy, text=listo, fill="white", font=("Segoe UI", -18, "bold"))
    c.tag_raise(aviso, c.create_rectangle(c.bbox(aviso), fill="#0b0b0d", outline="#0b0b0d", width=12, tags="aviso"))
    c.addtag_withtag("aviso", aviso)
    inicio = []
    respuestas = queue.Queue()
    turno = 0  # si se marca otra área antes de terminar, la respuesta vieja se descarta
    dibujante = Dibujante(c)

    def cerrar(_=None):
        global abierta
        nonlocal turno
        if abierta:
            abierta = False
            turno += 1
            win.destroy()
            al_cerrar()

    def estado(ocupado):
        c.itemconfig(aviso, text="Traduciendo… · Esc para cancelar" if ocupado else listo)
        c.itemconfig("aviso", state="normal")
        c.config(cursor="watch" if ocupado else "crosshair")

    def presionar(e):
        nonlocal turno
        turno += 1
        estado(False)
        inicio[:] = [e.x, e.y]
        c.delete("sel", "trad")

    def arrastrar(e):
        if inicio:
            c.delete("sel")
            c.create_rectangle(*inicio, e.x, e.y, outline=CELESTE, width=2, tags="sel")

    def soltar(e):
        if not inicio:
            return
        x1, x2 = sorted((min(max(v, 0), foto.width) for v in (inicio[0], e.x)))
        y1, y2 = sorted((min(max(v, 0), foto.height) for v in (inicio[1], e.y)))
        inicio.clear()
        if x2 - x1 < 10 or y2 - y1 < 10:
            return
        area = foto.crop((x1, y1, x2, y2))
        estado(True)

        def trabajar(mio=turno):
            try:
                respuestas.put((mio, procesar(area, ajustes), None))
            except Exception as err:
                respuestas.put((mio, None, err))
        threading.Thread(target=trabajar, daemon=True).start()
        root.after(30, esperar, turno, area, x1, y1)

    def esperar(mio, area, x1, y1):
        if mio != turno:
            return
        try:
            quien, resultados, error = respuestas.get_nowait()
        except queue.Empty:
            root.after(30, esperar, mio, area, x1, y1)
            return
        if quien != mio:
            esperar(mio, area, x1, y1)
            return
        if error is None:
            dibujante.dibujar(area, x1, y1, resultados, ajustes["idioma_destino"] in idiomas.DERECHA_A_IZQUIERDA)
        estado(False)
        if error is None:
            c.itemconfig("aviso", state="hidden")  # que no tape la traducción
        else:
            messagebox.showerror("TranslateScreen", str(error), parent=win)

    c.bind("<ButtonPress-1>", presionar)
    c.bind("<B1-Motion>", arrastrar)
    c.bind("<ButtonRelease-1>", soltar)
    c.bind("<Button-3>", cerrar)
    win.bind("<Escape>", cerrar)
    win.focus_force()
