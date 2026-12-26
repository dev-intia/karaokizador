---
name: analizar-cancion
description: Mide el tempo (BPM) de una canción y cómo varía, estima la tonalidad y saca los acordes cada medio compás con la nota del bajo, a partir de las pistas separadas. Usar cuando pregunten «¿en qué tono está?», «¿a qué tempo va?», «¿qué acordes tiene?», «saca los acordes», «analiza esta canción» o antes de montar un medley o grabar encima con metrónomo.
---

# Analizar canción

Necesita las pistas separadas (skill `separar-pistas`) y la librería `librosa`.

## Antes de empezar

- Usa el Python del usuario (`python` en Windows, `python3` en Mac y Linux). Las rutas `scripts/…` son relativas a la carpeta de esta skill.
- Cada canción vive en su carpeta, `<base>/<Artista - Título>/`. `<base>` es `~/Karaokizador`, salvo que exista la variable de entorno `KARAOKIZADOR_DIR`.
- Si falta un programa o una librería, el script lo dice. La instalación está en `docs/instalacion.md` del repositorio.

## Cómo se usa

```bash
python scripts/analizar.py "<carpeta de la canción>" --bpm 113
```

- `--bpm N`: tempo aproximado, si se sabe. Evita que el programa lo confunda con el doble o la mitad. Si el resultado sale el doble o la mitad de lo que marca el pie, repite con `--bpm`.
- `--compas 3`: para compases de 3 (vals). Por defecto, 4.

Deja `analisis.md` en la carpeta: tempo medio y por tramos, tonalidad más probable con dos alternativas, y una tabla de acordes (cada fila, 4 compases, con el minuto).

## Cómo leer el resultado (y contárselo al usuario)

- **Es una ayuda para el oído, no una partitura.** Preséntalo así y nunca como dato seguro.
- Solo distingue acordes mayores y menores: un Si7 sale como `B`, un Mim7 como `Em`.
- `G/D` significa acorde de Sol con Re en el bajo. Fíate más de las zonas donde acorde y bajo coinciden y se repiten.
- Busca el **patrón que se repite** (la rueda de acordes) en lugar de leer celda a celda: los acordes sueltos que rompen el patrón suelen ser errores.
- La tonalidad se confunde a menudo con su relativa o su vecina (Do mayor, La menor, Re menor comparten casi todas las notas). Decide por el acorde en el que descansa la canción.
- El primer compás se supone en el primer pulso detectado: la tabla puede ir corrida uno o dos pulsos respecto al compás real.
- Las grabaciones sin claqueta cambian de tempo (es normal ver 110-116 BPM en una misma canción). Para grabar encima con metrónomo hay que seguir ese mapa de tempo, no un valor fijo.
- Nombres: C = Do, D = Re, E = Mi, F = Fa, G = Sol, A = La, B = Si; `m` = menor; `#` = sostenido.
