# VTF-03 — Diagnóstico operacional e validação independente

## Escopo
Diagnóstico em dezembro de 2026, executado pelo operador na VPS, com comandos somente leitura. Referência de implantação identificada em 05/12: ca99ed5cd179087164a118dc05db7501c95a258f. Não houve nova confirmação do SHA/PID neste conjunto de saídas. Não houve alteração de código, serviço, dados ou privilégios.

## 03.1 Configuração
Processo Python separado, usando módulos do projeto: provedor openai; modelo gpt-5.6-luna; SEMANTIC_PROFILE não definido no ambiente consultado; max_rows 1000; query_timeout_ms 3000; pool_max 5; tarifas de entrada/cache/saída 0.0. Provedor e modelo também informados pelo operador na verificação anterior. Não demonstrada equivalência integral ao ambiente efetivo do serviço. Perfil não definido não prova ausência de glossário, pois pode haver comportamento padrão. Custo zero exibido não prova gratuidade.

## 03.2 Segurança
Conexão via build_dsn(): rolsuper, rolcreatedb, rolcreaterole, rolbypassrls = true; SELECT, INSERT, UPDATE, DELETE sobre agora.remuneracoes = true; statement_timeout = 3s; transaction_read_only = on (explicitamente imposto pelo diagnóstico). Risco crítico de privilégios excessivos na conta testada; não há evidência de exploração. Confirmar identidade da conexão efetiva da aplicação e migrar para papel de privilégio mínimo antes de homologar a nova versão. Não publicar credenciais.

## 03.3 Metadados e qualidade
vw_remuneracoes_semanticas: 27 colunas; id bigint, ano/mes integer, nome/cargo/lotacao_original/lotacao_canonica text, lotacao_canonicalizada boolean, lotacao_match_type text, lotacao_confidence numeric; valores remuneratórios numeric; arquivo_origem text, data_carga timestamp. Não há coluna explícita de chefia ou identificador individual estável nessa visão.
Primeiro semestre de 2025: 8124 registros, 8124 IDs distintos, 1455 nomes distintos, 355 lotações distintas, 0 rendimentos negativos, 2 zero, 0 nulos em rendimento, nome, lotação, indenizações e créditos. Flag lotacao_canonicalizada verdadeira em 414 registros (5,10%); não inferir erro nos demais. Nenhum grupo repetido nome/unidade/mês. Contagens mensais: 1338,1379,1348,1357,1355,1347. IDs parecem identificar registros; semântica não comprovada. Nomes não garantem identidade individual.

## 03.3c Validação independente
Python Decimal, agrupamento por lotacao_canonica e nome, soma semestral dos rendimentos; G = soma de diferenças absolutas de todos os pares / (2*n*soma dos rendimentos). Comparação com os dez índices exibidos na VTF-02.5 por posição, não por chave de unidade. 355 unidades calculadas, 0 excluídas. Percentual = 100*soma indenizações/soma créditos. Cobertura = grupos com seis meses distintos.

| Posição | Nomes | Gini Python (6 decimais) | Gini Ágora | Delta exibido | Indenizações (%) Python | Seis meses |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 0.704208 | 0.704208 | 0.00000006 | 38.5744 | 4 |
| 2 | 7 | 0.674496 | 0.674496 | 0.00000000 | 39.1358 | 5 |
| 3 | 6 | 0.653010 | 0.653010 | 0.00000018 | 43.6235 | 6 |
| 4 | 5 | 0.648355 | 0.648355 | 0.00000046 | 45.3831 | 5 |
| 5 | 7 | 0.646884 | 0.646884 | 0.00000018 | 24.7368 | 3 |
| 6 | 12 | 0.645478 | 0.645478 | 0.00000002 | 33.6137 | 8 |
| 7 | 6 | 0.639419 | 0.639419 | 0.00000015 | 39.1456 | 5 |
| 8 | 5 | 0.620488 | 0.620488 | 0.00000002 | 39.7476 | 5 |
| 9 | 12 | 0.618459 | 0.618459 | 0.00000015 | 32.8314 | 4 |
| 10 | 5 | 0.614958 | 0.614958 | 0.00000031 | 42.5025 | 5 |

Concordância 10/10 a seis casas; maior delta exibido 4.6e-7, compatível com arredondamento. Delta zero exibido não significa igualdade exata. Percentuais calculados independentemente, não confrontados com valores originais cortados no PDF. 73 grupos nome/unidade, 50 com seis meses (68,49%); 23 parciais. Cobertura desigual pode influenciar Gini acumulado; não equivale automaticamente à desigualdade de remuneração mensal. Não há validação de chefia, identidade individual, unidade por chave, ou generalização para outras perguntas.

## Encaminhamento
VTF-03 documentada com as ressalvas acima. VTF-04: privilégios mínimos (crítico), dados numéricos estruturados e gráfico, distinção semântica, respostas parciais, custos não configurados, testes automatizados e reavaliação. Preservar baseline e não implantar sem homologação. Referências: VTF-01.md e VTF-02.md.
