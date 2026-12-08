-- =========================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- CAMADA: DATA WAREHOUSE
-- OBJETIVO: ajustar dimensões conforme a STAGING
-- =========================================================

ALTER TABLE dw.dim_clientes
    ADD COLUMN nome VARCHAR(150) NOT NULL;

ALTER TABLE dw.dim_produtos
    DROP COLUMN marca;

ALTER TABLE dw.dim_produtos
    ADD COLUMN ativo BOOLEAN NOT NULL DEFAULT TRUE;

-- =========================================================
-- FIM DOS AJUSTES
-- =========================================================
