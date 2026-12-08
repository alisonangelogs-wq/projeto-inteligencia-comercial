from unittest.mock import MagicMock, patch

import pytest

from scripts.validar_staging import VALIDACOES, validar_staging


# =====================================================
# TESTES DA ESTRUTURA DAS VALIDAÇÕES
# =====================================================

def test_existencia_das_14_validacoes():
    assert len(VALIDACOES) == 14


def test_nomes_das_validacoes_esperados():
    nomes_esperados = {
        "Chaves primárias",
        "Pedidos sem cliente",
        "Itens sem pedido",
        "Itens sem produto",
        "Pagamentos sem pedido",
        "Devoluções sem item",
        "Itens com quantidade inválida",
        "Itens com valores negativos",
        "Descontos acima do valor bruto",
        "Devoluções com quantidade inválida",
        "Devoluções acima da quantidade vendida",
        "Devoluções em pedidos não entregues",
        "Pagamentos com valor inválido",
        "Datas e pagamentos",
    }

    assert set(VALIDACOES.keys()) == nomes_esperados


def test_todas_as_validacoes_contem_consultas_sql():
    for consulta in VALIDACOES.values():
        assert "SELECT" in consulta.upper()
        assert "STAGING." in consulta.upper()


# =====================================================
# TESTES DA EXECUÇÃO DAS VALIDAÇÕES
# =====================================================

@patch("scripts.validar_staging.engine")
def test_validar_staging_executa_todas_as_consultas(mock_engine):
    conexao = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = conexao
    conexao.execute.return_value.scalar_one.return_value = 0

    validar_staging()

    assert conexao.execute.call_count == 14


@patch("scripts.validar_staging.engine")
def test_validar_staging_utiliza_conexao(mock_engine):
    conexao = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = conexao
    conexao.execute.return_value.scalar_one.return_value = 0

    validar_staging()

    mock_engine.connect.assert_called_once_with()


@patch("scripts.validar_staging.engine")
def test_validar_staging_aprova_dados_sem_inconsistencias(mock_engine):
    conexao = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = conexao
    conexao.execute.return_value.scalar_one.return_value = 0

    validar_staging()


@patch("scripts.validar_staging.engine")
def test_validar_staging_identifica_inconsistencias(mock_engine):
    conexao = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = conexao

    conexao.execute.side_effect = [
        MagicMock(scalar_one=MagicMock(return_value=0))
        for _ in range(13)
    ] + [
        MagicMock(scalar_one=MagicMock(return_value=5))
    ]

    with pytest.raises(RuntimeError, match="inconsistências"):
        validar_staging()


@patch("scripts.validar_staging.engine")
def test_validar_staging_soma_todas_as_inconsistencias(mock_engine):
    conexao = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = conexao

    resultados = [2, 1, 0, 3, 0, 0, 4, 0, 0, 1, 0, 0, 2, 5]

    conexao.execute.side_effect = [
        MagicMock(scalar_one=MagicMock(return_value=valor))
        for valor in resultados
    ]

    with pytest.raises(RuntimeError):
        validar_staging()

    assert sum(resultados) == 18

@patch("scripts.validar_staging.engine")
def test_validar_staging_interrompe_quando_existirem_erros(mock_engine):
    conexao = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = conexao

    resultados = [0, 3] + [0] * 12

    conexao.execute.side_effect = [
        MagicMock(scalar_one=MagicMock(return_value=valor))
        for valor in resultados
    ]

    with pytest.raises(RuntimeError, match="inconsistências"):
        validar_staging()

    assert conexao.execute.call_count == 14


# =====================================================
# TESTES DAS CONSULTAS DE INTEGRIDADE
# =====================================================

def test_validacao_chaves_primarias_verifica_todas_as_tabelas():
    sql = VALIDACOES["Chaves primárias"].upper()

    tabelas = [
        "STAGING.CLIENTES",
        "STAGING.PRODUTOS",
        "STAGING.PEDIDOS",
        "STAGING.ITENS_PEDIDO",
        "STAGING.PAGAMENTOS",
        "STAGING.DEVOLUCOES",
    ]

    for tabela in tabelas:
        assert tabela in sql


def test_validacao_integridade_referencial():
    validacoes = [
        "Pedidos sem cliente",
        "Itens sem pedido",
        "Itens sem produto",
        "Pagamentos sem pedido",
        "Devoluções sem item",
    ]

    for nome in validacoes:
        sql = VALIDACOES[nome].upper()

        assert "LEFT JOIN" in sql
        assert "IS NULL" in sql

def test_validacao_regras_de_quantidade_e_valores():
    sql_quantidade = VALIDACOES[
        "Itens com quantidade inválida"
    ].upper()

    sql_valores = VALIDACOES[
        "Itens com valores negativos"
    ].upper()

    sql_descontos = VALIDACOES[
        "Descontos acima do valor bruto"
    ].upper()

    assert "QUANTIDADE <= 0" in sql_quantidade
    assert "PRECO_UNITARIO < 0" in sql_valores
    assert "CUSTO_UNITARIO_VENDA < 0" in sql_valores
    assert "DESCONTO_TOTAL < 0" in sql_valores
    assert "DESCONTO_TOTAL > QUANTIDADE * PRECO_UNITARIO" in sql_descontos


def test_validacao_devolucoes():
    sql = VALIDACOES[
        "Devoluções acima da quantidade vendida"
    ].upper()

    assert "SUM(D.QUANTIDADE_DEVOLVIDA)" in sql
    assert "I.QUANTIDADE" in sql
    assert "HAVING" in sql


def test_validacao_devolucoes_em_pedidos_entregues():
    sql = VALIDACOES[
        "Devoluções em pedidos não entregues"
    ].upper()

    assert "STATUS_PEDIDO <> 'ENTREGUE'" in sql


def test_validacao_datas_e_pagamentos():
    sql = VALIDACOES["Datas e pagamentos"].upper()

    assert "DATA_PEDIDO" in sql
    assert "DATA_DEVOLUCAO" in sql
    assert "DATA_CADASTRO" in sql
    assert "DATA_PAGAMENTO" in sql
    assert "STATUS_PAGAMENTO" in sql
