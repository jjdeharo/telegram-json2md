# 0005. Retirada del cuaderno de eXeLearning

- Fecha: 15/12/2026
- Estado: aceptada

## Contexto

El grupo de eXeLearning tenía un cuaderno de NotebookLM, «Karla» (enlazado con el atajo `ja.cat/karla`), que
este repositorio mantenía al día con las conversaciones del grupo y con la documentación del programa. Desde
octubre de 2026 lo sustituye Karla bot, que responde por privado en Telegram con las mismas fuentes y enlaza cada
respuesta al mensaje o al apartado de donde sale. El 29/11/2026, en la revisión de las preguntas sin resolver,
Juanjo aprobó retirar el cuaderno el 15/12/2026, con un aviso en el grupo una semana antes: Karla bot respondió
128 preguntas en noviembre sin ninguna valoración negativa, y lo que no resolvía tampoco estaba en el cuaderno, que
tenía las mismas fuentes.

## Decisión

- **Un grupo sin cuaderno se sigue archivando, pero no se sube.** En `config.json`, el grupo de eXeLearning ya no
  lleva `notebook`. `actualizar.py` exporta sus mensajes y genera el Markdown de cada mes, como siempre, porque de
  ahí bebe Karla, y no lo sube a ningún sitio.
- **La documentación de eXeLearning se sigue preparando.** `exelearning.py` actualiza los repositorios y escribe
  `material/exelearning/`, que es lo que lee Karla bot; sin cuaderno, termina ahí y anota «sin cuaderno: N
  documentos preparados para Karla». La revisión periódica (`revisar-exelearning.py`) y la clasificación automática
  de documentación nueva (`decidir-exelearning.py`) siguen igual, porque deciden lo que entra en ese material; el
  informe dice que el cuaderno está retirado en vez de contar sus fuentes. El parte diario (`resumen-diario.py`)
  dice cuántos documentos se han preparado para Karla.
- Los otros dos grupos (ChatGPT-IA-edu y Vibe Coding Educativo) siguen con su cuaderno.
- El cuaderno se borró el 16/12/2026, por decisión de Juanjo y con todo lo que tenía dentro. El atajo `ja.cat/karla`
  lleva desde ese día a Karla bot.

## Consecuencias

- Probado el 15/12/2026 con una copia del repositorio y de los datos, en el contenedor del NAS y sin el `notebook`
  del grupo: `exelearning.py` deja los mismos 87 documentos en `material/exelearning/` que la pasada anterior y no
  llama a NotebookLM; `revisar-exelearning.py` termina bien y su informe dice «Cuaderno: retirado».
- Para volver a tener cuaderno habría que crear uno nuevo y poner su identificador en `notebook` en el grupo.
