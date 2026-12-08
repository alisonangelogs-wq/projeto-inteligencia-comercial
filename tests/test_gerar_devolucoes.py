import pandas as pd

from scripts.config import END_DATE
from scripts.gerar_referencias import gerar_clientes, gerar_produtos
from scripts.gerar_vendas import gerar_pedidos, gerar_itens_pedido
from scripts.gerar_devolucoes import (
    PESOS_MOTIVOS,
    TAXA_DEVOLUCAO,
    gerar_devolucoes,
)


def obter_dados():
    clientes = gerar_clientes()
    produtos = gerar_produtos()
    pedidos = gerar_pedidos(clientes)
    itens = gerar_itens_pedido(pedidos, produtos)

    return pedidos, itens


def test_colunas_devolucoes():
    pedidos, itens = obter_dados()
    devolucoes = gerar_devolucoes(pedidos, itens)

    assert devolucoes.columns.tolist() == [
        "devolucao_id",
        "item_id",
        "data_devolucao",
        "quantidade_devolvida",
        "motivo",
    ]


def test_ids_devolucoes_unicos():
    pedidos, itens = obter_dados()
    devolucoes = gerar_devolucoes(pedidos, itens)

    assert devolucoes["devolucao_id"].is_unique


def test_ids_devolucoes_sequenciais():
    pedidos, itens = obter_dados()
    devolucoes = gerar_devolucoes(pedidos, itens)

    assert devolucoes["devolucao_id"].tolist() == list(
        range(1, len(devolucoes) + 1)
    )


def test_devolucoes_apenas_pedidos_entregues():
    pedidos, itens = obter_dados()
    devolucoes = gerar_devolucoes(pedidos, itens)

    pedidos_entregues = pedidos.loc[
        pedidos["status_pedido"] == "entregue",
        "pedido_id",
    ]

    itens_entregues = itens[
        itens["pedido_id"].isin(pedidos_entregues)
    ]

    assert set(devolucoes["item_id"]).issubset(
        set(itens_entregues["item_id"])
    )


def test_itens_devolvidos_existentes():
    pedidos, itens = obter_dados()
    devolucoes = gerar_devolucoes(pedidos, itens)

    assert set(devolucoes["item_id"]).issubset(
        set(itens["item_id"])
    )


def test_quantidades_devolvidas_positivas():
    pedidos, itens = obter_dados()
    devolucoes = gerar_devolucoes(pedidos, itens)

    assert (devolucoes["quantidade_devolvida"] > 0).all()


def test_quantidade_devolvida_nao_supera_vendida():
    pedidos, itens = obter_dados()
    devolucoes = gerar_devolucoes(pedidos, itens)

    quantidades_devolvidas = (
        devolucoes.groupby("item_id")["quantidade_devolvida"]
        .sum()
    )

    quantidades_vendidas = itens.set_index("item_id")["quantidade"]

    for item_id, quantidade in quantidades_devolvidas.items():
        assert quantidade <= quantidades_vendidas[item_id]


def test_datas_devolucao_validas():
    pedidos, itens = obter_dados()
    devolucoes = gerar_devolucoes(pedidos, itens)

    dados = devolucoes.merge(
        itens[["item_id", "pedido_id"]],
        on="item_id",
        validate="many_to_one",
    ).merge(
        pedidos[["pedido_id", "data_pedido"]],
        on="pedido_id",
        validate="many_to_one",
    )

    for registro in dados.to_dict("records"):
        data_devolucao = registro["data_devolucao"]
        data_pedido = pd.to_datetime(
            registro["data_pedido"]
        ).date()

        assert data_devolucao >= data_pedido
        assert data_devolucao <= END_DATE
        assert (data_devolucao - data_pedido).days <= 30


def test_motivos_devolucao_validos():
    pedidos, itens = obter_dados()
    devolucoes = gerar_devolucoes(pedidos, itens)

    assert set(devolucoes["motivo"]).issubset(
        PESOS_MOTIVOS.keys()
    )


def test_geracao_devolucoes_reprodutivel():
    pedidos, itens = obter_dados()

    devolucoes_1 = gerar_devolucoes(pedidos, itens)
    devolucoes_2 = gerar_devolucoes(pedidos, itens)

    pd.testing.assert_frame_equal(devolucoes_1, devolucoes_2)


def test_quantidade_total_devolvida_consistente():
    pedidos, itens = obter_dados()
    devolucoes = gerar_devolucoes(pedidos, itens)

    assert devolucoes["quantidade_devolvida"].sum() >= len(
        devolucoes
    )
