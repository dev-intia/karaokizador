# Karaokizador

Herramientas para estudiar y cantar canciones con el ordenador: quitar la voz a una canción, separar sus instrumentos, cambiarla de tono, hacer el vídeo de karaoke con la letra e imprimir la letra para clase.

Están pensadas para usarlas **hablando con un asistente de IA** (Claude Code, Codex, Gemini…): tú pides «hazme el karaoke de esta canción, un tono más baja» y el asistente ejecuta los pasos. También funcionan **sin asistente**, escribiendo las órdenes a mano.

Todo se hace en tu ordenador. Lo único que sale a internet es la descarga de la canción de YouTube y la búsqueda de la letra.

## Qué puedes hacer

| Quiero… | Skill | Qué obtengo |
|---|---|---|
| Quitar la voz a una canción o separar sus instrumentos | [separar-pistas](skills/separar-pistas/SKILL.md) | `sin_voz.mp3` y una pista por instrumento: voz, batería, bajo y resto (opcional: guitarra y piano) |
| La letra con el minuto de cada verso | [letra-sincronizada](skills/letra-sincronizada/SKILL.md) | `letra.lrc` y `letra.txt` |
| Un vídeo de karaoke | [video-karaoke](skills/video-karaoke/SKILL.md) | `karaoke.mp4`: verso actual en grande, los siguientes y cuenta atrás en las partes instrumentales |
| Cantarla en mi tono, o más lenta para estudiarla | [cambiar-tono](skills/cambiar-tono/SKILL.md) | La canción subida o bajada por semitonos, con y sin voz |
| La letra en papel para apuntar encima | [letras-pdf](skills/letras-pdf/SKILL.md) | PDF con una columna para notas; varias canciones en un cancionero |
| Saber tono, tempo y acordes | [analizar-cancion](skills/analizar-cancion/SKILL.md) | `analisis.md`: BPM, tonalidad probable y acordes compás a compás |
| La partitura de la voz o de un instrumento | [partituras](skills/partituras/SKILL.md) | Guía: qué pista subir a qué servicio y cómo corregirla en MuseScore |
| Unir dos canciones en una pista de ensayo | [montar-medley](skills/montar-medley/SKILL.md) | Método y un ejemplo resuelto (Entre dos aguas × Two Shoes) |

## Puesta en marcha

1. **Instala lo necesario** (Python, ffmpeg, Deno y las librerías): sigue [docs/instalacion.md](docs/instalacion.md). Es media hora, una sola vez.
2. **Comprueba** que está todo:
   ```bash
   python comprobar.py
   ```
3. **Elige cómo usarlo**:
   - Con un asistente de IA: [docs/uso-con-asistentes.md](docs/uso-con-asistentes.md).
   - A mano: sigue leyendo.

En Claude Code se instala como plugin con una línea: `/plugin install karaokizador --marketplace dev-intia/karaokizador`.

## Un ejemplo completo, a mano

Quiero cantar *Two Shoes*, de The Cat Empire, un tono más alta, con la letra impresa. Desde la carpeta del repositorio:

```bash
# 1. Descargar y separar (de 3 a 10 minutos)
python skills/separar-pistas/scripts/separar.py "The Cat Empire Two Shoes" --nombre "The Cat Empire - Two Shoes"

# 2. La letra con sus tiempos
python skills/letra-sincronizada/scripts/letra.py "~/Karaokizador/The Cat Empire - Two Shoes"

# 3. El vídeo de karaoke, en el tono original
python skills/video-karaoke/scripts/karaoke.py "~/Karaokizador/The Cat Empire - Two Shoes"

# 4. Un tono arriba (2 semitonos)
python skills/cambiar-tono/scripts/transponer.py "~/Karaokizador/The Cat Empire - Two Shoes" --semitonos 2

# 5. La letra en PDF
python skills/letras-pdf/scripts/letras_pdf.py "~/Karaokizador/The Cat Empire - Two Shoes" --pie "Clase de canto"
```

En Mac y Linux escribe `python3` en lugar de `python`. Cada script explica sus opciones con `--help`.

## Dónde queda todo

Cada canción tiene su carpeta dentro de `Karaokizador`, en tu carpeta de usuario (`C:\Users\TuNombre\Karaokizador` en Windows):

```
Karaokizador/
└── The Cat Empire - Two Shoes/
    ├── original.mp3          la canción completa
    ├── sin_voz.mp3           para cantar encima
    ├── pistas/               vocals.mp3, drums.mp3, bass.mp3, other.mp3
    ├── letra.lrc             la letra con tiempos
    ├── letra.txt             la letra sin tiempos (se puede corregir a mano)
    ├── letra.pdf             para imprimir
    ├── karaoke.mp4           el vídeo
    ├── analisis.md           tempo, tono y acordes
    └── tono_+2/              la misma canción un tono arriba
```

Para guardarlas en otro sitio, define la variable de entorno `KARAOKIZADOR_DIR` con la carpeta que quieras.

## Lo que conviene saber

- **Es lento sin tarjeta gráfica.** Separar una canción tarda de 3 a 10 minutos; transcribir una letra con Whisper, más. El resto son segundos.
- **La letra puede ir desplazada.** Si la letra encontrada se hizo para otra versión de la canción, los versos saldrán antes o después de tiempo. Se corrige con `--desfase` al hacer el vídeo: está explicado en [video-karaoke](skills/video-karaoke/SKILL.md).
- **El análisis de acordes es orientativo.** Acierta el tempo y da una buena pista de la rueda de acordes, pero hay que comprobarlo tocando.
- **La separación no es perfecta.** En la pista sin voz pueden quedar restos de coros, y en la de voz, algo de instrumentos.

## Uso responsable

Las canciones y sus letras tienen derechos de autor. Estas herramientas son para **estudiar, ensayar y dar clase**: no publiques ni repartas las pistas, los vídeos ni las letras que saques con ellas. Este repositorio no contiene ninguna canción ni letra, y su `.gitignore` impide subir audio por descuido.

## Programas en los que se apoya

[yt-dlp](https://github.com/yt-dlp/yt-dlp) (descarga), [Demucs](https://github.com/adefossez/demucs) (separación de pistas), [ffmpeg](https://ffmpeg.org) con Rubber Band (audio, vídeo y cambio de tono), [LRCLIB](https://lrclib.net) (letras sincronizadas), [stable-ts](https://github.com/jianfch/stable-ts) sobre Whisper (transcripción), [librosa](https://librosa.org) (análisis) y [ReportLab](https://www.reportlab.com) (PDF).

## Licencia

El código y la documentación de este repositorio se publican con licencia [MIT](LICENSE): puedes usarlos, copiarlos y adaptarlos. La licencia cubre solo estas herramientas, no las canciones ni las letras que proceses con ellas.
