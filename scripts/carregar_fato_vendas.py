from sqlalchemy import text

from scripts.database import engine


# =====================================================
# CARGA DA TABELA FATO VENDAS
# DATA WAREHOUSE - COMERCIAL HORIZONTE
# =====================================================

SQL_VERIFICAR_DIMENSOES = text("""
    SELECT COUNT(*)
    FROM staging.itens_pedido ip
    JOIN staging.pedidos p
        ON p.pedido_id = ip.pedido_id
    LEFT JOIN dw.dim_clientes dc
        ON dc.cliente_id = p.cliente_id
    LEFT JOIN dw.dim_produtos dp
        ON dp.produto_id = ip.produto_id
    LEFT JOIN dw.dim_tempo dt
        ON dt.data = p.data_pedido
    WHERE p.status_pedido = 'entregue'
      AND (
          dc.cliente_sk IS NULL
          OR dp.produto_sk IS NULL
          OR dt.tempo_sk IS NULL
      );
""")


SQL_CONTAR_ITENS = text("""
    SELECT COUNT(*)
    FROM staging.itens_pedido ip
    JOIN staging.pedidos p
        ON p.pedido_id = ip.pedido_id
    WHERE p.status_pedido = 'entregue';
""")


SQL_CARREGAR_FATO = text("""
    WITH devolucoes_agrupadas AS (
        SELECT
            item_id,
            SUM(quantidade_devolvida)::INTEGER
                AS quantidade_devolvida
        FROM staging.devolucoes
        GROUP BY item_id
    ),

    base AS (
        SELECT
            ip.item_id,
            ip.pedido_id,
            dc.cliente_sk,
            dp.produto_sk,
            dt.tempo_sk,

            ip.quantidade AS quantidade_vendida,

            COALESCE(
                da.quantidade_devolvida, 0
            ) AS quantidade_devolvida,

            ip.preco_unitario AS valor_unitario,

            (
                ip.quantidade * ip.preco_unitario
            )::NUMERIC(14,2) AS valor_bruto,

            ip.desconto_total AS valor_desconto,
            ip.custo_unitario_venda,

            (
                (
                    (
                        ip.quantidade * ip.preco_unitario
                        - ip.desconto_total
                    )::NUMERIC
                    / ip.quantidade
                ) * COALESCE(
                    da.quantidade_devolvida, 0
                )
            ) AS valor_devolvido

        FROM staging.itens_pedido ip

        JOIN staging.pedidos p
            ON p.pedido_id = ip.pedido_id

        JOIN dw.dim_clientes dc
            ON dc.cliente_id = p.cliente_id

        JOIN dw.dim_produtos dp
            ON dp.produto_id = ip.produto_id

        JOIN dw.dim_tempo dt
            ON dt.data = p.data_pedido

        LEFT JOIN devolucoes_agrupadas da
            ON da.item_id = ip.item_id

        WHERE p.status_pedido = 'entregue'
    ),

    calculos AS (
        SELECT
            item_id,
            pedido_id,
            cliente_sk,
            produto_sk,
            tempo_sk,

            quantidade_vendida,
            quantidade_devolvida,

            quantidade_vendida
                - quantidade_devolvida
                AS quantidade_liquida,

            valor_unitario,
            valor_bruto,
            valor_desconto,
            valor_devolvido,

            valor_bruto
                - valor_desconto
                - valor_devolvido
                AS faturamento_liquido,

            (
                quantidade_vendida
                - quantidade_devolvida
            ) * custo_unitario_venda AS cmv

        FROM base
    )

    INSERT INTO dw.fato_vendas (
        item_id,
        pedido_id,
        cliente_sk,
        produto_sk,
        tempo_sk,
        quantidade_vendida,
        quantidade_devolvida,
        quantidade_liquida,
        valor_unitario,
        valor_bruto,
        valor_desconto,
        valor_devolvido,
        faturamento_liquido,
        cmv,
        lucro_bruto,
        margem_bruta_percentual
    )

    SELECT
        item_id,
        pedido_id,
        cliente_sk,
        produto_sk,
        tempo_sk,
        quantidade_vendida,
        quantidade_devolvida,
        quantidade_liquida,
        valor_unitario,
        valor_bruto,
        valor_desconto,
        valor_devolvido,
        faturamento_liquido,
        cmv,

        faturamento_liquido - cmv AS lucro_bruto,

        CASE
            WHEN faturamento_liquido > 0
            THEN ROUND(
                (
                    (
                        faturamento_liquido - cmv
                    ) / faturamento_liquido
                ) * 100,
                4
            )
            ELSE NULL
        END AS margem_bruta_percentual

    FROM calculos

    ON CONFLICT (item_id)
    DO UPDATE SET
        pedido_id = EXCLUDED.pedido_id,
        cliente_sk = EXCLUDED.cliente_sk,
        produto_sk = EXCLUDED.produto_sk,
        tempo_sk = EXCLUDED.tempo_sk,
        quantidade_vendida = EXCLUDED.quantidade_vendida,
        quantidade_devolvida = EXCLUDED.quantidade_devolvida,
        quantidade_liquida = EXCLUDED.quantidade_liquida,
        valor_unitario = EXCLUDED.valor_unitario,
        valor_bruto = EXCLUDED.valor_bruto,
        valor_desconto = EXCLUDED.valor_desconto,
        valor_devolvido = EXCLUDED.valor_devolvido,
        faturamento_liquido = EXCLUDED.faturamento_liquido,
        cmv = EXCLUDED.cmv,
        lucro_bruto = EXCLUDED.lucro_bruto,
        margem_bruta_percentual = EXCLUDED.margem_bruta_percentual;
""")


def main():
    """Executa a carga da tabela fato em uma transação."""

    print("=" * 60)
    print("CARGA DA TABELA FATO VENDAS")
    print("=" * 60)

    with engine.begin() as conn:

        inconsistencias = conn.execute(
            SQL_VERIFICAR_DIMENSOES
        ).scalar_one()

        if inconsistencias > 0:
            raise RuntimeError(
                f"Foram encontrados {inconsistencias} "
                "itens sem correspondência dimensional."
            )

        total_esperado = conn.execute(
            SQL_CONTAR_ITENS
        ).scalar_one()

        resultado = conn.execute(SQL_CARREGAR_FATO)
        total_processado = resultado.rowcount

        if total_processado != total_esperado:
            raise RuntimeError(
                "Divergência na carga da fato: "
                f"esperados {total_esperado}, "
                f"processados {total_processado}."
            )

    print("-" * 60)
    print(f"Itens entregues esperados: {total_esperado}")
    print(f"Itens processados: {total_processado}")
    print("CARGA DA FATO VENDAS CONCLUÍDA COM SUCESSO.")


if __name__ == "__main__":
    main()
