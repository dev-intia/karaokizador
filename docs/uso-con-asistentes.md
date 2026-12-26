# Uso con asistentes de IA

Las herramientas son **skills**: cada carpeta de `skills/` tiene un `SKILL.md` que le explica al asistente cuándo usarla y cómo, y un programa en Python que hace el trabajo. El formato es el estándar abierto de *Agent Skills*, así que sirven para cualquier asistente que pueda leer archivos y ejecutar órdenes en tu ordenador.

Antes de nada, haz la [instalación](instalacion.md).

## Cualquier asistente (Claude Code, Codex, Gemini CLI, Cursor, Copilot…)

Abre el asistente **en la carpeta de este repositorio** y pide lo que quieras con tus palabras. El archivo `AGENTS.md` de la raíz le indica dónde están las skills (Claude Code lee `CLAUDE.md`, que apunta al mismo sitio).

Ejemplos de lo que puedes pedir:

- «Separa *La flaca* de Jarabe de Palo y hazme el vídeo de karaoke.»
- «Me queda alta: bájala un tono y medio y rehaz el karaoke.»
- «La letra va un par de segundos adelantada, corrígelo.»
- «¿En qué tono está y qué acordes lleva el estribillo?»
- «Hazme un cancionero en PDF con estas cinco canciones para la clase del jueves.»
- «Ponme el estribillo al 80 % de velocidad para estudiarlo.»

Si tu asistente no lee `AGENTS.md` por sí solo, díselo al empezar: «lee AGENTS.md y las skills de la carpeta skills».

## Claude Code: tenerlas siempre a mano

Para usar las skills desde cualquier carpeta, sin abrir este repositorio:

**Como plugin** (se actualiza con el repositorio). Dentro de Claude Code:

```
/plugin install karaokizador --marketplace dev-intia/karaokizador
```

En versiones antiguas de Claude Code, en dos pasos: `/plugin marketplace add dev-intia/karaokizador` y después `/plugin install karaokizador@karaokizador`.

**O copiándolas** a tu carpeta personal de skills:

- Windows (PowerShell): `Copy-Item -Recurse skills\* $HOME\.claude\skills\`
- Mac y Linux: `mkdir -p ~/.claude/skills && cp -r skills/* ~/.claude/skills/`

## Otros asistentes: instalarlas de forma permanente

Copia las carpetas de `skills/` a la carpeta de skills de tu asistente (en Codex y otros que siguen el estándar, `~/.agents/skills/`). Consulta su documentación: el nombre de la carpeta cambia de uno a otro, el contenido es el mismo.

## Asistentes de chat sin acceso a tu ordenador

ChatGPT, Gemini o Claude en el navegador no pueden ejecutar programas en tu ordenador. Aun así te pueden ayudar: pégales el `SKILL.md` de la skill que te interese y pídeles que te digan qué orden escribir en la terminal para tu caso.

## Qué esperar del asistente

- Separar una canción tarda minutos: es normal que el asistente se quede esperando.
- Antes de imprimir o de dar un vídeo por bueno, revisa tú la letra y que vaya a tiempo. El asistente no oye la canción.
- El asistente debería decirte qué vídeo de YouTube ha descargado. Si no es la versión que querías, pásale el enlace exacto.
