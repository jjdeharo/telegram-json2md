# eXeLearning: recetas probadas

Cómo resolver tareas para las que eXeLearning no tiene una opción directa (cambiar
algo en todas las páginas con un trozo de código, o traer contenido de otro
sitio) o que el programa permite aunque no lo parezca. Cada receta se ha probado de verdad: se dice con qué versión, en qué casos
funciona y en cuáles no, y lo que no se ha podido probar se dice como tal.

Este documento es una síntesis propia. **Cada afirmación indica de dónde sale**:
el manual, el código del programa, un mensaje del grupo o la prueba hecha.

Última revisión: 22 de diciembre de 2026.

---

## Código personalizado: dónde se pone

En **Propiedades del proyecto** (menú Archivo), apartado **Código personalizado**,
hay dos cuadros: **HEAD** y **Pie de página**. Lo que se escribe en HEAD se añade
a todas las páginas del contenido exportado; ahí van los estilos (`<style>…</style>`).
El manual de la 4.0.5 lo menciona sin más detalle: en las propiedades del proyecto
se puede «añadir código personalizado».

**Ojo: en la 4.0.5, el código de HEAD solo llega a la exportación como sitio web.**
Al exportar como página única (en el menú, «Página sola»), SCORM o ePub no se incluye. Comprobado el
29-10-2026 exportando el mismo proyecto en los cuatro formatos, y en el código del
programa: solo el exportador de sitio web lo añade, también en la versión en
desarrollo de esa fecha. Lo mismo pasa con el cuadro **Pie de página**. En la
3.0.2 sí llegaba a todos los formatos. Está avisado al equipo en la incidencia
https://github.com/exelearning/exelearning/issues/2667. Para los demás formatos,
la vía es poner la regla en el estilo (ver más abajo).

Para deshacer cualquier receta, basta con borrar el trozo y volver a exportar.

---

## Ocultar el título de todas las páginas

Cada página tiene la casilla **Ocultar título de la página** en sus propiedades,
pero no hay una opción para todas a la vez. Con este código, el título deja de
verse en todas las páginas del proyecto:

```
<style>
.page-title {
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    margin: -1px !important;
    padding: 0 !important;
    overflow: hidden !important;
    clip: rect(0, 0, 0, 0) !important;
    white-space: nowrap !important;
    border: 0 !important;
}
</style>
```

**Qué hace.** Oculta el título igual que la casilla de cada página: deja de verse,
pero sigue en la página para los lectores de pantalla y los buscadores. Es lo que
pide el equipo de eXeLearning: las páginas siempre tienen título, y no debe
quitarse del todo (Ignacio, equipo de eXeLearning:
https://t.me/eXeLearning/34114). Por eso no vale un `display: none`.

**No toca** el título del proyecto, que va en la cabecera, ni los títulos de los
iDevices.

**Por qué esta regla y no otra.** Varios estilos sacan el título de la cabecera de
la página y lo colocan encima del contenido. Una regla que busque el título dentro
de la cabecera (`.page-header .page-title`) no funciona con ellos: en la prueba
dejó el título a la vista con Flux, Neo, Nova y Zen.

**Probado** el 29-10-2026 con eXeLearning 4.0.5, exportando como sitio web un
proyecto de 14 páginas con los siete estilos que trae el programa (Base,
Educablue, Flux, Neo, Nova, Universal y Zen): el título queda oculto en todas las
páginas, en Chromium y en Firefox, en ordenador y en móvil, y la página no se
descoloca.

### En SCORM, página única o ePub

Como el código de HEAD no llega a esos formatos, la misma regla (sin las líneas
`<style>` y `</style>`) tiene que ir dentro del estilo, al final de su archivo
`style.css`. El estilo viaja con el contenido en todos los formatos.

**Probado** el 29-10-2026 con la 4.0.5: con la regla al final del `style.css` del
estilo, el título queda oculto en SCORM 1.2, en página única y en ePub (el ePub,
abierto en Chromium).

Para editar el estilo sin instalar nada está el
[Editor de estilos para eXeLearning (EdEX)](https://exe-style-editor.github.io/),
de Juan José de Haro: se carga el proyecto `.elpx` o el estilo, se pega la regla
al final de `style.css` en la pestaña Archivos y se exporta el `.elpx` con el
estilo ya modificado (o el estilo en `.zip` para importarlo en eXeLearning). Este
recorrido por EdEX no se ha probado con esta regla; lo que se ha probado es que la
regla funciona dentro del estilo.

---

## Pasar una web a eXeLearning (Google Sites y otras)

eXeLearning no importa webs. eXeConvert (https://execonvert.github.io/), de
Juan José de Haro, convierte una web guardada en un proyecto de eXeLearning
(`.elpx`): una página o un sitio entero en un ZIP. **Pasa el contenido, no el
diseño.** Lo que sigue vale desde la versión 0.7.2 de eXeConvert (29-10-2026).

**Google Sites.** Google Sites no tiene botón de descarga; se saca con Google
Takeout (takeout.google.com):
1. Desmarca todo, marca Drive y, en la lista de carpetas de Drive, deja marcada
   solo la carpeta donde está el sitio. Takeout no deja elegir archivos sueltos:
   si el sitio está suelto en «Mi unidad», muévelo antes a una carpeta propia y
   devuélvelo después.
2. Crea la exportación. Google avisa por correo cuando está lista y pide la
   contraseña de la cuenta al descargar el ZIP.
3. Sube a eXeConvert el ZIP tal como llega, sin abrirlo, y guarda el `.elpx`.

Si el sitio está publicado, el ZIP trae el borrador y la versión publicada;
eXeConvert convierte el borrador, con los cambios que aún no se hayan publicado.

**Otras webs.** Funciona con un ZIP de una web estática cuyas páginas se enlazan
entre sí con rutas relativas, como la que guardan los programas para descargar
webs (HTTrack, `wget`) o la que crean los generadores de webs (MkDocs, Jekyll…).
Una página suelta se puede subir como `.html` o en un ZIP con sus imágenes.

**Qué hace eXeConvert:**
- Cada página de la web es una página del proyecto, en el orden y con la
  jerarquía del menú de la web, y con el nombre que lleva en el menú.
- Los encabezados de cada página se convierten en bloques.
- Los enlaces entre páginas siguen funcionando; los enlaces a otras webs se
  mantienen.
- Las imágenes se guardan en el proyecto, y las de más de 1920 px se reducen a
  esa medida para que el proyecto no pese de más.
- Deja fuera el menú, la cabecera, el pie y las barras laterales de la web: en
  eXeLearning el menú es el del propio programa.

**Qué no llega o hay que retocar:**
- El diseño: columnas, colores, fondos y tarjetas.
- El tamaño con que se veía cada imagen. Una imagen grande puede verse más
  grande que en la web original; se ajusta en eXeLearning, en las propiedades
  de la imagen.
- Lo que la web genera al mostrarse, como la lista automática de subpáginas de
  Google Sites, y los archivos de Drive incrustados.
- Las webs que cargan el contenido con JavaScript llegan vacías.
- Las páginas enlazadas con la dirección completa de la web
  (`https://…`) no se siguen: solo entra la principal.
- Los desplegables del menú que no son una página (un rótulo que agrupa
  otras) no se conservan: sus páginas quedan a su mismo nivel.

Probado el 29-10-2026 con dos Google Sites, uno de ellos de 27 páginas, y con la
web de MkDocs descargada con `wget`. eXeLearning 4.0.6 abrió los proyectos y
los exportó con sus imágenes y sus enlaces.

---

## Saltos de línea en la retroalimentación del Formulario

En el iDevice **Formulario**, los campos de retroalimentación de cada pregunta
(el que se muestra al acertar y el que se muestra al fallar) son de una sola
línea: la tecla Intro no hace un salto. Para partir el texto, se escribe
`<br>` donde tiene que ir el salto:

```
¡Correcto!<br>El agua hierve a 100 °C a nivel del mar.
```

**Probado** el 5-11-2026 con eXeLearning 4.0.6 en una pregunta de verdadero o
falso: el texto sale en varias líneas en el editor y en la vista previa, y el
`<br>` se conserva al volver a editar la pregunta. Según el código del
programa, los otros tipos de pregunta del Formulario (rellenar, desplegable y
selección) usan los mismos campos; con ellos no se ha probado. Otra vía que
encontró un usuario del grupo, `\( \\ \)`, también parte la línea, pero lo
hace con el motor de fórmulas; `<br>` es más directo.

---

## Crear un proyecto a partir de un PDF o de un documento de LibreOffice

eXeLearning no importa PDF ni documentos de oficina: solo abre e importa
proyectos (`.elpx`, `.elp`), paquetes `.zip` editables y `.epub` (código de la
4.0.6). Para traer su contenido está eXeConvert (https://execonvert.github.io/),
de Juan José de Haro, que lo convierte en un proyecto de eXeLearning (`.elpx`)
en el navegador, sin subir el archivo a ningún sitio. **Pasa el contenido, no
el diseño.**

**PDF** (desde la versión 0.8.0 de eXeConvert en la web, y desde la 0.9.0 también
en la versión de terminal y sus instaladores):
1. Abre el PDF en eXeConvert, elige cómo se reparten las páginas (qué títulos
   abren página nueva) y pulsa **Previsualizar**.
2. En la ventana que se abre se eligen las páginas del PDF, se quitan los
   encabezados y pies repetidos, se conservan las imágenes y, si hay páginas
   escaneadas, se puede aplicar OCR para tener su texto. Pulsa **Convertir**,
   revisa la vista previa y pulsa **Crear el proyecto**.
3. Revisa la vista previa del proyecto y guarda el `.elpx`.

En la versión de terminal, las opciones van en la orden:
`execonvert informe.pdf informe.elpx --pages 1-10 --ocr` (con `--keep-headers`
se conservan los encabezados repetidos y con `--no-images` se dejan fuera las
imágenes). La primera vez que se usa el OCR en un idioma descarga sus datos.

Llegan el texto, los títulos, las listas, las tablas con líneas, las imágenes y
las notas al pie (al final de la sección que las cita). No llegan el diseño ni
las columnas, y una tabla sin líneas verticales sale como párrafos. La primera
vez descarga el conversor (unos 34 MB), y en Firefox tarda algo más que en
Chrome.

**Documento de texto de LibreOffice (`.odt`)**: en LibreOffice, **Archivo >
Guardar como** en formato Word (`.docx`), que conserva mejor el formato que un
PDF, y abre ese `.docx` en eXeConvert.

**Presentación (`.odp` o `.pptx`)**: eXeConvert no las abre. Exporta la
presentación a PDF desde LibreOffice o PowerPoint y sigue los pasos del PDF;
llega el texto de cada diapositiva, no su composición.

**Probado** el 5-11-2026 con eXeConvert 0.8.0 (web), en Chromium y en Firefox, con
tres PDF: uno con notas al pie y una tabla, uno con imagen, tablas y
encabezados repetidos, y uno escaneado con OCR. La vista previa de eXeConvert,
que usa el motor de eXeLearning 4.0.6, mostró el proyecto con sus páginas,
imágenes y notas. La versión de terminal 0.9.0 se probó con los mismos PDF en
Linux y en Windows (instalador `.exe`), OCR incluido, y da el mismo proyecto.
Lo de los `.odt` y las presentaciones no se ha probado.

---

## Recuperar un iDevice, un bloque o una página que se ha borrado

Mientras el proyecto siga abierto, se recupera con **Deshacer**: la flecha hacia
la izquierda de la barra superior, junto al menú Ayuda, o **Ctrl+Z** (**⌘+Z** en
Mac). La flecha de al lado, o **Ctrl+Mayús+Z**, lo rehace. El iDevice vuelve con
su contenido y en su sitio.

**No hay que fiarse del aviso.** Al borrar un iDevice, eXeLearning pregunta
«¿Eliminar el iDevice? Esta acción no se puede deshacer», pero sí se puede. Al
borrar una página, en cambio, el aviso ya dice que se puede deshacer. Está avisado
al equipo en la incidencia https://github.com/exelearning/exelearning/issues/2685.

**Cuándo no funciona:**
- Si hay un iDevice abierto para editar, primero hay que cerrarlo (guardándolo o
  descartando los cambios): mientras está abierto, Ctrl+Z deshace dentro de ese
  iDevice, no en el proyecto.
- Deshacer va paso a paso hacia atrás: si después de borrar se hicieron otros
  cambios, se deshacen antes esos.
- El historial se pierde al cerrar el proyecto o abrir otro. Entonces solo queda
  una copia guardada antes de borrarlo: si desde que se borró no se ha guardado,
  se puede cerrar sin guardar y volver a abrir el archivo, a costa de perder todo
  lo hecho desde la última vez que se guardó.

**Probado** el 1-11-2026 en la versión en desarrollo de eXeLearning en línea
(online.exelearning.dev): un iDevice de texto borrado volvió con la flecha y con
Ctrl+Z. Con bloques y páginas no se ha probado: según el código, el mismo
historial guarda todos los cambios de la estructura del proyecto. En el código
del programa, Deshacer existe desde la 4.0.0, y la parte que lo hace es igual en
la 4.0.6 que en la versión probada; en la 4.0.6 instalada no se ha probado.

---

## Números de una lista en negrita

El editor no tiene una opción para dar formato solo a los números (o a las
viñetas) de una lista: si se selecciona la lista y se pone en negrita, se pone en
negrita el texto, no los números. Está pedido al equipo en la incidencia
https://github.com/exelearning/exelearning/issues/1514 (abierta). Mientras, se
hace en el código de la lista: se pone la negrita a toda la lista y se le quita
al texto de cada elemento.

1. En el iDevice, pulsa el botón **Editar el código fuente (editor avanzado)**
   de la barra del editor.
2. Cambia `<ol>` por `<ol style="font-weight: bold;">` y envuelve el texto de
   cada elemento en `<span style="font-weight: normal;">…</span>`:

```html
<ol style="font-weight: bold;">
<li><span style="font-weight: normal;">Primer paso</span></li>
<li><span style="font-weight: normal;">Segundo paso</span></li>
</ol>
```

Solo afecta a esa lista, y como el estilo va dentro del propio contenido, no
depende del cuadro de Código personalizado.

**Probado** el 14-11-2026 con los archivos de eXeLearning 4.0.6 abiertos como
web, en Chromium y en Firefox, en un iDevice de texto: después de guardarlo, los
números salen en negrita y el texto normal, en el editor y en la vista previa
(esta, comprobada en Chromium). No se ha probado: el mismo truco con `color` para
cambiar el color de los números, con viñetas (`<ul>`), en las exportaciones, ni
qué pasa al añadir elementos nuevos después desde el editor visual (conviene
revisar el código).

---

## GeoGebra: applets propios y por qué no se ven al editar

Hay dos maneras de poner un applet de GeoGebra:

- **El iDevice GeoGebra** (categoría Ciencias) solo acepta la dirección de un
  material publicado en geogebra.org (`https://www.geogebra.org/m/VgHhQXCC`) o
  su identificador (`VgHhQXCC`). No admite un archivo `.ggb` ni el parámetro
  `ggbBase64` (código de la 4.0.6).
- **El código de GeoGebra en un iDevice de texto**, con el botón **Editar el
  código fuente (editor avanzado)**. Sirve para un applet que no está publicado,
  pasándolo en `ggbBase64`:

```html
<div id="ggbApplet1"></div>
<script src="https://www.geogebra.org/apps/deployggb.js"></script>
<script>
var params = {"appName": "classic", "width": 600, "height": 400, "ggbBase64": "UEsDBBQ…"};
var applet = new GGBApplet(params, true);
window.addEventListener("load", function () { applet.inject("ggbApplet1"); });
</script>
```

  `ggbBase64` es el archivo `.ggb` entero pasado a base64; en Linux,
  `base64 -w0 archivo.ggb` lo escribe en una línea. Con
  `"material_id": "VgHhQXCC"` en lugar de `ggbBase64` se carga uno publicado. Si
  hay varios applets en la misma página, cada uno necesita su propio `id`.

**Que no se vea mientras se edita es normal.** eXeLearning desactiva los scripts
dentro del editor (los guarda como `type="text/plain"` con
`data-exe-inert-script`) para que no se ejecuten mientras se trabaja: en el
editor queda el hueco vacío, y el applet aparece en la vista previa y en lo que
se exporta.

Las dos maneras cargan GeoGebra de geogebra.org cada vez que se abre la página,
así que necesitan conexión a internet (según el código; sin conexión no se ha
probado).

**Probado** el 14-11-2026 con los archivos de eXeLearning 4.0.6 abiertos como
web, en Chromium: con `material_id` y con `ggbBase64` (un `.ggb` con dos
puntos), el editor deja el hueco vacío y la vista previa muestra el applet. En
Firefox y en la versión de escritorio no se ha probado.

---

## Liberar espacio en disco en la versión de escritorio

La versión de escritorio guarda sus datos en una carpeta del usuario:

- **Linux**: `~/.config/exelearning` (comprobado).
- **Windows**: `%APPDATA%\exelearning`, y **macOS**:
  `~/Library/Application Support/exelearning`, según la forma en que guardan sus
  datos los programas hechos como este (con Electron); no se ha comprobado en
  esos sistemas.

Lo que más ocupa suele ser:

- **Los restos de la versión 3**: las carpetas `data` y `cache` y el archivo
  `exelearning.db`. La 4 no los usa ni los borra. En un equipo real eran
  340 MB de 537. **Antes de borrarlos**: `data/perm/odes` guarda copias
  automáticas (`.elpx`) de proyectos hechos con la 3; si falta alguno, se copia
  de ahí.
- **Las cachés del navegador interno**: las carpetas `Cache`, `Code Cache` y
  `GPUCache`. Se vuelven a crear solas.

Los proyectos abiertos no se acumulan: eXeLearning borra sus datos de trabajo al
cerrarlos (código de la 4.0.6). Para limpiar: **cierra eXeLearning**, borra esas
carpetas y vuelve a abrirlo.

El programa en sí, instalado con el paquete `.deb` en Ubuntu o Debian, está en
`/opt/eXeLearning`. Los iDevices y estilos que trae van empaquetados dentro de
`/opt/eXeLearning/resources/app.asar`, así que no se pueden modificar ahí, y
cada actualización lo sustituye entero.

**Probado** el 14-11-2026 con eXeLearning 4.0.6 de escritorio en Linux, sobre
una copia de la carpeta de datos de un equipo real: sin los restos de la 3 y
sin las cachés, pasó de 537 MB a 92 MB, el programa arrancó normal, abrió un
proyecto nuevo y no volvió a crear los restos. En Windows y macOS no se ha
probado.

---

## Elegir un icono para un bloque

Al pulsar el icono que va delante del título de un bloque se abre la ventana
**Seleccionar icono**. Arriba tiene un buscador y el botón **Imagen**, para usar
una imagen propia; debajo, en una sola lista que se desplaza, dos apartados:

- **Iconos del estilo**: los del estilo elegido (Neo, por ejemplo, trae 50). Sus
  nombres, estilo por estilo, están en el documento
  `exelearning-iconos-de-los-estilos`.
- **Iconos generales**: una colección común a todos los estilos, de 3.798 iconos.

**El buscador solo entiende los nombres en inglés**: «science» encuentra
iconos y «ciencia» no encuentra ninguno; «experiment» encuentra el del estilo y
uno general. Al pasar el ratón por un icono se ve su nombre.

**Probado** el 14-11-2026 con los archivos de eXeLearning 4.0.6 abiertos como
web, en Chromium, con el estilo Neo.

---

## Fórmulas: qué LaTeX admite, la división con caja y los paquetes

eXeLearning muestra las fórmulas con MathJax, que entiende la notación de LaTeX
(fracciones, raíces, matrices, tablas) pero **no carga paquetes**: las órdenes de
un paquete como `polynom` (`\polylongdiv`) salen en rojo, como orden desconocida.
Para algo así hay dos salidas: escribirlo con la notación normal o hacer el
dibujo fuera, recortarlo y ponerlo como imagen.

**La división con caja**, como se hace en el aula (dividendo a la izquierda, el
divisor en la caja, el cociente debajo y las restas en columna), se escribe con una
tabla. Se pega en el icono de fórmulas (LaTeX) del editor de textos:

```
\begin{array}{r|l}
2026 & \underline{4} \\
\underline{-20}\phantom{26} & 506 \\
\phantom{-}02\phantom{6} & \\
\phantom{-0}26 & \\
\underline{\phantom{-}-24} & \\
\phantom{-0}2 &
\end{array}
```

Los `\phantom{…}` son espacios invisibles para alinear las cifras: si algo queda
torcido, se ajustan a ojo. Para la caja anglosajona (el divisor a la izquierda y
la caja sobre el dividendo) está `\enclose{longdiv}{2026}`, que funciona sin
cargar nada más.

**Probado** el 29-11-2026 con eXeLearning 4.0.6 (los archivos del programa
abiertos como web): la tabla y `\enclose{longdiv}` se ven bien, y `\polylongdiv`
sale en rojo, en la vista previa y exportando como sitio web y como SCORM 1.2,
abiertos en Chromium y en Firefox.

### Dibujos de TikZ

MathJax no dibuja TikZ, pero se puede usar **TikZJax**, que lo convierte en una
imagen en el navegador. En un iDevice de texto, con el botón **Editar el código
fuente (editor avanzado)**, se pega:

```html
<script src="https://tikzjax.com/v1/tikzjax.js"></script>
<script type="text/tikz">
\begin{tikzpicture}
\draw (0,0) circle (1cm);
\draw (-1.5,0) -- (1.5,0);
\node at (0,1.4) {$r = 1$};
\end{tikzpicture}
</script>
```

La primera línea carga TikZJax y la segunda etiqueta lleva el dibujo. Con la
primera dentro del iDevice, el dibujo sale también en SCORM, al que no llega lo
que se pone en el código de HEAD del proyecto. Si hay varios dibujos en la página,
basta con cargar TikZJax una vez.

**Probado** el 29-11-2026 con la 4.0.6: el dibujo, con su texto, se ve en la vista
previa y exportando como sitio web y como SCORM 1.2, en Chromium y en Firefox.
**Límites**: necesita Internet al ver el recurso (se carga de tikzjax.com), tarda
unos segundos en dibujarse y no trae todas las bibliotecas de TikZ (en el grupo ya
se avisó de que es limitado: https://t.me/eXeLearning/12075). No se ha probado sin
conexión ni con bibliotecas como `chemfig`.

---

## Ocultar el título del proyecto

El título del proyecto (el de la cabecera, encima del título de cada página) no
tiene una casilla para ocultarlo. Se hace con la misma regla que la receta
«Ocultar el título de todas las páginas», aplicada a ese título:

```
<style>
.package-title {
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    margin: -1px !important;
    padding: 0 !important;
    overflow: hidden !important;
    clip: rect(0, 0, 0, 0) !important;
    white-space: nowrap !important;
    border: 0 !important;
}
</style>
```

**Dónde se pone depende de cómo se exporte:**

- **Sitio web**: en **Propiedades del proyecto → Código personalizado → HEAD**.
- **SCORM** (y, según la receta del título de las páginas, también página única y
  ePub): ni el HEAD ni el **Pie de página** del código personalizado llegan a esos
  formatos (está avisado al equipo en la incidencia
  https://github.com/exelearning/exelearning/issues/2667, abierta). La regla, sin las líneas `<style>` y `</style>`, va al final del archivo
  `style.css` del estilo, que viaja con el contenido. Para editarlo sin instalar
  nada está el Editor de estilos para eXeLearning (EdEX),
  https://exe-style-editor.github.io/.

Como la de las páginas, la regla oculta el título a la vista pero lo deja para los
lectores de pantalla. **No toca** el título de cada página.

**Probado** el 29-11-2026 con la 4.0.6: con la regla en el HEAD, el título del
proyecto queda oculto en la vista previa con los once estilos del programa (Base,
Cedec, Educablue, eTwinning, Flux, Intef, Kids, Neo, Nova, Universal y Zen) y el de
la página sigue a la vista; sin la regla se ve en todos. Exportando como sitio web
la regla llega; como SCORM 1.2, no llega desde el HEAD ni desde el pie, y sí
funciona puesta al final del `style.css` del estilo (comprobado en Chromium y en
Firefox). No se ha probado en página única ni en ePub con la 4.0.6, ni el
recorrido por EdEX.

---

## Cambiar el color de fondo de unas pestañas (efecto Pestañas)

Ni el efecto Pestañas ni el editor tienen una opción para el color del fondo: lo
pone el estilo. El editor tampoco conserva una etiqueta `<style>` dentro del
iDevice. Se hace con un poco de código en el mismo iDevice de texto que lleva las
pestañas: con el botón **Editar el código fuente (editor avanzado)**, se pega al
final, después de las pestañas:

```html
<script>
(function pintar(n) {
  var p = $(".exe-tabs").eq(0).find(".fx-tab-content");
  if (p.length) p.css("background-color", "#fff3cd");
  else if (n < 50) setTimeout(function () { pintar(n + 1); }, 100);
})(0);
</script>
```

- `#fff3cd` es el color (un amarillo claro): se cambia por el que se quiera.
- `.eq(0)` es el primer bloque de pestañas de la página; para el segundo, `.eq(1)`.
- Espera a que el programa monte las pestañas y entonces pinta el fondo de todos
  sus paneles.

Al ir dentro del iDevice, funciona en todas las exportaciones, también en SCORM.

**Probado** el 29-11-2026 con la 4.0.6: el fondo cambia en la vista previa con los
once estilos del programa, y exportando como sitio web y como SCORM 1.2, en
Chromium y en Firefox. No se ha probado cambiar el color de las propias pestañas
(los botones de arriba), ni en página única ni en ePub.

---

## Dejar abierto un apartado de un acordeón al cargar la página

El efecto Acordeón muestra siempre todos los apartados cerrados, y la 4.0.6 no tiene
una opción para que uno salga abierto. Se hace con un poco de código en el mismo
iDevice de texto que lleva el acordeón: con el botón **Editar el código fuente
(editor avanzado)**, se pega al final, después del acordeón:

```html
<script>
(function abrir(n) {
  var t = $(".exe-accordion").eq(0).find(".fx-accordion-title-1");
  if (t.length) { if (!t.hasClass("active")) t.trigger("click"); }
  else if (n < 50) setTimeout(function () { abrir(n + 1); }, 100);
})(0);
</script>
```

- `fx-accordion-title-1` es el apartado que se abre, contando desde 0: el primero es
  `fx-accordion-title-0`, el segundo `fx-accordion-title-1`, y así.
- `.eq(0)` es el primer acordeón de la página; para el segundo, `.eq(1)`.
- No vale marcar el título del apartado con una clase propia: el editor la quita al
  guardar. El número sí se conserva.

Al ir dentro del iDevice, funciona en todas las exportaciones, también en SCORM. El
apartado se abre igual que si se pulsara: se puede cerrar y abrir los demás.

**Probado** el 29-11-2026 con la 4.0.6: el segundo apartado sale abierto y los demás
cerrados en la vista previa con los once estilos del programa, y exportando como
sitio web y como SCORM 1.2, en Chromium y en Firefox. No se ha probado en página
única ni en ePub.

---

## Contar las palabras mientras se escribe

La 4.0.6 no tiene ningún recuento de palabras ni de caracteres en el editor. El
editor que usa eXeLearning (TinyMCE) tiene un complemento oficial que lo muestra en
la barra inferior del editor y lo actualiza al escribir, pero eXeLearning no lo
incluye. Está pedido al equipo en la incidencia
https://github.com/exelearning/exelearning/issues/2828 (abierta).

Mientras tanto, para saber cuántas palabras lleva un texto, se selecciona en el
editor, se copia y se pega en un procesador de textos (LibreOffice, Word, Google
Docs), que da el recuento. No es un recuento sobre la marcha.

**Comprobado** el 29-11-2026: el complemento `wordcount` no está entre los del editor
de la 4.0.6 ni en la versión en desarrollo (`main`, 23-11-2026).

---

## El menú se ve pero no responde en el ordenador (estilo propio)

**Síntoma:** en un contenido exportado como sitio web, o en la vista previa, los
enlaces del menú de páginas se ven pero no hacen nada al pulsarlos en el ordenador,
y en el móvil sí funcionan. Pasa con estilos propios, no con los once oficiales tal
como vienen.

**Causa:** en pantalla ancha, los estilos oficiales dejan el menú (`#siteNav`) fijo
a un lado. Los estilos Base, Neo, Nova y Zen lo meten para eso en una capa
`#sidebar-nav`, que crea el `style.js` del estilo, así que no está en el HTML
exportado, pero sí existe en la página. Si el estilo propio coloca encima otra
parte de la página (lo más corriente: el contenido, `main.page`, con
`position: relative`), esa parte se queda los clics aunque el menú se vea. En el
móvil el menú va encima del contenido, no al lado, y por eso allí funciona.

**Cómo comprobarlo:** botón derecho sobre un enlace del menú → **Inspeccionar**. Si
el inspector no marca el enlace sino otra cosa (por ejemplo `<main class="page">`),
hay algo encima.

**Arreglo:** subir el menú por encima de lo demás. Al final del `style.css` del
estilo:

```css
#sidebar-nav, #siteNav { z-index: 20; }
```

No hay que añadir `position: relative` a `#siteNav` ni volver a declarar
`#sidebar-nav.fixed { position: fixed; }`, como propone a veces otra IA. Lo primero
quita el menú fijo en el ordenador a Cedec, EducaBlue, eTwinning, Flux, Intef, Kids
y Universal, que lo fijan con el propio `#siteNav` (en EducaBlue desaparece el
contenido de la página). Lo segundo anula la regla que en el móvil devuelve el menú a
su sitio, y en Base queda encima del texto.

## Cambiar los colores del menú lateral

Al final del `style.css` del estilo, con los colores que se quieran:

```css
#siteNav { background: #ffe9a8 !important; }
#siteNav a { color: #7a1f00 !important; background: transparent !important; }
#siteNav a.active { color: #fff !important; background: #7a1f00 !important; }
```

- La primera línea es el fondo del menú; la segunda, el texto de los enlaces; la
  tercera, la página en la que se está.
- El `!important` hace falta: varios estilos (Flux, Neo, Zen) dan a las subpáginas
  y a las páginas con hijas un color propio, con reglas más concretas.
- `background: transparent` quita el fondo que algunos estilos ponen a cada enlace
  (en Flux, un azul oscuro en las páginas con hijas), que con otros colores deja el
  texto ilegible.
- En Flux, el rótulo «Menú» y las flechas de las subpáginas son blancos: con un
  fondo claro dejan de verse, así que ahí conviene un fondo oscuro.

**Dónde se pone, en las dos recetas:** en un estilo propio, al final de su
`style.css`, que viaja con el contenido en todas las exportaciones. Para editarlo sin
instalar nada está el Editor de estilos para eXeLearning (EdEX),
https://exe-style-editor.github.io/, en su pestaña de archivos. Con un estilo
oficial sin tocar, se puede probar en **Propiedades del proyecto → Código
personalizado → HEAD**, entre `<style>` y `</style>`, que solo llega a la
exportación como sitio web (ver «Ocultar el título del proyecto»).

**Probado** el 02-12-2026 con la 4.0.6, exportando como sitio web un proyecto de
varias páginas con cada uno de los once estilos del programa, en Chromium y en
Firefox, a tamaño de ordenador (1280 px) y de móvil (390 px):

- Con `main.page { position: relative; }` añadido al estilo, el menú deja de
  responder en el ordenador con nueve de los once (todos menos EducaBlue y Flux), y
  en el móvil sigue funcionando: el síntoma de la pregunta. Con la regla del
  `z-index`, los enlaces vuelven a llevar a su página en los once, el botón de
  abrir y cerrar el menú sigue respondiendo, y la página queda igual que con el
  estilo original en el ordenador y que sin la regla en el móvil.
- Con la otra propuesta (`position: relative` en `#siteNav` y `#sidebar-nav` y
  `position: fixed` en `#sidebar-nav.fixed`), el menú responde, pero cambia la
  página en los estilos y tamaños que se dicen arriba.
- Con las tres reglas de color, el fondo y los seis enlaces del menú cambian en los
  once estilos, en ordenador y en móvil.

No se ha probado en la vista previa del programa (solo en el sitio web exportado),
con el modo oscuro de los estilos que lo tienen, desde el HEAD, ni en SCORM, página
única o ePub.

---

## Contenido DUA: que el contenido principal no desaparezca al abrir la lectura facilitada

En el iDevice **Contenido DUA**, al pulsar el icono de la lectura facilitada (o el del
audio o el del apoyo visual) el contenido principal se esconde y en su lugar sale la
alternativa. **No es un fallo: está hecho así** (el código del iDevice oculta todos los
contenidos del bloque antes de mostrar la alternativa), y el principal vuelve con el
aspa de cerrar o pulsando otra vez el mismo icono. En la 4.0.6 el editor no tiene
ninguna opción para cambiarlo. Hay dos maneras de que se mantenga.

**1. Con una regla de estilo.** Vale para todos los iDevices DUA del proyecto y para las
tres alternativas: el contenido principal se queda a la vista y la alternativa se abre
debajo. No afecta a otros iDevices ni cambia lo que se imprime. Dónde se pone depende de
cómo se exporte:

- **Sitio web**: en **Propiedades del proyecto → Código personalizado → HEAD**. Si el
  cuadro ya tiene algo, se añade debajo, sin borrarlo:

  ```html
  <style>
  .exe-udlContent .exe-udlContent-content-main { display: block !important; }
  </style>
  ```

- **SCORM o página única** (en el menú, «Página sola»): el código del HEAD no llega a
  esos formatos (ver «Código personalizado: dónde se pone»). La regla, sin las líneas
  `<style>` y `</style>`, va al final del archivo `style.css` del estilo, que viaja con el
  contenido y sirve también para el sitio web. Se puede hacer con el Editor de estilos
  para eXeLearning (EdEX), https://exe-style-editor.github.io/, sin instalar nada:
  1. Se carga el proyecto con **Seleccionar ELPX**.
  2. En la pestaña **Archivos** se abre `style.css` y se pega la regla al final.
  3. En la primera pestaña se despliega **Información y exportación** y se pulsa
     **Guardar ELPX con el estilo modificado**.
  4. **Hay que cambiar el nombre del estilo y su título visible** cuando lo pida. Si se
     deja el nombre de un estilo que eXeLearning ya tiene, el programa usa el suyo, sin
     avisar, y la regla no hace nada.
  5. Se abre ese `.elpx` en eXeLearning y se acepta instalar el estilo cuando lo pregunte.
     En un eXeLearning en línea puede estar desactivada la instalación de estilos; ahí
     esta vía no sirve.

**2. Sin código, con dos bloques en el mismo iDevice.** En el primer bloque se escribe el
contenido principal, sin lectura facilitada y con **Texto del botón** vacío. Se añade un
**Nuevo bloque**, se le pone «Lectura facilitada» en **Texto del botón** y el texto fácil
se escribe como contenido principal de ese segundo bloque. Al pulsar el botón, el texto
fácil se despliega debajo y el primero sigue a la vista. A cambio:

- sale un botón en vez del icono, y el texto fácil no lleva las letras y las líneas más
  separadas que eXeLearning da a la lectura facilitada;
- con el estilo Flux, el texto del botón se lee mal (gris oscuro sobre un fondo de color);
- al imprimir, el botón no sale y el texto fácil aparece sin título: si se va a imprimir,
  conviene escribirle uno dentro.

**Probado** el 22-12-2026 con la 4.0.6, en Chromium y en Firefox, a tamaño de ordenador
y de móvil, sobre el contenido exportado, por dos agentes de IA por separado:

- Sin la regla, el contenido principal desaparece al abrir una alternativa con los once
  estilos del programa. Con la regla al final del `style.css`, se mantiene en los once con
  las tres alternativas, y al cerrar queda solo el principal.
- La regla en el `style.css` llega a sitio web, página única, SCORM 1.2, IMS y ePub (este,
  abierto en un navegador, no en un lector de ePub). Puesta en el HEAD, solo al sitio web.
- Los dos bloques funcionan en los once estilos.
- Al imprimir desde el navegador (Chromium, con Base y Flux), sale lo mismo con la regla que
  sin ella.
- En EdEX se ha recorrido el camino hasta guardar el proyecto y exportarlo después a SCORM
  con la regla dentro.

No se ha probado en el programa abierto (ni el recorrido por el editor, ni la vista previa,
ni instalar el estilo al abrir el proyecto): eso está mirado en el código.

---

## Ensanchar el panel de estructura del editor

En la 4.0.6 **no se puede ensanchar** el panel de la izquierda del editor, donde está la
estructura (el árbol de páginas): ni arrastrando el borde ni con un ajuste. Su ancho lo
fija el programa: en el ordenador, entre 323 y 400 píxeles, por grande que sea la
pantalla.

- **Para leer un título que sale cortado** (acaba en puntos suspensivos), se deja el ratón
  quieto encima del título, en el árbol, y aparece entero.
- **Para que quepa en el árbol**, se le pone a la página un título corto y, en
  **Propiedades de la página**, se marca **Título diferente en la página** y se escribe el
  largo en **Título en la página**. El corto saldrá también en el menú del contenido
  exportado.
- El botón **Ocultar/Mostrar paneles** esconde la columna entera: da más sitio a la zona
  de trabajo, no a la estructura. Si la ventana mide menos de 1200 píxeles de ancho, los
  paneles se esconden solos, y vuelven con ese mismo botón.
- **Ya está pedido al equipo**: incidencia
  https://github.com/exelearning/exelearning/issues/2613, abierta el 22-10-2026, que
  propone poder ensanchar el árbol para ver los títulos completos. El 22-12-2026 seguía
  abierta y sin respuesta, y el cambio no estaba en la versión en desarrollo.

No hay que confundirlo con el menú del contenido ya exportado, que depende del estilo.

**Comprobado** el 22-12-2026 en el código de la 4.0.6 y en el de desarrollo, y midiendo el
ancho con la hoja de estilos del programa sobre una maqueta del panel. El título diferente
en la página se ha probado exportando a sitio web, página única y SCORM 1.2. No se ha
probado en el programa abierto.
