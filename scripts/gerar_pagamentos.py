import random
from datetime import timedelta

import pandas as pd

from scripts.config import (
    END_DATE,
    RANDOM_SEED,
    RAW_DATA_DIR,
)

PESOS_FORMAS_PAGAMENTO = {
    "pix": 35,
    "cartao_credito": 40,
    "cartao_debito": 15,
    "boleto": 10,
}


def gerar_pagamentos(pedidos, itens):
    rng = random.Random(RANDOM_SEED + 2)

    itens_calculados = itens.copy()

    itens_calculados["valor_liquido"] = (
        itens_calculados["quantidade"]
        * itens_calculados["preco_unitario"]
        - itens_calculados["desconto_total"]
    ).round(2)

    valores_pedidos = (
        itens_calculados.groupby("pedido_id")["valor_liquido"]
        .sum()
        .round(2)
        .to_dict()
    )

    pagamentos = []

    for pedido in pedidos.to_dict("records"):
        status_pedido = pedido["status_pedido"]

        if status_pedido == "entregue":
            status_pagamento = "confirmado"

        elif status_pedido == "enviado":
            status_pagamento = rng.choices(
                ["confirmado", "pendente"],
                weights=[65, 35],
                k=1,
            )[0]

        elif status_pedido == "em_processamento":
            status_pagamento = "pendente"

        else:
            status_pagamento = rng.choices(
                ["estornado", "pendente"],
                weights=[70, 30],
                k=1,
            )[0]

        forma_pagamento = rng.choices(
            list(PESOS_FORMAS_PAGAMENTO.keys()),
            weights=list(PESOS_FORMAS_PAGAMENTO.values()),
            k=1,
        )[0]

        data_pedido = pd.to_datetime(
            pedido["data_pedido"]
        ).date()

        if status_pagamento in ["confirmado", "estornado"]:
            dias_ate_pagamento = rng.randint(0, 3)

            data_pagamento = min(
                data_pedido + timedelta(days=dias_ate_pagamento),
                END_DATE,
            )
        else:
            data_pagamento = None

        valor_pagamento = valores_pedidos[pedido["pedido_id"]]

        pagamentos.append({
            "pagamento_id": len(pagamentos) + 1,
            "pedido_id": pedido["pedido_id"],
            "data_pagamento": data_pagamento,
            "forma_pagamento": forma_pagamento,
            "valor_pagamento": valor_pagamento,
            "status_pagamento": status_pagamento,
        })

    return pd.DataFrame(pagamentos)


def main():
    pedidos = pd.read_csv(
        RAW_DATA_DIR / "pedidos.csv"
    )

    itens = pd.read_csv(
        RAW_DATA_DIR / "itens_pedido.csv"
    )

    pagamentos = gerar_pagamentos(pedidos, itens)

    pagamentos.to_csv(
        RAW_DATA_DIR / "pagamentos.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("Geração de pagamentos concluída.")
    print(f"Pagamentos: {len(pagamentos)}")
    print(
        f"Valor total registrado: "
        f"R$ {pagamentos['valor_pagamento'].sum():,.2f}"
    )
    print("\nDistribuição dos status:")
    print(pagamentos["status_pagamento"].value_counts())
    print("\nDistribuição das formas de pagamento:")
    print(pagamentos["forma_pagamento"].value_counts())
    print(f"\nArquivo salvo em: {RAW_DATA_DIR / 'pagamentos.csv'}")


if __name__ == "__main__":
    main()
