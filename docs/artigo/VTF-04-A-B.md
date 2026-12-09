# VTF-04 — Entregas A e B

## Evidência de execução
Terminal fornecido pelo operador em /opt/agora-homologacao.
Commit testado: 1caec8efad3074b5f1dbd7882982e814840c1d59.
Python 3.12.3, pytest 9.2.0, pluggy 1.7.0, AnyIO 4.14.2.

| Grupo | Aprovados |
|---|---:|
| Segurança | 8/8 |
| Visualização API | 5/5 |
| Semântica | 11/11 |
| Operações | 15/15 |
| Conversão numérica JS | 24/24 |
| Visualização JS | 9/9 |
| Total | 72/72 |

Backend: 39 passed, 1 warning in 1.59s (depreciação CallSpec2). Frontend: 33 pass, zero fail/cancelled/skipped/todo, duração 340.611091 ms.

## Intervenções
VTF-04.4: conceitos institucionais de remuneração, rubricas, chefia e Gini; seleção configurável de perfil TJRR.
VTF-04.5: preservação de limitações e resultados SQL em respostas parciais.
VTF-04.6: orientações semânticas e estatísticas de cobertura, identidade e granularidade.
VTF-04.7: distinção entre custo não estimado e estimativa tarifária; uso incompleto.
VTF-04.8: identificação de truncamento por leitura de uma linha adicional, estados HTTP e isolamento de metadados por thread.

## Limites da evidência
Os testes selecionados são unitários e de integração simulada; não comprovam qualidade semântica real do LLM, renderização no navegador, concorrência ponta a ponta ou desempenho de produção. O limite de recuperação não é limite de processamento do PostgreSQL. Gemini não possui medição de uso comprovada. As tarifas reais ainda precisam ser parametrizadas e verificadas. Não houve implantação de produção nesta etapa.

## Próximo marco
VTF-04.9: homologação integrada em instância separada, com papel restrito, perfil TJRR explícito, teste de fronteiras do limite e reexecução das perguntas VTF-02. Comparação com a baseline v0.3.0 somente após registro das condições experimentais.
