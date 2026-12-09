# VTF-04.2 — Integridade numérica do frontend

Evidências fornecidas pelo operador em 09/12/2026, ambiente /opt/agora-homologacao, commit 9235baa55f9486d3c1323017d8bbe52ef3c5dd6b. Correção em 1202861a529748197b2961446386049fa5ee357b.

## Resultado
node --test frontend/tests/numero.test.cjs: 24 testes, 24 aprovados, 0 falhas, 0 cancelados, 0 ignorados, duração 218.592454 ms. A versão exata do Node não foi informada. Testes executam a função real extraída do frontend sem DOM ou rede. Regressão VTF-02.4: textos 1.338, 1.379, 1.348, 1.357, 1.355, 1.347 convertidos nos inteiros correspondentes. Casos adicionais: milhares múltiplos, decimal pt-BR, moedas e sinais, percentuais, Gini, números estruturados, nulos, texto, identificadores, datas, formato inválido, infinito, NaN e booleano.

## Parecer
Conversor aprovado no escopo unitário. Gráfico completo no navegador ainda não homologado. A convenção pt-BR é assumida para textos ambíguos (ex.: 1.379); dados estruturados devem eliminar essa ambiguidade na etapa seguinte. Não houve implantação em produção.
