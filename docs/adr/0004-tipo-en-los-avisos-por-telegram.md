# 0004. Tipo en los avisos por Telegram

- Fecha: 30/11/2026
- Estado: aceptada

## Contexto

Los avisos de este automatismo llegan a Juanjo por el bot «Agentes IA», el mismo
canal por el que le escriben los demás programas (el diario, meteo-local, el vigía
del NAS, la agenda) y las sesiones de los agentes. El 30/11/2026 pidió que todos se
distingan de un vistazo: «estoy recibiendo demasiados y se me mezclan los mensajes si
todo va con el mismo formato». `avisar-juanjo` pone desde ese día una cabecera de dos
líneas: el origen como etiqueta y el tipo resaltado arriba, y quién escribe y la hora
debajo. Juanjo pidió que valga para todo lo que le llega por ese bot.

## Decisión

- `scripts/informar.py` sigue mandando por la API de bots sin dependencias (en el
  contenedor del NAS no está `avisar-juanjo`, solo su configuración), pero con la
  misma cabecera: `🗂️ #memoria_telegram · 🔴 FALLO` y, debajo, en cursiva,
  `⚙️ Memoria de Telegram · HH:MM`. Los rótulos son los de `avisar-juanjo`: fallo,
  resuelto, decide, revisar (PARA VER), hecho, recordatorio e info (sin rótulo).
- `informar(texto, tipo="info")`; por la línea de órdenes, `informar.py --tipo T`.
- Cada aviso lleva el suyo: la pasada diaria, info, o fallo si hubo incidencias; el
  CLI de NotebookLM actualizado y comprobado, hecho; si no se pudo actualizar, revisar;
  si se volvió atrás y funciona, resuelto; si ni así, fallo; la reparación que
  arregla, resuelto, y la que no o la bloqueada, fallo; la documentación de
  eXeLearning clasificada sola, revisar.
- El guion bajo de la etiqueta va escapado, porque en el Markdown de la API de bots
  abriría una cursiva.

## Consecuencias

- Si cambian los rótulos de `avisar-juanjo`, hay que cambiarlos también aquí.
- Probado con el envío sustituido por una función que solo guarda el texto: no se
  mandó ningún aviso real.
