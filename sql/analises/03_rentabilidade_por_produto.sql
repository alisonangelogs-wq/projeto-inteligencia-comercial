-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 03: RENTABILIDADE POR PRODUTO
-- ============================================================

SELECT
    ROW_NUMBER() OVER (
        ORDER BY SUM(fv.lucro_bruto) DESC
    ) AS ranking_lucro,

    dp.sku,
    dp.nome_produto,
    dp.categoria,

    COUNT(DISTINCT fv.pedido_id) AS pedidos_entregues,

    SUM(fv.quantidade_vendida) AS unidades_vendidas,
    SUM(fv.quantidade_devolvida) AS unidades_devolvidas,
    SUM(fv.quantidade_liquida) AS unidades_liquidas,

    ROUND(SUM(fv.faturamento_liquido), 2) AS faturamento_liquido,
    ROUND(SUM(fv.cmv), 2) AS cmv,
    ROUND(SUM(fv.lucro_bruto), 2) AS lucro_bruto,

    ROUND(
        SUM(fv.lucro_bruto)
        / NULLIF(SUM(fv.faturamento_liquido), 0) * 100,
        2
    ) AS margem_bruta_percentual,

    ROUND(
        SUM(fv.quantidade_devolvida)::NUMERIC
        / NULLIF(SUM(fv.quantidade_vendida), 0) * 100,
        2
    ) AS taxa_devolucao_percentual

FROM dw.fato_vendas fv

INNER JOIN dw.dim_produtos dp
    ON fv.produto_sk = dp.produto_sk

GROUP BY
    dp.sku,
    dp.nome_produto,
    dp.categoria

ORDER BY
    SUM(fv.lucro_bruto) DESC

LIMIT 20;
