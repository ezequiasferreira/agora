# VTF-04.3 — Dados estruturados para visualizações

Evidência: saída de terminal fornecida pelo operador, ambiente /opt/agora-homologacao, commit 1b7f6a6eaaa764c20d15323e4c4424577b4b8e21.

## Implementação
Commits 42e990f (contrato de visualização), 6988452 (endpoint /ask), 6786563 (frontend), 762c360 (testes API), 1b7f6a6 (testes frontend). Campo visualization preserva representação decimal e índices das colunas numéricas. Frontend prioriza os dados SQL para tabelas e séries; narrativa continua separada. Compatibilidade com respostas antigas preservada.

## Resultados
- Backend: Python 3.12.3, pytest 9.2.0, pluggy 1.7.0, AnyIO 4.14.2. 13 passed, 1 warning in 1.27s (8 segurança, 5 visualização). Aviso de depreciação CallSpec2.
- Frontend: 33 testes, 33 aprovados, 0 falhas/cancelados/ignorados, duração 524.826381 ms (24 conversão, 9 visualização).
- Total: 46/46 na suíte selecionada.

Testes cobrem serialização decimal e inteiros grandes, nulos, dimensões inconsistentes, contrato /ask com processamento simulado, prioridade sobre Markdown, dataset fevereiro=1379, decimal canônico, identificadores textuais, lacunas, precisão de tabela, rejeição de inteiro inseguro no gráfico, contagens sem formatação monetária e payload inválido.

## Limitações
Endpoint testado com processamento simulado; não comprova execução real do LLM nem renderização no navegador. Gráficos usam ponto flutuante JS, tabelas preservam representação decimal. Não houve implantação em produção. Próxima etapa: consistência semântica e glossário; reavaliação ponta a ponta posterior.
