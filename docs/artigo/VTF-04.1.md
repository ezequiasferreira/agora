# VTF-04.1 — Segurança PostgreSQL

Data: 09/12/2026. Evidências: saídas de terminal fornecidas pelo operador. Ambiente isolado /opt/agora-homologacao, worktree detached no commit 2557656c79c305ba3eebe84c42866c5b9f9ba089. Código de proteção: 49ef2217b4042a6e7f169a976579ab788fa91db2. Produção não modificada.

## Conta dedicada
agora_readonly: rolsuper, rolcreatedb, rolcreaterole, rolbypassrls = false. Nos dez objetos do catálogo, SELECT=true; INSERT/UPDATE/DELETE/TRUNCATE/TRIGGER/REFERENCES e privilégios de escrita por coluna=false nas verificações agregadas. CREATE no banco, schema agora e public=false; associação a outros papéis=0.
Autenticação direta: current_user=agora_readonly; transaction_read_only=on; statement_timeout=3s; contagem janeiro/2025=1338.

## Testes
Python 3.12.3, pytest 9.2.0, pluggy 1.7.0, anyio 4.14.2. 8 passed, 1 warning in 0.14s. Sete casos simulados rejeitados e um aceito. Aviso de depreciação CallSpec2 no plugin AnyIO. Ambiente virtual isolado.
Integração positiva: POOL OK; colunas ['quantidade_registros']; resultado [(1338,)]; TEMPO_MS 1; HOMOLOGACAO PASS.
Integração negativa: módulo /opt/agora-homologacao/api/app/db.py; CONTA PRIVILEGIADA REJEITADA; TESTE DE SEGURANCA PASS. Configuração original utilizada no processo de diagnóstico.

## Parecer
Intervenção aprovada no escopo testado. Não equivale a certificação de segurança; revisão de funções, outros schemas, objetos, privilégios PUBLIC e ownership continua pertinente. Não foi feita implantação nem troca do usuário de produção. Próxima intervenção: conversão numérica e visualização. Nenhuma credencial registrada.
