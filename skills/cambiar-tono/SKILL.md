---
name: cambiar-tono
description: Sube o baja el tono de una canción por semitonos, y opcionalmente la hace más lenta o más rápida, sin deformar la voz. Si hay pistas separadas, la batería no se transpone y el resultado suena natural. Usar cuando pidan «sube un tono», «bájala medio tono», «me queda alta/grave», «ponla en mi tono», «transpón la canción», «ponla más lenta para estudiarla» o «cambia el tempo».
---

# Cambiar tono (y tempo)

Necesita la carpeta de la canción, mejor con las pistas separadas (skill `separar-pistas`).

## Antes de empezar

- Usa el Python del usuario (`python` en Windows, `python3` en Mac y Linux). Las rutas `scripts/…` son relativas a la carpeta de esta skill.
- Cada canción vive en su carpeta, `<base>/<Artista - Título>/`. `<base>` es `~/Karaokizador`, salvo que exista la variable de entorno `KARAOKIZADOR_DIR`.
- Si falta un programa o una librería, el script lo dice. La instalación está en `docs/instalacion.md` del repositorio.

## Cómo se usa

```bash
python scripts/transponer.py "<carpeta de la canción>" --semitonos 2
```

- `--semitonos N`: `2` = un tono arriba; `-1` = medio tono abajo; `-3` = tono y medio abajo. Admite decimales para afinar (`0.5` = un cuarto de tono).
- `--tempo F`: `0.9` = un 10 % más lenta; `0.75` para estudiar un pasaje; `1.1` = más rápida. Se puede combinar con `--semitonos` o usar solo.

## Qué deja

Una subcarpeta con el cambio en el nombre, por ejemplo `tono_+2/` o `tono_-1_tempo_0.9/`:

- `sin_voz.mp3` y `con_voz.mp3`
- `letra.lrc`, con los tiempos ya corregidos si cambió el tempo

Para el vídeo en ese tono, el script imprime la orden exacta de la skill `video-karaoke`.

## Cómo elegir el cambio

- Si el usuario dice «me queda alta», prueba `-2`; «me queda grave», `+2`. Hazle dos o tres versiones (por ejemplo `-1`, `-2`, `-3`) y que cante encima: decide el oído, no la teoría.
- Si canta una octava por debajo o por encima del original, a veces conviene subir o bajar 4 o 5 semitonos en vez de 1 o 2.
- Di siempre el tono resultante si se conoce el original (Re menor + 2 semitonos = Mi menor), para quien toque un instrumento.
- Más de 3 o 4 semitonos empieza a sonar artificial, sobre todo la voz.
