-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 09: DEVOLUÇÕES E MOTIVOS
-- ============================================================

WITH resumo_devolucoes AS (
    SELECT
        d.motivo,
        dp.categoria,

        COUNT(DISTINCT d.devolucao_id) AS total_devolucoes,

        COUNT(DISTINCT d.item_id) AS itens_afetados,

        SUM(d.quantidade_devolvida) AS unidades_devolvidas,

        SUM(
            fv.valor_devolvido
            * d.quantidade_devolvida
            / NULLIF(fv.quantidade_devolvida, 0)
        ) AS valor_devolvido

    FROM staging.devolucoes d

    INNER JOIN staging.itens_pedido ip
        ON d.item_id = ip.item_id

    INNER JOIN dw.fato_vendas fv
        ON d.item_id = fv.item_id

    INNER JOIN dw.dim_produtos dp
        ON fv.produto_sk = dp.produto_sk

    GROUP BY
        d.motivo,
        dp.categoria
)

SELECT
    motivo,
    categoria,

    total_devolucoes,
    itens_afetados,
    unidades_devolvidas,

    ROUND(valor_devolvido, 2) AS valor_devolvido,

    ROUND(
        valor_devolvido
        / NULLIF(SUM(valor_devolvido) OVER (), 0) * 100,
        2
    ) AS participacao_valor_devolvido_percentual

FROM resumo_devolucoes

ORDER BY
    valor_devolvido DESC;
