# __NOME__

## Contexto
Descreva aqui o objetivo do projeto.

## Convenções
- Idioma: português
- Dados locais ficam em `data/` (não versionados)

## Memória / Decisões
Registre aqui decisões importantes e aprendizados. Atualize sempre que algo relevante for decidido.

## Skills do projeto
Ficam em `.claude/skills/<nome>/SKILL.md`. Inclusa: `anotar` (anotações em SQLite local, `data/notas.db`). `convencoes` (consulta ao Mediador, SQLite `data/convencoes.db`, análise e comparação de PDFs).

## Resumo padrão de convenção para o cliente
Ao receber o PDF de qualquer convenção/acordo coletivo, gerar resumo em tabela
(Tema | O que diz | Cláusula) com exatamente estes temas, nesta ordem (mais a linha 3a quando existir):
1. Vigência e data-base
2. Piso salarial (todas as faixas/funções e a data de início)
3. Reajuste (percentual, tabela proporcional, base da próxima revisão)
3a. Adicional por tempo de serviço (quinquênio, triênio, prêmio por tempo de serviço): SEMPRE incluir como linha própria da tabela, logo após o Reajuste, quando a convenção tiver (percentuais, base de cálculo, limites, natureza). Se não houver, omitir a linha.
4. Vale-refeição ou alimentação (valores, municípios, natureza, proporcionalidade)
5. Vale-transporte
6. Seguro de vida em grupo
7. Estabilidade da gestante
8. Jornada (horas extras, adicional noturno, limites de horário, repouso)
8a. Compensação de jornada (linha própria, SEMPRE, logo após Jornada): como fica a compensação/banco de horas; o que pode (acordo individual, termo de adesão, acordo coletivo com sindicato); quantidade de funcionários exigida ou limite por porte do estabelecimento ("não há limite" quando o texto não trouxer); e exceções. Só citar banco de horas se o texto trouxer regras.
9. Contribuição negocial dos empregados (valor, parcelas, meses de desconto, oposição)
Regras: citar sempre o nº da cláusula; conferir valores por extenso x numéricos e
apontar divergências; se o tema não existir no PDF, escrever "Não consta". Se
houver cláusulas relevantes além desses temas (ex.: contribuição patronal), listar em "Outros pontos".
Relatório ao cliente: seguir o padrão visual da ata da Analyse (logo da empresa).
Relatórios em PDF: sempre salvar em `~/Downloads` (padrão do `relatorio.py`) e, em sessão na nuvem, também enviar o arquivo ao usuário.
Pontos de atenção: NUNCA incluir no PDF nem no Excel (regra vigente desde 26/10/2026, substitui a pergunta anterior). Apresentar os pontos de atenção apenas na resposta no chat, depois de entregar os arquivos, sem perguntar.
Ausências: se um tema do modelo não existir na convenção, OMITIR a linha. Nunca escrever "Não consta" nem frases de ausência (ex.: "não há limite"). Informação relacionada que exista (ex.: auxílio funeral no lugar de seguro de vida, estabilidades) vai em "Outros pontos relevantes". Observações sobre lacunas do texto (ex.: cláusula citada e ausente) vão só no chat.
