#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Prepara la documentación de eXeLearning para Karla y, si el grupo tiene cuaderno de
NotebookLM, la sincroniza con él. El cuaderno «Karla» se retiró el 15-12-2026 (ADR 0005):
desde entonces solo se escribe `material/exelearning/`, que es lo que lee Karla bot.

El cuaderno «Karla» responde a usuarios de eXeLearning, pero con criterio de
programador: además del manual, lleva la documentación técnica del proyecto para
poder explicar POR QUÉ el programa se comporta como lo hace. Eso solo sirve si
está al día, y a mano se quedó cuatro meses atrás.

    python3 scripts/exelearning.py            # sincroniza con el repo
    python3 scripts/exelearning.py --manual   # además, rehace el manual desde la web
    python3 scripts/exelearning.py --sin-subir

El repositorio de eXeLearning se actualiza con `git pull` antes de nada.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))

import notebook  # noqa: E402

CONFIG = BASE / "config.json"
ESTADO = BASE / "estado.json"
MATERIAL = BASE / "material" / "exelearning"
# Documentos escritos a mano que van al cuaderno. Van versionados, no en
# `material/`, porque no se generan de nada: si se pierden, se pierden. Cubren lo
# que se pregunta y no está documentado en ningún repositorio, como qué hace cada
# plataforma con un contenido de eXeLearning.
FUENTES = BASE / "fuentes"
AVISAR = BASE / "scripts" / "avisar.sh"

# Qué documentación entra en el cuaderno. El criterio es una sola pregunta:
# ¿ayuda a explicar el programa o su formato de archivo? Lo que solo explica
# cómo se colabora en el repositorio (pull requests, ramas, pruebas, entorno de
# desarrollo) se queda fuera: no puede responder a nadie y compite con lo útil
# a la hora de recuperar fragmentos.
# Decisiones automáticas del 03/09/2026:
# Decisiones automáticas del 20/10/2026:
# Decisiones automáticas del 05/12/2026:
# Decisiones automáticas del 19/12/2026:
INCLUIR = [
    "doc/manual/index.md",  # Versión en inglés de la página del manual de usuario: describe qué cubre, cómo descargar cada versión y los archivos .elpx y html.zip que verá el usuario.
    "doc/manual/index.es.md",  # Presenta el manual de usuario de eXeLearning, cómo obtener el de cada versión y su formato .elpx, información útil para quien usa el programa.
    "doc/plugins/wordpress.md",  # Versión en inglés de la guía de instalación y uso del plugin de WordPress.
    "doc/plugins/wordpress.es.md",  # Describe los requisitos, la instalación y el uso del plugin de WordPress, incluidas la edición y la publicación de recursos.
    "doc/plugins/onedrive.md",  # Versión en inglés de la guía del plugin de OneDrive: consentimiento, uso y autoalojamiento.
    "doc/plugins/onedrive.es.md",  # Explica el consentimiento de Microsoft 365, el uso y el autoalojamiento del plugin de OneDrive, que influyen en lo que ve el usuario.
    "doc/plugins/omeka-s.md",  # Versión en inglés de la guía del módulo de Omeka S.
    "doc/plugins/omeka-s.es.md",  # Describe los requisitos, la instalación, la configuración y el uso del módulo de Omeka S.
    "doc/plugins/nextcloud.md",  # Versión en inglés de la guía de instalación y uso del plugin de Nextcloud.
    "doc/plugins/nextcloud.es.md",  # Explica los requisitos, la instalación y el reconocimiento de archivos .elpx en Nextcloud, útil para diagnosticar problemas.
    "doc/plugins/moodle.md",  # Versión en inglés de la guía de los plugins de Moodle: requisitos, instalación y calificaciones.
    "doc/plugins/moodle.es.md",  # Describe los tres plugins de Moodle, sus requisitos, su instalación y cómo califican, es decir, comportamientos que ve el usuario.
    "doc/plugins/manual.es.md",  # Presenta el manual de instalación y uso de los plugins de integración, dirigido a administración y profesorado.
    "doc/plugins/index.md",  # Versión en inglés del resumen de plugins por plataforma.
    "doc/plugins/index.es.md",  # Resume qué plugin de integración corresponde a cada plataforma y cómo califica cada uno, información útil para el usuario.
    "doc/plugins/google-drive.md",  # Versión en inglés de la guía del plugin de Google Drive: instalación, permisos y uso.
    "doc/plugins/google-drive.es.md",  # Explica la instalación, los permisos y el uso del plugin de Google Drive, que el profesorado y la administración pueden necesitar para diagnosticar problemas.
    "README.md",
    "KNOWN_ISSUES.md",
    "UPGRADE.md",
    "doc/index.md",
    "doc/overview.md",
    "doc/install.md",
    "doc/deployment.md",
    "doc/deploy/README.md",
    "doc/high-availability.md",
    "doc/profile-avatars.md",
    "doc/architecture.md",
    "doc/conventions.md",
    "doc/contentv3-format.md",
    "doc/elpx-format.md",
    "doc/elpx-format/**/*.md",
    "doc/development/authentication.md",
    "doc/development/customization.md",
    "doc/development/embedding.md",
    "doc/development/installers.md",
    "doc/development/internationalization.md",
    "doc/development/real-time.md",
    "doc/development/rest-api.md",
    "doc/development/scorm12-runtime-contract.md",
    "doc/development/styles.md",
    "public/CHANGELOG.md",           # qué trae cada versión: se pregunta en cada salida
    "public/files/perm/idevices/base/lomloe/README.md",   # el iDevice de currículo
]

# Documentación que se deja fuera a propósito. Está aquí escrita, y no solo
# ausente de INCLUIR, para que la revisión periódica pueda distinguir entre «esto
# se descartó en su día» y «esto es nuevo y hay que decidir qué hacer con ello».
EXCLUIR = [
    "CONTRIBUTING.md",  # Explica solo cómo colaborar en el repositorio (política de pull requests, issues y aprobaciones), sin describir ningún comportamiento del programa que un usuario pueda ver.
    "doc/development/user-manual.md",  # Explica cómo los mantenedores editan, compilan y publican el manual dentro del repositorio; es un flujo de colaboración, no describe el comportamiento del programa.
    "doc/development/c10k-benchmark.md",  # Versión en inglés del mismo informe interno de benchmark, orientado a quien desarrolla y prueba el servidor, no a diagnosticar problemas de uso.
    "doc/development/c10k-benchmark.es.md",  # Informe interno de investigación de rendimiento con metodología de laboratorio y herramientas de carga, no describe comportamientos que sufra un usuario.
    "AGENTS.md",                     # instrucciones para una IA que toca el código
    "CLAUDE.md",                     # ídem
    "SECURITY.md",                   # política de seguridad del proyecto
    "THIRD-PARTY-NOTICES.md",        # listado de licencias
    "doc/architecture/migration-map.md",   # tabla de identificadores retirados
    "doc/architecture/adr/**/*.md",   # entran, pero consolidados en un solo documento
    "doc/architecture/changes/**/*.md",    # papeles de trabajo: propuestas, investigación
    "doc/architecture/sdd/**/*.md",        # ídem
    "doc/development/contributing.md",     # cómo abrir un pull request
    "doc/development/environment.md",      # montar el entorno de desarrollo
    "doc/development/profiling.md",        # instrumentación para depurar
    "doc/development/testing.md",          # cómo ejecutar las pruebas
    "doc/development/version-control.md",  # estrategia de ramas
    "public/app/**/*.md",            # librerías empaquetadas dentro de la aplicación
    "public/libs/**/*.md",           # ídem, con sus changelogs y licencias
    "public/files/perm/idevices/base/lomloe/ES-VC-descriptors-alignment.md",  # dataset
]

# El ecosistema alrededor del programa. Lo más preguntado del grupo no es cómo se
# usa eXeLearning, que el manual cubre bien, sino cómo se saca el contenido de él
# y se pone donde el alumnado lo use: los plugins de Moodle, el visor, las
# utilidades. Nada de eso vive en el repositorio principal.
#
# El criterio para elegir qué se trae de cada uno es el mismo de siempre: lo que
# explica qué hace la herramienta y cómo se usa, no cómo se colabora en su
# repositorio. Las rutas están en `repos_complementarios`, en config.json; el que
# no esté configurado se salta con un aviso.
COMPLEMENTARIOS = {
    "mod_exescorm": ["README.md", "CHANGELOG.md"],
    "mod_exeweb": ["README.md", "CHANGELOG.md"],
    "wp-exelearning": ["README.md", "docs/SHORTCODES.md", "docs/HOOKS.md",
                       "docs/architecture/README.md"],
    "exeviewer": ["README_es.md", "CHANGELOG.md"],
    "execonvert": ["README.md", "CHANGELOG.md"],
    "edex": ["README.md"],
    "hackexe4": ["README.md"],
    "visor-webzip": ["README.md"],
}

# HackeXe4 es un catálogo: lo que sirve al cuaderno no es su README, sino los
# recursos, con su código. Están en `HackeXe4.json`, el único archivo de datos
# de la aplicación, y se suben convertidos a Markdown, uno por sección, con el
# enlace a su ficha para que Karla pueda remitir a ella. Sustituye a la hoja de
# cálculo que se subió a mano y que dejó de actualizarse en mayo de 2026.
HACKEXE_JSON = "HackeXe4.json"
HACKEXE_TITULO = "hackexe4-recursos.md"
HACKEXE_FICHA = "https://hackexe4.github.io/#script="


def valla(codigo: str) -> str:
    """Una valla más larga que cualquier secuencia de acentos graves del código."""
    tramos = re.findall(r"`+", codigo)
    return "`" * max(3, max((len(t) for t in tramos), default=0) + 1)


def catalogo_hackexe(repo: Path) -> str | None:
    """El catálogo de HackeXe4 en Markdown, o None si el JSON no está."""
    ruta = repo / HACKEXE_JSON
    if not ruta.is_file():
        registrar(f"  aviso: no existe hackexe4:{HACKEXE_JSON}")
        return None
    recursos = json.loads(ruta.read_text(encoding="utf-8"))
    lineas = [
        "# HackeXe4: recursos para ampliar eXeLearning",
        "",
        "Catálogo completo de https://hackexe4.github.io/, generado a partir de su",
        "archivo de datos. Hay dos clases de recursos: fragmentos de HTML, CSS o",
        "JavaScript para pegar en eXeLearning (llevan «Dónde insertar» y «Código»),",
        "y fichas de programas, plataformas y documentación relacionados.",
        "Al recomendar un recurso, enlaza su ficha.",
        "",
    ]
    for r in recursos:
        descripcion = r.get("descripcion", "").strip()
        # La descripción repite el título como encabezado: sobra aquí.
        descripcion = re.sub(r"^#+ .*\n+", "", descripcion)
        # Sus encabezados bajan un nivel para quedar dentro de la sección.
        descripcion = re.sub(r"(?m)^(#+) ", lambda m: "#" * max(len(m.group(1)), 3) + " ",
                             descripcion)
        lineas += [f"## {r['titulo']} ({r['id']})", "",
                   f"- Ficha: {HACKEXE_FICHA}{r['id']}"]
        if r.get("categorias"):
            lineas.append(f"- Categorías: {', '.join(r['categorias'])}")
        if r.get("donde"):
            lineas.append(f"- Dónde insertar: {', '.join(r['donde'])}")
        if r.get("etiquetas"):
            lineas.append(f"- Etiquetas: {', '.join(r['etiquetas'])}")
        if r.get("fuente"):
            lineas.append(f"- Fuente: {r['fuente']}")
        lineas += ["", r.get("resumen", "").strip(), "", descripcion, ""]
        if r.get("script", "").strip():
            v = valla(r["script"])
            lineas += ["### Código", "", f"{v}html", r["script"].strip(), v, ""]
    return "\n".join(lineas).rstrip() + "\n"


# Los iconos que cada estilo ofrece para los bloques no están documentados en
# ningún sitio: son los archivos de su carpeta `icons`, y el selector muestra su
# nombre de archivo. Se listan de la versión publicada, para que Karla pueda decir
# qué iconos tiene un estilo y por qué palabra buscarlos (el buscador del
# selector solo entiende esos nombres, en inglés). Pregunta del grupo que lo
# motivó, el 08-11-2026: «Estoy usando el estilo NEO y […] me cuesta elegir de
# tantos que hay».
ICONOS_TITULO = "exelearning-iconos-de-los-estilos.md"
ICONOS_ESTILOS = "public/files/perm/themes/base"
ICONOS_GENERALES = "public/app/workarea/project/idevices/content/materialIconCatalog.js"


def iconos_de_los_estilos(repo: Path, version: str) -> str | None:
    """Los iconos de cada estilo oficial en la versión publicada, en Markdown."""
    estilos: dict[str, list[str]] = {}
    for ruta in archivos_del_tag(repo, version):
        partes = ruta.split("/")
        if (ruta.startswith(ICONOS_ESTILOS + "/") and len(partes) == 8
                and partes[6] == "icons"):
            estilos.setdefault(partes[5], []).append(Path(partes[7]).stem)
    if not estilos:
        registrar(f"  aviso: no hay iconos de estilos en la {version}")
        return None
    catalogo = subprocess.run(["git", "-C", str(repo), "show", f"{version}:{ICONOS_GENERALES}"],
                              capture_output=True, text=True).stdout
    generales = len(re.findall(r'^\s*"[^"]+",?\s*$', catalogo, re.M))
    lineas = [
        "# Iconos de los estilos de eXeLearning",
        "",
        f"Iconos que trae cada estilo oficial de la {version} para ponerlos delante",
        "del título de un bloque, sacados de su carpeta `icons`. En la ventana",
        "**Seleccionar icono** salen primero los **Iconos del estilo** elegido y,",
        "debajo, los **Iconos generales**, que son los mismos para todos los estilos"
        + (f" ({generales})." if generales else "."),
        "El nombre de cada icono es el que se ve al pasar el ratón por encima y el",
        "que encuentra el buscador del selector, que solo busca por estos nombres,",
        "en inglés: a quien busca en español hay que darle la palabra inglesa.",
        "",
    ]
    for estilo in sorted(estilos):
        nombres = sorted(set(estilos[estilo]))
        lineas += [f"## {estilo} ({len(nombres)} iconos)", "", ", ".join(nombres), ""]
    return "\n".join(lineas).rstrip() + "\n"


# Karla no tenía el código de los estilos oficiales, solo su documentación, y el
# 14-11-2026 negó dos veces que `#sidebar-nav` existiera («quizá Claude se lo
# haya inventado»): es la capa con la que el `style.js` de Base, Neo, Nova y Zen
# deja fijo el menú en pantalla ancha, y era justo lo que tapaba el menú de quien
# preguntaba. También dijo que la letra Atkinson era la del estilo por defecto sin
# poder saberlo. Este documento sale del código de la versión publicada: archivos,
# letra y reglas del menú de cada estilo, para responder sobre estilos propios.
ESTILOS_TITULO = "exelearning-estilos-oficiales-por-dentro.md"
MENU_SELECTOR = re.compile(r"^(?:body[\w.-]*\s+)?(?:#siteNav|#sidebar-nav)(?:\.[\w-]+)?"
                           r"(?:\s+(?:>\s*)?(?:ul|a|a\.active|li))?$")
MENU_PROPIEDADES = {"position", "z-index", "top", "left", "right", "bottom", "inset", "width",
                    "height", "max-height", "float", "display", "overflow", "overflow-y",
                    "background", "background-color", "color", "pointer-events", "transform"}


def reglas_css(css: str) -> list[tuple[str, str, list[tuple[str, str]]]]:
    """(contexto @media, selector, declaraciones) de cada regla sin bloques dentro."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    pila: list[str] = []
    texto, salida = "", []
    for c in css:
        if c == "{":
            pila.append(texto.strip())
            texto = ""
        elif c == "}":
            if pila:
                selector = pila.pop()
                if not selector.startswith("@") and texto.strip():
                    decl = [tuple(x.strip() for x in d.split(":", 1))
                            for d in texto.split(";") if ":" in d]
                    contexto = " ".join(s for s in pila if s.startswith("@"))
                    salida.append((contexto, selector, decl))
            texto = ""
        else:
            texto += c
    return salida


def familias_de_letra(css: str) -> list[str]:
    """La primera familia de cada `font-family`, sin repetir y en orden."""
    vistas: list[str] = []
    for valor in re.findall(r"font-family\s*:\s*([^;}]+)", css):
        primera = valor.split(",")[0].strip().strip("\"'")
        if primera and primera not in vistas and not primera.startswith("var("):
            vistas.append(primera)
    return vistas


def estilos_por_dentro(repo: Path, version: str) -> str | None:
    """Archivos, letra, código y reglas del menú de cada estilo oficial, en Markdown."""
    estilos: dict[str, set[str]] = {}
    for ruta in archivos_del_tag(repo, version):
        partes = ruta.split("/")
        if ruta.startswith(ICONOS_ESTILOS + "/") and len(partes) >= 7:
            estilos.setdefault(partes[5], set()).add(partes[6] + ("/" if len(partes) > 7 else ""))
    if not estilos:
        registrar(f"  aviso: no hay estilos en la {version}")
        return None

    def mostrar(ruta: str) -> str:
        r = subprocess.run(["git", "-C", str(repo), "show", f"{version}:{ruta}"],
                           capture_output=True, text=True, check=False)
        return r.stdout if r.returncode == 0 else ""

    fichas, con_atkinson = [], []
    for estilo in sorted(estilos):
        base = f"{ICONOS_ESTILOS}/{estilo}"
        config, css, js = (mostrar(f"{base}/{a}") for a in ("config.xml", "style.css", "style.js"))

        def dato(etiqueta: str, config: str = config) -> str:
            m = re.search(fr"<{etiqueta}>(.*?)</{etiqueta}>", config, re.DOTALL)
            return m.group(1).strip() if m else ""

        letras = familias_de_letra(css)
        if any("atkinson" in x.lower() for x in letras):
            con_atkinson.append(dato("title") or estilo)
        lineas = [f"## {dato('title') or estilo} (`{estilo}`)", "",
                  (f"- Autoría: {dato('author') or 'sin indicar'}; licencia: "
                   f"{dato('license') or 'sin indicar'}."),
                  f"- Archivos: {', '.join(f'`{a}`' for a in sorted(estilos[estilo]))}.",
                  "- Letra: " + (", ".join(letras) if letras else
                                 "no declara ninguna; usa la del sistema, que pone Bootstrap") + "."]
        hace = []
        if "sidebar-nav" in js:
            hace.append("mete el menú en `#sidebar-nav` y lo fija en pantalla ancha")
        if "inert" in js:
            hace.append("marca el menú como `inert` al ocultarlo")
        if re.search(r"dark", js, re.IGNORECASE):
            hace.append("tiene modo oscuro")
        if hace:
            lineas.append(f"- Su `style.js` {', '.join(hace)}.")
        reglas = []
        for contexto, selector, decl in reglas_css(css):
            for sel in (s.strip() for s in selector.split(",")):
                if MENU_SELECTOR.match(sel):
                    props = [f"{p}: {v}" for p, v in decl if p.lower() in MENU_PROPIEDADES]
                    if props:
                        reglas.append((f"{contexto} " if contexto else "")
                                      + f"{sel} {{ {'; '.join(props)} }}")
        if reglas:
            lineas += ["- Reglas del menú en `style.css`:", "", "```css",
                       *dict.fromkeys(reglas), "```"]
        fichas.append("\n".join(lineas))

    defecto = re.search(r"default_theme', '\{\"type\":\"base\",\"dirName\":\"([\w-]+)\"",
                        mostrar("src/db/migrations/001_initial.ts"))
    titulo_defecto = ""
    if defecto:
        m = re.search(r"<title>(.*?)</title>", mostrar(f"{ICONOS_ESTILOS}/{defecto.group(1)}/config.xml"))
        titulo_defecto = m.group(1).strip() if m else defecto.group(1)
    cabecera = [
        "# Cómo están hechos por dentro los estilos oficiales de eXeLearning",
        "",
        f"Sacado del código de los estilos oficiales de la {version}, la última versión",
        "publicada. Sirve para responder sobre estilos propios, sobre todo los hechos",
        "a partir de uno oficial: qué archivos lleva cada estilo, qué letra usa, qué",
        "añade su `style.js` a la página y con qué reglas de `style.css` coloca el",
        "menú. Los estilos de la 4.x tienen un solo `style.css` y un `style.js`; los",
        "archivos `nav.css` y `content.css` eran de versiones antiguas.",
        "",
        "## Lo común a todos",
        "",
        *([(f"- El estilo que el programa pone por defecto a un proyecto nuevo es "
            f"`{defecto.group(1)}` (en el programa se llama «{titulo_defecto}»), si quien "
            "administra el sitio o la persona en sus preferencias no eligen otro.")]
          if defecto else []),
        "- El menú de páginas es `#siteNav`. El botón de abrir y cerrarlo,",
        "  `#siteNavToggler`, lo añade el `style.js` del estilo.",
        "- Al ocultar el menú, el `style.js` pone la clase `siteNav-off` en `body` y,",
        "  en los estilos que lo indican abajo, marca `#siteNav` como `inert`: el menú",
        "  no responde a clics ni al teclado mientras está oculto.",
        "- Algunos estilos meten `#siteNav` dentro de una capa `#sidebar-nav` que",
        "  crea su `style.js`: no está en el HTML exportado, pero sí en la página.",
        "  En pantalla ancha, si el menú cabe en la altura de la ventana, le ponen la",
        "  clase `fixed` y queda fijo; en pantalla estrecha vuelve a su sitio. Otros",
        "  estilos fijan directamente `#siteNav`. Se ve en las reglas de cada uno.",
        "- Un menú que se ve pero no responde en el ordenador y sí en el móvil, o",
        "  cambiar sus colores: recetas «El menú se ve pero no responde en el",
        "  ordenador (estilo propio)» y «Cambiar los colores del menú lateral».",
    ]
    if con_atkinson:
        cabecera += [
            "- La letra Atkinson Hyperlegible la usan "
            + (", ".join(con_atkinson[:-1]) + " y " if len(con_atkinson) > 1 else "")
            + f"{con_atkinson[-1]}. La diseñó",
            "  el Braille Institute para facilitar la lectura a personas con baja visión;",
            "  se añadió a la lista de letras del programa por eso",
            "  (https://github.com/exelearning/exelearning/issues/1156), y la barra de",
            "  accesibilidad de los contenidos también la ofrece.",
        ]
    return "\n".join(cabecera + [""] + ["\n\n".join(fichas)]).rstrip() + "\n"


# Las decisiones de arquitectura explican por qué el programa hace lo que hace,
# pero son veinte archivos cortos: como fuentes sueltas se pisan entre ellas, así
# que van en un único documento.
CONSOLIDAR = {
    "exelearning-doc-architecture-decisiones.md": (
        "doc/architecture/adr/*.md",
        "Decisiones de arquitectura (ADR)",
        "Cada decisión lleva su propio campo `status`: `Proposed` es una propuesta "
        "—puede que ni siquiera se llegue a hacer—, `Accepted` está aprobada. "
        "Ninguno de los dos significa que esté publicada.",
    ),
}

# Documentos que no son Markdown y se suben envueltos en él.
#
# `.env.dist` es el único sitio donde el proyecto documenta cada variable de
# configuración del servidor, y —esto es lo que lo hace imprescindible aquí— es
# donde avisa de los cambios que rompen instalaciones ya en marcha, marcados como
# `SECURITY / UPGRADE NOTE`. El CHANGELOG no los detalla: de todo el endurecimiento
# de la v4.0.2 dice solo «SSRF protection», y quien actualiza se encuentra la
# integración con Moodle rechazando todo con «Invalid token or unauthorized
# provider» sin nada que se lo explique. Pasó en el NAS de Juanjo el 05/09/2026.
#
# El cuaderno tenía la ADR del asunto, que explica cómo se comparan las entradas
# de PROVIDER_URLS, pero no que vacía dejara de significar «todo permitido».
ENVUELTOS = {
    "exelearning-configuracion-env.md": (
        ".env.dist",
        "Configuración del servidor (`.env.dist`)",
        "dotenv",
        "Cada variable con su valor por defecto y su explicación. Las notas "
        "marcadas como `SECURITY / UPGRADE NOTE` avisan de cambios que rompen "
        "instalaciones existentes: son el sitio donde mirar cuando algo deja de "
        "funcionar justo después de actualizar.",
    ),
}

# El cuaderno describe el programa **publicado**: la documentación técnica se
# toma del último tag, no de `main`, para que no explique funciones que quien
# pregunta todavía no tiene. Lo que está por llegar vive concentrado en dos
# sitios, y estos sí se toman de la rama de desarrollo: el CHANGELOG, cuya
# sección `Unreleased` es justamente eso, y los ADR, que son decisiones sobre lo
# que vendrá y avisan de ello en su cabecera.
DESDE_DESARROLLO = {"public/CHANGELOG.md"}

# Fuentes de la etapa manual que hay que retirar. Todo se sube ahora en Markdown,
# así que cualquier .docx del proyecto es una versión superada: se reconocen por
# la forma del título en vez de enumerarlos, para que no haga falta tocar esta
# lista cada vez. Los PDF pedagógicos no se tocan.
LEGADO_EXPLICITO = {
    "styles.docx",
    "tinymce-editor-compatibility.docx",
    "manual_exe3.pdf",          # manual de la 3.0, sustituido por el de la 4.0.1
    # La guía de REA de 2019 (NIPO 847-19-122-0) estaba escrita para la 2.9 de
    # escritorio: describía un programa de hace dos generaciones. La sustituye
    # `guia-rea-exelearning-2026.md`, consolidada de la edición de 2026. Lo único
    # que se pierde con ella son las «12 recomendaciones» de accesibilidad, que
    # la nueva no trae y que por eso se conservan aparte, en `fuentes/`.
    "guia_rea_exe.pdf",
    # La hoja de HackeXe4 se subió a mano desde Google Sheets y dejó de
    # actualizarse cuando la aplicación pasó sus datos a HackeXe4.json, en mayo
    # de 2026. La sustituye `hackexe4-recursos.md`, generado de ese JSON.
    "HackeXe4 - Hoja 1",
}


def es_legado(titulo: str) -> bool:
    return titulo in LEGADO_EXPLICITO or (
        titulo.startswith("exelearning-") and titulo.endswith(".docx")
    )


def registrar(mensaje: str = "") -> None:
    print(mensaje, flush=True)


def avisar(orden: str, *argumentos: str) -> None:
    try:
        subprocess.run([str(AVISAR), orden, *argumentos], timeout=15,
                       capture_output=True, check=False)
    except (OSError, subprocess.SubprocessError):
        pass


def huella(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def titulo_de(ruta_relativa: str, prefijo: str = "exelearning") -> str:
    """doc/elpx-format/idevices/catalog.md → exelearning-doc-elpx-format-idevices-catalog.md

    Los nombres se aplanan porque NotebookLM no tiene carpetas: el título es lo
    único que sitúa un documento, así que conserva la ruta. El prefijo dice de
    qué repositorio viene, que es lo que distingue el programa de su ecosistema.
    """
    return f"{prefijo}-" + ruta_relativa[:-3].replace("/", "-") + ".md"


def archivos_del_tag(repo: Path, version: str) -> list[str]:
    """Todo lo que hay en la versión publicada, para resolver los patrones ahí.

    Los patrones no se pueden resolver contra el disco: en el disco está `main`,
    y un archivo que solo exista allí acabaría subido como si estuviera publicado.
    """
    return subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", version],
                          capture_output=True, text=True).stdout.split("\n")


def recoger(repo: Path, patrones: list[str], prefijo: str,
            version: str | None = None) -> dict[str, str]:
    """{título: contenido} de los patrones que se resuelven dentro de un repositorio.

    Con `version`, el contenido se toma de esa etiqueta —la última publicada— y no
    del árbol de trabajo, salvo para lo que está en DESDE_DESARROLLO.
    """
    documentos = {}
    inventario = archivos_del_tag(repo, version) if version else []
    for patron in patrones:
        if version and patron not in DESDE_DESARROLLO:
            if "*" in patron:
                suelto = patron.replace("**/", "")
                rutas = sorted(r for r in inventario if fnmatch.fnmatch(r, suelto))
            else:
                rutas = [patron] if patron in inventario else []
            if not rutas:
                registrar(f"  {prefijo}:{patron}: todavía no está en la {version}")
                continue
            for relativa in rutas:
                documentos[titulo_de(relativa, prefijo)] = subprocess.run(
                    ["git", "-C", str(repo), "show", f"{version}:{relativa}"],
                    capture_output=True, text=True).stdout
            continue
        rutas = sorted(repo.glob(patron)) if "*" in patron else [repo / patron]
        for ruta in rutas:
            if not ruta.is_file():
                registrar(f"  aviso: no existe {prefijo}:{patron}")
                continue
            relativa = str(ruta.relative_to(repo))
            documentos[titulo_de(relativa, prefijo)] = ruta.read_text(encoding="utf-8")
    return documentos


def estado_desarrollo(repo: Path) -> tuple[str, int]:
    """Última versión publicada, y cuántos commits lleva la rama por delante.

    La documentación se sincroniza desde `main`, así que describe un programa que
    todavía no está en manos de nadie. Quien lea estas fuentes necesita saberlo,
    y necesita saber cuánto: no es lo mismo ir dos commits por delante que
    cincuenta.
    """
    def git(*orden: str) -> str:
        return subprocess.run(["git", "-C", str(repo), *orden],
                              capture_output=True, text=True).stdout.strip()

    version = git("describe", "--tags", "--abbrev=0") or "desconocida"
    adelanto = git("rev-list", f"{version}..HEAD", "--count") if version != "desconocida" else ""
    return version, int(adelanto) if adelanto.isdigit() else 0


def aviso_publicado(version: str, adelanto: int) -> list[str]:
    """Lo que hay que saber del cuaderno en conjunto: describe lo publicado."""
    cuanto = (f" El desarrollo va {adelanto} commit(s) por delante, y eso no"
              if adelanto else " Lo que se esté desarrollando no")
    return [
        f"> **La documentación técnica de aquí es la de la {version}**, la última",
        "> versión publicada y la que tiene instalada quien pregunta: se toma de",
        f"> esa etiqueta y no de la rama de desarrollo.{cuanto}",
        "> está en estas fuentes, con dos excepciones a propósito:",
        "> `exelearning-public-CHANGELOG`, cuya sección `Unreleased` es lo que",
        "> falta por publicar, y `exelearning-doc-architecture-decisiones`, que",
        "> recoge decisiones aún por hacer. Fuera de esas dos, si algo no está",
        "> documentado aquí, es que todavía no ha salido.",
    ]


def aviso_desarrollo(version: str, adelanto: int) -> list[str]:
    """El párrafo que separa lo que ya está publicado de lo que aún no."""
    cuanto = (f"hoy {adelanto} commit(s) por delante de la **{version}**"
              if adelanto else f"hoy a la altura de la **{version}**")
    return [
        "> **Ojo: esto no describe el programa publicado.** Estas fuentes se",
        f"> sincronizan desde la rama de desarrollo, {cuanto},",
        "> que es la última versión publicada y la que tiene instalada quien",
        "> pregunta. Lo que aquí se cuenta puede no haber salido todavía. Para",
        "> saber qué está ya disponible, la referencia es",
        "> `exelearning-public-CHANGELOG`: su sección `Unreleased` es justamente",
        "> lo que falta por publicar.",
    ]


def reunir_documentos(repo: Path, extras: dict[str, Path]) -> dict[str, str]:
    """Devuelve {título: contenido} de todo lo que debe estar en el cuaderno."""
    version, adelanto = estado_desarrollo(repo)
    documentos = recoger(repo, INCLUIR, "exelearning",
                         version if version != "desconocida" else None)

    if version != "desconocida":
        iconos = iconos_de_los_estilos(repo, version)
        if iconos:
            documentos[ICONOS_TITULO] = iconos
        estilos = estilos_por_dentro(repo, version)
        if estilos:
            documentos[ESTILOS_TITULO] = estilos

    for prefijo, ruta_repo in extras.items():
        documentos.update(recoger(ruta_repo, COMPLEMENTARIOS[prefijo], prefijo))
        if prefijo == "hackexe4":
            catalogo = catalogo_hackexe(ruta_repo)
            if catalogo:
                documentos[HACKEXE_TITULO] = catalogo

    for titulo, (patron, encabezado, nota) in CONSOLIDAR.items():
        partes = [f"# {encabezado}\n",
                  "\n".join(aviso_desarrollo(version, adelanto) + [f"> {nota}"]) + "\n"]
        for ruta in sorted(repo.glob(patron)):
            if ruta.name in ("README.md", "template.md") or "template" in ruta.name:
                continue
            partes.append(f"\n---\n\n<!-- {ruta.relative_to(repo)} -->\n")
            partes.append(ruta.read_text(encoding="utf-8").strip())
        if len(partes) > 1:
            documentos[titulo] = "\n".join(partes) + "\n"

    for titulo, (relativa, encabezado, lenguaje, nota) in ENVUELTOS.items():
        # Del tag publicado, igual que INCLUIR: el cuaderno describe lo instalado.
        contenido = subprocess.run(
            ["git", "-C", str(repo), "show", f"{version}:{relativa}"],
            capture_output=True, text=True).stdout
        if not contenido.strip():
            registrar(f"  aviso: {relativa} no está en la {version}")
            continue
        documentos[titulo] = "\n".join([
            f"# {encabezado}", "",
            *aviso_publicado(version, adelanto), "",
            f"> {nota}", "",
            f"<!-- {relativa} -->", "",
            f"```{lenguaje}", contenido.strip(), "```", "",
        ])

    return documentos


def escribir_indice(documentos: dict[str, str], repo: Path) -> tuple[str, str]:
    """Un índice para que el cuaderno sepa qué tiene y a qué responde cada cosa."""
    version, adelanto = estado_desarrollo(repo)
    lineas = [
        "# Índice del cuaderno de eXeLearning",
        "",
        "Documentación técnica de eXeLearning, sincronizada desde el repositorio",
        "oficial, y la de las herramientas que lo rodean. El manual de usuario va",
        "aparte, en `manual-exelearning-<versión>.md`, el de la última versión publicada.",
        "",
        *aviso_publicado(version, adelanto),
        "",
        "Las fuentes llevan el nombre del proyecto por delante: `exelearning-` es el",
        "programa; `mod_exescorm-`, `mod_exeweb-` y `wp-exelearning-` son los plugins",
        "con los que se publica; `exeviewer-`, `visor-webzip-`, `edex-`, `execonvert-`",
        "y `hackexe4-`, las herramientas de alrededor.",
        "",
        "## Cómo usar estas fuentes",
        "",
        "- **Preguntas de uso** (cómo hago X): el manual.",
        "- **Problemas con un archivo .elp/.elpx** (importar, exportar, contenido que",
        "  se pierde): las fuentes `doc-elpx-format-*`, empezando por",
        "  `idevices-catalog` e `idevices-patterns`.",
        "- **Instalación y servidores**: `doc-install`, `doc-deployment`,",
        "  `doc-deploy-README`, `doc-high-availability`.",
        "- **Qué trae cada versión, y si un fallo ya está corregido**:",
        "  `exelearning-public-CHANGELOG`, que llega hasta la última publicada.",
        "- **Publicar en Moodle**: `mod_exescorm-README` y `mod_exeweb-README` son los",
        "  plugins oficiales. Cuando alguien dice que su aula virtual rechaza un",
        "  exportado de la 4.x, casi siempre es que la plataforma lleva la versión",
        "  antigua del módulo y solo la administración puede actualizarla.",
        # El contrato del runtime solo se cita si está: es documentación que se
        # adelantó a la versión publicada, y una remisión a una fuente ausente
        # manda a buscar lo que no hay.
        *(["  El contrato del runtime está en "
           "`doc-development-scorm12-runtime-contract`."]
          if "exelearning-doc-development-scorm12-runtime-contract.md" in documentos
          else []),
        "- **Publicar en WordPress**: `wp-exelearning-*`.",
        "- **Qué hace cada plataforma con un contenido de eXeLearning** (Moodle,",
        "  Procomún, EducaMadrid, Junta de Andalucía, GitHub Pages):",
        "  `exelearning-en-cada-plataforma`, que es donde está reunido y fechado lo",
        "  que en las conversaciones aparece disperso.",
        "- **Compartir sin aula virtual**: `exeviewer-README_es` (se instala como",
        "  aplicación y funciona sin conexión) y `visor-webzip-README`.",
        "- **Estilos propios**: `doc-development-styles` y `edex-README`, el editor.",
        "- **Cómo está hecho un estilo oficial** (archivos, letra, código del menú),",
        "  para responder sobre estilos propios: `exelearning-estilos-oficiales-por-dentro`.",
        "- **Qué iconos tiene un estilo y cómo encontrarlos en el selector**:",
        "  `exelearning-iconos-de-los-estilos`.",
        "- **Convertir entre formatos** (.elp, .elpx, .docx, .md, .pdf):",
        "  `execonvert-README`.",
        "- **Ampliar lo que hacen los iDevices** pegando HTML, CSS o JS, o buscar",
        "  una utilidad o un plugin para eXeLearning: `hackexe4-recursos`, el",
        "  catálogo de HackeXe4 con el código y el enlace a la ficha de cada recurso.",
        "- **Currículo, competencias y DUA**: el iDevice de fundamentación curricular,",
        "  en `exelearning-public-files-perm-idevices-base-lomloe-README`.",
        "- **Comportamientos raros pero intencionados**: `KNOWN_ISSUES`,",
        "  `doc-conventions`, `doc-architecture-decisiones`.",
        "- **Al pasar de la 3.x a la 4.x**: `UPGRADE`.",
        "- **Si algo solo aparece en `doc-architecture-decisiones` o en la sección",
        "  `Unreleased` del CHANGELOG**, está por llegar: hay que decirlo así, no",
        "  explicar cómo usarlo. El resto de fuentes describen lo ya publicado.",
        "",
        "Las rutas que aparecen en la documentación técnica son del árbol de código",
        "del proyecto. No sirven para quien ha instalado el programa: a esa persona",
        "hay que responderle con menús y opciones de la aplicación, no con rutas.",
        "",
        "## Fuentes disponibles",
        "",
    ]
    lineas += [f"- `{t}`" for t in sorted(documentos)]
    return "exelearning-indice.md", "\n".join(lineas) + "\n"


def actualizar_repo(repo: Path, nombre: str) -> None:
    """`git pull`, salvo que haya trabajo sin guardar: varios de estos
    repositorios son de Juanjo y puede estar editándolos ahora mismo."""
    sucio = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"],
                           capture_output=True, text=True, timeout=60).stdout.strip()
    if sucio:
        registrar(f"  {nombre}: con cambios locales, no se actualiza")
        return
    subprocess.run(["git", "-C", str(repo), "pull", "--quiet"], check=False, timeout=300)


def repos_complementarios(config: dict) -> dict[str, Path]:
    """Los del ecosistema que están configurados y existen en el disco."""
    configurados = config.get("repos_complementarios", {})
    encontrados = {}
    for prefijo in COMPLEMENTARIOS:
        ruta = configurados.get(prefijo)
        if not ruta:
            registrar(f"  aviso: {prefijo} no está en repos_complementarios")
            continue
        ruta = Path(ruta).expanduser()
        if not ruta.is_dir():
            registrar(f"  aviso: {prefijo} no está en el disco ({ruta})")
            continue
        encontrados[prefijo] = ruta
    return encontrados


def sincronizar(config: dict, estado: dict, subir: bool) -> int:
    grupo = next(g for g in config["grupos"] if g["prefijo"] == "exelearning")
    cuaderno = grupo.get("notebook")
    repo = Path(config["repo_exelearning"]).expanduser()

    registrar("actualizando los repositorios…")
    actualizar_repo(repo, "exelearning")
    extras = repos_complementarios(config)
    for prefijo, ruta in extras.items():
        actualizar_repo(ruta, prefijo)

    documentos = reunir_documentos(repo, extras)
    titulo_indice, contenido_indice = escribir_indice(documentos, repo)
    documentos[titulo_indice] = contenido_indice

    # El manual de usuario y la guía de REA no vienen del repositorio: son
    # publicaciones de CEDEC consolidadas aparte, y se conserva la que haya.
    MATERIAL.mkdir(parents=True, exist_ok=True)
    for consolidado in sorted([*MATERIAL.glob("manual-*.md"), *MATERIAL.glob("guia-*.md")]):
        documentos[consolidado.name] = consolidado.read_text(encoding="utf-8")

    # Y los documentos escritos a mano, que sí están versionados.
    for propia in sorted(FUENTES.glob("*.md")):
        documentos[propia.name] = propia.read_text(encoding="utf-8")

    registrar(f"{len(documentos)} documentos deben estar en el cuaderno")

    for titulo, contenido in documentos.items():
        (MATERIAL / titulo).write_text(contenido, encoding="utf-8")

    # Sin cuaderno (retirado el 15-12-2026, ADR 0005), el material solo es para
    # Karla bot, que lo lee de esta carpeta: escrito, no hay nada que subir.
    if not cuaderno:
        registrar(f"sin cuaderno: {len(documentos)} documentos preparados para Karla")
        return 0

    propio = estado.setdefault("exelearning", {}).setdefault("fuentes", {})
    presentes = {f["title"]: f["id"] for f in notebook.fuentes(cuaderno)}

    nuevas = altas = cambios = retiradas = 0
    for titulo, contenido in sorted(documentos.items()):
        actual = huella(contenido)
        if titulo in presentes and propio.get(titulo, {}).get("huella") == actual:
            continue
        nuevo = titulo not in presentes
        if not subir:
            registrar(f"  {'+' if nuevo else '~'} {titulo} (sin subir)")
            if nuevo:
                altas += 1
            else:
                cambios += 1
            continue
        registrar(f"  {'+ añadiendo' if nuevo else '~ actualizando'} {titulo}")
        efecto = notebook.sustituir_fuente(cuaderno, MATERIAL / titulo, registrar)
        if efecto["lista"]:
            propio[titulo] = {"huella": actual, "fuente": efecto["subida"]}
        nuevas += 1
        if nuevo:
            altas += 1
        else:
            cambios += 1

    # Retirada de lo que sobra: las fuentes de la etapa manual, y cualquier
    # documento que este script gestionara antes y ya no esté en el repositorio.
    sobran = [t for t in presentes
              if t not in documentos and (es_legado(t) or t in propio)]
    for titulo in sorted(sobran):
        if not subir:
            registrar(f"  - {titulo} (sin retirar)")
            retiradas += 1
            continue
        registrar(f"  - retirando {titulo}")
        try:
            notebook._cli("source", "delete", presentes[titulo], "-n", cuaderno, "--yes")
            propio.pop(titulo, None)
            retiradas += 1
        except notebook.ErrorNotebook as error:
            registrar(f"    aviso: no se pudo retirar: {error}")

    registrar(f"resumen: {altas} nueva(s), {cambios} actualizada(s), {retiradas} retirada(s)")
    return nuevas + retiradas


def main() -> int:
    analizador = argparse.ArgumentParser(description=__doc__,
                                         formatter_class=argparse.RawDescriptionHelpFormatter)
    analizador.add_argument("--manual", action="store_true",
                            help="rehacer antes el manual de usuario desde la web")
    analizador.add_argument("--sin-subir", dest="subir", action="store_false",
                            help="ver qué cambiaría sin tocar NotebookLM")
    args = analizador.parse_args()

    with open(CONFIG, encoding="utf-8") as f:
        config = json.load(f)
    estado = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {"grupos": {}}

    if args.manual:
        registrar("reconstruyendo el manual de usuario…")
        subprocess.run([sys.executable, str(BASE / "scripts" / "manual_exelearning.py")],
                       check=True, timeout=1800)

    try:
        grupo = next(g for g in config["grupos"] if g["prefijo"] == "exelearning")
        if args.subir and grupo.get("notebook"):
            notebook.comprobar_acceso()
        hechos = sincronizar(config, estado, args.subir)
    except Exception as error:  # noqa: BLE001
        registrar(f"ERROR: {type(error).__name__}: {error}")
        avisar("error", "Cuaderno de eXeLearning: fallo", str(error))
        return 1
    finally:
        with open(ESTADO, "w", encoding="utf-8") as f:
            json.dump(estado, f, ensure_ascii=False, indent=2)

    if hechos and args.subir:
        avisar("fin", f"Cuaderno de eXeLearning al día ({hechos} cambio(s)).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
