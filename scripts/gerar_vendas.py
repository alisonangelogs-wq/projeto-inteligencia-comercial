import calendar
import random
from datetime import date

import pandas as pd

from scripts.config import (
    CATEGORIAS,
    END_DATE,
    RANDOM_SEED,
    START_DATE,
    TOTAL_PEDIDOS,
    MEDIA_ITENS_POR_PEDIDO,
    RAW_DATA_DIR,
)


# =====================================================
# CONFIGURAÇÃO
# =====================================================

rng = random.Random(RANDOM_SEED)

PESOS_CATEGORIAS = {
    "Computadores": 1.3,
    "Notebooks": 1.4,
    "Monitores": 1.1,
    "Armazenamento": 1.0,
    "Periféricos": 1.2,
    "Componentes": 1.3,
    "Impressoras": 0.9,
    "Acessórios": 1.2,
}

PESOS_MESES = {
    1: 0.85,
    2: 0.90,
    3: 1.00,
    4: 1.00,
    5: 1.05,
    6: 1.00,
    7: 0.95,
    8: 1.00,
    9: 1.05,
    10: 1.10,
    11: 1.45,
    12: 1.60,
}


# =====================================================
# GERAÇÃO DAS DATAS DOS PEDIDOS
# =====================================================

def gerar_datas_pedidos():
    meses_disponiveis = []

    ano_atual = START_DATE.year

    while ano_atual <= END_DATE.year:
        for mes in range(1, 13):
            primeiro_dia = date(ano_atual, mes, 1)

            ultimo_dia = date(
                ano_atual,
                mes,
                calendar.monthrange(ano_atual, mes)[1],
            )

            if ultimo_dia < START_DATE or primeiro_dia > END_DATE:
                continue

            inicio = max(primeiro_dia, START_DATE)
            fim = min(ultimo_dia, END_DATE)

            meses_disponiveis.append({
                "ano": ano_atual,
                "mes": mes,
                "inicio": inicio,
                "fim": fim,
                "peso": PESOS_MESES[mes],
            })

        ano_atual += 1

    datas = []

    pesos = [mes["peso"] for mes in meses_disponiveis]

    for _ in range(TOTAL_PEDIDOS):
        mes_escolhido = rng.choices(
            meses_disponiveis,
            weights=pesos,
            k=1,
        )[0]

        intervalo = (
            mes_escolhido["fim"] - mes_escolhido["inicio"]
        ).days

        data_pedido = mes_escolhido["inicio"].fromordinal(
            mes_escolhido["inicio"].toordinal()
            + rng.randint(0, intervalo)
        )

        datas.append(data_pedido)

    return sorted(datas)


# =====================================================
# DISTRIBUIÇÃO DOS STATUS
# =====================================================

def gerar_status_pedido(data_pedido):
    dias_ate_fim = (END_DATE - data_pedido).days

    if dias_ate_fim >= 15:
        opcoes = ["entregue", "cancelado"]
        pesos = [94, 6]

    elif dias_ate_fim >= 4:
        opcoes = ["entregue", "enviado", "cancelado"]
        pesos = [70, 25, 5]

    else:
        opcoes = [
            "entregue",
            "enviado",
            "em_processamento",
            "cancelado",
        ]
        pesos = [15, 55, 25, 5]

    return rng.choices(opcoes, weights=pesos, k=1)[0]


# =====================================================
# GERAÇÃO DOS PEDIDOS
# =====================================================

def gerar_pedidos(clientes):
    rng.seed(RANDOM_SEED)

    datas = gerar_datas_pedidos()

    clientes_ids = clientes["cliente_id"].tolist()

    pesos_clientes = [
        rng.gammavariate(1.4, 1.0)
        for _ in clientes_ids
    ]

    pedidos = []

    for pedido_id, data_pedido in enumerate(datas, start=1):

        cliente_id = rng.choices(
            clientes_ids,
            weights=pesos_clientes,
            k=1,
        )[0]

        status = gerar_status_pedido(data_pedido)

        canal = rng.choices(
            ["loja_fisica", "e_commerce"],
            weights=[30, 70],
            k=1,
        )[0]

        pedidos.append({
            "pedido_id": pedido_id,
            "cliente_id": cliente_id,
            "data_pedido": data_pedido,
            "status_pedido": status,
            "canal_venda": canal,
        })

    return pd.DataFrame(pedidos)


# =====================================================
# QUANTIDADE DE ITENS POR PEDIDO
# =====================================================

def gerar_quantidades_itens(total_pedidos):
    quantidade_um = round(total_pedidos * 0.20)
    quantidade_tres = round(total_pedidos * 0.20)

    quantidade_dois = (
        total_pedidos - quantidade_um - quantidade_tres
    )

    distribuicao = (
        [1] * quantidade_um
        + [2] * quantidade_dois
        + [3] * quantidade_tres
    )

    rng.shuffle(distribuicao)

    return distribuicao


# =====================================================
# SELEÇÃO DE PRODUTOS
# =====================================================

def selecionar_produtos(produtos, quantidade):
    disponiveis = produtos.to_dict("records")

    selecionados = []

    while len(selecionados) < quantidade:
        pesos = [
            PESOS_CATEGORIAS[produto["categoria"]]
            for produto in disponiveis
        ]

        escolhido = rng.choices(
            disponiveis,
            weights=pesos,
            k=1,
        )[0]

        selecionados.append(escolhido)
        disponiveis.remove(escolhido)

    return selecionados


# =====================================================
# GERAÇÃO DOS ITENS DE PEDIDO
# =====================================================

def gerar_itens_pedido(pedidos, produtos):
    rng.seed(RANDOM_SEED + 1)

    quantidades = gerar_quantidades_itens(len(pedidos))

    itens = []
    item_id = 1

    for pedido, quantidade_itens in zip(
        pedidos.to_dict("records"),
        quantidades,
    ):

        produtos_escolhidos = selecionar_produtos(
            produtos,
            quantidade_itens,
        )

        for produto in produtos_escolhidos:

            quantidade = rng.choices(
                [1, 2, 3],
                weights=[72, 23, 5],
                k=1,
            )[0]

            preco_unitario = round(
                produto["preco_referencia"]
                * rng.uniform(0.96, 1.04),
                2,
            )

            custo_unitario_venda = round(
                produto["custo_unitario"]
                * rng.uniform(0.97, 1.03),
                2,
            )

            valor_bruto = round(
                quantidade * preco_unitario,
                2,
            )

            percentual_desconto = rng.uniform(0.00, 0.08)

            desconto_total = round(
                valor_bruto * percentual_desconto,
                2,
            )

            itens.append({
                "item_id": item_id,
                "pedido_id": pedido["pedido_id"],
                "produto_id": produto["produto_id"],
                "quantidade": quantidade,
                "preco_unitario": preco_unitario,
                "custo_unitario_venda": custo_unitario_venda,
                "desconto_total": desconto_total,
            })

            item_id += 1

    return pd.DataFrame(itens)


# =====================================================
# EXECUÇÃO E EXPORTAÇÃO
# =====================================================

def main():
    rng.seed(RANDOM_SEED)

    clientes = pd.read_csv(
        RAW_DATA_DIR / "clientes.csv"
    )

    produtos = pd.read_csv(
        RAW_DATA_DIR / "produtos.csv"
    )

    pedidos = gerar_pedidos(clientes)

    itens = gerar_itens_pedido(
        pedidos,
        produtos,
    )

    pedidos.to_csv(
        RAW_DATA_DIR / "pedidos.csv",
        index=False,
        encoding="utf-8-sig",
    )

    itens.to_csv(
        RAW_DATA_DIR / "itens_pedido.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("Geração comercial concluída.")
    print(f"Pedidos: {len(pedidos)}")
    print(f"Itens de pedidos: {len(itens)}")
    print(f"Data inicial: {pedidos['data_pedido'].min()}")
    print(f"Data final: {pedidos['data_pedido'].max()}")
    print(f"Arquivos salvos em: {RAW_DATA_DIR}")


if __name__ == "__main__":
    main()
