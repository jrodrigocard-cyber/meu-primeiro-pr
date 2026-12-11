# __NOME__

## Contexto
Descreva aqui o objetivo do projeto.

## Convenções
- Idioma: português
- Dados locais ficam em `data/` (não versionados)

## Memória / Decisões
Registre aqui decisões importantes e aprendizados. Atualize sempre que algo relevante for decidido.

## Skills do projeto
Ficam em `.claude/skills/<nome>/SKILL.md`. Inclusas:
- `anotar` — memória de fatos/decisões curtas (SQLite, `data/notas.db`).
- `conhecimento` — base de conhecimento: indexa documentos e busca por relevância (SQLite FTS5, `data/conhecimento.db`). Consulte-a antes de responder sobre material indexado e cite a fonte.
