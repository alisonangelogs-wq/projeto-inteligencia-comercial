-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 07: INDICADORES GERAIS DE DESEMPENHO
-- ============================================================

SELECT
    COUNT(DISTINCT pedido_id) AS pedidos_entregues,

    COUNT(item_id) AS itens_vendidos,

    SUM(quantidade_vendida) AS unidades_vendidas,
    SUM(quantidade_devolvida) AS unidades_devolvidas,
    SUM(quantidade_liquida) AS unidades_liquidas,

    ROUND(SUM(valor_bruto), 2) AS faturamento_bruto,
    ROUND(SUM(valor_desconto), 2) AS descontos,
    ROUND(SUM(valor_devolvido), 2) AS valor_devolucoes,

    ROUND(SUM(faturamento_liquido), 2) AS faturamento_liquido,

    ROUND(SUM(cmv), 2) AS cmv,

    ROUND(SUM(lucro_bruto), 2) AS lucro_bruto,

    ROUND(
        SUM(lucro_bruto)
        / NULLIF(SUM(faturamento_liquido), 0) * 100,
        2
    ) AS margem_bruta_percentual,

    ROUND(
        SUM(faturamento_liquido)
        / NULLIF(COUNT(DISTINCT pedido_id), 0),
        2
    ) AS ticket_medio

FROM dw.fato_vendas;
