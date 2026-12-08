-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 06: DESEMPENHO POR CANAL DE VENDA
-- ============================================================

SELECT
    p.canal_venda,

    COUNT(DISTINCT fv.pedido_id) AS pedidos_entregues,

    COUNT(fv.item_id) AS itens_vendidos,

    SUM(fv.quantidade_vendida) AS unidades_vendidas,
    SUM(fv.quantidade_devolvida) AS unidades_devolvidas,
    SUM(fv.quantidade_liquida) AS unidades_liquidas,

    ROUND(SUM(fv.valor_bruto), 2) AS faturamento_bruto,
    ROUND(SUM(fv.valor_desconto), 2) AS descontos,
    ROUND(SUM(fv.valor_devolvido), 2) AS valor_devolucoes,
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
    ) AS ticket_medio,

    ROUND(
        SUM(fv.faturamento_liquido)
        / NULLIF(
            SUM(SUM(fv.faturamento_liquido)) OVER (),
            0
        ) * 100,
        2
    ) AS participacao_faturamento_percentual

FROM dw.fato_vendas fv

INNER JOIN staging.pedidos p
    ON fv.pedido_id = p.pedido_id

GROUP BY
    p.canal_venda

ORDER BY
    faturamento_liquido DESC;
