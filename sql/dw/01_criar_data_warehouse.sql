-- =========================================================
-- PROJETO: INTELIGÊNCIA COMERCIAL E RENTABILIDADE
-- CAMADA: DATA WAREHOUSE
-- MODELO: ESQUEMA ESTRELA
-- OBJETIVO: estruturar dimensões e fatos de vendas
-- =========================================================

CREATE SCHEMA IF NOT EXISTS dw;

-- =========================================================
-- DIMENSÃO CLIENTES
-- =========================================================

CREATE TABLE IF NOT EXISTS dw.dim_clientes (
    cliente_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    cliente_id BIGINT NOT NULL UNIQUE,
    tipo_cliente VARCHAR(2) NOT NULL,
    cidade VARCHAR(100) NOT NULL,
    estado CHAR(2) NOT NULL,
    regiao VARCHAR(30) NOT NULL,
    data_cadastro DATE NOT NULL
);

-- =========================================================
-- DIMENSÃO PRODUTOS
-- =========================================================

CREATE TABLE IF NOT EXISTS dw.dim_produtos (
    produto_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    produto_id BIGINT NOT NULL UNIQUE,
    sku VARCHAR(30) NOT NULL,
    nome_produto VARCHAR(150) NOT NULL,
    categoria VARCHAR(80) NOT NULL,
    marca VARCHAR(80) NOT NULL,
    preco_referencia NUMERIC(14,2) NOT NULL,
    custo_unitario_atual NUMERIC(14,2) NOT NULL
);

-- =========================================================
-- DIMENSÃO TEMPO
-- =========================================================

CREATE TABLE IF NOT EXISTS dw.dim_tempo (
    tempo_sk INTEGER PRIMARY KEY,
    data DATE NOT NULL UNIQUE,
    ano SMALLINT NOT NULL,
    semestre SMALLINT NOT NULL,
    trimestre SMALLINT NOT NULL,
    mes SMALLINT NOT NULL,
    nome_mes VARCHAR(15) NOT NULL,
    ano_mes CHAR(7) NOT NULL,
    semana_ano SMALLINT NOT NULL,
    dia SMALLINT NOT NULL,
    dia_semana SMALLINT NOT NULL,
    nome_dia_semana VARCHAR(15) NOT NULL,
    fim_de_semana BOOLEAN NOT NULL
);

-- =========================================================
-- TABELA FATO VENDAS
-- GRANULARIDADE: UM REGISTRO POR ITEM DE PEDIDO ENTREGUE
-- =========================================================

CREATE TABLE IF NOT EXISTS dw.fato_vendas (
    venda_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    item_id BIGINT NOT NULL UNIQUE,
    pedido_id BIGINT NOT NULL,

    cliente_sk BIGINT NOT NULL,
    produto_sk BIGINT NOT NULL,
    tempo_sk INTEGER NOT NULL,

    quantidade_vendida INTEGER NOT NULL,
    quantidade_devolvida INTEGER NOT NULL DEFAULT 0,
    quantidade_liquida INTEGER NOT NULL,

    valor_unitario NUMERIC(14,2) NOT NULL,
    valor_bruto NUMERIC(14,2) NOT NULL,
    valor_desconto NUMERIC(14,2) NOT NULL,
    valor_devolvido NUMERIC(14,2) NOT NULL,
    faturamento_liquido NUMERIC(14,2) NOT NULL,

    cmv NUMERIC(14,2) NOT NULL,
    lucro_bruto NUMERIC(14,2) NOT NULL,
    margem_bruta_percentual NUMERIC(8,4),

    FOREIGN KEY (cliente_sk)
        REFERENCES dw.dim_clientes (cliente_sk),

    FOREIGN KEY (produto_sk)
        REFERENCES dw.dim_produtos (produto_sk),

    FOREIGN KEY (tempo_sk)
        REFERENCES dw.dim_tempo (tempo_sk),

    CHECK (quantidade_vendida > 0),
    CHECK (quantidade_devolvida >= 0),
    CHECK (quantidade_liquida >= 0),
    CHECK (quantidade_devolvida <= quantidade_vendida),
    CHECK (quantidade_liquida = quantidade_vendida - quantidade_devolvida),

    CHECK (valor_bruto >= 0),
    CHECK (valor_desconto >= 0),
    CHECK (valor_desconto <= valor_bruto),
    CHECK (valor_devolvido >= 0),
    CHECK (valor_devolvido <= valor_bruto - valor_desconto),
    CHECK (faturamento_liquido >= 0),

    CHECK (cmv >= 0),
    CHECK (lucro_bruto = faturamento_liquido - cmv)


);

-- =========================================================
-- ÍNDICES PARA CONSULTAS ANALÍTICAS
-- =========================================================

CREATE INDEX IF NOT EXISTS idx_fato_vendas_cliente
    ON dw.fato_vendas (cliente_sk);

CREATE INDEX IF NOT EXISTS idx_fato_vendas_produto
    ON dw.fato_vendas (produto_sk);

CREATE INDEX IF NOT EXISTS idx_fato_vendas_tempo
    ON dw.fato_vendas (tempo_sk);

CREATE INDEX IF NOT EXISTS idx_fato_vendas_pedido
    ON dw.fato_vendas (pedido_id);

CREATE INDEX IF NOT EXISTS idx_dim_produtos_categoria
    ON dw.dim_produtos (categoria);

CREATE INDEX IF NOT EXISTS idx_dim_clientes_localizacao
    ON dw.dim_clientes (estado, cidade);

-- =========================================================
-- FIM DA ESTRUTURA DO DATA WAREHOUSE
-- =========================================================
