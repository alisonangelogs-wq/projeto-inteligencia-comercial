# Modelo Entidade-Relacionamento — Comercial Horizonte

## 1. Objetivo

Representar as entidades do sistema comercial e seus
relacionamentos, estabelecendo a estrutura do banco
de dados operacional.

## 2. Diagrama entidade-relacionamento

```mermaid
erDiagram
    CLIENTES ||--o{ PEDIDOS : realiza
    PEDIDOS ||--o{ ITENS_PEDIDO : contem
    PRODUTOS ||--o{ ITENS_PEDIDO : comercializado
    PEDIDOS ||--o{ PAGAMENTOS : recebe
    ITENS_PEDIDO ||--o{ DEVOLUCOES : possui

    CLIENTES {
        bigint cliente_id PK
        varchar nome
        varchar tipo_cliente
        varchar email
        varchar cidade
        char estado
        varchar regiao
        date data_cadastro
    }

    PRODUTOS {
        bigint produto_id PK
        varchar sku UK
        varchar nome_produto
        varchar categoria
        numeric custo_unitario
        numeric preco_referencia
        boolean ativo
    }

    PEDIDOS {
        bigint pedido_id PK
        bigint cliente_id FK
        date data_pedido
        varchar status_pedido
        varchar canal_venda
    }

    ITENS_PEDIDO {
        bigint item_id PK
        bigint pedido_id FK
        bigint produto_id FK
        integer quantidade
        numeric preco_unitario
        numeric custo_unitario_venda
        numeric desconto_total
    }

    PAGAMENTOS {
        bigint pagamento_id PK
        bigint pedido_id FK
        date data_pagamento
        varchar forma_pagamento
        numeric valor_pagamento
        varchar status_pagamento
    }

    DEVOLUCOES {
        bigint devolucao_id PK
        bigint item_id FK
        date data_devolucao
        integer quantidade_devolvida
        varchar motivo
    }
```

## 3. Descrição dos relacionamentos

### Clientes e pedidos

Um cliente pode realizar vários pedidos.
Cada pedido pertence a um único cliente.

### Pedidos e itens

No conjunto de dados simulado, cada pedido possui pelo menos um item.
Cada item pertence a um único pedido. A chave estrangeira, isoladamente,
não garante a existência de itens para todo pedido.

### Produtos e itens

Um produto pode aparecer em vários itens de pedidos.
Cada item identifica um único produto.

### Pedidos e pagamentos

O modelo permite que um pedido possua nenhum, um ou vários pagamentos.
Cada pagamento pertence a um único pedido. No conjunto simulado atual,
existe um pagamento associado a cada pedido.

### Itens e devoluções

Um item pode não possuir devoluções ou apresentar
múltiplos registros de devolução parcial.

A quantidade acumulada devolvida não poderá
superar a quantidade originalmente vendida.

## 4. Integridade referencial

Todas as chaves estrangeiras deverão referenciar
registros existentes nas respectivas tabelas.

Os identificadores deverão ser únicos e obrigatórios.

As exclusões de registros comerciais deverão
preservar o histórico e a integridade dos dados.

## 5. Dimensão temporal

A dimensão temporal foi implementada no Data Warehouse como
a tabela dim_tempo. Ela não integra o modelo operacional de origem.

As datas dos pedidos, pagamentos e devoluções
serão preservadas para análises temporais específicas.

## 6. Arquitetura analítica

O modelo operacional alimenta a camada staging por meio de carga completa.
Após as validações de qualidade, os dados são carregados no Data Warehouse,
organizado em dimensões e tabela fato para consultas analíticas e possível
consumo por ferramentas de BI, como o Power BI.

## 7. Modelo dimensional — Data Warehouse

O Data Warehouse utiliza um modelo dimensional em estrela,
com três dimensões relacionadas à tabela fato de vendas.

```mermaid
erDiagram
    DIM_CLIENTES ||--o{ FATO_VENDAS : identifica
    DIM_PRODUTOS ||--o{ FATO_VENDAS : classifica
    DIM_TEMPO ||--o{ FATO_VENDAS : contextualiza

    DIM_CLIENTES {
        bigint cliente_sk PK
        bigint cliente_id UK
        varchar nome
        varchar tipo_cliente
        varchar cidade
        char estado
        varchar regiao
        date data_cadastro
    }

    DIM_PRODUTOS {
        bigint produto_sk PK
        bigint produto_id UK
        varchar sku
        varchar nome_produto
        varchar categoria
        numeric preco_referencia
        numeric custo_unitario_atual
        boolean ativo
    }

    DIM_TEMPO {
        integer tempo_sk PK
        date data UK
        smallint ano
        smallint semestre
        smallint trimestre
        smallint mes
        varchar nome_mes
        char ano_mes
        smallint semana_ano
        smallint dia
        smallint dia_semana
        varchar nome_dia_semana
        boolean fim_de_semana
    }

    FATO_VENDAS {
        bigint venda_sk PK
        bigint item_id UK
        bigint pedido_id
        bigint cliente_sk FK
        bigint produto_sk FK
        integer tempo_sk FK
        integer quantidade_vendida
        integer quantidade_devolvida
        integer quantidade_liquida
        numeric valor_unitario
        numeric valor_bruto
        numeric valor_desconto
        numeric valor_devolvido
        numeric faturamento_liquido
        numeric cmv
        numeric lucro_bruto
        numeric margem_bruta_percentual
    }
```

### Granularidade da tabela fato

Cada registro da fato_vendas representa um item de pedido entregue,
identificado unicamente pelo campo item_id.

A tabela reúne medidas de quantidade vendida, devolvida e líquida,
faturamento, custo da mercadoria vendida (CMV), lucro bruto
e margem bruta percentual.

### Dimensões

- dim_clientes: atributos cadastrais e localização dos clientes.
- dim_produtos: identificação, categoria e informações dos produtos.
- dim_tempo: atributos de calendário para análises temporais.

A dimensão temporal contém 706 datas, de 01/01/2025 a 07/12/2026.

### Relacionamentos e finalidade analítica

As chaves substitutas (SK) conectam a tabela fato às dimensões.
As chaves de origem permitem rastrear os registros operacionais.

Essa estrutura permite analisar vendas e rentabilidade por cliente,
produto, categoria, período e localização geográfica.
