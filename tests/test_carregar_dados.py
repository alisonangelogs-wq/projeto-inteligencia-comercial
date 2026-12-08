from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from scripts.carregar_dados import ARQUIVOS, carregar_dados


@patch("scripts.carregar_dados.engine")
def test_carregar_dados_verifica_tabelas_vazias(mock_engine):
    conexao = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conexao

    dados = {
        "clientes": pd.DataFrame({
            "cliente_id": [1],
            "data_cadastro": ["2026-01-01"],
        }),
        "produtos": pd.DataFrame({
            "produto_id": [1],
        }),
        "pedidos": pd.DataFrame({
            "pedido_id": [1],
            "data_pedido": ["2026-01-01"],
        }),
        "itens_pedido": pd.DataFrame({
            "item_id": [1],
        }),
        "pagamentos": pd.DataFrame({
            "pagamento_id": [1],
            "data_pagamento": ["2026-01-01"],
        }),
        "devolucoes": pd.DataFrame({
            "devolucao_id": [1],
            "data_devolucao": ["2026-01-01"],
        }),
    }

    resultados = [0] * 6 + [1] * 6 + [None] * 6

    conexao.execute.side_effect = [
        MagicMock(scalar_one=MagicMock(return_value=valor))
        for valor in resultados
    ]

    with patch(
        "scripts.carregar_dados.pd.read_csv",
        side_effect=lambda arquivo: dados[arquivo.stem].copy(),
    ) as mock_read:
        with patch(
            "scripts.carregar_dados.pd.DataFrame.to_sql"
        ) as mock_to_sql:
            carregar_dados()

    assert mock_read.call_count == 6
    assert mock_to_sql.call_count == 6
    assert conexao.execute.call_count == 18


@patch("scripts.carregar_dados.engine")
def test_carregar_dados_cancela_se_tabela_nao_estiver_vazia(mock_engine):
    conexao = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conexao

    conexao.execute.return_value.scalar_one.return_value = 10

    with pytest.raises(RuntimeError, match="não está vazia"):
        carregar_dados()

    assert conexao.execute.call_count == 1


def test_arquivos_e_tabelas_esperados():
    tabelas = [item[0] for item in ARQUIVOS]

    assert tabelas == [
        "clientes",
        "produtos",
        "pedidos",
        "itens_pedido",
        "pagamentos",
        "devolucoes",
    ]


def test_colunas_de_data_configuradas():
    configuracao = {
        tabela: colunas_data
        for tabela, _, colunas_data in ARQUIVOS
    }

    assert configuracao["clientes"] == ["data_cadastro"]
    assert configuracao["pedidos"] == ["data_pedido"]
    assert configuracao["pagamentos"] == ["data_pagamento"]
    assert configuracao["devolucoes"] == ["data_devolucao"]


def test_colunas_identificadoras_configuradas():
    configuracao = {
        tabela: coluna_id
        for tabela, coluna_id, _ in ARQUIVOS
    }

    assert configuracao == {
        "clientes": "cliente_id",
        "produtos": "produto_id",
        "pedidos": "pedido_id",
        "itens_pedido": "item_id",
        "pagamentos": "pagamento_id",
        "devolucoes": "devolucao_id",
    }
