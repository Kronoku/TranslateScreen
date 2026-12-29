# Publicar una versión

Para quien mantiene el repositorio. GitHub compila el programa gratis en los repositorios públicos.

## La primera vez

1. En GitHub, crea un repositorio **público** llamado `TranslateScreen`, vacío: sin README ni licencia, porque ya vienen aquí.
2. Abre una terminal en esta carpeta y ejecuta:

   ```powershell
   git init -b main
   git add .
   git commit -m "Primera version"
   git remote add origin https://github.com/Kronoku/TranslateScreen.git
   git push -u origin main
   ```

Para que el enlace del repositorio muestre la imagen del robot al compartirlo, ve a **Settings > General > Social preview**
y sube `docs/img/compartir.png`.

## Probar antes de publicar

1. En GitHub, abre **Actions > Compilar > Run workflow**.
2. Cuando termine, entra a la ejecución y descarga **TranslateScreen** en la sección *Artifacts*.
3. Pruébalo en tu computadora.

## Publicar

1. Anota los cambios en `CHANGELOG.md` y súbelos.
2. Crea la etiqueta con el número de versión:

   ```powershell
   git tag v1.0.0
   git push origin v1.0.0
   ```

3. Al terminar la compilación, el instalador y el `.exe` aparecen solos en **Releases**.

Para la siguiente versión usa otro número, por ejemplo `v1.1.0`.

Si la compilación falla, ábrela en **Actions** y mira el paso con la ✕ roja.
