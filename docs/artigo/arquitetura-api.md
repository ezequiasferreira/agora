# Ágora — arquitetura e controles de execução

## 3.3 Arquitetura da aplicação

Em 26 de novembro de 2026, a equipe registrou a versão 0.3.0 na especificação publicada. O manuscrito histórico citava /ask e /health. A inspeção de /openapi.json também identificou POST /query (ART-04, achado A38). Na aplicação pública, o teste EV-13 obteve status e database iguais a ok. Esses registros sustentam as interfaces externas. O vínculo com o commit e o procedimento operacional de implantação aguardam confirmação da coordenação.

O usuário formula uma pergunta na interface web. A aplicação FastAPI registra as rotas antes de montar, em `/`, os arquivos estáticos do diretório `frontend`, quando disponível. O navegador envia a pergunta ao backend. O serviço de perguntas seleciona o provedor configurado e usa o tradutor com contexto do catálogo para propor SQL. O catálogo descreve a estrutura disponível para a geração da consulta. A decisão de executar cabe ao backend. Quando o tradutor pede esclarecimentos ou identifica uma pergunta sem resposta, o serviço devolve esse estado sem consultar o banco.

```mermaid
flowchart TD
 UI["Interface web"] -->|POST /ask| A["Serviço de perguntas"]
 C["Catálogo"] --> T["Tradutor e provedor de linguagem"]
 A --> T
 T -->|SQL proposto| A
 A -->|Consulta| V["Validação SQL"]
 Q["POST /query"] --> V
 V --> D["Executor Python"]
 D -->|SQL| B["PostgreSQL"]
 B -->|Resultado| D
 D -->|Colunas e linhas| R["Respondedor"]
 R --> A
 A -->|Resposta e indicadores| UI
```

**Figura 1.** Caminho de uma pergunta respondível na implementação versionada. A entrada SQL direta usa o mesmo validador e executor e devolve o resultado ao cliente. No caminho de perguntas, a chamada ao executor ocorre dentro do processo Python. O cliente independente em `llm/api_client.py` envia o SQL como JSON pelo método HTTP POST para `/query`. Já o fluxo integrado de `/ask` chama o validador e o executor diretamente. Os dois caminhos coexistem no commit examinado.

| Rota | Entrada | Saída observável no código |
|---|---|---|
| GET /health | Sem corpo | Teste de conexão com SELECT 1. HTTP 200 com status e database iguais a ok, ou 503 com degraded e error. |
| POST /query | Objeto com sql textual obrigatório | Sucesso inclui columns, rows, row_count, execution_time_ms e executed_sql. Erros de validação usam HTTP 400. O cancelamento identificado como timeout usa 504. |
| POST /ask | Objeto com question textual obrigatória | success e status acompanham answer. Conforme o caminho, também há generated_sql, columns, rows, row_count, execution_time_ms e usage. |

## 4 Implementação e evidências

A camada Python usa um pool de conexões psycopg2. Antes da execução, o validador examina a instrução, trata literais e comentários e rejeita separadores entre comandos e tokens proibidos. A camada de banco configura a sessão para leitura e o tempo máximo de instrução. O cronômetro do executor abrange configuração da sessão, execução e leitura do resultado após a obtenção da conexão. A latência percebida pelo usuário inclui ainda geração de SQL, preparação da resposta e comunicação com a interface.

| Controle | Classificação | Evidência e alcance |
|---|---|---|
| Consultas de leitura | Implementado/comprovado | O validador aceitou três consultas de leitura e rejeitou seis palavras de comando em testes locais. |
| Múltiplas instruções | Implementado/comprovado | O validador rejeitou duas instruções separadas por ponto e vírgula e aceitou esse caractere dentro de um literal. |
| Limite de linhas | Documentado mas não testado | O executor usa `fetchmany(settings.max_rows)`, com padrão de 1.000 linhas. A contagem da resposta representa as linhas devolvidas. |
| Timeout | Documentado mas não testado | O código configura `statement_timeout` na conexão, com padrão de 3.000 ms. Falta observar o cancelamento pelo servidor. |
| Sessão de leitura | Documentado mas não testado | O executor solicita `readonly=True` à conexão. A configuração efetiva depende do ambiente. |
| Privilégios da conta em produção | Pendente | A inspeção do código não estabelece os privilégios concedidos à conta no servidor publicado. |

A execução documentada inicia Uvicorn com o módulo app.main:app. O Dockerfile de API copia os requisitos e o diretório app e inicia o servidor na porta 8000. A aplicação completa também requer o módulo llm, suas dependências e o frontend na estrutura esperada pelo código. A receita isolada da imagem não comprova como esses arquivos chegaram ao servidor publicado. O repositório identifica o endereço público, mas a associação entre o deploy e um commit exige registro do responsável pela implantação.

**Base de inspeção:** [código consultado](https://github.com/ezequiasferreira/agora/tree/10c576fe3ff98914351abd03b83f57fd1e2e248a). Fontes: [rotas e montagem](https://github.com/ezequiasferreira/agora/blob/10c576fe3ff98914351abd03b83f57fd1e2e248a/api/app/main.py), [serviço de perguntas](https://github.com/ezequiasferreira/agora/blob/10c576fe3ff98914351abd03b83f57fd1e2e248a/api/app/ask_service.py), [contratos de dados](https://github.com/ezequiasferreira/agora/blob/10c576fe3ff98914351abd03b83f57fd1e2e248a/api/app/schemas.py), [validador](https://github.com/ezequiasferreira/agora/blob/10c576fe3ff98914351abd03b83f57fd1e2e248a/api/app/query_validator.py), [executor](https://github.com/ezequiasferreira/agora/blob/10c576fe3ff98914351abd03b83f57fd1e2e248a/api/app/db.py), [configuração](https://github.com/ezequiasferreira/agora/blob/10c576fe3ff98914351abd03b83f57fd1e2e248a/api/app/config.py), [interface](https://github.com/ezequiasferreira/agora/blob/10c576fe3ff98914351abd03b83f57fd1e2e248a/frontend/app.js), [imagem](https://github.com/ezequiasferreira/agora/blob/10c576fe3ff98914351abd03b83f57fd1e2e248a/api/Dockerfile) e [testes de integração da API](https://github.com/ezequiasferreira/agora/blob/10c576fe3ff98914351abd03b83f57fd1e2e248a/api/tests/test_query.py). Consulte também o [cliente HTTP do módulo LLM](https://github.com/ezequiasferreira/agora/blob/10c576fe3ff98914351abd03b83f57fd1e2e248a/llm/api_client.py).

Evidência da versão publicada: [revisão A38](https://github.com/ezequiasferreira/agora/blob/066d400e8a7fe7c184fb16bcbf15911152a246d6/docs/artigo/ART-04/revisao_artigo_achados.md) e [matriz EV-13](https://github.com/ezequiasferreira/agora/blob/066d400e8a7fe7c184fb16bcbf15911152a246d6/docs/artigo/ART-04/matriz_testes_ART-04.md).
