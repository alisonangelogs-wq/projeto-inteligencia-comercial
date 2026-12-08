from datetime import timedelta
import pandas as pd

from scripts.config import (
    CATEGORIAS,
    END_DATE,
    START_DATE,
    TOTAL_PEDIDOS,
)

from scripts.gerar_referencias import (
    FAIXAS_PRECO,
    gerar_clientes,
    gerar_produtos,
)

from scripts.gerar_vendas import (
    PESOS_CATEGORIAS,
    gerar_datas_pedidos,
    gerar_status_pedido,
    gerar_pedidos,
    gerar_quantidades_itens,
    selecionar_produtos,
    gerar_itens_pedido,
)


def obter_dados():
    return gerar_clientes(), gerar_produtos()


def test_quantidade_datas_pedidos():
    datas = gerar_datas_pedidos()

    assert len(datas) == TOTAL_PEDIDOS


def test_datas_dentro_do_periodo():
    datas = gerar_datas_pedidos()

    assert all(START_DATE <= data <= END_DATE for data in datas)


def test_datas_ordenadas():
    datas = gerar_datas_pedidos()

    assert datas == sorted(datas)


def test_quantidade_pedidos():
    clientes, _ = obter_dados()

    pedidos = gerar_pedidos(clientes)

    assert len(pedidos) == TOTAL_PEDIDOS


def test_ids_pedidos_unicos():
    clientes, _ = obter_dados()

    pedidos = gerar_pedidos(clientes)

    assert pedidos["pedido_id"].is_unique


def test_clientes_dos_pedidos_validos():
    clientes, _ = obter_dados()

    pedidos = gerar_pedidos(clientes)

    assert set(pedidos["cliente_id"]).issubset(
        set(clientes["cliente_id"])
    )

def test_status_compativeis_com_data():
    datas = [
        END_DATE,
        END_DATE - timedelta(days=4),
        END_DATE - timedelta(days=15),
    ]

    for data in datas:
        status = gerar_status_pedido(data)

        if (END_DATE - data).days >= 15:
            assert status in {"entregue", "cancelado"}

        elif (END_DATE - data).days >= 4:
            assert status in {"entregue", "enviado", "cancelado"}

        else:
            assert status in {
                "entregue",
                "enviado",
                "em_processamento",
                "cancelado",
            }


def test_canais_venda_validos():
    clientes, _ = obter_dados()

    pedidos = gerar_pedidos(clientes)

    assert set(pedidos["canal_venda"]).issubset(
        {"loja_fisica", "e_commerce"}
    )

def test_status_compativeis_com_data():
    datas = [
        END_DATE,
        END_DATE - timedelta(days=4),
        END_DATE - timedelta(days=15),
    ]

    for data in datas:
        status = gerar_status_pedido(data)

        if (END_DATE - data).days >= 15:
            assert status in {"entregue", "cancelado"}
        elif (END_DATE - data).days >= 4:
            assert status in {"entregue", "enviado", "cancelado"}
        else:
            assert status in {
                "entregue",
                "enviado",
                "em_processamento",
                "cancelado",
            }

def test_status_compativeis_com_data():
    datas = [
        END_DATE,
        END_DATE - timedelta(days=4),
        END_DATE - timedelta(days=15),
    ]

    for data in datas:
        status = gerar_status_pedido(data)

        if (END_DATE - data).days >= 15:
            assert status in {"entregue", "cancelado"}
        elif (END_DATE - data).days >= 4:
            assert status in {"entregue", "enviado", "cancelado"}
        else:
            assert status in {
                "entregue",
                "enviado",
                "em_processamento",
                "cancelado",
            }

def test_quantidades_itens_por_pedido():
    quantidades = gerar_quantidades_itens(100)

    assert len(quantidades) == 100
    assert set(quantidades).issubset({1, 2, 3})


def test_selecao_sem_repeticao_de_produtos():
    _, produtos = obter_dados()

    selecionados = selecionar_produtos(produtos, 3)

    ids = [produto["produto_id"] for produto in selecionados]

    assert len(ids) == len(set(ids))


def test_geracao_itens_pedido():
    clientes, produtos = obter_dados()

    pedidos = gerar_pedidos(clientes)

    itens = gerar_itens_pedido(pedidos, produtos)

    assert not itens.empty
    assert itens["item_id"].is_unique
    assert set(itens["pedido_id"]).issubset(
        set(pedidos["pedido_id"])
    )
    assert set(itens["produto_id"]).issubset(
        set(produtos["produto_id"])
    )


def test_quantidades_e_valores_itens():
    clientes, produtos = obter_dados()

    pedidos = gerar_pedidos(clientes)

    itens = gerar_itens_pedido(pedidos, produtos)

    assert itens["quantidade"].between(1, 3).all()

    assert (itens["preco_unitario"] > 0).all()

    assert (itens["custo_unitario_venda"] > 0).all()

    assert (itens["desconto_total"] >= 0).all()

    assert (
        itens["desconto_total"]
        <= itens["quantidade"] * itens["preco_unitario"] * 0.08 + 0.01
    ).all()


def test_precos_proximos_a_referencia():
    _, produtos = obter_dados()

    pedidos = pd.DataFrame({
        "pedido_id": [1],
    })

    itens = gerar_itens_pedido(
        pedidos,
        produtos,
    )

    precos = produtos.set_index("produto_id")["preco_referencia"]

    for _, item in itens.iterrows():
        referencia = precos.loc[item["produto_id"]]

        assert referencia * 0.96 - 0.01 <= item["preco_unitario"]
        assert item["preco_unitario"] <= referencia * 1.04 + 0.01


def test_geracao_pedidos_reprodutivel():
    clientes, _ = obter_dados()

    primeira = gerar_pedidos(clientes)
    segunda = gerar_pedidos(clientes)

    pd.testing.assert_frame_equal(primeira, segunda)


def test_geracao_itens_reprodutivel():
    clientes, produtos = obter_dados()

    pedidos = gerar_pedidos(clientes)

    primeira = gerar_itens_pedido(pedidos, produtos)
    segunda = gerar_itens_pedido(pedidos, produtos)

    pd.testing.assert_frame_equal(primeira, segunda)
