-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 15: RENTABILIDADE POR CLASSE ABC DE CLIENTES
-- ============================================================

WITH desempenho_clientes AS (
    SELECT
        dc.cliente_id,

        COUNT(DISTINCT fv.pedido_id) AS pedidos_entregues,

        SUM(fv.quantidade_vendida) AS unidades_vendidas,
        SUM(fv.quantidade_devolvida) AS unidades_devolvidas,

        SUM(fv.faturamento_liquido) AS faturamento_liquido,
        SUM(fv.cmv) AS cmv,
        SUM(fv.lucro_bruto) AS lucro_bruto

    FROM dw.fato_vendas fv

    INNER JOIN dw.dim_clientes dc
        ON fv.cliente_sk = dc.cliente_sk

    GROUP BY dc.cliente_id
),

ranking_clientes AS (
    SELECT
        *,

        SUM(faturamento_liquido) OVER () AS faturamento_total,

        SUM(faturamento_liquido) OVER (
            ORDER BY faturamento_liquido DESC, cliente_id
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS faturamento_acumulado

    FROM desempenho_clientes
),

classificacao_abc AS (
    SELECT
        *,

        (faturamento_acumulado - faturamento_liquido)
            / NULLIF(faturamento_total, 0) * 100
            AS participacao_anterior_percentual

    FROM ranking_clientes
),

clientes_classificados AS (
    SELECT
        *,

        CASE
            WHEN participacao_anterior_percentual < 80 THEN 'A'
            WHEN participacao_anterior_percentual < 95 THEN 'B'
            ELSE 'C'
        END AS classe_abc

    FROM classificacao_abc
),

indicadores_gerais AS (
    SELECT
        SUM(faturamento_liquido) AS faturamento_total,
        SUM(lucro_bruto) AS lucro_bruto_total
    FROM clientes_classificados
)

SELECT
    cc.classe_abc,

    COUNT(*) AS quantidade_clientes,

    SUM(cc.pedidos_entregues) AS pedidos_entregues,

    SUM(cc.unidades_vendidas) AS unidades_vendidas,
    SUM(cc.unidades_devolvidas) AS unidades_devolvidas,

    ROUND(SUM(cc.faturamento_liquido), 2)
        AS faturamento_liquido,

    ROUND(SUM(cc.cmv), 2) AS cmv,

    ROUND(SUM(cc.lucro_bruto), 2) AS lucro_bruto,

    ROUND(
        SUM(cc.lucro_bruto)
        / NULLIF(SUM(cc.faturamento_liquido), 0) * 100,
        2
    ) AS margem_bruta_percentual,

    ROUND(
        SUM(cc.faturamento_liquido)
        / NULLIF(SUM(cc.pedidos_entregues), 0),
        2
    ) AS ticket_medio,

    ROUND(
        SUM(cc.faturamento_liquido)
        / NULLIF(COUNT(*), 0),
        2
    ) AS faturamento_medio_cliente,

    ROUND(
        SUM(cc.faturamento_liquido)
        / NULLIF(MAX(ig.faturamento_total), 0) * 100,
        2
    ) AS participacao_faturamento_percentual,

    ROUND(
        SUM(cc.lucro_bruto)
        / NULLIF(MAX(ig.lucro_bruto_total), 0) * 100,
        2
    ) AS participacao_lucro_bruto_percentual

FROM clientes_classificados cc

CROSS JOIN indicadores_gerais ig

GROUP BY cc.classe_abc

ORDER BY cc.classe_abc;
