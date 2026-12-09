import pytest
from unittest.mock import MagicMock

from app.db import UnsafeDatabaseRoleError, validar_perfil_conexao


@pytest.mark.parametrize("flags", [
    (True, False, False, False, False),
    (False, True, False, False, False),
    (False, False, True, False, False),
    (False, False, False, True, False),
    (False, False, False, False, True),
    (None, False, False, False, False),
    None,
])
def test_rejeita_perfil_inseguro(flags):
    conn = MagicMock()
    conn.cursor.return_value.__enter__.return_value.fetchone.return_value = flags
    with pytest.raises(UnsafeDatabaseRoleError):
        validar_perfil_conexao(conn)


def test_aceita_perfil_restrito():
    conn = MagicMock()
    conn.cursor.return_value.__enter__.return_value.fetchone.return_value = (
        False, False, False, False, False
    )
    validar_perfil_conexao(conn)
