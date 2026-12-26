---
name: separar-pistas
description: Descarga una canción de YouTube (por enlace o buscando «artista título») o toma un archivo de audio, y la separa en pistas con Demucs (voz, batería, bajo y resto; con --seis también guitarra y piano). Deja además la pista sin voz para cantar encima. Usar cuando pidan «separa esta canción», «trocea esta canción», «saca los stems», «quita la voz», «hazme la pista sin voz», «descarga y separa» o pasen un enlace de YouTube de una canción.
---

# Separar pistas

Es el primer paso de casi todo: crea la carpeta de la canción que usan las demás skills.

## Antes de empezar

- Usa el Python del usuario (`python` en Windows, `python3` en Mac y Linux). Las rutas `scripts/…` son relativas a la carpeta de esta skill.
- Cada canción vive en su carpeta, `<base>/<Artista - Título>/`. `<base>` es `~/Karaokizador`, salvo que exista la variable de entorno `KARAOKIZADOR_DIR`.
- Si falta un programa o una librería, el script lo dice. La instalación está en `docs/instalacion.md` del repositorio.

## Cómo se usa

```bash
python scripts/separar.py "<enlace de YouTube | artista y título | archivo de audio>" --nombre "Artista - Título"
```

- `--nombre "Artista - Título"`: nombre de la carpeta. **Ponlo siempre con ese formato**: la skill `letra-sincronizada` saca de ahí el artista y el título. Sin `--nombre` se usa el título del vídeo, que suele traer ruido («Official Video», «Remastered»…).
- `--seis`: separa también guitarra y piano (modelo `htdemucs_6s`). Esas dos pistas salen con menos calidad; úsalo solo si las piden.
- `--modelo htdemucs`: modelo rápido, para probar. Por defecto se usa `htdemucs_ft`, el de más calidad.
- `--base CARPETA`: otra carpeta donde guardar las canciones.

Si le das texto que no es un enlace ni un archivo, busca en YouTube y coge el primer resultado: dile al usuario qué vídeo ha cogido (el script imprime el título) por si no es la versión que quería.

## Qué deja

```
<base>/<Artista - Título>/
├── original.mp3      la canción completa
├── sin_voz.mp3       todo menos la voz
└── pistas/
    ├── vocals.mp3    voz
    ├── drums.mp3     batería
    ├── bass.mp3      bajo
    └── other.mp3     resto (guitarras, teclados, vientos…)
```

## A tener en cuenta

- Sin tarjeta gráfica tarda entre 3 y 10 minutos por canción. La primera vez descarga el modelo (más de 300 MB). Lánzalo y espera: no lo repitas ni lo cortes.
- Si un paso ya está hecho, no lo repite. Para rehacer una canción, borra su carpeta.
- Si falla la descarga (error 403, «No supported JavaScript runtime»), casi siempre es que `yt-dlp` se ha quedado viejo: `python -m pip install -U "yt-dlp[default]"` y vuelve a probar. YouTube pide además Deno o Node instalados (ver `docs/instalacion.md`).
- Las pistas son para estudiar y ensayar. No las publiques ni las repartas.
- Varias canciones: una llamada por canción, una detrás de otra (en paralelo se pelean por la memoria).
