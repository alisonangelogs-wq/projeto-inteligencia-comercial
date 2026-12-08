-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 04: DESEMPENHO REGIONAL
-- ============================================================

SELECT
    dc.regiao,
    dc.estado,

    COUNT(DISTINCT dc.cliente_sk) AS clientes_com_compras,
    COUNT(DISTINCT fv.pedido_id) AS pedidos_entregues,

    SUM(fv.quantidade_vendida) AS unidades_vendidas,
    SUM(fv.quantidade_devolvida) AS unidades_devolvidas,

    ROUND(SUM(fv.faturamento_liquido), 2) AS faturamento_liquido,
    ROUND(SUM(fv.cmv), 2) AS cmv,
    ROUND(SUM(fv.lucro_bruto), 2) AS lucro_bruto,

    ROUND(
        SUM(fv.lucro_bruto)
        / NULLIF(SUM(fv.faturamento_liquido), 0) * 100,
        2
    ) AS margem_bruta_percentual,

    ROUND(
        SUM(fv.faturamento_liquido)
        / NULLIF(COUNT(DISTINCT fv.pedido_id), 0),
        2
    ) AS ticket_medio

FROM dw.fato_vendas fv

INNER JOIN dw.dim_clientes dc
    ON fv.cliente_sk = dc.cliente_sk

GROUP BY
    dc.regiao,
    dc.estado

ORDER BY
    SUM(fv.faturamento_liquido) DESC;
