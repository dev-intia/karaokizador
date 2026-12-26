# Medley Entre dos aguas × Two Shoes (pista de ensayo)

Ejemplo real, hecho en diciembre de 2026 para una clase de canto.

## La idea
Las dos canciones comparten la cadencia andaluza **Em – D – C – B7**, a un compás por acorde:
- **Entre dos aguas**: la base de 90 BPM está en Mi menor. La rumba hace Am – Bm – Am – B7 y después viene la cadencia.
- **Two Shoes**: el original está en Re menor. Subida un tono queda en Mi menor, y su solo hace la misma cadencia.

Armónicamente encajan sin más. El problema era el tempo (90 frente a unos 113 BPM), y se resuelve **acelerando la cadencia durante 8 compases**.

## Estructura (dura 7:16)

| Minuto | Compases | Qué suena | BPM |
|---|---|---|---|
| 0:00 | – | Entrada de la base | 90 |
| 0:04 | 1–52 | Rumba: 13 vueltas de Am – Bm – Am – B7 | 90 |
| 2:23 | 53 | B7 que se corta: dos tiempos sonando, se apaga en el tercero y el cuarto en silencio | 90 |
| 2:25 | 54 | B7 sonando | 90 |
| 2:28 | 55–62 | Cadencia Em – D – C – B7, dos vueltas | 90 |
| 2:49 | 63–70 | La misma cadencia acelerando, dos vueltas | 90 → 113 |
| 3:08 | 71–73 | Intro de Two Shoes: tres compases para pasar de la guitarra a la voz | 113 |
| 3:15 | 74 | Entra la voz, «One day…» | 113 |
| ≈ 5:06 | – | Solo de Two Shoes sobre la misma cadencia: sitio para una falseta de Paco | ≈ 113 |

## Qué se entregó
- Vídeo guía con acordes, compás, BPM y letra.
- Medley sin voz con clic en la transición (compases 53–54, la subida y la intro de Two Shoes).
- Medley sin voz, limpio.
- Medley con voz, de referencia.

## Cómo está hecho
- Two Shoes sale de las pistas separadas con Demucs. Bajo, instrumentos y voz suben 2 semitonos; la batería no se transpone.
- En la subida, la batería se recoloca por semicorcheas y la armonía se comprime sin cambiar de tono.
- El compás 54 es el que va justo antes de la cadencia en la base original, así que el paso del 54 al 55 es audio seguido.
- Acordes, pulso y uniones están comprobados midiendo el audio, no de oído.
- Scripts: `medley_mezcla.py` y `medley_video.py`, en esta carpeta.

## Versiones
1. 32 compases de rumba: se quedaba corta.
2. 56 compases: sobraban.
3. **52 compases + corte en B7 (53) + B7 (54)**: la actual.

## Lo que se aprendió
- Hicieron falta tres versiones para dar con la duración de la primera parte (32 compases se quedaban cortos y 56 sobraban; se quedó en 52 más un compás de corte). Conviene acordar la estructura en compases antes de mezclar.
- El tempo de Two Shoes no es fijo: oscila entre 110 y 116 BPM. Para grabar encima con metrónomo, el mapa de tempo tiene que seguir a la grabación.
