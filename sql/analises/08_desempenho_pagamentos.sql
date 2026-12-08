-- ============================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- EMPRESA: COMERCIAL HORIZONTE (DADOS SIMULADOS)
-- ANÁLISE 08: DESEMPENHO DOS MEIOS DE PAGAMENTO
-- ============================================================

WITH resumo_pagamentos AS (
    SELECT
        forma_pagamento,

        COUNT(*) AS total_transacoes,

        COUNT(*) FILTER (
            WHERE status_pagamento = 'confirmado'
        ) AS transacoes_confirmadas,

        COUNT(*) FILTER (
            WHERE status_pagamento = 'pendente'
        ) AS transacoes_pendentes,

        COUNT(*) FILTER (
            WHERE status_pagamento = 'estornado'
        ) AS transacoes_estornadas,

        SUM(valor_pagamento) AS valor_total,

        SUM(valor_pagamento) FILTER (
            WHERE status_pagamento = 'confirmado'
        ) AS valor_confirmado,

        SUM(valor_pagamento) FILTER (
            WHERE status_pagamento = 'pendente'
        ) AS valor_pendente,

        SUM(valor_pagamento) FILTER (
            WHERE status_pagamento = 'estornado'
        ) AS valor_estornado

    FROM staging.pagamentos

    GROUP BY forma_pagamento
)

SELECT
    forma_pagamento,

    total_transacoes,
    transacoes_confirmadas,
    transacoes_pendentes,
    transacoes_estornadas,

    ROUND(valor_total, 2) AS valor_total,
    ROUND(valor_confirmado, 2) AS valor_confirmado,
    ROUND(valor_pendente, 2) AS valor_pendente,
    ROUND(valor_estornado, 2) AS valor_estornado,

    ROUND(
        valor_confirmado
        / NULLIF(SUM(valor_confirmado) OVER (), 0) * 100,
        2
    ) AS participacao_recebimentos_percentual

FROM resumo_pagamentos

ORDER BY valor_confirmado DESC;
