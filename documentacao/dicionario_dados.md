# Dicionário de Dados — Comercial Horizonte

## 1. Objetivo

Documentar as estruturas, atributos, tipos de dados,
chaves e regras de validação do projeto
Inteligência Comercial e Rentabilidade.

O projeto utiliza três camadas de dados:

- Operacional: armazenamento dos dados de origem.
- Staging: recepção e validação dos dados.
- Data Warehouse: estrutura dimensional para análises.

## 2. Padrões técnicos

- Banco de dados: PostgreSQL 17.
- Identificadores operacionais: BIGINT.
- Identificadores dimensionais: BIGINT ou INTEGER.
- Valores monetários operacionais: NUMERIC(12,2).
- Valores monetários no Data Warehouse: NUMERIC com precisão
  definida conforme a necessidade de cada indicador.
- Datas: DATE.
- Data de carga: TIMESTAMP WITHOUT TIME ZONE.
- Campos textuais: VARCHAR ou CHAR.
- Campos booleanos: BOOLEAN.

## 3. Camada operacional

O schema operacional contém seis tabelas.

### 3.1 clientes

Armazena os dados cadastrais dos clientes.

| Campo | Tipo | Restrição |
|---|---|---|
| cliente_id | BIGINT | PK, NOT NULL |
| nome | VARCHAR(150) | NOT NULL |
| tipo_cliente | VARCHAR(20) | NOT NULL |
| email | VARCHAR(150) | NULL |
| cidade | VARCHAR(100) | NOT NULL |
| estado | CHAR(2) | NOT NULL |
| regiao | VARCHAR(20) | NOT NULL |
| data_cadastro | DATE | NOT NULL |

### 3.2 produtos

Armazena o catálogo de produtos.

| Campo | Tipo | Restrição |
|---|---|---|
| produto_id | BIGINT | PK, NOT NULL |
| sku | VARCHAR(30) | UNIQUE, NOT NULL |
| nome_produto | VARCHAR(150) | NOT NULL |
| categoria | VARCHAR(80) | NOT NULL |
| custo_unitario | NUMERIC(12,2) | NOT NULL |
| preco_referencia | NUMERIC(12,2) | NOT NULL |
| ativo | BOOLEAN | NOT NULL |

O custo cadastrado representa o custo de referência atual.
O custo histórico da venda é preservado nos itens do pedido.

### 3.3 pedidos

Armazena os dados gerais dos pedidos.

| Campo | Tipo | Restrição |
|---|---|---|
| pedido_id | BIGINT | PK, NOT NULL |
| cliente_id | BIGINT | FK, NOT NULL |
| data_pedido | DATE | NOT NULL |
| status_pedido | VARCHAR(30) | NOT NULL |
| canal_venda | VARCHAR(30) | NOT NULL |

Status utilizados:
- entregue
- enviado
- em_processamento
- cancelado

Canais utilizados:
- loja_fisica
- e_commerce

Somente pedidos entregues integram as métricas de vendas realizadas.

### 3.4 itens_pedido

Armazena os produtos de cada pedido.

| Campo | Tipo | Restrição |
|---|---|---|
| item_id | BIGINT | PK, NOT NULL |
| pedido_id | BIGINT | FK, NOT NULL |
| produto_id | BIGINT | FK, NOT NULL |
| quantidade | INTEGER | NOT NULL |
| preco_unitario | NUMERIC(12,2) | NOT NULL |
| custo_unitario_venda | NUMERIC(12,2) | NOT NULL |
| desconto_total | NUMERIC(12,2) | NOT NULL |

O custo_unitario_venda preserva o custo histórico
do produto no momento da venda.

O valor bruto do item corresponde à quantidade
multiplicada pelo preço unitário.

### 3.5 pagamentos

Armazena os pagamentos associados aos pedidos.

| Campo | Tipo | Restrição |
|---|---|---|
| pagamento_id | BIGINT | PK, NOT NULL |
| pedido_id | BIGINT | FK, NOT NULL |
| data_pagamento | DATE | NULL quando pendente |
| forma_pagamento | VARCHAR(30) | NOT NULL |
| valor_pagamento | NUMERIC(12,2) | NOT NULL |
| status_pagamento | VARCHAR(20) | NOT NULL |

Formas utilizadas:
- pix
- cartao_credito
- cartao_debito
- boleto

Status utilizados:
- confirmado
- pendente
- estornado

No cenário simulado, existe um pagamento associado
a cada pedido.

Pagamentos pendentes não são considerados recebimentos
confirmados. Pagamentos confirmados e estornados possuem
data de pagamento.

### 3.6 devolucoes

Registra as devoluções de itens vendidos.

| Campo | Tipo | Restrição |
|---|---|---|
| devolucao_id | BIGINT | PK, NOT NULL |
| item_id | BIGINT | FK, NOT NULL |
| data_devolucao | DATE | NOT NULL |
| quantidade_devolvida | INTEGER | NOT NULL |
| motivo | VARCHAR(100) | NOT NULL |

Regras:
- Toda devolução deve estar associada a um item de pedido.
- Somente pedidos entregues podem possuir devoluções.
- A quantidade devolvida deve ser positiva.
- A soma das quantidades devolvidas não pode superar
  a quantidade originalmente vendida.
- A data da devolução não pode ser anterior à data do pedido.
- O valor devolvido é proporcional ao valor líquido
  original do item.
- O custo das unidades devolvidas é excluído do CMV.

## 4. Camada staging

O schema staging contém seis tabelas correspondentes
às entidades operacionais:

- clientes
- produtos
- pedidos
- itens_pedido
- pagamentos
- devolucoes

As tabelas recebem os dados da camada operacional
e possuem uma coluna adicional:

| Campo | Tipo | Restrição |
|---|---|---|
| data_carga | TIMESTAMP WITHOUT TIME ZONE | NOT NULL |

As demais colunas preservam os nomes e tipos
correspondentes às tabelas de origem.

A camada staging permite receber os dados antes
da transformação e da carga no Data Warehouse.

As colunas de origem não possuem obrigatoriedade
de preenchimento nessa camada, permitindo que
inconsistências sejam identificadas pelas validações.

O processo de carga implementado utiliza Full Load:
as tabelas são limpas e recarregadas a partir
da camada operacional, em uma transação.

## 5. Camada Data Warehouse

O schema dw utiliza modelagem dimensional,
com três dimensões e uma tabela fato.

### 5.1 dim_clientes

Dimensão de clientes.

| Campo | Tipo | Restrição |
|---|---|---|
| cliente_sk | BIGINT | PK, NOT NULL |
| cliente_id | BIGINT | UNIQUE, NOT NULL |
| tipo_cliente | VARCHAR(2) | NOT NULL |
| cidade | VARCHAR(100) | NOT NULL |
| estado | CHAR(2) | NOT NULL |
| regiao | VARCHAR(30) | NOT NULL |
| data_cadastro | DATE | NOT NULL |
| nome | VARCHAR(150) | NOT NULL |

cliente_sk é a chave substituta da dimensão.
cliente_id preserva o identificador da origem.

### 5.2 dim_produtos

Dimensão de produtos.

| Campo | Tipo | Restrição |
|---|---|---|
| produto_sk | BIGINT | PK, NOT NULL |
| produto_id | BIGINT | UNIQUE, NOT NULL |
| sku | VARCHAR(30) | NOT NULL |
| nome_produto | VARCHAR(150) | NOT NULL |
| categoria | VARCHAR(80) | NOT NULL |
| preco_referencia | NUMERIC(14,2) | NOT NULL |
| custo_unitario_atual | NUMERIC(14,2) | NOT NULL |
| ativo | BOOLEAN | NOT NULL |

produto_sk é a chave substituta da dimensão.
produto_id preserva o identificador da origem.

### 5.3 dim_tempo

Dimensão temporal utilizada nas análises.

| Campo | Tipo | Restrição |
|---|---|---|
| tempo_sk | INTEGER | PK, NOT NULL |
| data | DATE | UNIQUE, NOT NULL |
| ano | SMALLINT | NOT NULL |
| semestre | SMALLINT | NOT NULL |
| trimestre | SMALLINT | NOT NULL |
| mes | SMALLINT | NOT NULL |
| nome_mes | VARCHAR(15) | NOT NULL |
| ano_mes | CHAR(7) | NOT NULL |
| semana_ano | SMALLINT | NOT NULL |
| dia | SMALLINT | NOT NULL |
| dia_semana | SMALLINT | NOT NULL |
| nome_dia_semana | VARCHAR(15) | NOT NULL |
| fim_de_semana | BOOLEAN | NOT NULL |

A dimensão foi construída para o período
de 01/01/2025 a 07/12/2026, totalizando 706 datas.

tempo_sk utiliza o formato numérico AAAAMMDD.

### 5.4 fato_vendas

Tabela fato com granularidade de um registro
por item de pedido entregue.

| Campo | Tipo | Restrição |
|---|---|---|
| venda_sk | BIGINT | PK, NOT NULL |
| item_id | BIGINT | UNIQUE, NOT NULL |
| pedido_id | BIGINT | NOT NULL |
| cliente_sk | BIGINT | FK, NOT NULL |
| produto_sk | BIGINT | FK, NOT NULL |
| tempo_sk | INTEGER | FK, NOT NULL |
| quantidade_vendida | INTEGER | NOT NULL |
| quantidade_devolvida | INTEGER | NOT NULL |
| quantidade_liquida | INTEGER | NOT NULL |
| valor_unitario | NUMERIC(14,2) | NOT NULL |
| valor_bruto | NUMERIC(14,2) | NOT NULL |
| valor_desconto | NUMERIC(14,2) | NOT NULL |
| valor_devolvido | NUMERIC(18,8) | NOT NULL |
| faturamento_liquido | NUMERIC(18,8) | NOT NULL |
| cmv | NUMERIC(14,2) | NOT NULL |
| lucro_bruto | NUMERIC(18,8) | NOT NULL |
| margem_bruta_percentual | NUMERIC(8,4) | NULL |

A granularidade representa um item de pedido entregue.
A chave item_id impede duplicidade do mesmo item na fato.

A quantidade líquida corresponde à quantidade vendida
menos a quantidade devolvida.

O faturamento líquido corresponde ao valor bruto
menos os descontos e as devoluções.

O CMV considera somente as unidades mantidas
pelos clientes e utiliza o custo histórico da venda.

O lucro bruto corresponde ao faturamento líquido
menos o CMV.

A margem bruta é armazenada como percentual
e pode ser nula quando não aplicável.

## 6. Integridade referencial

Relacionamentos operacionais:

- pedidos.cliente_id referencia clientes.cliente_id.
- itens_pedido.pedido_id referencia pedidos.pedido_id.
- itens_pedido.produto_id referencia produtos.produto_id.
- pagamentos.pedido_id referencia pedidos.pedido_id.
- devolucoes.item_id referencia itens_pedido.item_id.

Relacionamentos dimensionais:

- fato_vendas.cliente_sk referencia dim_clientes.cliente_sk.
- fato_vendas.produto_sk referencia dim_produtos.produto_sk.
- fato_vendas.tempo_sk referencia dim_tempo.tempo_sk.

## 7. Qualidade e validação

A camada operacional aplica restrições de integridade,
chaves estrangeiras, verificações de valores e gatilhos
para proteger regras de devoluções e pagamentos.

A camada staging permite identificar:
- Chaves primárias nulas ou duplicadas.
- Registros sem correspondência nas entidades relacionadas.
- Quantidades e valores inválidos.
- Descontos superiores ao valor bruto.
- Devoluções acima da quantidade vendida.
- Devoluções em pedidos não entregues.
- Inconsistências de datas e pagamentos.

A validação executada na carga atual não identificou
inconsistências nos critérios implementados.

## 8. Observações técnicas

Os dados utilizados são simulados e representam
um estudo de caso fictício.

O Data Warehouse foi construído a partir dos dados
validados na camada staging.

A dimensão de produtos mantém o custo unitário atual
como informação cadastral, enquanto a fato de vendas
preserva o custo histórico efetivamente praticado.

Os indicadores financeiros representam lucro e margem
brutos. Não incluem despesas administrativas,
operacionais, financeiras ou tributos.
