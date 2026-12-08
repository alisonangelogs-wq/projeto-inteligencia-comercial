-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 17: EVOLUÇÃO MENSAL DA RENTABILIDADE
-- ============================================================

WITH desempenho_mensal AS (
    SELECT
        dt.ano,
        dt.mes,
        dt.ano_mes,

        COUNT(DISTINCT fv.pedido_id) AS pedidos_entregues,

        SUM(fv.quantidade_vendida) AS unidades_vendidas,
        SUM(fv.quantidade_devolvida) AS unidades_devolvidas,

        SUM(fv.faturamento_liquido) AS faturamento_liquido,
        SUM(fv.cmv) AS cmv,
        SUM(fv.lucro_bruto) AS lucro_bruto,

        SUM(fv.lucro_bruto)
            / NULLIF(SUM(fv.faturamento_liquido), 0) * 100
            AS margem_bruta_percentual

    FROM dw.fato_vendas fv

    INNER JOIN dw.dim_tempo dt
        ON fv.tempo_sk = dt.tempo_sk

    GROUP BY
        dt.ano,
        dt.mes,
        dt.ano_mes
),

comparativo_mensal AS (
    SELECT
        *,

        LAG(faturamento_liquido) OVER (
            ORDER BY ano, mes
        ) AS faturamento_mes_anterior,

        LAG(lucro_bruto) OVER (
            ORDER BY ano, mes
        ) AS lucro_bruto_mes_anterior,

        LAG(margem_bruta_percentual) OVER (
            ORDER BY ano, mes
        ) AS margem_mes_anterior

    FROM desempenho_mensal
)

SELECT
    ano,
    mes,
    ano_mes,

    pedidos_entregues,
    unidades_vendidas,
    unidades_devolvidas,

    ROUND(faturamento_liquido, 2) AS faturamento_liquido,
    ROUND(cmv, 2) AS cmv,
    ROUND(lucro_bruto, 2) AS lucro_bruto,

    ROUND(margem_bruta_percentual, 2)
        AS margem_bruta_percentual,

    ROUND(
        (faturamento_liquido - faturamento_mes_anterior)
        / NULLIF(faturamento_mes_anterior, 0) * 100,
        2
    ) AS variacao_faturamento_percentual,

    ROUND(
        (lucro_bruto - lucro_bruto_mes_anterior)
        / NULLIF(lucro_bruto_mes_anterior, 0) * 100,
        2
    ) AS variacao_lucro_bruto_percentual,

    ROUND(
        margem_bruta_percentual - margem_mes_anterior,
        2
    ) AS variacao_margem_pontos_percentuais,

    CASE
        WHEN ano = 2026 AND mes = 12 THEN 'PARCIAL'
        ELSE 'COMPLETO'
    END AS situacao_periodo

FROM comparativo_mensal

ORDER BY
    ano,
    mes;
