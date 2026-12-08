-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 01: EVOLUÇÃO MENSAL DE VENDAS
-- ============================================================

SELECT
    dt.ano,
    dt.mes,
    dt.nome_mes,
    dt.ano_mes,

    COUNT(DISTINCT fv.pedido_id) AS pedidos_entregues,
    COUNT(fv.venda_sk) AS itens_vendidos,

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
    ) AS ticket_medio

FROM dw.fato_vendas fv

INNER JOIN dw.dim_tempo dt
    ON fv.tempo_sk = dt.tempo_sk

GROUP BY
    dt.ano,
    dt.mes,
    dt.nome_mes,
    dt.ano_mes

ORDER BY
    dt.ano,
    dt.mes;
