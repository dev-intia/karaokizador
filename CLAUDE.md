@AGENTS.md

## Solo para Claude Code

- Las skills de `skills/` no se cargan solas al abrir este repositorio (Claude Code busca en `.claude/skills/` y en los plugins instalados). Si no aparecen en tu lista de skills, lee el `SKILL.md` de la carpeta correspondiente y ejecuta su script directamente: funciona igual.
- El repositorio es también un plugin (`.claude-plugin/`): quien lo instale con `/plugin install` las tendrá disponibles en cualquier carpeta.
- Separar pistas y transcribir con Whisper son órdenes largas: lánzalas en segundo plano o con un tiempo de espera amplio (10 minutos o más).
