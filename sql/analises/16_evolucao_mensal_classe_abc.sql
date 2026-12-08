-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 16: EVOLUÇÃO MENSAL POR CLASSE ABC
-- ============================================================

WITH desempenho_clientes AS (
    SELECT
        dc.cliente_id,
        SUM(fv.faturamento_liquido) AS faturamento_liquido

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
        cliente_id,

        CASE
            WHEN
                (faturamento_acumulado - faturamento_liquido)
                / NULLIF(faturamento_total, 0) * 100 < 80
                THEN 'A'

            WHEN
                (faturamento_acumulado - faturamento_liquido)
                / NULLIF(faturamento_total, 0) * 100 < 95
                THEN 'B'

            ELSE 'C'
        END AS classe_abc

    FROM ranking_clientes
),

vendas_mensais AS (
    SELECT
        dt.ano,
        dt.mes,
        dt.ano_mes,
        ca.classe_abc,

        COUNT(DISTINCT dc.cliente_id) AS clientes_ativos,

        COUNT(DISTINCT fv.pedido_id) AS pedidos_entregues,

        COUNT(*) AS itens_vendidos,

        SUM(fv.quantidade_vendida) AS unidades_vendidas,
        SUM(fv.quantidade_devolvida) AS unidades_devolvidas,

        SUM(fv.faturamento_liquido) AS faturamento_liquido,
        SUM(fv.cmv) AS cmv,
        SUM(fv.lucro_bruto) AS lucro_bruto

    FROM dw.fato_vendas fv

    INNER JOIN dw.dim_clientes dc
        ON fv.cliente_sk = dc.cliente_sk

    INNER JOIN dw.dim_tempo dt
        ON fv.tempo_sk = dt.tempo_sk

    INNER JOIN classificacao_abc ca
        ON dc.cliente_id = ca.cliente_id

    GROUP BY
        dt.ano,
        dt.mes,
        dt.ano_mes,
        ca.classe_abc
),

indicadores_mensais AS (
    SELECT
        *,

        SUM(faturamento_liquido) OVER (
            PARTITION BY ano_mes
        ) AS faturamento_total_mes

    FROM vendas_mensais
)

SELECT
    ano,
    mes,
    ano_mes,
    classe_abc,

    clientes_ativos,
    pedidos_entregues,
    itens_vendidos,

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
        / NULLIF(faturamento_total_mes, 0) * 100,
        2
    ) AS participacao_faturamento_mensal_percentual

FROM indicadores_mensais

ORDER BY
    ano,
    mes,
    classe_abc;
