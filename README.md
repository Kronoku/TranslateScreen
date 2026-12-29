<div align="center">
  <img src="recursos/robot.png" width="180" alt="Robot de TranslateScreen">
  <h1>TranslateScreen</h1>
  <p>Marca cualquier texto en tu pantalla y léelo en tu idioma, justo donde estaba.<br>
  Gratis y de código abierto, para Windows 10 y 11.</p>
  <p><a href="https://github.com/Kronoku/TranslateScreen/releases/latest"><b>Descargar</b></a> ·
  <a href="docs/INSTALACION.md">Instalación</a> ·
  <a href="docs/GUIA_DE_USO.md">Guía de uso</a></p>
</div>

Sirve para juegos, imágenes, videos en pausa, programas sin traducción: cualquier texto que se vea pero no se pueda copiar.

## Cómo se usa

1. Pulsa **Ctrl + Alt + menos del teclado numérico**, o haz clic en el robot junto al reloj y elige **Activar**.
2. Arrastra el mouse sobre el texto.
3. La traducción aparece encima. Marca otra área, o pulsa **Esc** para salir.

## Configuración

<img src="docs/img/configuracion.png" width="550" alt="Ventana de configuración">

- **Idiomas:** detecta solo el idioma del texto, o lo eliges tú, y traduce a más de 100. Al instalarlo traduce a inglés; cámbialo en **Traducir a**.
- **Teclas:** cualquier combinación con Ctrl, Alt, Shift o Win, o una tecla F sola.
- **Mouse:** botón central, botones laterales o rueda hacia los lados.
- **Sin atajo:** solo desde el robot junto al reloj.

¿Tienes un Logitech G502 u otro mouse con muchos botones? Mira [cómo usarlos todos](docs/GUIA_DE_USO.md#mouse-con-muchos-botones-logitech-g502).

## Instalación

Descarga `TranslateScreen-Setup.exe` desde [Releases](https://github.com/Kronoku/TranslateScreen/releases/latest) y ábrelo.
No necesitas Python ni permisos de administrador.

Windows puede mostrar un aviso porque el programa no tiene firma digital de pago. La [guía de instalación](docs/INSTALACION.md)
explica ese aviso y los demás pasos.

## Privacidad

- La imagen **no sale de tu computadora**: Windows lee el texto localmente.
- El **texto** del área que marcas se envía a Google Translate para traducirlo. No marques contraseñas ni datos privados.
- El programa no registra lo que escribes, no guarda capturas y no tiene estadísticas ni publicidad.

Más detalle en [PRIVACIDAD.md](docs/PRIVACIDAD.md).

## Limitaciones

- Solo lee los idiomas que tu Windows tenga instalados. [Agregar más](docs/GUIA_DE_USO.md#idiomas) toma unos minutos.
- No lee hindi, tailandés ni hebreo, y pierde acentos en vietnamita, porque Windows no tiene lector para ellos.
  Sí traduce **a** todos esos idiomas.
- Necesita internet.
- Usa un acceso gratuito y no oficial de Google Translate, que podría limitarse o dejar de funcionar.
- No está afiliado a Google, Microsoft ni Logitech.

## Colaborar

Los errores y las ideas van en [Issues](https://github.com/Kronoku/TranslateScreen/issues).
Para ejecutar o compilar el código, lee [CONTRIBUTING.md](CONTRIBUTING.md).

## Licencia

[MIT](LICENSE) © 2026 [Kronoku](https://kronoku.github.io). Componentes incluidos: [licencias de terceros](LICENCIAS_DE_TERCEROS.md).

El nombre y el logo de Kronoku no están incluidos en la licencia MIT: no los uses en otras versiones o proyectos sin permiso.

<div align="center">
  <br>
  <a href="https://kronoku.github.io/"><img src="docs/img/kronoku.png" width="160" alt="Logo de Kronoku"></a>
  <p>Hecho por <a href="https://kronoku.github.io/"><b>Kronoku</b></a></p>
</div>
