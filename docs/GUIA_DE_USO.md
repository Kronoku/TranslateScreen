# Guía de uso

## El robot junto al reloj

Está en la flechita **^**. Haz clic en él, con cualquiera de los dos botones:

| Opción | Qué hace |
|---|---|
| **Activar** | Empieza a traducir |
| **Configuración** | Cambia el idioma y el atajo |
| **Cerrar** | Finaliza el programa |

## Traducir

1. Activa el programa. La pantalla se congela y aparece un borde celeste.
2. Arrastra sobre el texto y suelta. La traducción aparece encima.
3. Marca otra área si quieres.
4. Sal con **Esc** o clic derecho. También sirve para cancelar mientras traduce.

Funciona mejor con texto nítido y marcando solo lo que quieres leer.

## Cambiar el atajo

1. Abre **Configuración** y pulsa **Cambiar**.
2. Pulsa la combinación de teclas o el botón del mouse.
3. Pulsa **Guardar**.

Qué se puede usar:

- Cualquier tecla junto con **Ctrl**, **Alt** o **Win**. También puedes sumar **Shift**.
- **F1 a F24**, **Pausa** o **Bloq Despl** solas.
- **Botón central**, **laterales** o **rueda hacia los lados**, solos o con Ctrl, Alt, Shift o Win.

Los clics izquierdo y derecho no se pueden usar, porque los necesitas para todo lo demás. Mientras el programa esté abierto,
el botón que elijas deja de hacer su función normal. Por ejemplo, el lateral ya no irá a la página anterior.

### Usarlo sin atajo

Desmarca **Activar con teclas o botón del mouse** y pulsa **Guardar**. Desde ahí solo se activa con el robot.

## Mouse con muchos botones (Logitech G502)

Windows solo reconoce directamente algunos botones. El resto los controla el programa del mouse.

| Botón del G502 | Cómo usarlo |
|---|---|
| Central, laterales (atrás y adelante) y rueda hacia los lados | Elígelos en **Configuración > Cambiar** |
| DPI, G7, G8, G9 y los demás | Asígnales la combinación de teclas en Logitech G HUB |

Para los segundos:

1. En TranslateScreen, deja una combinación de teclas, por ejemplo **Ctrl + Alt + Num -**.
2. En G HUB, elige tu mouse y abre **Asignaciones**.
3. Asigna al botón esa misma combinación, como tecla o como macro.

**¿No detecta los botones laterales?** G HUB los tiene con otra función. Asígnales la combinación con estos mismos pasos,
o ponles las funciones de mouse **Atrás** y **Adelante** para que Windows los vea como botones normales.

Con otras marcas es igual, desde su propio programa. Si ya cambiaste un botón lateral en G HUB, TranslateScreen recibirá
lo que G HUB envíe y no el botón original.

## Idiomas

**Traducir a:** elige el idioma en **Configuración** y pulsa **Guardar**. Los más usados están al principio. También puedes
escribir las primeras letras, por ejemplo `por` para Portugués.

**Traducir de:** viene en **Detectar automáticamente**. Si siempre lees el mismo idioma, elígelo: es más rápido y no se confunde.
Si a tu PC le falta el lector de ese idioma, aparece el botón **Descargar**.

No están los idiomas que Windows no puede leer, como hindi, tailandés o hebreo. Sí puedes traducir a ellos.

### Agregar un idioma para leer

La detección automática solo reconoce los idiomas instalados. Para sumar uno, por ejemplo japonés:

1. En **Configuración**, pulsa **Agregar idioma** y elígelo.
2. Acepta el permiso de administrador. Se abre una ventana que lo descarga de Windows.
3. Cuando diga «Listo», ciérrala, cierra TranslateScreen y vuelve a abrirlo.

Agrega solo los que uses: con menos idiomas, la detección es más rápida y acierta más.

### Si detecta mal

Lo más seguro es elegir el idioma en **Traducir de**. Pasa sobre todo con palabras sueltas, así que también ayuda marcar
una frase completa. Después de leer una frase, el programa da preferencia a ese
idioma en las palabras sueltas que siguen.

Windows no tiene lector de vietnamita ni de otros idiomas con alfabeto latino, como catalán o indonesio. Si los eliges en
**Traducir de**, se leen con otro lector y pueden perder algunos acentos.

## Problemas comunes

**El atajo no responde.** Si la ventana que tienes delante se abrió como administrador, Windows no deja que otros programas
reciban el atajo. Actívalo desde el robot o abre TranslateScreen también como administrador.

**Dice que otro programa ya usa el atajo.** Elige otra combinación en Configuración.

**La captura de un juego sale negra.** Pon el juego en modo ventana o ventana sin bordes.

**No detecta el texto.** Revisa que tu Windows [pueda leer ese idioma](#agregar-un-idioma-para-leer) y marca un área más ajustada. Las letras muy decoradas o pequeñas son difíciles de leer.

**Dice que no se pudo traducir.** Revisa tu conexión. Si funciona, puede que Google esté limitando las consultas: espera unos minutos.
