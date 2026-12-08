from unittest.mock import MagicMock, call, patch

import pytest

from scripts.carregar_staging import TABELAS, carregar_staging


@patch("scripts.carregar_staging.engine")
def test_carregar_staging_executa_transacao(mock_engine):
    conexao = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conexao

    conexao.execute.return_value.scalar_one.return_value = 10

    carregar_staging()

    mock_engine.begin.assert_called_once()


@patch("scripts.carregar_staging.engine")
def test_carregar_staging_limpa_tabelas_staging(mock_engine):
    conexao = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conexao

    conexao.execute.return_value.scalar_one.return_value = 10

    carregar_staging()

    primeiro_comando = conexao.execute.call_args_list[0].args[0]

    assert "TRUNCATE TABLE" in str(primeiro_comando)

    for tabela in TABELAS:
        assert f"staging.{tabela}" in str(primeiro_comando)


@patch("scripts.carregar_staging.engine")
def test_carregar_staging_insere_todas_as_tabelas(mock_engine):
    conexao = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conexao

    conexao.execute.return_value.scalar_one.return_value = 10

    carregar_staging()

    comandos = [
        str(chamada.args[0])
        for chamada in conexao.execute.call_args_list
    ]

    for tabela in TABELAS:
        assert any(
            f"INSERT INTO staging.{tabela}" in comando
            for comando in comandos
        )


@patch("scripts.carregar_staging.engine")
def test_carregar_staging_confere_quantidades(mock_engine):
    conexao = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conexao

    conexao.execute.return_value.scalar_one.return_value = 10

    carregar_staging()

    # Uma execução de TRUNCATE e quatro consultas por tabela:
    # INSERT, COUNT origem e COUNT destino.
    assert conexao.execute.call_count == 1 + len(TABELAS) * 3


@patch("scripts.carregar_staging.engine")
def test_carregar_staging_detecta_divergencia(mock_engine):
    conexao = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conexao

    conexao.execute.return_value.scalar_one.side_effect = [
        10, 9
    ]

    with pytest.raises(RuntimeError, match="Falha na conferência"):
        carregar_staging()


@patch("scripts.carregar_staging.engine")
def test_carregar_staging_interrompe_apos_divergencia(mock_engine):
    conexao = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conexao

    conexao.execute.return_value.scalar_one.side_effect = [
        10, 9
    ]

    with pytest.raises(RuntimeError):
        carregar_staging()

    # TRUNCATE, INSERT, COUNT origem e COUNT destino da primeira tabela.
    assert conexao.execute.call_count == 4


def test_tabelas_staging_esperadas():
    assert list(TABELAS.keys()) == [
        "clientes",
        "produtos",
        "pedidos",
        "itens_pedido",
        "pagamentos",
        "devolucoes",
    ]


def test_colunas_definidas_para_todas_as_tabelas():
    for tabela, colunas in TABELAS.items():
        assert isinstance(tabela, str)
        assert isinstance(colunas, list)
        assert len(colunas) > 0
        assert len(colunas) == len(set(colunas))
