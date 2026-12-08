import pandas as pd

from scripts.config import END_DATE, TOTAL_PEDIDOS
from scripts.gerar_referencias import gerar_clientes, gerar_produtos
from scripts.gerar_vendas import gerar_pedidos, gerar_itens_pedido
from scripts.gerar_pagamentos import (
    PESOS_FORMAS_PAGAMENTO,
    gerar_pagamentos,
)


def obter_dados():
    clientes = gerar_clientes()
    produtos = gerar_produtos()
    pedidos = gerar_pedidos(clientes)
    itens = gerar_itens_pedido(pedidos, produtos)

    return pedidos, itens


def test_quantidade_pagamentos():
    pedidos, itens = obter_dados()
    pagamentos = gerar_pagamentos(pedidos, itens)

    assert len(pagamentos) == TOTAL_PEDIDOS


def test_ids_pagamentos_unicos():
    pedidos, itens = obter_dados()
    pagamentos = gerar_pagamentos(pedidos, itens)

    assert pagamentos["pagamento_id"].is_unique


def test_ids_pagamentos_sequenciais():
    pedidos, itens = obter_dados()
    pagamentos = gerar_pagamentos(pedidos, itens)

    assert pagamentos["pagamento_id"].tolist() == list(
        range(1, len(pagamentos) + 1)
    )


def test_um_pagamento_por_pedido():
    pedidos, itens = obter_dados()
    pagamentos = gerar_pagamentos(pedidos, itens)

    assert pagamentos["pedido_id"].is_unique
    assert set(pagamentos["pedido_id"]) == set(pedidos["pedido_id"])


def test_formas_pagamento_validas():
    pedidos, itens = obter_dados()
    pagamentos = gerar_pagamentos(pedidos, itens)

    assert set(pagamentos["forma_pagamento"]).issubset(
        PESOS_FORMAS_PAGAMENTO.keys()
    )


def test_status_pagamento_compativeis_com_pedido():
    pedidos, itens = obter_dados()
    pagamentos = gerar_pagamentos(pedidos, itens)

    dados = pagamentos.merge(
        pedidos[["pedido_id", "status_pedido"]],
        on="pedido_id",
        validate="one_to_one",
    )

    for registro in dados.to_dict("records"):
        if registro["status_pedido"] == "entregue":
            assert registro["status_pagamento"] == "confirmado"

        elif registro["status_pedido"] == "em_processamento":
            assert registro["status_pagamento"] == "pendente"

        elif registro["status_pedido"] == "enviado":
            assert registro["status_pagamento"] in {
                "confirmado",
                "pendente",
            }

        else:
            assert registro["status_pagamento"] in {
                "estornado",
                "pendente",
            }


def test_datas_pagamento_compativeis_com_status():
    pedidos, itens = obter_dados()
    pagamentos = gerar_pagamentos(pedidos, itens)

    for registro in pagamentos.to_dict("records"):
        if registro["status_pagamento"] in {"confirmado", "estornado"}:
            assert pd.notna(registro["data_pagamento"])
            assert registro["data_pagamento"] <= END_DATE
        else:
            assert pd.isna(registro["data_pagamento"])


def test_valores_pagamento_corretos():
    pedidos, itens = obter_dados()
    pagamentos = gerar_pagamentos(pedidos, itens)

    itens_calculados = itens.copy()

    itens_calculados["valor_liquido"] = (
        itens_calculados["quantidade"]
        * itens_calculados["preco_unitario"]
        - itens_calculados["desconto_total"]
    ).round(2)

    valores_esperados = (
        itens_calculados.groupby("pedido_id")["valor_liquido"]
        .sum()
        .round(2)
        .to_dict()
    )

    for registro in pagamentos.to_dict("records"):
        assert registro["valor_pagamento"] == valores_esperados[
            registro["pedido_id"]
        ]


def test_valores_pagamento_nao_negativos():
    pedidos, itens = obter_dados()
    pagamentos = gerar_pagamentos(pedidos, itens)

    assert (pagamentos["valor_pagamento"] >= 0).all()


def test_geracao_pagamentos_reprodutivel():
    pedidos, itens = obter_dados()

    pagamentos_1 = gerar_pagamentos(pedidos, itens)
    pagamentos_2 = gerar_pagamentos(pedidos, itens)

    pd.testing.assert_frame_equal(pagamentos_1, pagamentos_2)
