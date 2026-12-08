-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 12: RANKING DE ESTADOS POR MARGEM BRUTA
-- ============================================================

WITH desempenho_estadual AS (
    SELECT
        dc.estado,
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
        dc.estado,
        dc.regiao
)

SELECT
    RANK() OVER (
        ORDER BY
            lucro_bruto / NULLIF(faturamento_liquido, 0) DESC
    ) AS ranking_margem,

    estado,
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
    ) AS margem_bruta_percentual

FROM desempenho_estadual

ORDER BY
    ranking_margem,
    faturamento_liquido DESC;
