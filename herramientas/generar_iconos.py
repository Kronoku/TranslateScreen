"""Regenera recursos/robot.png y recursos/robot.ico desde los SVG.

Solo hace falta si cambias el dibujo. Necesita Pillow y el programa rsvg-convert.
"""
import io
import struct
import subprocess
from pathlib import Path

RECURSOS = Path(__file__).resolve().parent.parent / "recursos"


def png(svg, lado):
    return subprocess.run(["rsvg-convert", "-w", str(lado), "-h", str(lado), str(RECURSOS / svg)],
                          check=True, capture_output=True).stdout


(RECURSOS / "robot.png").write_bytes(png("robot.svg", 512))
(RECURSOS / "robot-bandeja.png").write_bytes(png("robot-chico.svg", 64))

# .ico escrito a mano para usar el dibujo simplificado en los tamaños chicos
tamanos = [16, 20, 24, 32, 48, 64, 128, 256]
datos = [png("robot-chico.svg" if t <= 32 else "robot.svg", t) for t in tamanos]
salida = io.BytesIO()
salida.write(struct.pack("<HHH", 0, 1, len(tamanos)))
desde = 6 + 16 * len(tamanos)
for t, d in zip(tamanos, datos):
    salida.write(struct.pack("<BBBBHHII", t % 256, t % 256, 0, 0, 1, 32, len(d), desde))
    desde += len(d)
for d in datos:
    salida.write(d)
(RECURSOS / "robot.ico").write_bytes(salida.getvalue())
