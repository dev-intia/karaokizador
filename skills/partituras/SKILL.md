---
name: partituras
description: Guía para sacar partituras o tablaturas de una canción a partir de sus pistas separadas, con servicios de transcripción automática (Klangio, Songscription) y MuseScore para corregirlas. No transcribe por sí misma - explica qué pista subir a qué herramienta, qué formato pedir y cómo revisarlo. Usar cuando pidan «saca la partitura», «partitura de la voz», «tablatura del bajo», «transcribe la melodía» o «pásalo a MuseScore».
---

# Partituras a partir de las pistas

Esta skill no tiene programa: los servicios que transcriben bien son webs de pago y se usan a mano. Aquí está el camino y lo aprendido al probarlos.

## El camino

1. **Separa la canción** con la skill `separar-pistas`. Para guitarra o piano, con `--seis`.
2. **Sube cada pista por separado** al servicio de transcripción. Con la mezcla completa el resultado es mucho peor.
3. **Exporta en MusicXML** (y en PDF si solo se quiere leer). MusicXML es lo que abre MuseScore, Dorico o Sibelius; MIDI pierde la notación.
4. **Corrige en MuseScore** (gratis, https://musescore.org): tonalidad y compás primero, luego ritmo, luego notas. Escucha la partitura contra la pista original.
5. Si la quiere otro tono, transponla en MuseScore (Herramientas → Transportar), no vuelvas a transcribir.

## Qué pista con qué herramienta (Klangio)

Klangio (https://klang.io) tiene una aplicación por instrumento:

| Pista | Aplicación |
|---|---|
| `vocals` | Sing2Notes |
| `piano` | Piano2Notes |
| `guitar` | Guitar2Tabs |
| `drums` | Drum2Notes |
| `other` con vientos | Wind2Notes |
| `bass` | No hay una propia: probar Guitar2Tabs o la transcripción general |

Songscription (https://www.songscription.ai) es una sola aplicación para todo, con vista de teclado (piano roll) sincronizada con la grabación, que va muy bien para revisar nota a nota.

## Lo que hay que saber antes de pagar

Comprobado en noviembre de 2026; los planes cambian, míralo en su web:

- **Los planes gratis solo sirven para probar**: transcriben los primeros 30 segundos y, como mucho, dejan bajar un PDF. Sin MusicXML no se puede seguir hacia MuseScore.
- Klangio tiene pago por canción suelta y suscripción mensual con decenas de transcripciones. Si cada pista cuenta como una transcripción, cinco canciones con todas sus pistas caben en un mes de suscripción: compensa pagar un mes y hacerlo todo de golpe.
- Klangio tiene API de pago; Songscription no tiene.
- Al subir un audio hay que confirmar que se tienen los derechos para transcribirlo. Es responsabilidad de quien lo sube: uso privado, para estudiar y ensayar.

## Qué esperar

- La voz y el bajo (una nota a la vez) salen razonablemente bien. Los vientos mezclados en `other` y los acordes de guitarra, bastante peor.
- Fallos típicos: ritmos con demasiadas figuras con puntillo (cuantización), armadura equivocada, octava equivocada en el bajo. Comprueba tonalidad y tempo con la skill `analizar-cancion` antes de fiarte.
- La transcripción automática es un borrador que ahorra tiempo, no una partitura acabada. Dilo así al usuario.
