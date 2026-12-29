# Colaborar

## Reportar un error

Abre un [Issue](https://github.com/Kronoku/TranslateScreen/issues) con tu versión de Windows, lo que hiciste, lo que pasó y,
si ayuda, una captura sin datos privados.

## Ejecutar el código

Necesitas Windows y [Python](https://www.python.org/downloads/) 3.11 a 3.14.

```powershell
git clone https://github.com/Kronoku/TranslateScreen.git
cd TranslateScreen
py -m pip install -r requirements.txt
py src\translatescreen.py
```

Pruebas:

```powershell
py tests\test_logica.py
py tests\test_windows.py
```

La segunda simula teclas y botones reales. Cierra TranslateScreen antes de ejecutarla.

## Organización

| Archivo | Contenido |
|---|---|
| `src/translatescreen.py` | Inicio, ícono junto al reloj y coordinación |
| `src/atajos.py` | Atajos de teclado y mouse |
| `src/ventana.py` | Ventana de Configuración |
| `src/captura.py` | Captura, lectura, traducción y dibujo |
| `src/bloques.py` | Convierte lo que lee el OCR en párrafos alineados |
| `src/idiomas.py` | Lista de idiomas y detección automática |
| `src/ajustes.py` | Leer y guardar la configuración |
| `instalador/` | Instalador (Inno Setup) |
| `.github/workflows/` | Compilación automática |

Los íconos salen de `recursos/*.svg` con `herramientas/generar_iconos.py`.

## Compilar el .exe en tu computadora

```powershell
py -m pip install pyinstaller
py -m PyInstaller --noconfirm --clean --onefile --noconsole --name TranslateScreen --icon recursos/robot.ico --add-data "recursos/robot-bandeja.png;recursos" --collect-all winrt --hidden-import pystray._win32 src/translatescreen.py
```

El resultado queda en `dist\TranslateScreen.exe`.
