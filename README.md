# Memoria de Telegram

Archiva las conversaciones de tres supergrupos públicos de Telegram como
Markdown mensual y mantiene ese Markdown como fuente de un notebook de
NotebookLM por grupo, de modo que cada notebook es un agente que conoce lo que
se ha hablado en su grupo. El de eXeLearning ya no tiene cuaderno: lo sustituyó
Karla bot, que lee el mismo Markdown y la documentación preparada en
`material/exelearning/` (ADR 0005).

**Se actualiza solo, cada día**: exporta el día anterior, lo añade al archivo del
mes en curso y refresca la fuente del notebook correspondiente. Corre en el NAS
de casa, en un contenedor, para no depender de que el ordenador esté encendido
—ver [docs/nas.md](docs/nas.md)—.

El cuaderno de eXeLearning lleva además el manual de usuario, la documentación
técnica del proyecto y la de las herramientas que lo rodean —los plugins de
Moodle y WordPress, el visor, las utilidades—, que se sincronizan desde sus
repositorios en la misma pasada
—ver [docs/cuaderno-exelearning.md](docs/cuaderno-exelearning.md)—.

| Grupo | Telegram | Carpeta de salida |
|---|---|---|
| ChatGPT-IA-edu | [@ChatGPTedu](https://t.me/ChatGPTedu) | `salida/chatgpt-ia-edu/` |
| eXeLearning | [@exelearning](https://t.me/exelearning) | `salida/exelearning/` |
| Vibe Coding Educativo | [@vceduca](https://t.me/vceduca) | `salida/vibe-coding-educativo/` |

> **Los datos no están en este repositorio.** Las conversaciones contienen
> mensajes con nombre y apellidos de cientos de personas, y este repositorio es
> público: `salida/`, `datos/`, la sesión de Telegram y `config.json` se quedan
> en el ordenador. El índice de lo archivado está en `salida/INDICE.md`.

## Uso

Normalmente no hay que hacer nada: lo lanza el temporizador. A mano:

```bash
python3 scripts/actualizar.py                     # lo pendiente hasta ayer
python3 scripts/actualizar.py --desde 2026-08-01  # rehacer desde una fecha
python3 scripts/actualizar.py --solo vceduca      # un solo grupo
python3 scripts/actualizar.py --sin-subir         # generar sin tocar NotebookLM

python3 scripts/exelearning.py                    # documentación de eXeLearning
python3 scripts/manual_exelearning.py             # rehacer el manual de usuario
```

En el NAS el disparo lo lleva el bucle del contenedor y no hay nada que
instalar. En un ordenador con escritorio, el disparo es cron:

```bash
scripts/instalar.sh            # @reboot + cada 15 min de 7:00 a 23:59
scripts/instalar.sh --quitar
```

El detalle del funcionamiento diario está en
[docs/automatizacion.md](docs/automatizacion.md); el formato del Markdown que se
genera, en [docs/formato-markdown.md](docs/formato-markdown.md).

Para operarlo con una IA hay una skill lista en
[`skills/memoria-telegram/`](skills/memoria-telegram/SKILL.md). Enlazándola desde
la carpeta de skills del agente queda disponible sin más:

```bash
ln -sfn "$PWD/skills/memoria-telegram" ~/.claude/skills/memoria-telegram
```

## Estructura

```
scripts/
  actualizar.py         orquestador: exporta, genera y sube. Punto de entrada
  exportar.py           Telegram → datos/<grupo>-YYYY-MM.json
  generar.py            JSON → salida/<grupo>/conversacion-YYYY-MM.md + índice
  procesar_telegram.py  la conversión en sí: hilos, días, formato
  notebook.py           alta y baja de fuentes en NotebookLM
  podar.py              comprime exportaciones viejas y acota el estado
  exelearning.py        sincroniza la documentación de eXeLearning y su ecosistema
  manual_exelearning.py consolida el manual de usuario web en un solo Markdown
  revisar-exelearning.py busca documentación nueva que aún no está decidida
  decidir-exelearning.py clasifica sola esa documentación nueva y deja constancia
  actualizar-cli.py     actualiza el CLI de NotebookLM y comprueba que todo sigue
  reparar.py            diagnostica y arregla la pasada cuando falla
  informar.py           avisa por Telegram, desde el bot «Agentes IA», con su tipo (ADR 0004)
  avisar.sh             avisos en pantalla
  diario.sh             la pasada diaria, tal como la lanza cron
  instalar.sh           instala o retira el disparo en el crontab
nas/                    el contenedor con que corre en el NAS: imagen, composición y reloj
web/                    conversor JSON → Markdown en el navegador, sin instalar nada
docs/                   cómo funciona el automatismo y qué formato produce
fuentes/                documentos escritos a mano que van al cuaderno de eXeLearning
skills/                 instrucciones para que una IA opere todo esto:
  memoria-telegram        el archivado diario de las conversaciones
  cuaderno-exelearning    la revisión mensual de la documentación técnica
config.json             credenciales, grupos y repositorios (NO se versiona)
config.json.ejemplo     plantilla de lo anterior
datos/    salida/       exportaciones y conversaciones (NO se versionan)
material/               manual y documentación preparados para NotebookLM (NO se versiona)
sesion/   estado.json   sesión de Telegram y última fecha procesada (NO se versionan)
registro/               registros de cada pasada (NO se versiona)
```

## Puesta en marcha en un ordenador nuevo

```bash
cp config.json.ejemplo config.json && chmod 600 config.json  # y rellenarlo
pip install telethon "notebooklm-py[browser]"
notebooklm login                    # autoriza NotebookLM
python3 -c "from telethon import TelegramClient"             # comprobación
python3 scripts/actualizar.py --sin-subir                    # primera prueba
scripts/instalar.sh
```

La primera ejecución de Telethon pedirá el código de Telegram y dejará la sesión
autorizada en `sesion/telegram.session`; a partir de ahí no vuelve a pedir nada.

## El conversor del navegador

`web/index.html` es una herramienta aparte y autónoma: se abre en el navegador,
se le sueltan los JSON exportados de Telegram y produce el mismo Markdown, sin
instalar nada ni subir los datos a ningún sitio. Ver [web/README.md](web/README.md).

## Licencias

- Código: [AGPL v3](LICENSE) (`AGPL-3.0-or-later`).
- Documentación: [CC BY-SA 4.0](LICENSE-CONTENIDOS).
- La web usa [JSZip](https://stuk.github.io/jszip/) 3.10.1 (MIT o GPLv3).

© 2025-2026 [Juan José de Haro](https://bilateria.org).
