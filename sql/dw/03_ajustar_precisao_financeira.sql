-- =========================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- CAMADA: DATA WAREHOUSE
-- AJUSTE: PRECISÃO DOS VALORES FINANCEIROS
-- =========================================================

ALTER TABLE dw.fato_vendas
    ALTER COLUMN valor_devolvido TYPE NUMERIC(18,8),
    ALTER COLUMN faturamento_liquido TYPE NUMERIC(18,8),
    ALTER COLUMN lucro_bruto TYPE NUMERIC(18,8);

-- =========================================================
-- FIM DO AJUSTE
-- =========================================================
