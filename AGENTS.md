# Karaokizador: instrucciones para el asistente

Este repositorio es una colección de skills para estudiar y cantar canciones: separar pistas, letra sincronizada, vídeo de karaoke, cambio de tono, letras en PDF, análisis de tono y acordes, partituras y medleys. Quien lo usa suele ser cantante o estudiante de canto, no informático: habla en español, con lenguaje sencillo, y no le pidas que escriba órdenes si puedes ejecutarlas tú.

## Skills

Cada skill es una carpeta de `skills/` con un `SKILL.md` (cuándo usarla y cómo) y, casi siempre, un script en `scripts/`. **Lee el `SKILL.md` antes de usar una skill.**

| Skill | Para qué | Script |
|---|---|---|
| `separar-pistas` | Descargar una canción y separarla en pistas; pista sin voz | `skills/separar-pistas/scripts/separar.py` |
| `letra-sincronizada` | Letra con tiempos (LRCLIB o Whisper) | `skills/letra-sincronizada/scripts/letra.py` |
| `video-karaoke` | Vídeo de karaoke | `skills/video-karaoke/scripts/karaoke.py` |
| `cambiar-tono` | Subir o bajar el tono; cambiar el tempo | `skills/cambiar-tono/scripts/transponer.py` |
| `letras-pdf` | Letra en PDF para imprimir; cancionero | `skills/letras-pdf/scripts/letras_pdf.py` |
| `analizar-cancion` | Tempo, tonalidad y acordes | `skills/analizar-cancion/scripts/analizar.py` |
| `partituras` | Guía para sacar partituras con servicios externos | (solo guía) |
| `montar-medley` | Método y ejemplo para unir dos canciones | (guía y scripts de referencia) |

## Cómo se encadenan

Todo gira en torno a **la carpeta de la canción**, `~/Karaokizador/<Artista - Título>/` (o dentro de `KARAOKIZADOR_DIR` si está definida). La crea `separar-pistas`; las demás skills reciben esa carpeta y dejan en ella sus resultados.

Orden habitual para «hazme el karaoke de X»:

1. `separar.py "<enlace o artista y título>" --nombre "Artista - Título"`
2. `letra.py "<carpeta>"`
3. `transponer.py "<carpeta>" --semitonos N` (solo si piden otro tono)
4. `karaoke.py "<carpeta>"`
5. Dile al usuario dónde está el vídeo y pídele que compruebe que la letra va a tiempo.

## Reglas

- Usa `python` en Windows y `python3` en Mac y Linux. Todos los scripts tienen `--help`.
- Si falta algo, ejecuta `python comprobar.py` y sigue `docs/instalacion.md`. Pide permiso antes de instalar nada.
- Separar pistas tarda minutos. Espera a que acabe: no lo relances ni lances varias canciones a la vez.
- No oyes la canción: no des por bueno un vídeo o una letra sin que el usuario lo compruebe. No inventes ni corrijas versos de memoria.
- El análisis de acordes y tonalidad es orientativo: preséntalo como ayuda, no como dato seguro.
- Derechos de autor: todo es para estudio y ensayo. No subas pistas, vídeos ni letras a ningún sitio, y no añadas audio ni letras a este repositorio.
- Si mejoras un script, mantén el mismo estilo: mensajes en español, sin rutas personales, y un paso ya hecho no se repite.
