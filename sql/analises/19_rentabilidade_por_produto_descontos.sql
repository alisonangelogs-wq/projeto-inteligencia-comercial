-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 19: RENTABILIDADE POR PRODUTO E DESCONTO
-- ============================================================

WITH rentabilidade_produtos AS (
    SELECT
        dp.produto_id,
        dp.sku,
        dp.nome_produto,
        dp.categoria,

        COUNT(*) AS itens_vendidos,
        COUNT(DISTINCT fv.pedido_id) AS pedidos_entregues,

        SUM(fv.quantidade_vendida) AS unidades_vendidas,
        SUM(fv.quantidade_devolvida) AS unidades_devolvidas,

        SUM(fv.valor_bruto) AS faturamento_bruto,
        SUM(fv.valor_desconto) AS total_descontos,
        SUM(fv.faturamento_liquido) AS faturamento_liquido,
        SUM(fv.cmv) AS cmv,
        SUM(fv.lucro_bruto) AS lucro_bruto,

        SUM(fv.valor_desconto)
            / NULLIF(SUM(fv.valor_bruto), 0) * 100
            AS desconto_ponderado_percentual,

        SUM(fv.lucro_bruto)
            / NULLIF(SUM(fv.faturamento_liquido), 0) * 100
            AS margem_bruta_percentual

    FROM dw.fato_vendas fv

    INNER JOIN dw.dim_produtos dp
        ON fv.produto_sk = dp.produto_sk

    GROUP BY
        dp.produto_id,
        dp.sku,
        dp.nome_produto,
        dp.categoria
),

margem_empresa AS (
    SELECT
        SUM(lucro_bruto)
            / NULLIF(SUM(faturamento_liquido), 0) * 100
            AS margem_geral
    FROM dw.fato_vendas
)

SELECT
    rp.sku,
    rp.nome_produto,
    rp.categoria,

    rp.itens_vendidos,
    rp.pedidos_entregues,
    rp.unidades_vendidas,
    rp.unidades_devolvidas,

    ROUND(rp.faturamento_bruto, 2) AS faturamento_bruto,
    ROUND(rp.total_descontos, 2) AS total_descontos,
    ROUND(rp.faturamento_liquido, 2) AS faturamento_liquido,
    ROUND(rp.cmv, 2) AS cmv,
    ROUND(rp.lucro_bruto, 2) AS lucro_bruto,

    ROUND(rp.desconto_ponderado_percentual, 2)
        AS desconto_ponderado_percentual,

    ROUND(rp.margem_bruta_percentual, 2)
        AS margem_bruta_percentual,

    ROUND(me.margem_geral, 2)
        AS margem_geral_empresa,

    ROUND(
        rp.margem_bruta_percentual - me.margem_geral,
        2
    ) AS diferenca_margem_pontos_percentuais,

    RANK() OVER (
        ORDER BY rp.desconto_ponderado_percentual DESC
    ) AS ranking_desconto

FROM rentabilidade_produtos rp
CROSS JOIN margem_empresa me

ORDER BY
    rp.desconto_ponderado_percentual DESC,
    rp.lucro_bruto DESC;
