from unittest.mock import MagicMock, patch

import pytest

from scripts.carregar_fato_vendas import (
    SQL_VERIFICAR_DIMENSOES,
    SQL_CONTAR_ITENS,
    SQL_CARREGAR_FATO,
    main,
)


# =====================================================
# TESTES DAS CONSULTAS SQL
# =====================================================

def test_sql_verifica_todas_as_dimensoes():
    sql = str(SQL_VERIFICAR_DIMENSOES).upper()

    assert "STAGING.ITENS_PEDIDO" in sql
    assert "STAGING.PEDIDOS" in sql
    assert "DW.DIM_CLIENTES" in sql
    assert "DW.DIM_PRODUTOS" in sql
    assert "DW.DIM_TEMPO" in sql
    assert "LEFT JOIN" in sql
    assert "IS NULL" in sql
    assert "ENTREGUE" in sql


def test_sql_conta_apenas_itens_de_pedidos_entregues():
    sql = str(SQL_CONTAR_ITENS).upper()

    assert "COUNT(*)" in sql
    assert "STAGING.ITENS_PEDIDO" in sql
    assert "STAGING.PEDIDOS" in sql
    assert "STATUS_PEDIDO = 'ENTREGUE'" in sql


def test_sql_carrega_fato_vendas():
    sql = str(SQL_CARREGAR_FATO).upper()

    assert "INSERT INTO DW.FATO_VENDAS" in sql
    assert "STAGING.ITENS_PEDIDO" in sql
    assert "STAGING.DEVOLUCOES" in sql
    assert "DW.DIM_CLIENTES" in sql
    assert "DW.DIM_PRODUTOS" in sql
    assert "DW.DIM_TEMPO" in sql


def test_sql_agrega_devolucoes_por_item():
    sql = str(SQL_CARREGAR_FATO).upper()

    assert "DEVOLUCOES_AGRUPADAS" in sql
    assert "SUM(QUANTIDADE_DEVOLVIDA)" in sql
    assert "GROUP BY ITEM_ID" in sql
    assert "COALESCE" in sql


def test_sql_calcula_quantidade_liquida():
    sql = " ".join(str(SQL_CARREGAR_FATO).upper().split())

    assert "QUANTIDADE_VENDIDA - QUANTIDADE_DEVOLVIDA" in sql
    assert "QUANTIDADE_LIQUIDA" in sql


def test_sql_calcula_faturamento_liquido():
    sql = " ".join(str(SQL_CARREGAR_FATO).upper().split())

    assert "VALOR_BRUTO - VALOR_DESCONTO - VALOR_DEVOLVIDO" in sql
    assert "FATURAMENTO_LIQUIDO" in sql


def test_sql_calcula_cmv_e_lucro_bruto():
    sql = str(SQL_CARREGAR_FATO).upper()

    assert "AS CMV" in sql
    assert "FATURAMENTO_LIQUIDO - CMV AS LUCRO_BRUTO" in sql


def test_sql_calcula_margem_com_protecao_para_zero():
    sql = str(SQL_CARREGAR_FATO).upper()

    assert "CASE" in sql
    assert "WHEN FATURAMENTO_LIQUIDO > 0" in sql
    assert "ELSE NULL" in sql
    assert "MARGEM_BRUTA_PERCENTUAL" in sql


def test_sql_atualiza_registros_existentes():
    sql = str(SQL_CARREGAR_FATO).upper()

    assert "ON CONFLICT (ITEM_ID)" in sql
    assert "DO UPDATE SET" in sql
    assert "FATURAMENTO_LIQUIDO = EXCLUDED.FATURAMENTO_LIQUIDO" in sql
    assert "LUCRO_BRUTO = EXCLUDED.LUCRO_BRUTO" in sql


# =====================================================
# TESTES DA EXECUÇÃO DA CARGA
# =====================================================

@patch("scripts.carregar_fato_vendas.engine")
def test_main_executa_carga_com_sucesso(mock_engine):
    conn = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conn

    conn.execute.side_effect = [
        MagicMock(scalar_one=MagicMock(return_value=0)),
        MagicMock(scalar_one=MagicMock(return_value=3589)),
        MagicMock(rowcount=3589),
    ]

    main()

    assert conn.execute.call_count == 3
    mock_engine.begin.assert_called_once_with()


@patch("scripts.carregar_fato_vendas.engine")
def test_main_interrompe_se_existirem_dimensoes_ausentes(mock_engine):
    conn = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conn

    conn.execute.return_value.scalar_one.return_value = 5

    with pytest.raises(RuntimeError, match="5"):
        main()

    assert conn.execute.call_count == 1


@patch("scripts.carregar_fato_vendas.engine")
def test_main_nao_carrega_fato_com_dimensoes_ausentes(mock_engine):
    conn = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conn

    conn.execute.return_value.scalar_one.return_value = 3

    with pytest.raises(RuntimeError):
        main()

    chamadas = [
        str(chamada.args[0])
        for chamada in conn.execute.call_args_list
    ]

    assert all(
        "INSERT INTO DW.FATO_VENDAS" not in sql.upper()
        for sql in chamadas
    )


@patch("scripts.carregar_fato_vendas.engine")
def test_main_interrompe_se_houver_divergencia_na_carga(mock_engine):
    conn = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conn

    conn.execute.side_effect = [
        MagicMock(scalar_one=MagicMock(return_value=0)),
        MagicMock(scalar_one=MagicMock(return_value=3589)),
        MagicMock(rowcount=3588),
    ]

    with pytest.raises(RuntimeError, match="Divergência na carga"):
        main()

    assert conn.execute.call_count == 3


@patch("scripts.carregar_fato_vendas.engine")
def test_main_detecta_quantidade_processada_incorreta(mock_engine):
    conn = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conn

    conn.execute.side_effect = [
        MagicMock(scalar_one=MagicMock(return_value=0)),
        MagicMock(scalar_one=MagicMock(return_value=100)),
        MagicMock(rowcount=90),
    ]

    with pytest.raises(RuntimeError, match="esperados 100"):
        main()


@patch("scripts.carregar_fato_vendas.engine")
def test_main_aceita_carga_sem_itens(mock_engine):
    conn = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conn

    conn.execute.side_effect = [
        MagicMock(scalar_one=MagicMock(return_value=0)),
        MagicMock(scalar_one=MagicMock(return_value=0)),
        MagicMock(rowcount=0),
    ]

    main()

    assert conn.execute.call_count == 3


@patch("scripts.carregar_fato_vendas.engine")
def test_main_utiliza_uma_transacao(mock_engine):
    conn = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conn

    conn.execute.side_effect = [
        MagicMock(scalar_one=MagicMock(return_value=0)),
        MagicMock(scalar_one=MagicMock(return_value=10)),
        MagicMock(rowcount=10),
    ]

    main()

    mock_engine.begin.assert_called_once_with()
