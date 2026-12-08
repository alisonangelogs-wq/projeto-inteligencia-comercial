-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 11: DESEMPENHO POR REGIÃO
-- ============================================================

WITH desempenho_regional AS (
    SELECT
        dc.regiao,

        COUNT(DISTINCT dc.cliente_sk) AS clientes_com_compras,
        COUNT(DISTINCT fv.pedido_id) AS pedidos_entregues,

        SUM(fv.quantidade_vendida) AS unidades_vendidas,
        SUM(fv.quantidade_devolvida) AS unidades_devolvidas,

        SUM(fv.faturamento_liquido) AS faturamento_liquido,
        SUM(fv.cmv) AS cmv,
        SUM(fv.lucro_bruto) AS lucro_bruto

    FROM dw.fato_vendas fv

    INNER JOIN dw.dim_clientes dc
        ON fv.cliente_sk = dc.cliente_sk

    GROUP BY
        dc.regiao
)

SELECT
    regiao,

    clientes_com_compras,
    pedidos_entregues,

    unidades_vendidas,
    unidades_devolvidas,

    ROUND(faturamento_liquido, 2) AS faturamento_liquido,
    ROUND(cmv, 2) AS cmv,
    ROUND(lucro_bruto, 2) AS lucro_bruto,

    ROUND(
        lucro_bruto
        / NULLIF(faturamento_liquido, 0) * 100,
        2
    ) AS margem_bruta_percentual,

    ROUND(
        faturamento_liquido
        / NULLIF(pedidos_entregues, 0),
        2
    ) AS ticket_medio,

    ROUND(
        faturamento_liquido
        / NULLIF(SUM(faturamento_liquido) OVER (), 0) * 100,
        2
    ) AS participacao_faturamento_percentual

FROM desempenho_regional

ORDER BY
    faturamento_liquido DESC;
