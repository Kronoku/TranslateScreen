# Guía de instalación

Necesitas Windows 10 u 11 de 64 bits y conexión a internet.

## Instalar

1. Entra a [Releases](https://github.com/Kronoku/TranslateScreen/releases/latest) y descarga **`TranslateScreen-Setup.exe`**.
2. Ábrelo. Si aparece «Windows protegió su PC», lee [la explicación de abajo](#windows-protegió-su-pc).
3. Elige si quieres que inicie con Windows y pulsa **Instalar**.
4. Busca el robot en la **flechita ^** junto al reloj.
5. Haz clic en él, abre **Configuración** y elige tu idioma en **Traducir a**. Al principio está en inglés.

Para tenerlo siempre a la vista, arrastra el robot desde la flechita hasta la barra de tareas.

### Sin instalar

Descarga **`TranslateScreen.exe`** de la misma página y ábrelo. Funciona igual, pero no inicia con Windows.

## Windows protegió su PC

Windows muestra ese aviso con programas nuevos que no tienen firma digital, y la firma es de pago. Antes de continuar,
comprueba que lo descargaste de `github.com/Kronoku/TranslateScreen`. Después pulsa **Más información** y
**Ejecutar de todas formas**.

Si prefieres no confiar en el archivo, puedes [ejecutar el código directamente](../CONTRIBUTING.md).

## Si dice que falta el lector de texto (OCR)

Windows necesita el OCR del idioma que vas a leer. Lo más fácil es **Configuración > Agregar idioma**, como explica la
[guía de uso](GUIA_DE_USO.md#agregar-un-idioma-para-leer).

Si eso no funciona, hazlo a mano. Por ejemplo, para inglés:

1. Haz clic derecho en Inicio y abre **Terminal (administrador)** o **Windows PowerShell (administrador)**.
2. Pega esto y pulsa Enter:

   ```powershell
   Add-WindowsCapability -Online -Name "Language.OCR~~~en-US~0.0.1.0"
   ```

3. Cierra TranslateScreen y vuelve a abrirlo.

Para otro idioma, cambia `en-US` por `ja-JP` (japonés), `ru-RU` (ruso), `ko-KR` (coreano), `zh-CN` (chino), etc.

## Actualizar

Descarga el instalador nuevo y ábrelo. Reemplaza la versión anterior y conserva tu configuración.

## Desinstalar

Ve a **Configuración de Windows > Aplicaciones**, busca **TranslateScreen** y elige **Desinstalar**.

Tus ajustes quedan en `%APPDATA%\TranslateScreen`. Borra esa carpeta si tampoco los quieres.
