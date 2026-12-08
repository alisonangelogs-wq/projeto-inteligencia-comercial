-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 18: IMPACTO DOS DESCONTOS NA RENTABILIDADE
-- ============================================================

WITH itens_classificados AS (
    SELECT
        fv.pedido_id,
        fv.item_id,
        fv.valor_bruto,
        fv.valor_desconto,
        fv.faturamento_liquido,
        fv.cmv,
        fv.lucro_bruto,

        CASE
            WHEN fv.valor_bruto = 0 THEN 'Sem valor bruto'
            WHEN fv.valor_desconto = 0 THEN 'Sem desconto'
            WHEN fv.valor_desconto / fv.valor_bruto <= 0.05
                THEN 'Acima de 0% até 5%'
            WHEN fv.valor_desconto / fv.valor_bruto <= 0.10
                THEN 'Acima de 5% até 10%'
            WHEN fv.valor_desconto / fv.valor_bruto <= 0.15
                THEN 'Acima de 10% até 15%'
            ELSE 'Acima de 15%'
        END AS faixa_desconto,

        CASE
            WHEN fv.valor_bruto = 0 THEN 0
            ELSE fv.valor_desconto / fv.valor_bruto * 100
        END AS percentual_desconto

    FROM dw.fato_vendas fv
),

indicadores AS (
    SELECT
        faixa_desconto,

        COUNT(*) AS itens_vendidos,
        COUNT(DISTINCT pedido_id) AS pedidos_entregues,

        SUM(valor_bruto) AS faturamento_bruto,
        SUM(valor_desconto) AS total_descontos,
        SUM(faturamento_liquido) AS faturamento_liquido,
        SUM(cmv) AS cmv,
        SUM(lucro_bruto) AS lucro_bruto,

        AVG(percentual_desconto) AS desconto_medio_percentual,

        SUM(valor_desconto)
            / NULLIF(SUM(valor_bruto), 0) * 100
            AS desconto_ponderado_percentual,

        SUM(lucro_bruto)
            / NULLIF(SUM(faturamento_liquido), 0) * 100
            AS margem_bruta_percentual

    FROM itens_classificados

    GROUP BY faixa_desconto
)

SELECT
    faixa_desconto,
    itens_vendidos,
    pedidos_entregues,

    ROUND(faturamento_bruto, 2) AS faturamento_bruto,
    ROUND(total_descontos, 2) AS total_descontos,
    ROUND(faturamento_liquido, 2) AS faturamento_liquido,
    ROUND(cmv, 2) AS cmv,
    ROUND(lucro_bruto, 2) AS lucro_bruto,

    ROUND(desconto_medio_percentual, 2)
        AS desconto_medio_percentual,

    ROUND(desconto_ponderado_percentual, 2)
        AS desconto_ponderado_percentual,

    ROUND(margem_bruta_percentual, 2)
        AS margem_bruta_percentual

FROM indicadores

ORDER BY
    CASE faixa_desconto
        WHEN 'Sem desconto' THEN 1
        WHEN 'Acima de 0% até 5%' THEN 2
        WHEN 'Acima de 5% até 10%' THEN 3
        WHEN 'Acima de 10% até 15%' THEN 4
        WHEN 'Acima de 15%' THEN 5
        ELSE 6
    END;
