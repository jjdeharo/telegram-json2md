#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Manda un aviso por Telegram a Juanjo.

Los carteles en pantalla solo sirven si hay alguien delante del ordenador, y esto
trabaja a las siete de la mañana. Para lo que de verdad hay que contar —que se
actualizó una herramienta, que se clasificó documentación nueva, que algo se
rompió— se usa Telegram, que le llega al móvil.

Lo manda **el bot «Agentes IA»**, y no la cuenta de Juanjo, por un motivo concreto:
Telegram no notifica los mensajes que uno se escribe a sí mismo, así que un aviso
en «Mensajes guardados» se queda ahí sin avisar de nada. Un mensaje de un bot sí
suena.

Ese bot no es de este proyecto: es el canal por el que los agentes de IA le
escriben desde cualquier sesión —Claude y Codex—, y sus credenciales viven en
`~/.config/avisar-juanjo/config.json`. Si faltaran, el aviso cae a «Mensajes
guardados»: no notifica, pero no se pierde. Para rehacerlo:

    python3 ~/.claude/scripts/crear-bot-claude.py

Cada aviso lleva su tipo resaltado en la primera línea, con la misma cabecera
que `avisar-juanjo` (30-11-2026: «estoy recibiendo demasiados y se me mezclan
los mensajes si todo va con el mismo formato»): fallo, resuelto, decide,
revisar, hecho, recordatorio o info (sin rótulo).

Uso:

    python3 scripts/informar.py [--tipo TIPO] "texto del aviso"
    echo "texto" | python3 scripts/informar.py --tipo fallo
"""

from __future__ import annotations

import asyncio
import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))

from entorno import usar_venv  # noqa: E402

usar_venv()

CONFIG = BASE / "config.json"
SESION = BASE / "sesion" / "telegram"
BITACORA = BASE / "registro" / "avisos.log"
BOT_GLOBAL = Path.home() / ".config" / "avisar-juanjo" / "config.json"
BOT_ANTIGUO = Path.home() / ".claude" / "telegram-claude-ia.json"

# Los mismos rótulos que avisar-juanjo, para que todo lo que llega por el bot se
# lea igual: el origen y el tipo arriba; quién escribe y la hora debajo.
TIPOS = {
    "fallo": ("🔴", "FALLO"),
    "resuelto": ("🟢", "RESUELTO"),
    "decide": ("🟠", "DECIDE"),
    "revisar": ("👀", "PARA VER"),
    "hecho": ("✅", "HECHO"),
    "recordatorio": ("🔔", "RECORDATORIO"),
    "info": ("", ""),
}
# En el Markdown de la API de bots el guion bajo abre una cursiva: va escapado.
ORIGEN = "🗂️ #memoria\\_telegram"


def cabecera(tipo: str, hora: str) -> str:
    icono, rotulo = TIPOS.get(tipo, ("", ""))
    linea1 = ORIGEN + (f" · {icono} *{rotulo}*" if rotulo else "")
    return f"{linea1}\n_⚙️ Memoria de Telegram · {hora}_"


def _bot() -> dict:
    """Las credenciales del bot «Agentes IA», que es el canal de todo lo mío.

    Vive fuera de este repositorio, en ~/.claude/, porque no es de este proyecto:
    es por donde Claude le escribe a Juanjo desde cualquier sesión. Si algún día
    no estuviera, se mira aquí por compatibilidad y, en último extremo, el aviso
    se manda a «Mensajes guardados», que llega aunque no notifique.
    """
    for ruta, clave in ((BOT_GLOBAL, None), (BOT_ANTIGUO, None), (CONFIG, "bot_avisos")):
        if not ruta.exists():
            continue
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
        bot = datos.get(clave) if clave else datos
        if bot and bot.get("token") and bot.get("chat_id"):
            return bot
    return {}


def _por_bot(texto: str, bot: dict) -> None:
    """Vía la API de bots: un HTTPS y nada más, sin dependencias."""
    datos = urllib.parse.urlencode({
        "chat_id": bot["chat_id"], "text": texto, "parse_mode": "Markdown",
        "disable_web_page_preview": "true",
    }).encode()
    peticion = urllib.request.Request(
        f"https://api.telegram.org/bot{bot['token']}/sendMessage", data=datos)
    with urllib.request.urlopen(peticion, timeout=60) as r:
        respuesta = json.load(r)
    if not respuesta.get("ok"):
        raise RuntimeError(respuesta.get("description", "error desconocido"))


async def _enviar(texto: str) -> None:
    from telethon import TelegramClient

    with open(CONFIG, encoding="utf-8") as f:
        config = json.load(f)

    cliente = TelegramClient(str(SESION), config["api_id"], config["api_hash"])
    await cliente.start()
    try:
        await cliente.send_message("me", texto)
    finally:
        await cliente.disconnect()


def informar(texto: str, tipo: str = "info") -> bool:
    """Envía el aviso y lo anota. Nunca revienta: un aviso no vale una pasada."""
    ahora = datetime.now()
    marca = f"{ahora:%Y-%m-%d %H:%M}"
    mensaje = f"{cabecera(tipo, f'{ahora:%H:%M}')}\n\n{texto}"

    BITACORA.parent.mkdir(parents=True, exist_ok=True)
    with open(BITACORA, "a", encoding="utf-8") as f:
        f.write(f"{marca}  {texto.splitlines()[0]}\n")

    try:
        bot = _bot()
        if bot:
            _por_bot(mensaje, bot)
        else:
            # Sin bot no hay notificación —Telegram no avisa de lo que uno se
            # escribe a sí mismo—, pero el aviso no se pierde.
            asyncio.run(_enviar(mensaje.replace("\\_", "_", 1)))
        return True
    except Exception as error:  # noqa: BLE001
        with open(BITACORA, "a", encoding="utf-8") as f:
            f.write(f"{marca}  (no se pudo enviar a Telegram: {error})\n")
        return False


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    tipo = "info"
    if argumentos[:1] == ["--tipo"] and len(argumentos) > 1:
        tipo, argumentos = argumentos[1], argumentos[2:]
        if tipo not in TIPOS:
            print(f"tipo desconocido: {tipo} ({', '.join(TIPOS)})", file=sys.stderr)
            raise SystemExit(2)
    texto = " ".join(argumentos) if argumentos else sys.stdin.read()
    texto = texto.strip()
    if not texto:
        print("nada que informar", file=sys.stderr)
        raise SystemExit(2)
    raise SystemExit(0 if informar(texto, tipo) else 1)
