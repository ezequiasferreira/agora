import time
from threading import Lock

import psycopg2
from psycopg2.pool import ThreadedConnectionPool
from psycopg2.extensions import make_dsn

from app.config import settings

_pool: ThreadedConnectionPool | None = None
_pool_lock = Lock()


def build_dsn(*, connect_timeout: int = 2) -> str:
    return make_dsn(
        host=settings.db_host,
        port=settings.db_port,
        dbname=settings.db_name,
        user=settings.db_user,
        password=settings.db_password,
        connect_timeout=connect_timeout,
        options=(
            f"-c statement_timeout={settings.query_timeout_ms} "
            "-c default_transaction_read_only=on "
            "-c search_path=agora,public"
        ),
    )


class UnsafeDatabaseRoleError(RuntimeError):
    """A conta de consulta nao atende a politica de privilegios minimos."""


def validar_perfil_conexao(conn) -> None:
    # A politica exige uma conta dedicada, sem membros de outros papeis.
    # A checagem nao substitui a revisao de grants, funcoes e ownership pelo DBA.
    with conn.cursor() as cur:
        cur.execute("""
            SELECT
                EXISTS (
                    SELECT 1 FROM pg_roles
                    WHERE rolname = session_user
                      AND (rolsuper OR rolcreatedb OR rolcreaterole
                           OR rolbypassrls OR rolreplication)
                ),
                EXISTS (
                    SELECT 1 FROM pg_roles
                    WHERE rolname <> session_user
                      AND pg_has_role(session_user::regrole::oid, oid, 'MEMBER')
                ),
                has_database_privilege(session_user, current_database(), 'CREATE'),
                EXISTS (
                    SELECT 1 FROM pg_namespace
                    WHERE nspname = 'agora'
                      AND has_schema_privilege(session_user, oid, 'CREATE')
                ),
                EXISTS (
                    SELECT 1
                    FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                    WHERE n.nspname = 'agora'
                      AND c.relkind IN ('r', 'p', 'v', 'm', 'f')
                      AND (
                        has_table_privilege(session_user, c.oid,
                            'INSERT,UPDATE,DELETE,TRUNCATE,TRIGGER,REFERENCES')
                        OR has_any_column_privilege(session_user, c.oid,
                            'INSERT,UPDATE,REFERENCES')
                      )
                )
        """)
        flags = cur.fetchone()
    if flags is None or len(flags) != 5 or any(flag is not False for flag in flags):
        raise UnsafeDatabaseRoleError(
            "Conta de consulta insegura: configure um papel dedicado "
            "sem privilegios administrativos ou de escrita no schema agora."
        )


def criar_pool() -> ThreadedConnectionPool:
    pool = ThreadedConnectionPool(1, settings.pool_max, build_dsn())
    try:
        conn = pool.getconn()
        try:
            conn.set_session(autocommit=True, readonly=True)
            validar_perfil_conexao(conn)
        finally:
            pool.putconn(conn)
    except Exception:
        pool.closeall()
        raise
    return pool


def verificar_conexao() -> bool:
    try:
        conn = psycopg2.connect(build_dsn())
        try:
            with conn.cursor() as cur:
                validar_perfil_conexao(conn)
                cur.execute("SELECT 1")
                cur.fetchone()
        finally:
            conn.close()

        return True

    except Exception:
        return False


def configurar_pool() -> None:
    global _pool

    with _pool_lock:
        if _pool is None:
            _pool = criar_pool()


def fechar_pool() -> None:
    global _pool

    if _pool is not None:
        _pool.closeall()
        _pool = None


def executar_consulta(
    sql: str,
    *, detalhes: bool = False,
):
    if _pool is None:
        configurar_pool()

    conn = _pool.getconn()
    inicio = time.perf_counter()
    truncado = False

    try:
        conn.set_session(
            autocommit=True,
            readonly=True,
        )

        with conn.cursor() as cur:
            cur.execute(sql)

            if cur.description is None:
                colunas: list[str] = []
                linhas: list[list] = []

            else:
                colunas = [
                    desc.name
                    for desc in cur.description
                ]

                linhas = cur.fetchmany(
                    settings.max_rows + 1
                )
                truncado = len(linhas) > settings.max_rows
                linhas = linhas[:settings.max_rows]

        duracao = int(
            (time.perf_counter() - inicio)
            * 1000
        )

    except Exception:
        _pool.putconn(
            conn,
            close=True,
        )
        raise

    else:
        _pool.putconn(conn)

        resultado = (colunas, linhas, duracao)
        return (*resultado, truncado) if detalhes else resultado
