import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import ajustes
import atajos


def tecla(codigo, *mods):
    return {"tipo": "tecla", "mods": list(mods), "codigo": codigo}


class Atajos(unittest.TestCase):
    def test_nombres(self):
        self.assertEqual(atajos.nombre(tecla(0x6D, "alt", "ctrl")), "Ctrl + Alt + Num -")
        self.assertEqual(atajos.nombre(tecla(0x87)), "F24")
        self.assertIn("lateral 1", atajos.nombre({"tipo": "mouse", "mods": [], "codigo": "x1"}))

    def test_problema(self):
        self.assertIsNone(atajos.problema(tecla(0x41, "ctrl")))
        self.assertIsNone(atajos.problema(tecla(0x70)))
        self.assertIsNone(atajos.problema({"tipo": "mouse", "mods": [], "codigo": "central"}))
        for malo in (tecla(0x41), tecla(0x41, "shift"), tecla(0x11, "ctrl"), tecla(True, "ctrl"), None, {},
                     {"tipo": "mouse", "mods": [], "codigo": "izquierdo"}, tecla(0x41, "nada"),
                     {"tipo": "mouse", "mods": [[]], "codigo": []}):
            self.assertIsNotNone(atajos.problema(malo), malo)

    def test_mensajes_del_mouse(self):
        self.assertEqual(atajos.boton_de(0x020B, 1 << 16), ("x1", True))
        self.assertEqual(atajos.boton_de(0x020C, 2 << 16), ("x2", False))
        self.assertEqual(atajos.boton_de(0x020E, (0xFFFF & -120) << 16), ("inclinar_izq", None))
        self.assertEqual(atajos.boton_de(0x020E, 120 << 16), ("inclinar_der", None))
        self.assertIsNone(atajos.boton_de(0x0201, 0))

    def test_mouse(self):
        avisos, mods = [], []
        m = atajos.Mouse(lambda *a: avisos.append(a), lambda: list(mods))
        self.assertFalse(m.procesar("x1", True))
        m.atajo = {"tipo": "mouse", "mods": ["ctrl"], "codigo": "x1"}
        self.assertFalse(m.procesar("x1", True))  # falta Ctrl
        self.assertFalse(m.procesar("x1", False))
        mods.append("ctrl")
        self.assertTrue(m.procesar("x1", True))
        self.assertTrue(m.procesar("x1", False))  # también se retiene al soltar
        self.assertFalse(m.procesar("x2", True))
        self.assertEqual(avisos, [("atajo", None)])
        m.capturando = True
        self.assertTrue(m.procesar("central", True))
        self.assertEqual(avisos[-1], ("capturado", {"tipo": "mouse", "mods": ["ctrl"], "codigo": "central"}))
        self.assertFalse(m.capturando)


class Ajustes(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.addCleanup(setattr, ajustes, "ARCHIVO", ajustes.ARCHIVO)
        ajustes.ARCHIVO = Path(carpeta.name) / "sub" / "config.json"

    def test_ida_y_vuelta(self):
        nuevos = {**ajustes.PREDETERMINADOS, "atajo_activo": False, "atajo": tecla(0x70)}
        ajustes.guardar(nuevos)
        self.assertEqual(ajustes.cargar(), nuevos)

    def test_archivo_ausente_o_danado(self):
        self.assertEqual(ajustes.cargar(), ajustes.PREDETERMINADOS)
        ajustes.ARCHIVO.parent.mkdir()
        for texto in ("{roto", "[]", json.dumps({"atajo": {"tipo": "tecla"}, "atajo_activo": "no"})):
            ajustes.ARCHIVO.write_text(texto, encoding="utf-8")
            self.assertEqual(ajustes.cargar(), ajustes.PREDETERMINADOS)


if __name__ == "__main__":
    unittest.main()
