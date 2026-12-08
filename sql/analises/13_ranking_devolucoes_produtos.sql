-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 13: RANKING DE PRODUTOS POR TAXA DE DEVOLUÇÃO
-- ============================================================

WITH devolucoes_produtos AS (
    SELECT
        dp.sku,
        dp.nome_produto,
        dp.categoria,

        COUNT(DISTINCT fv.pedido_id) AS pedidos_entregues,

        SUM(fv.quantidade_vendida) AS unidades_vendidas,
        SUM(fv.quantidade_devolvida) AS unidades_devolvidas,

        SUM(fv.faturamento_liquido) AS faturamento_liquido,
        SUM(fv.valor_devolvido) AS valor_devolvido,

        SUM(fv.lucro_bruto) AS lucro_bruto

    FROM dw.fato_vendas fv

    INNER JOIN dw.dim_produtos dp
        ON fv.produto_sk = dp.produto_sk

    GROUP BY
        dp.sku,
        dp.nome_produto,
        dp.categoria
),

indicadores AS (
    SELECT
        *,

        unidades_devolvidas::NUMERIC
        / NULLIF(unidades_vendidas, 0) * 100
            AS taxa_devolucao

    FROM devolucoes_produtos
)

SELECT
    RANK() OVER (
        ORDER BY taxa_devolucao DESC
    ) AS ranking_devolucao,

    sku,
    nome_produto,
    categoria,

    pedidos_entregues,
    unidades_vendidas,
    unidades_devolvidas,

    ROUND(taxa_devolucao, 2) AS taxa_devolucao_percentual,

    ROUND(faturamento_liquido, 2) AS faturamento_liquido,
    ROUND(valor_devolvido, 2) AS valor_devolvido,
    ROUND(lucro_bruto, 2) AS lucro_bruto

FROM indicadores

ORDER BY
    taxa_devolucao DESC,
    unidades_devolvidas DESC,
    faturamento_liquido DESC;
