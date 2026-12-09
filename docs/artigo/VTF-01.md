# VTF-01 — Inspeção estática do Ágora

Data: 09/12/2026. Coordenação ART-01. Objeto: commit `ca99ed5cd179087164a118dc05db7501c95a258f`, identificado no checkout da VPS em 05/12/2026. Inspeção somente leitura; não constitui execução de testes ou comprovação retrospectiva da implantação em novembro.

## Resultados e decisões para V3

| ID | Achado | Evidência | Decisão |
|---|---|---|---|
| VTF-01.1 | Fluxo web POST /ask chama tradutor, validador e executor no processo Python; respondedor usa LLM quando há linhas. Cliente independente llm/main.py usa HTTP POST /query. | [ask_service.py](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/api/app/ask_service.py), [llm/main.py](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/llm/main.py), [responder.py](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/llm/responder.py) | Priorizar fluxo web; distinguir cliente independente. |
| VTF-01.2 | Tradutor carrega catalog/data_catalog.json: 10 objetos, 178 entradas de coluna. Arquivo llm/data_catalog.json contém 5 tabelas e 74 entradas, mas não é o caminho padrão usado. | [translator.py](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/llm/translator.py), [catálogo](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/catalog/data_catalog.json), [catálogo anterior](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/llm/data_catalog.json) | Descrever catálogo versionado; confrontar com banco na VTF-03. |
| VTF-01.3 | Seleção por LLM_PROVIDER; padrões gpt-5.6-luna e gemini-3.5-flash. Não há fallback automático no fluxo web. P3/P4 registram o primeiro identificador no painel, não uma comprovação independente do serviço remoto. | [ask_service.py](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/api/app/ask_service.py), [providers.py](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/llm/providers.py), [ART-04](ART-04/) | Confirmar configuração e registros de uso do Gemini; não confundir suporte com uso. |
| VTF-01.4 | converterNumeroTexto interpreta texto 1.379 como decimal 1,379, não inteiro 1379; criação de datasets usa a mesma função. Compatível com P2/P6. | [app.js, linhas 117–172](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/frontend/app.js#L117-L172), [datasets](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/frontend/app.js#L935-L963) | Preservar achado; recomendar dados numéricos estruturados da API para gráficos. Não corrigir produção antes de registrar evidências. |
| VTF-01.5 | Validador lexical restringe SELECT/WITH, comandos bloqueados e múltiplas instruções. Executor solicita sessão readonly, usa pool, fetchmany com padrão 1000 e statement_timeout padrão 3000 ms. | [validador](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/api/app/query_validator.py), [executor](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/api/app/db.py), [configuração](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/api/app/config.py) | Não afirmar segurança completa; limite de retorno não limita processamento do banco; verificar privilégios e timeout efetivos. |
| VTF-01.6 | /ask retorna HTTP 400 para falhas tratadas com success=false (inclusive QUERY_TIMEOUT), 500 para exceção não tratada; /query prevê 504 para timeout. | [main.py](https://github.com/ezequiasferreira/agora/blob/ca99ed5cd179087164a118dc05db7501c95a258f/api/app/main.py#L238-L338) | Distinguir estados internos e contratos HTTP. |

## Achados complementares

- VTF-A01: tarifas padrão zero em ask_service.py; custo estimado zero não demonstra gratuidade.
- VTF-A02: provedor, tradutor e respondedor reutilizados no processo; desempenho concorrente não avaliado.
- VTF-A03: metadados last_usage compartilhados no provedor; possível inconsistência concorrente, hipótese não testada.
- VTF-A04: respondedor distingue ausência de linhas de contagem válida igual a zero; não há segunda chamada ao LLM quando não há linhas.
- VTF-A05: diferença de tratamento HTTP entre /ask e /query conforme acima.
- VTF-A06: glossário depende de SEMANTIC_PROFILE; perfil efetivo não verificado.

## Pendências

VTF-02: reproduzir contagem de janeiro/2025, capturar SQL e comparar referência; verificar tabela/gráfico; validar consulta Gini e fórmula em separado. VTF-03: verificar perfil ativo, modelos configurados, limites, permissões efetivas do banco e disponibilidade de histórico de implantação, sem expor segredos. Não presumir causa da divergência 1338/9484 sem SQL capturado. Nenhuma mudança de produção autorizada por esta inspeção.

Referências complementares: [Issue #13](https://github.com/ezequiasferreira/agora/issues/13), [PR #18](https://github.com/ezequiasferreira/agora/pull/18), [PR #16](https://github.com/ezequiasferreira/agora/pull/16), [evidência operacional](https://github.com/ezequiasferreira/agora/pull/18#issuecomment-7442152523).
