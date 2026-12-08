-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 05: COMPORTAMENTO E CONCENTRAÇÃO DE CLIENTES
-- ============================================================

WITH desempenho_clientes AS (
    SELECT
        dc.cliente_id,
        dc.nome,
        dc.tipo_cliente,
        dc.cidade,
        dc.estado,
        dc.regiao,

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
        dc.cliente_id,
        dc.nome,
        dc.tipo_cliente,
        dc.cidade,
        dc.estado,
        dc.regiao
),

indicadores AS (
    SELECT
        *,
        SUM(faturamento_liquido) OVER () AS faturamento_total,

        ROW_NUMBER() OVER (
            ORDER BY faturamento_liquido DESC
        ) AS ranking_faturamento

    FROM desempenho_clientes
)

SELECT
    ranking_faturamento,
    cliente_id,
    nome,
    tipo_cliente,
    cidade,
    estado,
    regiao,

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
        / NULLIF(faturamento_total, 0) * 100,
        2
    ) AS participacao_faturamento_percentual

FROM indicadores

ORDER BY faturamento_liquido DESC

LIMIT 20;
