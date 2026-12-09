# VTF-05 — Implantação controlada do Ágora 0.3.1

Data: 09/12/2026. Evidência: saída de terminal fornecida pelo operador.
Baseline implantada anteriormente: ca99ed5cd179087164a118dc05db7501c95a258f.
Commit integrado e implantado: e46aa4f1cc2f19f4c564cc93410b5253675d5985.
PR: https://github.com/ezequiasferreira/agora/pull/19

## Procedimento
Validação prévia da conta dedicada agora_readonly, configuração complementar de ambiente systemd, atualização fast-forward da worktree /opt/agora e reinício do serviço agora.service. O procedimento preserva o arquivo de ambiente original e prevê rollback em caso de falha. A atualização de ca99ed5 a e46aa4f abrangeu 41 arquivos, 1841 inserções e 169 remoções, incluindo documentação anterior; o PR de evolução propriamente dito integrou 22 arquivos.

## Evidência pós-implantação
- CONEXAO RESTRITA: OK (pré-verificação).
- Quatro tentativas iniciais de conexão local falharam durante a inicialização.
- /health: status ok, database ok.
- OpenAPI: versão 0.3.1.
- /query: contagem real de janeiro de 2025 = 1338.
- systemctl is-active: active.
- IMPLANTACAO CONCLUIDA; HEAD e46aa4f.
- Não houve rollback reportado.

## Escopo e ressalvas
72 testes automatizados e cinco verificações reais de banco aprovados em homologação, sete consultas Text-to-SQL com HTTP 200 (seis ANSWER e uma PARTIAL_ANSWER). A primeira tentativa de inicialização do LLM em homologação falhou antes da recuperação da configuração; não confundir com falha em produção. A validação visual adicional foi dispensada pelo coordenador. O teste pós-implantação verificou saúde, versão e SQL direto, não uma nova chamada real ao LLM nem a interface gráfica em produção. Não é certificação de segurança integral. Aumento observado de 24,77% nos tokens das sete consultas, sem isolamento causal. Ver VTF-04.9.md e VTF-03.md.

## Encaminhamento
Consolidar os resultados no artigo acadêmico, preservando limitações de identidade e cobertura temporal do Gini, ausência de estimativa financeira e distinção entre latência SQL e latência total. Não publicar credenciais.
