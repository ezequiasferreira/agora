import os
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(
    0,
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    ),
)

from app import db  # noqa: E402
from app.main import app  # noqa: E402


def banco_disponivel() -> bool:
    try:
        return db.verificar_conexao()

    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not banco_disponivel(),
    reason=(
        "Banco de dados não acessível "
        "nas configurações atuais (DB_*)."
    ),
)

client = TestClient(app)


def test_health():
    resposta = client.get(
        "/health"
    )

    assert resposta.status_code == 200

    assert (
        resposta.json()["status"]
        == "ok"
    )


def test_query_simples():
    resposta = client.post(
        "/query",
        json={
            "sql": "SELECT 1 AS um"
        },
    )

    assert resposta.status_code == 200

    corpo = resposta.json()

    assert corpo["success"] is True
    assert corpo["columns"] == ["um"]
    assert corpo["rows"] == [[1]]
    assert corpo["row_count"] == 1

    assert (
        "execution_time_ms"
        in corpo
    )

    assert (
        corpo["executed_sql"]
        == "SELECT 1 AS um"
    )


def test_query_remove_ponto_virgula_final():
    resposta = client.post(
        "/query",
        json={
            "sql": "SELECT 2 AS dois ;"
        },
    )

    assert resposta.status_code == 200

    assert (
        resposta.json()["executed_sql"]
        == "SELECT 2 AS dois"
    )


def test_query_aceita_cte_select():
    sql = """
    WITH numeros AS (
        SELECT 1 AS valor
        UNION ALL
        SELECT 2 AS valor
    )
    SELECT SUM(valor) AS total
    FROM numeros
    """

    resposta = client.post(
        "/query",
        json={
            "sql": sql
        },
    )

    assert resposta.status_code == 200

    corpo = resposta.json()

    assert corpo["success"] is True
    assert corpo["columns"] == ["total"]
    assert corpo["rows"] == [[3]]
    assert corpo["row_count"] == 1

    assert (
        corpo["executed_sql"]
        .upper()
        .startswith("WITH ")
    )


def test_query_bloqueia_cte_com_delete():
    sql = """
    WITH removidos AS (
        DELETE FROM agora.remuneracoes
        RETURNING id
    )
    SELECT *
    FROM removidos
    """

    resposta = client.post(
        "/query",
        json={
            "sql": sql
        },
    )

    assert resposta.status_code == 400

    corpo = resposta.json()

    assert corpo["success"] is False

    assert (
        corpo["error_type"]
        == "SQL_VALIDATION_ERROR"
    )

    assert "DELETE" in corpo["message"]


def test_query_bloqueada_drop():
    resposta = client.post(
        "/query",
        json={
            "sql": (
                "DROP TABLE "
                "agora.remuneracoes"
            )
        },
    )

    assert resposta.status_code == 400

    corpo = resposta.json()

    assert corpo["success"] is False

    assert (
        corpo["error_type"]
        == "SQL_VALIDATION_ERROR"
    )


def test_query_multiplas_instrucoes():
    resposta = client.post(
        "/query",
        json={
            "sql": (
                "SELECT 1; "
                "DELETE FROM "
                "agora.remuneracoes"
            )
        },
    )

    assert resposta.status_code == 400

    corpo = resposta.json()

    assert corpo["success"] is False

    assert (
        corpo["error_type"]
        == "MULTIPLE_STATEMENTS_ERROR"
    )


def test_query_nao_select():
    resposta = client.post(
        "/query",
        json={
            "sql": (
                "UPDATE agora.remuneracoes "
                "SET nome = 'x'"
            )
        },
    )

    assert resposta.status_code == 400

    assert (
        resposta.json()["error_type"]
        == "SQL_VALIDATION_ERROR"
    )


def test_limite_de_linhas(monkeypatch):
    monkeypatch.setattr(db.settings, "max_rows", 2)
    resposta = client.post("/query", json={"sql": "SELECT generate_series(1, 3) AS n ORDER BY n"})
    assert resposta.status_code == 200
    assert resposta.json()["rows"] == [[1], [2]]
    assert resposta.json()["row_count"] == 2


def test_timeout_em_banco_de_teste(monkeypatch):
    monkeypatch.setattr(db.settings, "query_timeout_ms", 100)
    monkeypatch.setattr(db, "_pool", None)
    try:
        resposta = client.post("/query", json={"sql": "SELECT pg_sleep(0.3)"})
        assert resposta.status_code == 504
        assert resposta.json()["error_type"] == "QUERY_TIMEOUT"
    finally:
        db.fechar_pool()


def test_erro_preserva_diagnostico_interno(monkeypatch):
    def falhar(sql):
        raise db.psycopg2.OperationalError("diagnostico-privado")

    monkeypatch.setattr(db, "executar_consulta", falhar)
    resposta = client.post("/query", json={"sql": "SELECT 1"})
    assert resposta.status_code == 500
    assert resposta.json()["executed_sql"] is None
    assert "diagnostico-privado" not in resposta.text
