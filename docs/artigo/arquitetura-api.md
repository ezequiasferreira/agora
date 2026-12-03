# Ágora — arquitetura e controles de execução

## 3.3 Arquitetura da aplicação

O usuário formula uma pergunta na interface web. A aplicação FastAPI registra as rotas antes de montar, em `/`, os arquivos estáticos do diretório `frontend`, quando disponível. O navegador envia a pergunta ao backend. O serviço de perguntas seleciona o provedor configurado e usa o tradutor com contexto do catálogo para propor SQL. O catálogo descreve a estrutura disponível para a geração da consulta. A decisão de executar cabe ao backend. Quando o tradutor pede esclarecimentos ou identifica uma pergunta sem resposta, o serviço devolve esse estado sem consultar o banco.

```mermaid
flowchart TD
 UI["Interface web"] -->|POST /ask| A["Serviço de perguntas"]
 C["Catálogo"] --> T["Tradutor e provedor de linguagem"]
 A --> T
 T -->|SQL proposto| A
 A -->|Consulta| V["Validação SQL"]
 Q["POST /query"] --> V
 V --> D["Executor PostgreSQL"]
 D -->|Colunas e linhas| R["Respondedor"]
 R --> A
 A -->|Resposta e indicadores| UI
```

**Figura 1.** Caminho de uma pergunta respondível na implementação versionada. A entrada SQL direta usa o mesmo validador e executor e devolve o resultado ao cliente. No caminho de perguntas, a chamada ao executor ocorre dentro do processo Python. O fluxo conceitual de integração do README também descreve uma API entre a geração e a execução. Isso não implica uma segunda requisição HTTP dentro de `/ask`.

| Rota | Entrada | Saída observável no código |
|---|---|---|
| GET /health | Sem corpo | Teste de conexão com SELECT 1. HTTP 200 com status e database iguais a ok, ou 503 com degraded e error. |
| POST /query | Objeto com sql textual obrigatório | Sucesso inclui columns, rows, row_count, execution_time_ms e executed_sql. Erros de validação usam HTTP 400. O cancelamento identificado como timeout usa 504. |
| POST /ask | Objeto com question textual obrigatória | success e status acompanham answer. Conforme o caminho, também há generated_sql, columns, rows, row_count, execution_time_ms e usage. |

## 4 Implementação e evidências

A camada Python usa um pool de conexões psycopg2. Antes da execução, o validador examina a instrução, trata literais e comentários e rejeita separadores entre comandos e tokens proibidos. A camada de banco configura a sessão para leitura e o tempo máximo de instrução. O cronômetro do executor abrange configuração da sessão, execução e leitura do resultado após a obtenção da conexão. A latência percebida pelo usuário inclui ainda geração de SQL, preparação da resposta e comunicação com a interface.

| Controle | Evidência e alcance |
|---|---|
| Instrução de leitura e comando único | Implementado e comprovado nos casos exercitados diretamente no validador Python: três entradas de leitura aceitas, seis palavras de operações de escrita/administração rejeitadas e duas instruções de leitura na mesma entrada rejeitadas. |
| Limite de saída | Implementado com fetchmany(MAX_ROWS), padrão 1.000. row_count conta as linhas devolvidas. Esse limite se aplica à resposta e não mede o volume processado pelo servidor. Teste HTTP de três linhas com teto dois incluído na proposta. |
| Timeout | Implementado no parâmetro de conexão statement_timeout, padrão 3.000 ms. Teste de integração incluído para distinguir cancelamento no servidor e resposta HTTP 504. Execução com PostgreSQL pendente nesta revisão. |
| Sessão e identidade do banco | readonly=True consta no executor. Os privilégios efetivos da conta do ambiente publicado e a versão exata em produção seguem pendentes de confirmação operacional. |
| Diagnósticos | A proposta para #3 substitui a exceção bruta de /query por mensagem pública e adiciona teste de regressão. |

A execução documentada inicia Uvicorn com o módulo app.main:app. O Dockerfile de API copia os requisitos e o diretório app e inicia o servidor na porta 8000. A aplicação completa também requer o módulo llm, suas dependências e o frontend na estrutura esperada pelo código. A receita isolada da imagem não comprova como esses arquivos chegaram ao servidor publicado. O repositório identifica o endereço público, mas a associação entre o deploy e um commit exige registro do responsável pela implantação.

**Base de inspeção:** [código consultado](https://github.com/ezequiasferreira/agora/tree/10c576fe3ff98914351abd03b83f57fd1e2e248a). Fontes: [rotas e montagem](../../api/app/main.py), [serviço de perguntas](../../api/app/ask_service.py), [contratos de dados](../../api/app/schemas.py), [validador](../../api/app/query_validator.py), [executor](../../api/app/db.py), [configuração](../../api/app/config.py), [interface](../../frontend/app.js), [imagem](../../api/Dockerfile) e [testes de integração da API](../../api/tests/test_query.py). O benchmark histórico registra respostas do pipeline em outra execução. A contagem de 1.338 citada na issue #3 continua como referência histórica até reprodução com a base correspondente.
