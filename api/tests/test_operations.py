from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import MagicMock, Mock, patch

import pytest
from fastapi.testclient import TestClient
from app import db, ask_service as service
from app.main import app
from providers import LLMProvider


@pytest.mark.parametrize("n,expected", [(2, False), (3, False), (4, True)])
def test_limite(n, expected):
    pool = MagicMock()
    cur = pool.getconn.return_value.cursor.return_value.__enter__.return_value
    cur.description = [Mock()]
    cur.description[0].name = "valor"
    cur.fetchmany.return_value = [(i,) for i in range(n)]
    with patch.object(db, "_pool", pool), patch.object(db.settings, "max_rows", 3):
        cols, rows, _, truncated = db.executar_consulta("SELECT 1", detalhes=True)
    assert cols == ["valor"]
    assert len(rows) == min(n, 3)
    assert truncated is expected
    cur.fetchmany.assert_called_once_with(4)


def test_isolamento_threads():
    p = LLMProvider()
    barrier = Barrier(2)
    def worker(n):
        p.last_usage = {"total_tokens": n}
        barrier.wait(timeout=5)
        return p.obter_ultimo_uso()["total_tokens"]
    with ThreadPoolExecutor(max_workers=2) as executor:
        assert list(executor.map(worker, [10, 20])) == [10, 20]
    assert p.obter_ultimo_uso() is None


def test_custo_cache_e_ausencia():
    uso = {"input_tokens": 1000000, "cached_input_tokens": 500000,
           "output_tokens": 100000, "total_tokens": 1100000}
    with patch.multiple(service, LLM_PROVIDER="openai",
                        OPENAI_INPUT_COST_PER_1M=2.0,
                        OPENAI_CACHED_INPUT_COST_PER_1M=1.0,
                        OPENAI_OUTPUT_COST_PER_1M=10.0):
        result = service._somar_usos(uso, None)
        assert result["cost"]["total_cost_usd"] == 2.5
        assert result["cost_status"] == "ESTIMATED"
        assert service._somar_usos(uso, None, resposta_executada=True)["cost"] is None
    with patch.multiple(service, LLM_PROVIDER="openai",
                        OPENAI_INPUT_COST_PER_1M=0.0,
                        OPENAI_CACHED_INPUT_COST_PER_1M=0.0,
                        OPENAI_OUTPUT_COST_PER_1M=0.0):
        assert service._somar_usos(uso, None)["cost"] is None


@pytest.mark.parametrize("estado,http", [
    ("QUERY_TIMEOUT",504), ("PROVIDER_ERROR",502), ("FORMAT_ERROR",502),
    ("DB_QUERY_ERROR",500), ("INTERNAL_ERROR",500), ("DB_BUSY",503),
    ("SQL_VALIDATION_ERROR",400), ("MULTIPLE_STATEMENTS_ERROR",400)])
def test_http_ask(estado,http):
    with patch("app.main.processar_pergunta", return_value={"success":False,"status":estado,"answer":"Teste"}):
        response = TestClient(app).post("/ask", json={"question":"Teste"})
    assert response.status_code == http
    assert response.json()["status"] == estado


def test_query_truncada():
    with patch.object(db, "executar_consulta", return_value=(["valor"],[(1,)],1,True)):
        response = TestClient(app).post("/query", json={"sql":"SELECT 1"})
    assert response.status_code == 200
    assert response.json()["truncated"] is True
    assert response.json()["row_limit"] == db.settings.max_rows


def test_ask_truncada():
    p,t,r = Mock(),Mock(),Mock()
    p.obter_ultimo_uso.return_value = {"total_tokens": 10}
    t.processar_pergunta.return_value = {"status":"QUERY","sql":"SELECT 1","message":None}
    r.gerar_resposta.return_value = {"status":"ANSWER","message":"Resultado"}
    with patch.object(service,"_obter_componentes",return_value=(p,t,r)), patch.object(db,"executar_consulta",return_value=(["valor"],[(1,)],1,True)):
        result = service.processar_pergunta("Teste")
    assert result["status"] == "PARTIAL_ANSWER"
    assert result["truncated"] is True
    assert r.gerar_resposta.call_args.kwargs["resposta_api"]["truncated"] is True
