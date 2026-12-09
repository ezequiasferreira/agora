const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const source = fs.readFileSync(path.join(__dirname, "..", "app.js"), "utf8");
const context = vm.createContext({});
for (const [startName, endName] of [
    ["normalizarTexto", "limparEstadoResposta"],
    ["normalizarCelulasTabela", "valorPareceNumerico"],
    ["colunaEhTemporal", "exibirGraficoTemporal"],
]) {
    const start = source.indexOf("function " + startName + "(");
    const end = source.indexOf("function " + endName + "(", start);
    assert.ok(start >= 0 && end > start);
    vm.runInContext(source.slice(start, end), context);
}
const { construirTabelaEstruturada: build, numeroParaGrafico: num,
    formatarCelulaEstruturada: fmt, criarDatasetsGrafico: datasets,
    obterIndicesColunasNumericas: indices, formatarValorGrafico: tooltip } = context;
const result = {
    visualization: {
        columns: ["mes", "quantidade_registros", "gini", "codigo"],
        rows: [[1, 1338, "0.704208", "001"], [2, 1379, "1.379", "002"]],
        numeric_columns: [0, 1, 2],
    },
};
const table = build(result, "Introdução\n| mes | total |\n| --- | --- |\n| 2 | 1.379 |\nConclusão");
test("prioriza dados SQL, não Markdown", () => {
    assert.equal(table.linhas[1][1], 1379);
    assert.equal(table.textoAntes, "Introdução");
    assert.equal(table.textoDepois, "Conclusão");
});
test("regressão: dataset de fevereiro preserva inteiro", () => {
    assert.deepEqual(Array.from(datasets(table, [1])[0].data), [1338, 1379]);
});
test("decimal canônico nunca interpretado como milhar", () => {
    assert.equal(num(table, table.linhas[1], 2), 1.379);
});
test("texto numérico não vira série", () => {
    assert.equal(num(table, table.linhas[0], 3), null);
    assert.deepEqual(Array.from(indices(table, 0)), [1, 2]);
});
test("nulos permanecem lacunas", () => {
    const t = build({visualization:{columns:["mes","total"],rows:[[1,null],[2,1379]],numeric_columns:[0,1]}}, "");
    assert.deepEqual(Array.from(datasets(t, indices(t, 0))[0].data), [null,1379]);
});
test("formatação preserva precisão e zeros à esquerda", () => {
    assert.equal(fmt("9007199254740993", true), "9.007.199.254.740.993");
    assert.equal(fmt("0.704208123456789", true), "0,704208123456789");
    assert.equal(fmt("001", false), "001");
    assert.equal(fmt(null, true), "Não informado");
});
test("inteiro inseguro não é plotado", () => {
    assert.equal(num(table, [1,"9007199254740993"], 1), null);
});
test("contagem de remunerações não é moeda", () => {
    assert.equal(tooltip(1379, "quantidade registros de remuneracao"), "1.379");
});
test("payload ausente ou inconsistente não é aceito", () => {
    assert.equal(build({}, ""), null);
    assert.equal(build({visualization:{columns:["mes","total"],rows:[[1]],numeric_columns:[0]}}, ""), null);
});
