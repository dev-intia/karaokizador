---
name: letras-pdf
description: Hace un PDF de la letra de una o varias canciones, listo para imprimir, con una columna en blanco a la derecha para apuntar respiraciones, dinámicas y correcciones del profesor. Puede juntar varias canciones en un solo cancionero. Usar cuando pidan «imprime la letra», «PDF de la letra», «hoja de letra para clase», «cancionero» o «letras para apuntar».
---

# Letras en PDF

Necesita `letra.txt` o `letra.lrc` en la carpeta de cada canción (skill `letra-sincronizada`).

## Antes de empezar

- Usa el Python del usuario (`python` en Windows, `python3` en Mac y Linux). Las rutas `scripts/…` son relativas a la carpeta de esta skill.
- Cada canción vive en su carpeta, `<base>/<Artista - Título>/`. `<base>` es `~/Karaokizador`, salvo que exista la variable de entorno `KARAOKIZADOR_DIR`.
- Si falta un programa o una librería, el script lo dice. La instalación está en `docs/instalacion.md` del repositorio.

## Cómo se usa

```bash
python scripts/letras_pdf.py "<carpeta canción 1>" "<carpeta canción 2>" --juntar "<base>/cancionero.pdf" --pie "Clase de canto"
```

- Una o varias carpetas. Deja `letra.pdf` dentro de cada una.
- `--juntar ARCHIVO.pdf`: además, un único PDF con todas, en el orden dado (el del repertorio).
- `--pie "texto"`: línea pequeña bajo el título (grupo, clase, fecha, tono).

## A tener en cuenta

- El título de cada hoja es el nombre de la carpeta.
- Usa `letra.txt` si existe (respeta las estrofas); si no, `letra.lrc`. Para cambiar el reparto en estrofas, edita `letra.txt`: una línea en blanco entre estrofas.
- Antes de imprimir un cancionero entero, repasa la letra con el usuario: las de LRCLIB y, sobre todo, las de Whisper traen erratas.
- Tamaño A4. Cada página lleva número «canción.página».
