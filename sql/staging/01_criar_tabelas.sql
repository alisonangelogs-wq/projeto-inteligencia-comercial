-- =====================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- CAMADA: STAGING
-- OBJETIVO: criar tabelas para receber dados operacionais
-- ORIGEM: schema operacional
-- =====================================================

CREATE SCHEMA IF NOT EXISTS staging;

-- -----------------------------------------------------
-- 1. CLIENTES
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS staging.clientes (
    cliente_id BIGINT,
    nome VARCHAR,
    tipo_cliente VARCHAR,
    email VARCHAR,
    cidade VARCHAR,
    estado CHAR(2),
    regiao VARCHAR,
    data_cadastro DATE,
    data_carga TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------
-- 2. PRODUTOS
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS staging.produtos (
    produto_id BIGINT,
    sku VARCHAR,
    nome_produto VARCHAR,
    categoria VARCHAR,
    custo_unitario NUMERIC(12,2),
    preco_referencia NUMERIC(12,2),
    ativo BOOLEAN,
    data_carga TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------
-- 3. PEDIDOS
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS staging.pedidos (
    pedido_id BIGINT,
    cliente_id BIGINT,
    data_pedido DATE,
    status_pedido VARCHAR,
    canal_venda VARCHAR,
    data_carga TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------
-- 4. ITENS DOS PEDIDOS
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS staging.itens_pedido (
    item_id BIGINT,
    pedido_id BIGINT,
    produto_id BIGINT,
    quantidade INTEGER,
    preco_unitario NUMERIC(12,2),
    custo_unitario_venda NUMERIC(12,2),
    desconto_total NUMERIC(12,2),
    data_carga TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------
-- 5. PAGAMENTOS
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS staging.pagamentos (
    pagamento_id BIGINT,
    pedido_id BIGINT,
    data_pagamento DATE,
    forma_pagamento VARCHAR,
    valor_pagamento NUMERIC(12,2),
    status_pagamento VARCHAR,
    data_carga TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------
-- 6. DEVOLUÇÕES
-- -----------------------------------------------------

CREATE TABLE IF NOT EXISTS staging.devolucoes (
    devolucao_id BIGINT,
    item_id BIGINT,
    data_devolucao DATE,
    quantidade_devolvida INTEGER,
    motivo VARCHAR,
    data_carga TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------
-- ÍNDICES PARA CONSULTAS E RELACIONAMENTOS
-- -----------------------------------------------------

CREATE INDEX IF NOT EXISTS idx_stg_pedidos_cliente
    ON staging.pedidos (cliente_id);

CREATE INDEX IF NOT EXISTS idx_stg_itens_pedido
    ON staging.itens_pedido (pedido_id);

CREATE INDEX IF NOT EXISTS idx_stg_itens_produto
    ON staging.itens_pedido (produto_id);

CREATE INDEX IF NOT EXISTS idx_stg_pagamentos_pedido
    ON staging.pagamentos (pedido_id);

CREATE INDEX IF NOT EXISTS idx_stg_devolucoes_item
    ON staging.devolucoes (item_id);

-- =====================================================
-- FIM DA CRIAÇÃO DA CAMADA STAGING
-- =====================================================
