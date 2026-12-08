from sqlalchemy import text

from scripts.database import engine


VALIDACOES = {
    "Chaves primárias": """
        SELECT COUNT(*) FROM (
            SELECT cliente_id
            FROM staging.clientes
            GROUP BY cliente_id
            HAVING cliente_id IS NULL OR COUNT(*) > 1

            UNION ALL

            SELECT produto_id
            FROM staging.produtos
            GROUP BY produto_id
            HAVING produto_id IS NULL OR COUNT(*) > 1

            UNION ALL

            SELECT pedido_id
            FROM staging.pedidos
            GROUP BY pedido_id
            HAVING pedido_id IS NULL OR COUNT(*) > 1

            UNION ALL

            SELECT item_id
            FROM staging.itens_pedido
            GROUP BY item_id
            HAVING item_id IS NULL OR COUNT(*) > 1

            UNION ALL

            SELECT pagamento_id
            FROM staging.pagamentos
            GROUP BY pagamento_id
            HAVING pagamento_id IS NULL OR COUNT(*) > 1

            UNION ALL

            SELECT devolucao_id
            FROM staging.devolucoes
            GROUP BY devolucao_id
            HAVING devolucao_id IS NULL OR COUNT(*) > 1
        ) inconsistencias
    """,

    "Pedidos sem cliente": """
        SELECT COUNT(*)
        FROM staging.pedidos p
        LEFT JOIN staging.clientes c
            ON c.cliente_id = p.cliente_id
        WHERE c.cliente_id IS NULL
    """,

    "Itens sem pedido": """
        SELECT COUNT(*)
        FROM staging.itens_pedido i
        LEFT JOIN staging.pedidos p
            ON p.pedido_id = i.pedido_id
        WHERE p.pedido_id IS NULL
    """,

    "Itens sem produto": """
        SELECT COUNT(*)
        FROM staging.itens_pedido i
        LEFT JOIN staging.produtos p
            ON p.produto_id = i.produto_id
        WHERE p.produto_id IS NULL
    """,

    "Pagamentos sem pedido": """
        SELECT COUNT(*)
        FROM staging.pagamentos pg
        LEFT JOIN staging.pedidos p
            ON p.pedido_id = pg.pedido_id
        WHERE p.pedido_id IS NULL
    """,

    "Devoluções sem item": """
        SELECT COUNT(*)
        FROM staging.devolucoes d
        LEFT JOIN staging.itens_pedido i
            ON i.item_id = d.item_id
        WHERE i.item_id IS NULL
    """,

    "Itens com quantidade inválida": """
        SELECT COUNT(*)
        FROM staging.itens_pedido
        WHERE quantidade <= 0
    """,

    "Itens com valores negativos": """
        SELECT COUNT(*)
        FROM staging.itens_pedido
        WHERE preco_unitario < 0
           OR custo_unitario_venda < 0
           OR desconto_total < 0
    """,

    "Descontos acima do valor bruto": """
        SELECT COUNT(*)
        FROM staging.itens_pedido
        WHERE desconto_total > quantidade * preco_unitario
    """,

    "Devoluções com quantidade inválida": """
        SELECT COUNT(*)
        FROM staging.devolucoes
        WHERE quantidade_devolvida <= 0
    """,

    "Devoluções acima da quantidade vendida": """
        SELECT COUNT(*)
        FROM (
            SELECT
                d.item_id
            FROM staging.devolucoes d
            JOIN staging.itens_pedido i
                ON i.item_id = d.item_id
            GROUP BY d.item_id, i.quantidade
            HAVING SUM(d.quantidade_devolvida) > i.quantidade
        ) inconsistencias
    """,

    "Devoluções em pedidos não entregues": """
        SELECT COUNT(*)
        FROM staging.devolucoes d
        JOIN staging.itens_pedido i
            ON i.item_id = d.item_id
        JOIN staging.pedidos p
            ON p.pedido_id = i.pedido_id
        WHERE p.status_pedido <> 'entregue'
    """,

    "Pagamentos com valor inválido": """
        SELECT COUNT(*)
        FROM staging.pagamentos
        WHERE valor_pagamento <= 0
    """,

    "Datas e pagamentos": """
        SELECT
            (SELECT COUNT(*) FROM staging.pedidos
             WHERE data_pedido IS NULL
                OR data_pedido < DATE '2025-01-01'
                OR data_pedido > DATE '2026-12-07')
            +
            (SELECT COUNT(*)
             FROM staging.devolucoes d
             JOIN staging.itens_pedido i ON i.item_id = d.item_id
             JOIN staging.pedidos p ON p.pedido_id = i.pedido_id
             WHERE d.data_devolucao IS NULL
                OR d.data_devolucao < p.data_pedido
                OR d.data_devolucao > DATE '2026-12-07')
            +
            (SELECT COUNT(*) FROM staging.clientes
             WHERE data_cadastro IS NULL)
            +
            (SELECT COUNT(*)
             FROM staging.pagamentos pg
             JOIN staging.pedidos p ON p.pedido_id = pg.pedido_id
             WHERE
                (pg.status_pagamento = 'pendente'
                 AND pg.data_pagamento IS NOT NULL)
                OR
                (pg.status_pagamento IN ('confirmado', 'estornado')
                 AND pg.data_pagamento IS NULL)
                OR
                (pg.data_pagamento IS NOT NULL
                 AND (pg.data_pagamento < p.data_pedido
                      OR pg.data_pagamento > DATE '2026-12-07')))
    """
}


def validar_staging():
    total_inconsistencias = 0

    with engine.connect() as conexao:
        print("VALIDAÇÃO DA CAMADA STAGING\n")

        for descricao, consulta in VALIDACOES.items():
            quantidade = conexao.execute(
                text(consulta)
            ).scalar_one()

            status = "OK" if quantidade == 0 else "ERRO"

            print(
                f"[{status}] {descricao}: {quantidade}"
            )

            total_inconsistencias += quantidade

    print("\n" + "=" * 55)
    print(f"TOTAL DE INCONSISTÊNCIAS: {total_inconsistencias}")

    if total_inconsistencias:
        raise RuntimeError(
            "A validação do staging identificou inconsistências."
        )

    print("VALIDAÇÃO CONCLUÍDA COM SUCESSO.")


if __name__ == "__main__":
    validar_staging()
