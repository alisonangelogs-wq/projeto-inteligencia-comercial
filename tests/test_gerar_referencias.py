import pandas as pd

from scripts.config import (
    CATEGORIAS,
    ESTADOS_POR_REGIAO,
    TOTAL_CLIENTES,
    TOTAL_PRODUTOS,
)

from scripts.gerar_referencias import (
    CIDADES_POR_ESTADO,
    FAIXAS_PRECO,
    gerar_clientes,
    gerar_produtos,
)


def test_quantidade_clientes():
    clientes = gerar_clientes()

    assert len(clientes) == TOTAL_CLIENTES


def test_quantidade_produtos():
    produtos = gerar_produtos()

    assert len(produtos) == TOTAL_PRODUTOS


def test_ids_clientes_unicos():
    clientes = gerar_clientes()

    assert clientes["cliente_id"].is_unique


def test_emails_clientes_unicos():
    clientes = gerar_clientes()

    assert clientes["email"].is_unique


def test_regioes_estados_e_cidades_validos():
    clientes = gerar_clientes()

    estados_validos = {
        estado: regiao
        for regiao, estados in ESTADOS_POR_REGIAO.items()
        for estado in estados
    }

    for _, cliente in clientes.iterrows():
        assert cliente["estado"] in estados_validos

        assert cliente["regiao"] == estados_validos[
            cliente["estado"]
        ]

        assert cliente["cidade"] in CIDADES_POR_ESTADO[
            cliente["estado"]
        ]


def test_tipos_de_clientes_validos():
    clientes = gerar_clientes()

    assert set(clientes["tipo_cliente"]).issubset({"PF", "PJ"})


def test_ids_produtos_unicos():
    produtos = gerar_produtos()

    assert produtos["produto_id"].is_unique


def test_skus_produtos_unicos():
    produtos = gerar_produtos()

    assert produtos["sku"].is_unique


def test_categorias_produtos_validas():
    produtos = gerar_produtos()

    assert set(produtos["categoria"]).issubset(set(CATEGORIAS))


def test_precos_dentro_das_faixas():
    produtos = gerar_produtos()

    for _, produto in produtos.iterrows():
        minimo, maximo = FAIXAS_PRECO[produto["categoria"]]

        assert minimo <= produto["preco_referencia"] <= maximo


def test_custos_inferiores_aos_precos():
    produtos = gerar_produtos()

    assert (
        produtos["custo_unitario"] < produtos["preco_referencia"]
    ).all()


def test_produtos_ativos():
    produtos = gerar_produtos()

    assert produtos["ativo"].all()


def test_geracao_clientes_reprodutivel():
    primeira_geracao = gerar_clientes()
    segunda_geracao = gerar_clientes()

    pd.testing.assert_frame_equal(
        primeira_geracao,
        segunda_geracao,
    )


def test_geracao_produtos_reprodutivel():
    primeira_geracao = gerar_produtos()
    segunda_geracao = gerar_produtos()

    pd.testing.assert_frame_equal(
        primeira_geracao,
        segunda_geracao,
    )
