import random
from datetime import timedelta

import pandas as pd

from scripts.config import (
    END_DATE,
    RANDOM_SEED,
    RAW_DATA_DIR,
)

TAXA_DEVOLUCAO = 0.08

PESOS_MOTIVOS = {
    "defeito": 35,
    "arrependimento": 25,
    "produto_incorreto": 15,
    "avaria_transporte": 15,
    "incompatibilidade": 10,
}


def gerar_devolucoes(pedidos, itens):
    rng = random.Random(RANDOM_SEED + 3)

    pedidos_entregues = pedidos[
        pedidos["status_pedido"] == "entregue"
    ].copy()

    itens_elegiveis = itens.merge(
        pedidos_entregues[["pedido_id", "data_pedido"]],
        on="pedido_id",
        how="inner",
        validate="many_to_one",
    )

    devolucoes = []
    devolucao_id = 1

    for item in itens_elegiveis.to_dict("records"):

        if rng.random() >= TAXA_DEVOLUCAO:
            continue

        quantidade_vendida = int(item["quantidade"])

        quantidade_devolvida = rng.randint(
            1,
            quantidade_vendida,
        )

        # Permite dividir uma devolução em dois eventos.
        if (
            quantidade_devolvida >= 2
            and rng.random() < 0.25
        ):
            primeira_parte = rng.randint(
                1,
                quantidade_devolvida - 1,
            )

            quantidades = [
                primeira_parte,
                quantidade_devolvida - primeira_parte,
            ]
        else:
            quantidades = [quantidade_devolvida]

        data_pedido = pd.to_datetime(
            item["data_pedido"]
        ).date()

        dias_disponiveis = (
            END_DATE - data_pedido
        ).days

        for quantidade_evento in quantidades:

            dias_ate_devolucao = rng.randint(
                0,
                min(30, dias_disponiveis),
            )

            data_devolucao = (
                data_pedido
                + timedelta(days=dias_ate_devolucao)
            )

            motivo = rng.choices(
                list(PESOS_MOTIVOS.keys()),
                weights=list(PESOS_MOTIVOS.values()),
                k=1,
            )[0]

            devolucoes.append({
                "devolucao_id": devolucao_id,
                "item_id": item["item_id"],
                "data_devolucao": data_devolucao,
                "quantidade_devolvida": quantidade_evento,
                "motivo": motivo,
            })

            devolucao_id += 1

    return pd.DataFrame(
        devolucoes,
        columns=[
            "devolucao_id",
            "item_id",
            "data_devolucao",
            "quantidade_devolvida",
            "motivo",
        ],
    )


def main():
    pedidos = pd.read_csv(
        RAW_DATA_DIR / "pedidos.csv"
    )

    itens = pd.read_csv(
        RAW_DATA_DIR / "itens_pedido.csv"
    )

    devolucoes = gerar_devolucoes(
        pedidos,
        itens,
    )

    devolucoes.to_csv(
        RAW_DATA_DIR / "devolucoes.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("Geração de devoluções concluída.")
    print(f"Registros de devolução: {len(devolucoes)}")
    print(
        "Unidades devolvidas: "
        f"{devolucoes['quantidade_devolvida'].sum()}"
    )

    if not devolucoes.empty:
        print("\nDistribuição dos motivos:")
        print(devolucoes["motivo"].value_counts())

    print(
        f"\nArquivo salvo em: "
        f"{RAW_DATA_DIR / 'devolucoes.csv'}"
    )


if __name__ == "__main__":
    main()
