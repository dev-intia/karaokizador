---
name: letra-sincronizada
description: Consigue la letra de una canción con el minuto de cada verso (archivo .lrc). La busca en LRCLIB; si no está, la saca de la pista de voz con Whisper, o coloca en el tiempo una letra escrita a mano. Usar cuando pidan «busca la letra», «letra sincronizada», «sincroniza la letra», «saca la letra de la canción», «transcribe la letra» o antes de hacer un vídeo de karaoke o un PDF de letras.
---

# Letra sincronizada

Necesita la carpeta de la canción (skill `separar-pistas`).

## Antes de empezar

- Usa el Python del usuario (`python` en Windows, `python3` en Mac y Linux). Las rutas `scripts/…` son relativas a la carpeta de esta skill.
- Cada canción vive en su carpeta, `<base>/<Artista - Título>/`. `<base>` es `~/Karaokizador`, salvo que exista la variable de entorno `KARAOKIZADOR_DIR`.
- Si falta un programa o una librería, el script lo dice. La instalación está en `docs/instalacion.md` del repositorio.

## Cómo se usa

**1. Primero, LRCLIB** (rápido, gratis, sin cuenta; solo envía artista y título):

```bash
python scripts/letra.py "<carpeta de la canción>"
```

- Saca artista y título del nombre de la carpeta («Artista - Título»). Si no, pásalos con `--artista` y `--titulo`.
- Imprime las versiones que hay y elige la de duración más parecida a `original.mp3`. Para usar otra: `--rehacer --elige N`.
- **Lee el aviso de duración.** Si la letra se hizo para una versión de otra duración (directo, edición de radio, otra intro), irá desplazada. Se corrige al hacer el vídeo con `--desfase` (skill `video-karaoke`).

**2. Si LRCLIB no la tiene**, Whisper sobre la pista de voz:

```bash
python scripts/letra.py "<carpeta de la canción>" --transcribir --idioma es
```

- Si en la carpeta hay un `letra.txt` con la letra correcta (un verso por línea, estrofas separadas por una línea en blanco), no transcribe: **coloca esa letra en el tiempo**. Sale mucho mejor que dejar que Whisper adivine la letra, así que, si puedes, consigue antes la letra y guárdala en `letra.txt`.
- Sin `letra.txt`, transcribe lo que entiende. Avisa al usuario de que hay que repasarla.
- `--idioma`: `es`, `en`, `ca`, `fr`… `--modelo medium` va el doble de rápido y algo peor.
- Sin tarjeta gráfica tarda varias veces la duración de la canción. La primera vez descarga el modelo (unos 3 GB con `large-v2`).

## Qué deja

- `letra.lrc`: `[01:23.45] verso`. Una marca sin texto es un silencio.
- `letra.txt`: la letra sin tiempos, por estrofas (si ya existía, no la toca).
- `letra_palabras.json`: solo con `--transcribir`; el tiempo de cada palabra, para el karaoke palabra a palabra.

## A tener en cuenta

- `letra.lrc` y `letra.txt` son texto: se pueden corregir a mano (una errata, un verso que falta, un tiempo).
- No inventes versos ni «arregles» la letra de memoria: si dudas, pregunta al usuario.
- Las letras tienen derechos de autor: son para uso personal, no para publicarlas.
