---
name: conhecimento
description: Base de conhecimento local do projeto (SQLite FTS5 em data/conhecimento.db). Use para guardar documentos/arquivos de referência, buscar informações neles por relevância e citar a fonte. Use quando o usuário pedir para adicionar um documento à base, consultar a base, "o que temos sobre X" ou atualizar/remover uma fonte.
---

# Base de conhecimento

Documentos de referência (PDF, md, txt, código, csv, etc.) divididos em trechos e indexados localmente em `data/conhecimento.db`. Nada sai do computador. Complementa a skill `anotar` (anotações curtas/decisões).

## Como usar (a partir da raiz do projeto)

```bash
B=.claude/skills/conhecimento/scripts/base.py
python3 $B add caminho/arquivo.md [outro.txt pasta/] [--tag contrato]   # indexa (pasta = recursivo); reindexa se já existir
python3 $B add-texto "titulo" "conteúdo livre" [--tag faq]
python3 $B search "termos da busca" [--tag x] [--limit 5]
python3 $B list                      # fontes indexadas
python3 $B remove caminho/arquivo.md # remove uma fonte
```

## Regras

- Antes de responder perguntas sobre material já indexado, rode `search` e baseie a resposta nos trechos, citando a fonte (`arquivo#trecho`). Se nada relevante for encontrado, diga isso.
- Sem resultado? Tente sinônimos/termos mais curtos; a busca é por palavras (prefixos funcionam: `contrat*`).
- Fatos curtos e decisões → `anotar`; documentos e textos longos → `conhecimento`.
- Nunca edite o banco diretamente; use apenas o script. PDF é lido direto (precisa de `pdftotext`/poppler ou `pip install pypdf`); cada trecho traz `[p. N]` com a página — cite-a. PDF escaneado (sem texto) precisa de OCR antes (`ocrmypdf`). Word: converta para texto/PDF antes.
