"""Pulsa de verdad teclas y botones simulados. Solo corre en Windows."""
import queue
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import atajos


@unittest.skipUnless(sys.platform == "win32", "solo Windows")
class AtajoReal(unittest.TestCase):
    def setUp(self):
        self.avisos = queue.Queue()
        self.escuchador = atajos.Escuchador(lambda *a: self.avisos.put(a))
        self.escuchador.start()
        self.addCleanup(self.escuchador.aplicar, None)

    def test_teclado(self):
        self.assertTrue(self.escuchador.aplicar({"tipo": "tecla", "mods": ["ctrl", "alt"], "codigo": 0x6D}))
        for vk, soltar in ((0x11, 0), (0x12, 0), (0x6D, 0), (0x6D, 2), (0x12, 2), (0x11, 2)):
            atajos.user32.keybd_event(vk, 0, soltar, 0)
            time.sleep(0.02)
        self.assertEqual(self.avisos.get(timeout=3), ("atajo", None))

    def test_boton_lateral(self):
        atajo = {"tipo": "mouse", "mods": [], "codigo": "x1"}
        self.assertTrue(self.escuchador.capturar_mouse(True))
        self.pulsar_x1()
        self.assertEqual(self.avisos.get(timeout=3), ("capturado", atajo))
        self.assertTrue(self.escuchador.aplicar(atajo))
        self.pulsar_x1()
        self.assertEqual(self.avisos.get(timeout=3), ("atajo", None))

    @staticmethod
    def pulsar_x1():
        for accion in (0x0080, 0x0100):  # MOUSEEVENTF_XDOWN / XUP
            atajos.user32.mouse_event(accion, 0, 0, 1, 0)
            time.sleep(0.05)


if __name__ == "__main__":
    unittest.main()
