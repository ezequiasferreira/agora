# VTF-04.9 — Homologação funcional integrada

## Execução
Relato de terminal do operador, script versionado no commit 0d854350a4ac0f7d4d65e4b8a046e9e818381c7f. Primeira tentativa: inicialização do LLM falhou, HTTP 500 em 2,41 ms, sem SQL nem uso. Segunda tentativa, após importação seletiva de configuração do provedor da instalação original, inicialização OK, openai, gpt-5.6-luna, perfil tjrr, papel agora_readonly, max_rows=1000, timeout=3000 ms. Evidência original local: /tmp/agora-vtf-04.9-yynp4eb3/evidencias.json (não anexada; dados transcritos do terminal). Produção não alterada.

## Banco real
HEALTH 200; 999 linhas sem truncamento; 1000 sem truncamento; 1001 retorna 1000 e truncated=true; pg_sleep(4) retornou 504 QUERY_TIMEOUT. Cinco verificações aprovadas. Não constitui teste de carga.

## Reexecução
| Caso | HTTP | Status | Latência total ms | Tokens |
|---|---:|---|---:|---:|
| 02.1a | 200 | ANSWER | 4982.44 | 24563 |
| 02.1b | 200 | ANSWER | 2944.52 | 24504 |
| 02.1c | 200 | ANSWER | 2256.08 | 24455 |
| 02.2 | 200 | ANSWER | 3830.09 | 24510 |
| 02.3 | 200 | ANSWER | 5944.67 | 24814 |
| 02.4 | 200 | ANSWER | 5573.88 | 24781 |
| 02.5 | 200 | PARTIAL_ANSWER | 18478.89 | 26736 |

Todos retornaram truncated=false; modelo informado gpt-5.6-luna; custo UNAVAILABLE. Contagens: 1338 (3 repetições), 9484 rubricas, ambas separadamente, série mensal 1338/1379/1348/1357/1355/1347 (8124). Gini por posição, a seis casas: 0.704208, 0.674496, 0.653010, 0.648355, 0.646884, 0.645478, 0.639419, 0.620488, 0.618459, 0.614958. Percentuais a quatro casas: 38.5744, 39.1358, 43.6235, 45.3831, 24.7368, 33.6137, 39.1456, 39.7476, 32.8314, 42.5025. Concordância com VTF-03 por posição, não por chave de unidade. Chefia NULL em todas as linhas e limitação expressa; filtro de Gini válido informado. SQL usou COALESCE para valores nulos; diagnóstico anterior não encontrou nulos no recorte. Cobertura temporal e proxy de identidade ainda não explicitados integralmente na resposta; VTF-03 identificou 50/73 grupos nome/unidade com seis competências. Não interpretar como desigualdade mensal nem generalizar.

## Custo e desempenho
VTF-02: 139746 tokens em sete execuções (média 19963,71). VTF-04.9: 174363 (média 24909), aumento observado de 24,77%, sem atribuição causal isolada. Latência total média 6287,22 ms; mediana 4982,44 ms. Não comparar com tempo SQL da baseline. Custo não estimado, não zero. Primeira tentativa falha registrada separadamente.

## Parecer
72/72 testes automatizados anteriores; cinco verificações reais de banco; sete requisições reais com HTTP 200 (6 ANSWER, 1 PARTIAL_ANSWER). Resultado parcial preserva dados válidos, mas limitações estatísticas permanecem. Renderização do navegador, conferência do payload visual e avaliação final ainda pendentes. Não autoriza implantação automática.
