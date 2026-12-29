# Licencias de terceros

El código de TranslateScreen usa la licencia [MIT](LICENSE). El `.exe` incluye además estos proyectos:

| Proyecto | Para qué se usa | Licencia |
|---|---|---|
| [Python](https://www.python.org/) y Tcl/Tk | Lenguaje y ventanas | PSF / Tcl/Tk |
| [Pillow](https://github.com/python-pillow/Pillow) | Capturar y procesar imágenes | MIT-CMU |
| [pystray](https://github.com/moses-palmer/pystray) | Ícono junto al reloj | LGPL-3.0 |
| [six](https://github.com/benjaminp/six) | Dependencia de pystray | MIT |
| [winocr](https://github.com/GitHub30/winocr) | Acceso al OCR de Windows | MIT |
| [PyWinRT](https://github.com/pywinrt/pywinrt) | Acceso a las funciones de Windows | MIT |
| [PyInstaller](https://pyinstaller.org/) | Empaquetar el `.exe` | GPL-2.0 con excepción para los programas empaquetados |

**pystray (LGPL-3.0):** se usa sin modificar. Puedes cambiarla por otra versión: edita `requirements.txt` y
vuelve a compilar con los pasos de [CONTRIBUTING.md](CONTRIBUTING.md).
