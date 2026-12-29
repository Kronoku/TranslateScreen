"""Idiomas de destino y detección automática del idioma en pantalla.

El OCR de Windows no detecta el idioma: hay un lector por idioma y solo están los que Windows tiene
instalados. Por eso se lee con todos y aquí se decide cuál lectura tiene más sentido.
"""
import ctypes
import re
import unicodedata

PRINCIPALES = ["es", "en", "ru", "ja", "zh-CN", "ko", "pt", "it", "ar", "de", "vi", "tr"]

# códigos de Google Translate
DESTINOS = {
    "af": "Afrikáans", "sq": "Albanés", "de": "Alemán", "am": "Amárico", "ar": "Árabe", "hy": "Armenio",
    "as": "Asamés", "ay": "Aimara", "az": "Azerbaiyano", "bm": "Bambara", "bn": "Bengalí", "bho": "Bhoyapurí",
    "be": "Bielorruso", "my": "Birmano", "bs": "Bosnio", "bg": "Búlgaro", "km": "Camboyano", "kn": "Canarés",
    "ca": "Catalán", "ceb": "Cebuano", "cs": "Checo", "ny": "Chichewa", "zh-CN": "Chino simplificado",
    "zh-TW": "Chino tradicional", "si": "Cingalés", "ko": "Coreano", "co": "Corso", "ht": "Criollo haitiano",
    "hr": "Croata", "da": "Danés", "dv": "Dhivehi", "doi": "Dogri", "sk": "Eslovaco", "sl": "Esloveno",
    "es": "Español", "eo": "Esperanto", "et": "Estonio", "eu": "Euskera", "ee": "Ewé", "fi": "Finlandés",
    "fr": "Francés", "fy": "Frisón", "gd": "Gaélico escocés", "cy": "Galés", "gl": "Gallego", "ka": "Georgiano",
    "el": "Griego", "gn": "Guaraní", "gu": "Guyaratí", "ha": "Hausa", "haw": "Hawaiano", "iw": "Hebreo",
    "hi": "Hindi", "hmn": "Hmong", "hu": "Húngaro", "ig": "Igbo", "ilo": "Ilocano", "id": "Indonesio",
    "en": "Inglés", "ga": "Irlandés", "is": "Islandés", "it": "Italiano", "ja": "Japonés", "jw": "Javanés",
    "kk": "Kazajo", "rw": "Kiñaruanda", "ky": "Kirguís", "gom": "Konkaní", "kri": "Krio", "ku": "Kurdo (kurmanyi)",
    "ckb": "Kurdo (sorani)", "lo": "Lao", "la": "Latín", "lv": "Letón", "ln": "Lingala", "lt": "Lituano",
    "lg": "Luganda", "lb": "Luxemburgués", "mk": "Macedonio", "mai": "Maithili", "ml": "Malabar", "ms": "Malayo",
    "mg": "Malgache", "mt": "Maltés", "mi": "Maorí", "mr": "Maratí", "mni-Mtei": "Meiteilon (manipurí)",
    "lus": "Mizo", "mn": "Mongol", "nl": "Neerlandés", "ne": "Nepalí", "no": "Noruego", "or": "Oriya",
    "om": "Oromo", "pa": "Panyabí", "ps": "Pastún", "fa": "Persa", "pl": "Polaco", "pt": "Portugués",
    "qu": "Quechua", "ro": "Rumano", "ru": "Ruso", "sm": "Samoano", "sa": "Sánscrito", "nso": "Sepedi",
    "sr": "Serbio", "st": "Sesoto", "sn": "Shona", "sd": "Sindhi", "so": "Somalí", "sw": "Suajili",
    "sv": "Sueco", "su": "Sundanés", "tl": "Tagalo", "th": "Tailandés", "ta": "Tamil", "tt": "Tártaro",
    "tg": "Tayiko", "te": "Telugu", "ti": "Tigriña", "ts": "Tsonga", "tr": "Turco", "tk": "Turcomano",
    "ak": "Twi", "uk": "Ucraniano", "ug": "Uigur", "ur": "Urdu", "uz": "Uzbeko", "vi": "Vietnamita",
    "xh": "Xhosa", "yi": "Yidis", "yo": "Yoruba", "zu": "Zulú",
}
DERECHA_A_IZQUIERDA = {"ar", "ckb", "dv", "fa", "iw", "ps", "sd", "ug", "ur", "yi"}

# todos los lectores que Windows permite descargar
LECTORES = {
    "ar": "ar-SA", "bg": "bg-BG", "bs": "bs-LATN-BA", "cs": "cs-CZ", "da": "da-DK", "de": "de-DE", "el": "el-GR",
    "en": "en-US", "es": "es-ES", "fi": "fi-FI", "fr": "fr-FR", "hr": "hr-HR", "hu": "hu-HU", "it": "it-IT",
    "ja": "ja-JP", "ko": "ko-KR", "nl": "nl-NL", "no": "nb-NO", "pl": "pl-PL", "pt": "pt-BR", "ro": "ro-RO",
    "ru": "ru-RU", "sk": "sk-SK", "sl": "sl-SI", "sr": "sr-CYRL-RS", "sv": "sv-SE", "tr": "tr-TR",
    "zh-CN": "zh-CN", "zh-TW": "zh-TW",
}
# sin lector propio, pero con un alfabeto que otro lector sí ve (aunque pierda algunos acentos)
CON_CIRILICO = {"be", "kk", "ky", "mk", "mn", "tg", "tt", "uk"}
CON_LATINO = {
    "af", "ak", "ay", "az", "bm", "ca", "ceb", "co", "cy", "ee", "eo", "et", "eu", "fy", "ga", "gd", "gl", "gn", "ha",
    "haw", "hmn", "ht", "id", "ig", "ilo", "is", "jw", "kri", "ku", "la", "lb", "lg", "ln", "lt", "lus", "lv", "mg",
    "mi", "ms", "mt", "nso", "ny", "om", "qu", "rw", "sm", "sn", "so", "sq", "st", "su", "sw", "tk", "tl", "ts", "uz",
    "vi", "xh", "yo", "zu",
}


def lista_destinos():
    return ordenar(DESTINOS)


def lista_origenes():
    """Solo los que se pueden leer: Windows no tiene lector de hindi, tailandés, hebreo, etc."""
    return ordenar({*LECTORES, *CON_CIRILICO, *CON_LATINO})


def ordenar(codigos):
    """Primero los principales y luego los demás de la A a la Z."""
    return [c for c in PRINCIPALES if c in codigos] + sorted(
        (c for c in codigos if c not in PRINCIPALES), key=lambda c: sin_acentos(DESTINOS[c]))


def sin_acentos(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if not unicodedata.combining(c)).lower()


# --- lectores instalados en Windows ---

def consultar_lectores():
    from winrt.windows.media.ocr import OcrEngine
    return [idioma.language_tag for idioma in OcrEngine.available_recognizer_languages]


def lectores():
    try:
        return consultar_lectores()
    except OSError:
        return []


def base(etiqueta):
    """De la etiqueta de Windows al código de DESTINOS: "es-MX" -> "es", "zh-Hant-TW" -> "zh-TW"."""
    if etiqueta.startswith("zh"):
        return "zh-TW" if re.search("Hant|TW|HK|MO", etiqueta) else "zh-CN"
    codigo = etiqueta.split("-")[0]
    return "no" if codigo == "nb" else codigo


def lado_maximo():
    try:
        from winrt.windows.media.ocr import OcrEngine
        return OcrEngine.max_image_dimension
    except (ImportError, OSError):
        return 10_000


def lectores_para(origen, instalados):
    """Lectores instalados que sirven para leer ese idioma; el suyo si está."""
    if origen == "auto":
        return instalados
    propios = [e for e in instalados if base(e) == origen]
    if propios:
        return propios
    if origen in CON_CIRILICO:
        return [e for e in instalados if base(e) == "ru"]
    if escritura_del_lector(LECTORES.get(origen, origen)) == LATINO:
        return [e for e in instalados if escritura_del_lector(e) == LATINO]
    return []


def lector_que_falta(origen, instalados):
    """Código del lector que convendría descargar para ese idioma, o None."""
    if origen == "auto" or any(base(e) == origen for e in instalados):
        return None
    if origen in LECTORES:
        return origen
    if lectores_para(origen, instalados):
        return None
    return "ru" if origen in CON_CIRILICO else "en"


def nombres(etiquetas):
    return sorted({DESTINOS.get(base(e), e) for e in etiquetas}, key=sin_acentos)


def instalar_lector(codigo):
    """Abre PowerShell con permiso de administrador (Windows lo pregunta). False si no se aceptó."""
    orden = ("Write-Host 'Descargando. Puede tardar unos minutos...'; try { Add-WindowsCapability -Online "
             f"-Name 'Language.OCR~~~{LECTORES[codigo]}~0.0.1.0' -ErrorAction Stop | Out-Null; "
             "Write-Host 'Listo.' } catch { Write-Host $_ }; Read-Host 'Pulsa Enter para cerrar'")
    abrir = ctypes.WinDLL("shell32").ShellExecuteW
    abrir.argtypes = [ctypes.c_void_p, *[ctypes.c_wchar_p] * 4, ctypes.c_int]
    abrir.restype = ctypes.c_ssize_t
    return abrir(None, "runas", "powershell.exe", f'-NoProfile -Command "{orden}"', None, 1) > 32


# --- elegir la mejor lectura ---

COMUNES = {codigo: set(palabras.split()) for codigo, palabras in {
    "en": "the and you to of is it in that for on with this are be not have what your we was can will all no do he she they from at",
    "es": "el la de que y en los las un una por con para no se es del su al lo más como está pero qué ya este esta tu si",
    "pt": "o a de que e em os as um uma por com para não se é do da no na mais como está mas seu sua você isso ao foi",
    "it": "il la di che e in i le un una per con non si è del della al lo più come sono ma questo tuo gli ha mi da nel",
    "fr": "le la de que et en les des un une par avec pour ne pas est du il elle ce dans plus vous nous je au sur sont qui",
    "de": "der die das und ist in den ein eine mit für nicht du ich sie es zu auf von dem im wir sind war wie hat auch dich",
    "tr": "bir ve bu da de için ile ne çok var o mı mi gibi daha ama sen ben değil kadar olan her sana bana",
    "ru": "и в не на что он я с как это по но она ты мы вы за из у к от то для был все его так мне есть",
    "ar": "على هذا هذه إلى أنت ليس كان الذي التي",
    "uk": "і в не на що він я з як це по але вона ти ми ви за у до від та для був все його так є",
}.items()}

LATINO, CIRILICO, GRIEGO, ARABE, HAN, KANA, HANGUL = range(7)
ESCRITURA = {"ru": CIRILICO, "uk": CIRILICO, "bg": CIRILICO, "mk": CIRILICO, "be": CIRILICO,
             "el": GRIEGO, "ar": ARABE, "fa": ARABE, "ur": ARABE, "zh-CN": HAN, "zh-TW": HAN, "ko": HANGUL}
VOCALES = set("aeiouyıæœø" "аеиоуыэюяіїєў" "αειουηω")


def escritura_del_lector(etiqueta):
    if "cyrl" in etiqueta.lower():
        return CIRILICO
    return KANA if base(etiqueta) == "ja" else ESCRITURA.get(base(etiqueta), LATINO)


def escritura_de(letra):
    n = ord(letra)
    if n < 0x250 or 0x1E00 <= n < 0x1F00:
        return LATINO
    if 0x400 <= n < 0x530:
        return CIRILICO
    if 0x370 <= n < 0x400 or 0x1F00 <= n < 0x2000:
        return GRIEGO
    if 0x600 <= n < 0x780 or 0xFB50 <= n < 0xFE00 or 0xFE70 <= n < 0xFF00:
        return ARABE
    if 0x3400 <= n < 0xA000 or 0xF900 <= n < 0xFB00:
        return HAN
    if 0x3040 <= n < 0x3100:
        return KANA
    if 0xAC00 <= n < 0xD7B0 or 0x1100 <= n < 0x1200:
        return HANGUL
    return None


def parece_palabra(palabra):
    """Descarta la basura típica de leer con el lector equivocado: "wAKeS", "Tnp", "м4снiпе"."""
    if not palabra.isalpha():
        return False
    if not (palabra.islower() or palabra.isupper() or palabra.istitle()):
        return False
    return len(palabra) == 1 or any(c in VOCALES for c in sin_acentos(palabra))


def calidad(texto, etiqueta):
    """Qué tanto sentido tiene esta lectura para el idioma de su lector. Mayor es mejor."""
    ruido = 2 * sum(c in "()[]{}<>|\\/*=~^_¡¿" for c in texto)
    # un número de verdad lo ven todos los lectores; los inventados solo restan al que se equivoca
    ruido += sum(c.isdigit() for c in texto)
    # los signos en pareja son texto normal: "(hola)", "¿qué?"
    ruido -= 4 * sum(min(texto.count(a), texto.count(b)) for a, b in ("()", "[]", "{}", "<>"))
    ruido -= 2 * sum(min(texto.count(a), texto.count(b)) for a, b in ("¡!", "¿?"))
    return puntuar(texto, etiqueta) - ruido


def puntuar(texto, etiqueta):
    codigo = base(etiqueta)
    if codigo in ("ja", "zh-CN", "zh-TW", "ko"):
        cuenta = [0] * 7
        for c in texto:
            if c.isalpha() and escritura_de(c) is not None:
                cuenta[escritura_de(c)] += 1
        kana, han, hangul = cuenta[KANA], cuenta[HAN], cuenta[HANGUL]
        # cada carácter ocupa lo de varias letras; el texto latino que leen de paso vale poco
        if codigo == "ko":
            propios = 3.5 * hangul - han - kana
        elif codigo == "ja":
            propios = 3.5 * (kana + han) if kana else 2 * han
        else:
            propios = 3 * han - 2 * kana
        return propios + 0.3 * cuenta[LATINO]

    propia = escritura_del_lector(etiqueta)
    comunes = COMUNES.get(codigo, ())
    puntos = 0
    for palabra in re.findall(r"[^\W_]+", texto):
        propias = sum(c.isalpha() and escritura_de(c) == propia for c in palabra)
        if propias < len(palabra):
            puntos += 0.3 * propias - 0.5 * (len(palabra) - propias) if propias else 0
        elif propia == ARABE and palabra not in comunes:
            # el latín leído como árabe sale lleno de trazos verticales: "الالاه"
            trazos = sum(c in "اأإآل" for c in palabra)
            puntos += -len(palabra) if trazos > 0.6 * len(palabra) > 2 else len(palabra)
        elif palabra.lower() in comunes:
            puntos += 2 + 2 * len(palabra)
        elif parece_palabra(palabra):
            # un lector que ve los acentos de su idioma vale más que uno que los pierde
            puntos += len(palabra) + 0.5 * sum(c > "\x7f" for c in palabra if propia == LATINO)
        else:
            puntos -= len(palabra)
    return puntos


def elegir(lecturas, anterior=None):
    """Etiqueta de la mejor lectura, de {etiqueta: texto}. None si nadie leyó nada.

    Una palabra suelta puede ser ambigua: ahí pesa el idioma de la lectura anterior.
    """
    con_texto = [e for e, texto in lecturas.items() if any(c.isalnum() for c in texto)]
    # en un empate gana el primero: van antes los de alfabeto latino, en el orden de Windows
    con_texto.sort(key=lambda e: escritura_del_lector(e) != LATINO)

    def puntos(etiqueta):
        q = calidad(lecturas[etiqueta], etiqueta)
        return q * 1.3 if etiqueta == anterior and q > 0 else q
    return max(con_texto, key=puntos, default=None)


ASIATICO = r"[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff\u3000-\u303f\uff00-\uffef]"


def limpiar(texto):
    """El OCR separa con espacios cada carácter japonés o chino; así se traducen mal."""
    return re.sub(rf"(?<={ASIATICO})\s+(?={ASIATICO})", "", texto)
