-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 10: EVOLUÇÃO MENSAL DAS DEVOLUÇÕES
-- ============================================================

WITH devolucoes_mensais AS (
    SELECT
        DATE_TRUNC('month', d.data_devolucao)::DATE AS mes,

        COUNT(DISTINCT d.devolucao_id) AS total_devolucoes,

        COUNT(DISTINCT d.item_id) AS itens_afetados,

        SUM(d.quantidade_devolvida) AS unidades_devolvidas,

        SUM(
            fv.valor_devolvido
            * d.quantidade_devolvida
            / NULLIF(fv.quantidade_devolvida, 0)
        ) AS valor_devolvido

    FROM staging.devolucoes d

    INNER JOIN dw.fato_vendas fv
        ON d.item_id = fv.item_id

    GROUP BY
        DATE_TRUNC('month', d.data_devolucao)::DATE
)

SELECT
    TO_CHAR(mes, 'YYYY-MM') AS ano_mes,

    total_devolucoes,
    itens_afetados,
    unidades_devolvidas,

    ROUND(valor_devolvido, 2) AS valor_devolvido,

    ROUND(
        valor_devolvido
        / NULLIF(SUM(valor_devolvido) OVER (), 0) * 100,
        2
    ) AS participacao_valor_devolvido_percentual

FROM devolucoes_mensais

ORDER BY mes;
