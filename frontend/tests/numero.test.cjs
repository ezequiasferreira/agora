const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

// Execute a função real do frontend sem inicializar DOM ou rede.
const source = fs.readFileSync(path.join(__dirname, "..", "app.js"), "utf8");
const start = source.indexOf("function converterNumeroTexto(valor) {");
const end = source.indexOf("\n\nfunction limparEstadoResposta()", start);
assert.ok(start >= 0 && end > start, "Função de conversão não encontrada");
const converter = vm.runInNewContext(source.slice(start, end) + "\nconverterNumeroTexto;");

const casos = [
    ["milhar pt-BR", "1.379", 1379],
    ["milhares múltiplos", "1.234.567", 1234567],
    ["decimal pt-BR", "1.379,25", 1379.25],
    ["moeda pt-BR", "R$ 1.379,25", 1379.25],
    ["moeda negativa", "-R$ 1.379,25", -1379.25],
    ["sinal após moeda", "R$ -1.379,25", -1379.25],
    ["percentual", "38,5744%", 38.5744],
    ["Gini pt-BR", "0,704208", 0.704208],
    ["Gini com ponto", "0.704208", 0.704208],
    ["decimal com zero", "0.123", 0.123],
    ["número estruturado decimal", 1.379, 1.379],
    ["número estruturado inteiro", 1379, 1379],
    ["zero", 0, 0],
    ["nulo", null, null],
    ["indefinido", undefined, null],
    ["vazio", "  ", null],
    ["texto", "Não informado", null],
    ["identificador", "Unidade 123", null],
    ["data", "2025-01-01", null],
    ["formato inválido", "1,2,3", null],
    ["infinito", Infinity, null],
    ["NaN", NaN, null],
    ["booleano", true, null],
];

for (const [nome, entrada, esperado] of casos) {
    test(nome, () => assert.equal(converter(entrada), esperado));
}

test("regressão VTF-02.4: série mensal preserva escala inteira", () => {
    const valores = ["1.338", "1.379", "1.348", "1.357", "1.355", "1.347"];
    assert.deepEqual(valores.map(converter), [1338, 1379, 1348, 1357, 1355, 1347]);
});
