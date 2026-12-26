---
name: montar-medley
description: Método para unir dos canciones en una pista de ensayo (medley) cuando comparten acordes - analizar las dos, igualar el tono, resolver el cambio de tempo con una transición acelerada, mezclar y hacer el vídeo guía con acordes y letra. Es una guía con un ejemplo real y sus scripts de referencia, no un programa de un solo paso. Usar cuando pidan «une estas dos canciones», «haz un medley», «enlaza X con Y» o «pista de ensayo con las dos».
---

# Montar un medley

Cada medley es distinto, así que aquí no hay un script que valga para todos: hay un método, un ejemplo resuelto (`referencia/ejemplo_entre_dos_aguas_two_shoes.md`) y los scripts con los que se hizo (`referencia/`), para adaptarlos. Requiere programar: es una skill para usar con un agente.

## Método

1. **Separa las dos canciones** (skill `separar-pistas`).
2. **Analiza las dos** (skill `analizar-cancion`): tono, tempo y rueda de acordes de cada una. Busca qué comparten: la misma rueda, el mismo acorde de reposo, una cadencia común.
3. **Iguala el tono** con la skill `cambiar-tono`, moviendo la canción que menos sufra (pocos semitonos; mejor mover la que no canta el usuario, o la que le quede cómoda).
4. **Decide la unión** con el usuario, en compases: en qué compás se sale de la primera, cuántos compases de transición, en qué compás se entra en la segunda. Escríbelo en una tabla (minuto, compases, qué suena, BPM) antes de programar nada.
5. **Resuelve el tempo**. Si son parecidos (menos de un 5 %), estira una de las dos. Si no, haz una transición: varios compases sobre la cadencia común acelerando o frenando poco a poco.
6. **Mezcla** e iguala el volumen de las dos partes (misma sonoridad, en LUFS) y pon un limitador al final.
7. **Entrega varias versiones**: sin voz con clic en la transición (para aprender la entrada), sin voz limpia, con voz de referencia, y un vídeo guía con acordes, compás, BPM y letra.
8. **Comprueba midiendo, no solo de oído**: que los ataques de la batería caen en el pulso previsto y que las uniones no hacen clic.

## Trucos que funcionaron

- En una transición con cambio de tempo, **la batería se recoloca por trozos** (cada semicorchea se mueve a su sitio nuevo, con un fundido de milisegundos) en vez de estirarla: así los golpes no se emborronan. La armonía sí se estira, sin cambiar de tono.
- **No se transpone la batería** al cambiar de tono.
- Corta siempre en un tiempo fuerte y une con un fundido muy corto (8 ms): no se oye y evita el clic.
- Un compás de «aire» (acorde tenido o silencio) antes de la transición ayuda a quien canta o toca a colocarse.
- Deja dos o tres compases de introducción de la segunda canción antes de que entre la voz.
- Guarda la estructura en un archivo de datos (tiempos de cada sección) y genera el vídeo guía a partir de él: si cambias la mezcla, el vídeo se rehace solo.
- Las grabaciones reales no van a tempo fijo: mide el pulso real de cada canción antes de cuadrar nada.

## Referencia

- `referencia/ejemplo_entre_dos_aguas_two_shoes.md`: el medley explicado, con su tabla de estructura.
- `referencia/medley_mezcla.py`: la mezcla (rejilla de pulsos, transición acelerada, niveles, clic).
- `referencia/medley_video.py`: el vídeo guía con acordes y letra.

Son los scripts tal como se usaron, con las rutas quitadas: sirven para leerlos y adaptarlos, no para ejecutarlos tal cual. Necesitan `numpy`, `librosa` y `soundfile`.
