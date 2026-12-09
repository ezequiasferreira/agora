import json
from unittest.mock import Mock, patch

import pytest
from fastapi.testclient import TestClient
from app import ask_service as service
from app.main import app
from translator import TradutorNL2SQL


def test_glossario_tjrr():
    t = TradutorNL2SQL(Mock(), semantic_profile="tjrr")
    ids = {c["id"] for c in json.loads(t.glossario_str)["concepts"]}
    assert {"registros_remuneracao", "lancamentos_rubricas",
            "chefia_imediata", "gini_rendimento"} <= ids


def test_perfil_neutro():
    t = TradutorNL2SQL(Mock(), semantic_profile="")
    assert json.loads(t.glossario_str)["concepts"] == []


def test_perfil_invalido():
    with pytest.raises(ValueError):
        TradutorNL2SQL(Mock(), semantic_profile="../tjrr")


@pytest.mark.parametrize("raw", ["[]", '{"status":"QUERY","sql":123}', '{"status":"QUERY","sql":"  "}'])
def test_tradutor_rejeita_formato(raw):
    llm = Mock()
    llm.gerar_sql.return_value = raw
    assert TradutorNL2SQL(llm, semantic_profile="").processar_pergunta("teste")["status"] == "FORMAT_ERROR"


@pytest.mark.parametrize("status,limit,expected", [
    ("ANSWER", None, "ANSWER"),
    ("ANSWER", "Chefia indisponível", "PARTIAL_ANSWER"),
    ("FORMAT_ERROR", None, "PARTIAL_ANSWER"),
])
def test_preserva_resultado(status, limit, expected):
    p, t, r = Mock(), Mock(), Mock()
    p.obter_ultimo_uso.return_value = {"total_tokens": 10}
    t.processar_pergunta.return_value = {"status": "QUERY", "sql": "SELECT 1338 AS total", "message": limit}
    r.gerar_resposta.return_value = {"status": status, "message": "Resultado"}
    with patch.object(service, "_obter_componentes", return_value=(p,t,r)), patch.object(service.db, "executar_consulta", return_value=(["total"],[(1338,)],1,False)):
        result = service.processar_pergunta("Quantos?")
    assert result["status"] == expected
    assert result["success"]
    assert result["rows"] == [(1338,)]
    assert result.get("query_limitation") == limit
    assert r.gerar_resposta.call_args.kwargs["resposta_api"]["query_limitation"] == limit


def test_sem_linhas_nao_duplica_tokens():
    p, t, r = Mock(), Mock(), Mock()
    p.obter_ultimo_uso.return_value = {"total_tokens": 10}
    t.processar_pergunta.return_value = {"status": "QUERY", "sql": "SELECT 1", "message": None}
    r.gerar_resposta.return_value = {"status": "NO_DATA", "message": "Sem linhas"}
    with patch.object(service, "_obter_componentes", return_value=(p,t,r)), patch.object(service.db, "executar_consulta", return_value=(["total"],[],1,False)):
        result = service.processar_pergunta("Teste")
    assert result["usage"]["total_tokens"] == 10
    assert result["status"] == "NO_DATA"


def test_endpoint_parcial():
    result = {"success": True, "status": "PARTIAL_ANSWER", "answer": "Resultado",
              "query_limitation": "Chefia indisponível", "columns": ["total"], "rows": [(1338,)]}
    with patch("app.main.processar_pergunta", return_value=result):
        response = TestClient(app).post("/ask", json={"question": "Teste"})
    assert response.status_code == 200
    assert response.json()["query_limitation"] == "Chefia indisponível"
    assert response.json()["visualization"]["rows"] == [[1338]]
