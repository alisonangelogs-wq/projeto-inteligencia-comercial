-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 20: IDENTIFICAÇÃO DE OPORTUNIDADES COMERCIAIS
-- ============================================================

WITH indicadores_produtos AS (
    SELECT
        dp.sku,
        dp.nome_produto,
        dp.categoria,
        COUNT(DISTINCT fv.pedido_id) AS pedidos_entregues,
        SUM(fv.quantidade_vendida) AS unidades_vendidas,
        SUM(fv.quantidade_devolvida) AS unidades_devolvidas,
        SUM(fv.faturamento_liquido) AS faturamento_liquido,
        SUM(fv.lucro_bruto) AS lucro_bruto,
        SUM(fv.lucro_bruto)
            / NULLIF(SUM(fv.faturamento_liquido), 0) * 100
            AS margem_bruta_percentual,
        SUM(fv.quantidade_devolvida)::NUMERIC
            / NULLIF(SUM(fv.quantidade_vendida), 0) * 100
            AS taxa_devolucao_percentual
    FROM dw.fato_vendas fv
    INNER JOIN dw.dim_produtos dp
        ON fv.produto_sk = dp.produto_sk
    GROUP BY
        dp.sku,
        dp.nome_produto,
        dp.categoria
),

indicadores_empresa AS (
    SELECT
        SUM(lucro_bruto)
            / NULLIF(SUM(faturamento_liquido), 0) * 100
            AS margem_media_empresa,
        SUM(quantidade_devolvida)::NUMERIC
            / NULLIF(SUM(quantidade_vendida), 0) * 100
            AS taxa_devolucao_empresa
    FROM dw.fato_vendas
),

classificacao AS (
    SELECT
        ip.*,
        ie.margem_media_empresa,
        ie.taxa_devolucao_empresa,
        CASE
            WHEN ip.margem_bruta_percentual >= ie.margem_media_empresa
             AND ip.taxa_devolucao_percentual <= ie.taxa_devolucao_empresa
                THEN 'Desempenho favorável'
            WHEN ip.margem_bruta_percentual >= ie.margem_media_empresa
             AND ip.taxa_devolucao_percentual > ie.taxa_devolucao_empresa
                THEN 'Monitorar devoluções'
            WHEN ip.margem_bruta_percentual < ie.margem_media_empresa
             AND ip.taxa_devolucao_percentual <= ie.taxa_devolucao_empresa
                THEN 'Revisar rentabilidade'
            ELSE 'Prioridade de melhoria'
        END AS classificacao_gerencial
    FROM indicadores_produtos ip
    CROSS JOIN indicadores_empresa ie
)

SELECT
    sku,
    nome_produto,
    categoria,
    pedidos_entregues,
    unidades_vendidas,
    unidades_devolvidas,
    ROUND(faturamento_liquido, 2) AS faturamento_liquido,
    ROUND(lucro_bruto, 2) AS lucro_bruto,
    ROUND(margem_bruta_percentual, 2) AS margem_bruta_percentual,
    ROUND(taxa_devolucao_percentual, 2) AS taxa_devolucao_percentual,
    ROUND(margem_media_empresa, 2) AS margem_media_empresa,
    ROUND(taxa_devolucao_empresa, 2) AS taxa_devolucao_empresa,
    classificacao_gerencial
FROM classificacao
ORDER BY
    CASE classificacao_gerencial
        WHEN 'Prioridade de melhoria' THEN 1
        WHEN 'Revisar rentabilidade' THEN 2
        WHEN 'Monitorar devoluções' THEN 3
        WHEN 'Desempenho favorável' THEN 4
    END,
    lucro_bruto DESC;
