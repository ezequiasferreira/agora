"""Homologação real, somente leitura. Executar na worktree de homologação."""
import json
import os
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

# O operador pode fornecer as credenciais do LLM pelo ambiente.
# Reutiliza o arquivo existente apenas para leitura, sem registrar segredos.
load_dotenv("/opt/agora/llm/.env", override=False)

from app.config import settings
from app.main import app
from fastapi.testclient import TestClient

if settings.db_user != "agora_readonly":
    raise SystemExit("ABORTADO: papel agora_readonly obrigatório.")
if settings.semantic_profile != "tjrr":
    raise SystemExit("ABORTADO: perfil tjrr obrigatório.")
if settings.max_rows != 1000 or settings.query_timeout_ms != 3000:
    raise SystemExit("ABORTADO: limite 1000 e timeout 3000 ms obrigatórios.")

cases = [
    ("02.1a", "Quantos registros de remuneração existem em janeiro de 2025?"),
    ("02.1b", "Quantos registros de remuneração existem em janeiro de 2025?"),
    ("02.1c", "Quantos registros de remuneração existem em janeiro de 2025?"),
    ("02.2", "Quantos lançamentos de rubricas da folha existem em janeiro de 2025?"),
    ("02.3", "Quantos registros de remuneração e quantos lançamentos de rubricas da folha existem em janeiro de 2025? Apresente os dois totais separadamente em uma tabela."),
    ("02.4", "Gere uma TABELA com a quantidade de registros de remuneração por mês de 2025, ordenada por mês."),
    ("02.5", "Gere uma TABELA com as 10 unidades do TJRR com maior índice de Gini de rendimento líquido no primeiro semestre de 2025, incluindo nome da unidade, chefia imediata, Gini calculado e percentual da folha em verbas indenizatórias."),
]

folder = Path(tempfile.mkdtemp(prefix="agora-vtf-04.9-"))
evidence = folder / "evidencias.json"
report = {
    "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    "started_at": datetime.now(timezone.utc).isoformat(),
    "configuration": {"db_user": settings.db_user, "semantic_profile": settings.semantic_profile,
                      "max_rows": settings.max_rows, "query_timeout_ms": settings.query_timeout_ms,
                      "provider": os.getenv("LLM_PROVIDER", "openai"),
                      "configured_model": os.getenv("OPENAI_MODEL") if os.getenv("LLM_PROVIDER", "openai").lower() == "openai" else os.getenv("GEMINI_MODEL")},
    "checks": [], "cases": [],
}

def save():
    evidence.write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

def request(client, path, payload):
    start = time.perf_counter()
    response = client.post(path, json=payload)
    elapsed = round((time.perf_counter() - start) * 1000, 2)
    return response.status_code, response.json(), elapsed

save()
print("EVIDENCIA LOCAL:", evidence, flush=True)
print("CONFIG:", report["configuration"], flush=True)
with TestClient(app) as client:
    health = client.get("/health")
    print("HEALTH:", health.status_code, health.json(), flush=True)
    assert health.status_code == 200
    for n in (999, 1000, 1001):
        http, body, ms = request(client, "/query", {"sql": f"SELECT generate_series(1,{n}) AS numero"})
        ok = http == 200 and body.get("row_count") == min(n, 1000) and body.get("truncated") is (n > 1000)
        report["checks"].append({"n": n, "http": http, "rows": body.get("row_count"), "truncated": body.get("truncated"), "pass": ok})
        save()
        print("LIMITE:", report["checks"][-1], flush=True)
        assert ok
    http, body, ms = request(client, "/query", {"sql": "SELECT pg_sleep(4)"})
    ok = http == 504 and body.get("error_type") == "QUERY_TIMEOUT"
    report["checks"].append({"timeout": True, "http": http, "status": body.get("error_type"), "pass": ok})
    save()
    print("TIMEOUT:", report["checks"][-1], flush=True)
    assert ok
    for label, question in cases:
        http, body, ms = request(client, "/ask", {"question": question})
        report["cases"].append({"id": label, "question": question, "http": http, "elapsed_ms": ms, "response": body})
        save()
        usage = body.get("usage") or {}
        print("\nCASO:", label, "HTTP:", http, "STATUS:", body.get("status"), "TOTAL_MS:", ms, flush=True)
        print("SQL:", body.get("generated_sql"), flush=True)
        print("COLUNAS:", body.get("columns"), "LINHAS:", body.get("rows"), flush=True)
        print("LIMITACAO:", body.get("query_limitation"), body.get("answer_limitation"), "TRUNCADO:", body.get("truncated"), flush=True)
        print("MODELO:", usage.get("model"), "TOKENS:", usage.get("total_tokens"), "CUSTO:", usage.get("cost_status"), flush=True)
        if http != 200:
            print("ERRO:", body.get("answer"), flush=True)
            if body.get("status") in ("PROVIDER_ERROR", "INTERNAL_ERROR"):
                print("Interrompido para evitar repetição de falhas do provedor.", flush=True)
                break
report["finished_at"] = datetime.now(timezone.utc).isoformat()
save()
print("\nEVIDENCIA LOCAL:", evidence, flush=True)
