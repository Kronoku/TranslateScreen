"""Leer y guardar los ajustes en %APPDATA%\\TranslateScreen\\config.json."""
import json
import os
from pathlib import Path

import atajos

ARCHIVO = Path(os.environ.get("APPDATA", Path.home())) / "TranslateScreen" / "config.json"

PREDETERMINADOS = {
    "atajo_activo": True,
    "atajo": {"tipo": "tecla", "mods": ["ctrl", "alt"], "codigo": 0x6D},  # Ctrl+Alt+menos numérico
    "idioma_ocr": "en",       # idioma del texto en pantalla (ej. "ja", "zh-Hans")
    "idioma_destino": "es",
}


def cargar():
    """Ajustes guardados; lo que falte o esté dañado queda con su valor predeterminado."""
    ajustes = dict(PREDETERMINADOS)
    try:
        leido = json.loads(ARCHIVO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ajustes
    if not isinstance(leido, dict):
        return ajustes
    if isinstance(leido.get("atajo_activo"), bool):
        ajustes["atajo_activo"] = leido["atajo_activo"]
    if atajos.problema(leido.get("atajo")) is None:
        ajustes["atajo"] = leido["atajo"]
    for clave in ("idioma_ocr", "idioma_destino"):
        if isinstance(leido.get(clave), str) and leido[clave]:
            ajustes[clave] = leido[clave]
    return ajustes


def guardar(ajustes):
    ARCHIVO.parent.mkdir(parents=True, exist_ok=True)
    ARCHIVO.write_text(json.dumps(ajustes, indent=2, ensure_ascii=False), encoding="utf-8")
