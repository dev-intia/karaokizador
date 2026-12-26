---
name: video-karaoke
description: Hace un vídeo de karaoke (.mp4) de una canción con su pista sin voz y la letra sincronizada. Muestra el verso actual en grande, los dos siguientes, el anterior y una cuenta atrás en las partes instrumentales; opcionalmente colorea palabra a palabra. Usar cuando pidan «hazme el karaoke», «vídeo karaoke», «karaokiza esta canción», «vídeo con la letra» o «la letra va adelantada/atrasada».
---

# Vídeo karaoke

Necesita en la carpeta de la canción `sin_voz.mp3` (skill `separar-pistas`) y `letra.lrc` (skill `letra-sincronizada`). Si falta alguna, hazla antes.

## Antes de empezar

- Usa el Python del usuario (`python` en Windows, `python3` en Mac y Linux). Las rutas `scripts/…` son relativas a la carpeta de esta skill.
- Cada canción vive en su carpeta, `<base>/<Artista - Título>/`. `<base>` es `~/Karaokizador`, salvo que exista la variable de entorno `KARAOKIZADOR_DIR`.
- Si falta un programa o una librería, el script lo dice. La instalación está en `docs/instalacion.md` del repositorio.

## Cómo se usa

```bash
python scripts/karaoke.py "<carpeta de la canción>"
```

Opciones:

- `--desfase SEGUNDOS`: mueve toda la letra. **Positivo la retrasa, negativo la adelanta.** Ejemplo: si los versos aparecen 2 segundos antes de que se canten, `--desfase 2`.
- `--audio original.mp3`: vídeo con la voz original (para aprenderse la canción). Por defecto, `sin_voz.mp3`.
- `--titulo "Two Shoes · The Cat Empire"`: texto de la cabecera.
- `--palabras`: colorea palabra a palabra. Necesita `letra_palabras.json` (letra hecha con `--transcribir`).
- `--salida nombre.mp4`: para no pisar un vídeo anterior.
- Para otro tono: `--audio "tono_+2/sin_voz.mp3" --letra "tono_+2/letra.lrc" --salida "tono_+2/karaoke.mp4"` (skill `cambiar-tono`).

## Comprobar que la letra va a tiempo

Hazlo siempre que la skill de la letra haya avisado de una diferencia de duración, o que el usuario diga que va mal:

1. Pide al usuario que mire el primer verso, uno de la mitad y uno del final, con `--audio original.mp3` se ve más claro.
2. Si todo va desplazado lo mismo, repite con `--desfase`.
3. Si al principio va bien y luego se descoloca, la letra es de otra versión (le falta o le sobra un trozo). Prueba otra versión de LRCLIB (`letra.py --rehacer --elige N`) o corrige los tiempos en `letra.lrc`.

El vídeo se rehace en menos de un minuto, así que ajustar a base de pruebas es razonable.

## Qué deja

`karaoke.mp4` (1920×1080, se ve bien en tele, proyector y móvil) y `karaoke.ass` (los subtítulos, editables con Aegisub).
