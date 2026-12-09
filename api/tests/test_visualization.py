from decimal import Decimal
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.schemas import preparar_visualizacao


def test_visualizacao_preserva_numeros_e_textos():
    data = preparar_visualizacao(
        ["mes", "total", "gini", "identificador", "chefia", "ativo"],
        [(2, 1379, Decimal("0.704208123456789"), "001379", None, True)],
    ).model_dump(mode="json")
    assert data["numeric_columns"] == [0, 1, 2]
    assert data["rows"] == [[2, 1379, "0.704208123456789", "001379", None, True]]


def test_visualizacao_preserva_inteiro_grande():
    data = preparar_visualizacao(["total"], [(9007199254740993,)])
    assert data.rows == [["9007199254740993"]]


def test_visualizacao_coluna_com_nulos():
    data = preparar_visualizacao(["mes", "total"], [(1, None), (2, 1379)])
    assert data.numeric_columns == [0, 1]
    assert data.rows[0][1] is None


def test_visualizacao_rejeita_linha_inconsistente():
    assert preparar_visualizacao(["mes", "total"], [(1,)]) is None


def test_ask_entrega_visualizacao_independente_da_narrativa():
    result = {
        "success": True, "status": "ANSWER",
        "answer": "| mes | total |\\n|---|---|\\n|2|1.379|",
        "columns": ["mes", "total"], "rows": [(2, 1379)], "row_count": 1,
    }
    with patch("app.main.processar_pergunta", return_value=result):
        response = TestClient(app).post("/ask", json={"question": "Total por mes"})
    assert response.status_code == 200
    data = response.json()
    assert data["visualization"]["rows"] == [[2, 1379]]
    assert data["visualization"]["numeric_columns"] == [0, 1]
    assert data["answer"] == result["answer"]
