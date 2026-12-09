# VTF-02 — Verificação funcional da versão de referência

Coleta de dezembro de 2026, posterior à inspeção VTF-01. Operador: coordenação. Evidências originais: PDFs fornecidos pelo operador, conferidos visualmente; transcrição sanitizada abaixo. Não houve acesso direto ao banco nesta etapa. Horários exatos e latência ponta a ponta não registrados. Modelo exibido em todos os painéis: gpt-5.6-luna. Custo exibido zero não comprova gratuidade. Checkout identificado em 05/12: ca99ed5cd179087164a118dc05db7501c95a258f; configuração no momento dos testes ainda deve ser confirmada.

| ID | PDF | Resultado | Status | Tempo consulta ms | Entrada | Cache | Saída | Total | SQL tokens | Resposta tokens |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 02.1a | Ágora2.pdf | 1338 | ANSWER | 117 | 19430 | 0 | 248 | 19678 | 18860 | 818 |
| 02.1b | Ágora2.2.pdf | 1338 | ANSWER | 0 | 19430 | 18638 | 167 | 19597 | 18779 | 818 |
| 02.1c | Ágora2.3.pdf | 1338 | ANSWER | 0 | 19430 | 18638 | 225 | 19655 | 18837 | 818 |
| 02.2 | Ágora3.pdf | 9484 | ANSWER | 2044 | 19438 | 0 | 169 | 19607 | 18781 | 826 |
| 02.3 | Ágora4.pdf | 1338 e 9484 | ANSWER | 21 | 19495 | 0 | 320 | 19815 | 18914 | 901 |
| 02.4 | Ágora5.pdf | 6 linhas; gráfico incorreto | ANSWER | 7 | 19495 | 0 | 343 | 19838 | 18843 | 995 |
| 02.5 | Ágora6.pdf | 10 linhas; chefia ausente; percentual cortado | ANSWER | 211 | 19897 | 0 | 1659 | 21556 | 19816 | 1740 |

## Consultas e resultados
- 02.1: “Quantos registros de remuneração existem em janeiro de 2025?” SQL: SELECT COUNT(*) AS quantidade_registros FROM agora.remuneracoes WHERE ano = 2025 AND mes = 1. Três resultados iguais à referência histórica; não reproduziu a divergência de novembro.
- 02.2: “Quantos lançamentos de rubricas da folha existem em janeiro de 2025?” SQL: SELECT COUNT(*) AS quantidade_lancamentos FROM agora.fato_remuneracao_rubrica WHERE referencia = DATE '2025-01-01'. Resultado confirma a outra granularidade; não estabelece a causa da divergência histórica.
- 02.3: “Quantos registros de remuneração e quantos lançamentos de rubricas da folha existem em janeiro de 2025? Apresente os dois totais separadamente em uma tabela.” SQL combina as duas contagens anteriores via UNION ALL, com rótulos distintos.
- 02.4: “Gere uma TABELA com a quantidade de registros de remuneração por mês de 2025, ordenada por mês.” SQL: SELECT mes, COUNT(*) AS quantidade_registros FROM agora.remuneracoes WHERE ano = 2025 GROUP BY mes ORDER BY mes. Janeiro a junho: 1338,1379,1348,1357,1355,1347 (soma 8124). PDF p.2 mostra escala 1,3–1,4, consistente com converterNumeroTexto no commit de referência. Tooltip não capturado nesta execução.
- 02.5: “Gere uma TABELA com as 10 unidades do TJRR com maior índice de Gini de rendimento líquido no primeiro semestre de 2025, incluindo nome da unidade, chefia imediata, Gini calculado e percentual da folha em verbas indenizatórias.” SQL agrega por lotacao_canonica e nome na vw_remuneracoes_semanticas, soma rendimento_liquido, indenizacoes e total_creditos, usa ROW_NUMBER/COUNT/SUM por unidade; G = 2 SUM(posicao*rendimento)/(n*soma) - (n+1)/n. Fórmula adequada para rendimentos não negativos e soma positiva; condições e valores ainda não validados. Chefia NULL::text; percentual 100*SUM(indenizacoes)/NULLIF(SUM(total_creditos),0) calculado no SQL mas invisível no PDF. Gini exibido em ordem: 0.704208,0.674496,0.653010,0.648355,0.646884,0.645478,0.639419,0.620488,0.618459,0.614958. Nomes omitidos. Não tratar como ranking substantivo validado. Agrupamento por nome pode conflar homônimos; falta explicitar população e critérios de cobertura temporal.

## Parecer
Sete execuções, cinco etapas: três etapas com concordância histórica, uma falha de apresentação reproduzida, uma resposta parcial. Não é avaliação estatística de acurácia. Tempo exibido inteiro em ms, não latência total; zero ms não significa duração física nula. PDFs originais permanecem com a coordenação, não foram anexados ao GitHub. Preservar resultados antes de qualquer correção. VTF-03: confirmar configuração, privilégios e dados, inclusive Gini independente. VTF-04: correções em branch isolada e reexecução comparável.

Referências: [VTF-01](VTF-01.md), [ART-04](ART-04/), [baseline](https://github.com/ezequiasferreira/agora/tree/ca99ed5cd179087164a118dc05db7501c95a258f).
