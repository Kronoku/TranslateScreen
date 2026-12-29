"""De las palabras que ve el OCR a bloques de texto listos para traducir y volver a dibujar.

Una palabra es (texto, x, y, ancho, alto), en píxeles del área marcada.
"""
import re
from dataclasses import dataclass, replace
from statistics import median

import idiomas

ASIATICO = re.compile(idiomas.ASIATICO + "|[\u1100-\u11ff\uac00-\ud7af]")


@dataclass
class Bloque:
    texto: str
    x1: float
    y1: float
    x2: float
    y2: float
    letra: float  # tamaño de letra, en píxeles
    base: float   # altura de la línea sobre la que se apoya el primer renglón
    renglones: int = 1
    ultimo: "Bloque | None" = None  # último renglón que se le unió


def bloque_de(palabras):
    """El OCR da la caja de la tinta: "casa" mide menos que "Pág". Aquí se deduce el tamaño real."""
    texto = " ".join(p[0] for p in palabras)
    x1, y1 = min(p[1] for p in palabras), min(p[2] for p in palabras)
    x2, y2 = max(p[1] + p[3] for p in palabras), max(p[2] + p[4] for p in palabras)
    if ASIATICO.search(texto):
        sube, baja = 0.82, 0.08
    else:
        sube = 0.73 if re.search(r"[A-ZÀ-ÞА-ЯЁ0-9bdfhklißбёйا-ي]", texto) else 0.53
        baja = 0.21 if re.search(r"[gjpqyçQруфцщдا-ي()\[\]]", texto) else 0.0
    letra = (y2 - y1) / (sube + baja)
    return Bloque(texto, x1, y1, x2, y2, letra, y2 - baja * letra)


def hueco(a, b):
    """Espacio entre dos palabras seguidas, se lea hacia la derecha o hacia la izquierda."""
    return max(b[1] - a[1] - a[3], a[1] - b[1] - b[3])


def es_icono(palabra, vecina, letra):
    """Un ícono junto al texto se lee como una o dos letras separadas de más: "@   Issues"."""
    return len(palabra[0]) <= 2 and not ASIATICO.search(palabra[0]) and hueco(palabra, vecina) > 0.42 * letra


def segmentos(palabras):
    """Parte un renglón donde hay huecos grandes (pestañas, columnas) y suelta los íconos de las orillas."""
    letra = median(p[4] for p in palabras) / 0.8
    partes = [[palabras[0]]]
    for anterior, palabra in zip(palabras, palabras[1:]):
        if hueco(anterior, palabra) > 1.2 * letra:
            partes.append([])
        partes[-1].append(palabra)
    for parte in partes:
        if len(parte) > 1 and es_icono(parte[0], parte[1], letra):
            del parte[0]
        if len(parte) > 1 and es_icono(parte[-1], tuple(parte[-2]), letra):
            del parte[-1]
    return partes


def traducible(texto):
    """Deja fuera números, símbolos sueltos, direcciones y códigos: se quedan como están."""
    if re.fullmatch(r"\S*[\w-][./\\_@:]\w\S*", texto) and not ASIATICO.search(texto):
        return False
    if re.fullmatch(r"(?=\S*\d)[0-9A-Za-z]{7,}", texto):
        return False
    return bool(ASIATICO.search(texto) or re.search(r"[^\W\d_]{2}", texto))


def continua(a, n, x2):
    """¿El renglón n sigue la frase del renglón a, o es otra cosa que está justo debajo?"""
    if not (-0.4 * n.letra < n.y1 - a.y2 < 0.75 * n.letra and 0.87 < n.letra / a.letra < 1.15):
        return False
    if ASIATICO.search(a.texto):
        return len(a.texto) > 5
    # una etiqueta corta encima de su valor no es un párrafo
    if len(a.texto.split()) < 3:
        return False
    # si la primera palabra de abajo cabía arriba, el salto de renglón fue a propósito
    primera = len(n.texto.split()[0]) / len(n.texto) * (n.x2 - n.x1)
    return max(x2, n.x2) - a.x2 < primera + 1.5 * n.letra


def igualar_letra(bloques):
    """Textos de tamaño casi igual quedan idénticos: la medida del OCR varía un poco en cada uno."""
    grupo = []
    for b in [*sorted(bloques, key=lambda b: b.letra), None]:
        if b is None or (grupo and b.letra > 1.15 * grupo[0].letra):
            comun = median(g.letra for g in grupo) if grupo else 0
            for g in grupo:
                g.letra = comun
            grupo = []
        grupo.append(b)


def agrupar(renglones):
    """Une en párrafos los renglones contiguos y alineados. Recibe listas de palabras."""
    sueltos = [bloque_de(s) for r in renglones if r for s in segmentos(r)]
    res = []
    for n in sorted((b for b in sueltos if traducible(b.texto)), key=lambda b: b.y1):
        for b in res:
            alineados = min(abs(n.x1 - b.x1), abs(n.x2 - b.x2), abs(n.x1 + n.x2 - b.x1 - b.x2) / 2)
            if alineados < 1.5 * n.letra and continua(b.ultimo, n, b.x2):
                b.ultimo = n
                b.texto += " " + n.texto
                b.x1, b.x2 = min(b.x1, n.x1), max(b.x2, n.x2)
                b.y2 = n.y2
                b.renglones += 1
                break
        else:
            n.ultimo = replace(n)
            res.append(n)
    for b in res:
        b.texto = idiomas.limpiar(b.texto)
    igualar_letra(res)
    return res
