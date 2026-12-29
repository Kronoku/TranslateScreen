import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import ajustes
import atajos
import bloques
import idiomas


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
        nuevos = {**ajustes.PREDETERMINADOS, "atajo_activo": False, "atajo": tecla(0x70), "idioma_origen": "ru", "idioma_destino": "ja"}
        ajustes.guardar(nuevos)
        self.assertEqual(ajustes.cargar(), nuevos)

    def test_archivo_ausente_o_danado(self):
        self.assertEqual(ajustes.cargar(), ajustes.PREDETERMINADOS)
        ajustes.ARCHIVO.parent.mkdir()
        for texto in ("{roto", "[]", json.dumps({"atajo": {"tipo": "tecla"}, "atajo_activo": "no", "idioma_destino": "xx", "idioma_origen": []})):
            ajustes.ARCHIVO.write_text(texto, encoding="utf-8")
            self.assertEqual(ajustes.cargar(), ajustes.PREDETERMINADOS)


class Bloques(unittest.TestCase):
    @staticmethod
    def renglon(texto, x, y, hueco=4, alto=10):
        """Palabras de 7 px por letra; "|" pone un hueco de 30 px."""
        res = []
        for t in texto.split():
            if t == "|":
                x += 30
                continue
            res.append((t, x, y, 7 * len(t), alto))
            x += 7 * len(t) + hueco
        return res

    def textos(self, *renglones):
        return [b.texto for b in bloques.agrupar(renglones)]

    def test_separa_pestanas(self):
        self.assertEqual(self.textos(self.renglon("Pull requests | Actions | Settings", 0, 0)),
                         ["Pull requests", "Actions", "Settings"])

    def test_suelta_iconos(self):
        palabras = [("@", 0, 0, 10, 10), ("Issues", 20, 0, 42, 10)]
        bloque, = bloques.agrupar([palabras])
        self.assertEqual((bloque.texto, bloque.x1), ("Issues", 20))
        self.assertEqual(self.textos(self.renglon("I like it", 0, 0)), ["I like it"])

    def test_parrafo_y_etiquetas(self):
        self.assertEqual(self.textos(self.renglon("You can download the file", 0, 0),
                                     self.renglon("from the artifacts section", 0, 16)),
                         ["You can download the file from the artifacts section"])
        self.assertEqual(self.textos(self.renglon("Status", 0, 0), self.renglon("Success", 0, 16)),
                         ["Status", "Success"])

    def test_japones_y_arabe(self):
        kanji = [(c, 12 * i, 0, 12, 12) for i, c in enumerate("機械は目を覚ます")]
        self.assertEqual(self.textos(kanji), ["機械は目を覚ます"])
        arabe = [("لعبة", 60, 0, 30, 12), ("جديدة", 25, 0, 31, 12)]
        self.assertEqual(self.textos(arabe), ["لعبة جديدة"])

    def test_no_traduce_codigos(self):
        for texto in ("40.6", "#5", "github.com/Kronoku", "sha256:64b88e3245", "e0cc97c1"):
            self.assertFalse(bloques.traducible(texto), texto)
        for texto in ("Issues", "剣", "Level 5"):
            self.assertTrue(bloques.traducible(texto), texto)


class Idiomas(unittest.TestCase):
    def test_etiquetas_de_windows(self):
        for etiqueta, codigo in (("es-MX", "es"), ("zh-Hans-CN", "zh-CN"), ("zh-Hant-TW", "zh-TW"), ("nb-NO", "no")):
            self.assertEqual(idiomas.base(etiqueta), codigo)
        self.assertEqual(idiomas.nombres(["es-ES", "es-MX", "en-US"]), ["Español", "Inglés"])

    def test_destinos(self):
        lista = idiomas.lista_destinos()
        self.assertEqual(sorted(lista), sorted(idiomas.DESTINOS))
        self.assertEqual(lista[:2], ["es", "en"])

    def test_origen(self):
        instalados = ["en-US", "es-MX"]
        self.assertEqual(idiomas.lectores_para("es", instalados), ["es-MX"])
        self.assertEqual(idiomas.lectores_para("vi", instalados), instalados)
        self.assertEqual(idiomas.lectores_para("ja", instalados), [])
        self.assertEqual(idiomas.lectores_para("uk", ["en-US", "ru"]), ["ru"])
        self.assertEqual(idiomas.lector_que_falta("ja", instalados), "ja")
        self.assertEqual(idiomas.lector_que_falta("uk", instalados), "ru")
        self.assertIsNone(idiomas.lector_que_falta("vi", instalados))
        self.assertNotIn("hi", idiomas.lista_origenes())
        for codigo in idiomas.lista_origenes():
            self.assertIn(codigo, idiomas.DESTINOS)

    def test_elegir(self):
        # lecturas reales de un mismo texto con lectores distintos
        casos = {
            "ja": {"en-US": "KLUBDNGS", "zh-Hans-CN": "坏已好从已", "ja": "は じ め か ら"},
            "ru": {"en-US": "Y Bac HeQocTaTOUHO 3o/10Ta.", "ru": "У вас недостаточно золота."},
            "en-US": {"ru": "Мем/ бате", "en-US": "New Game", "ja": "New Game"},
            "ko": {"en-US": "A AI", "ko": "새 게임", "zh-Hans-CN": "州才名"},
            "es-MX": {"en-US": "La maquina despierta y mira hacia el cielo.",
                      "es-MX": "La máquina despierta y mira hacia el cielo."},
        }
        for esperado, lecturas in casos.items():
            self.assertEqual(idiomas.elegir(lecturas), esperado)
        self.assertIsNone(idiomas.elegir({"en-US": "", "ja": " ."}))

    def test_palabra_ambigua_usa_el_idioma_anterior(self):
        lecturas = {"en-US": "Bbixod,", "ru": "Выход"}
        self.assertEqual(idiomas.elegir(lecturas, "ru"), "ru")

    def test_limpiar(self):
        self.assertEqual(idiomas.limpiar("こ ん に ち は 世 界 HP 10"), "こんにちは世界 HP 10")
        self.assertEqual(idiomas.limpiar("새 게임 New Game"), "새 게임 New Game")


if __name__ == "__main__":
    unittest.main()
