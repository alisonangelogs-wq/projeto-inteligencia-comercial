# Inteligência Comercial e Rentabilidade

## Visão geral

Projeto de análise de dados desenvolvido para simular um cenário
de uma empresa varejista de tecnologia e eletrônicos, denominada
Comercial Horizonte.

O objetivo é transformar dados comerciais em informações
gerenciais que apoiem a avaliação de vendas, rentabilidade,
comportamento dos clientes, desempenho de produtos e resultados
regionais.

O projeto utiliza dados inteiramente simulados e foi desenvolvido
com foco na aplicação prática de SQL, Python, PostgreSQL,
modelagem dimensional e análise de dados.

## Problema de negócio

Como a empresa pode melhorar sua rentabilidade a partir da análise
de vendas, produtos, clientes e desempenho regional?

A investigação considera indicadores de faturamento, custos,
descontos, devoluções, lucro bruto e margem bruta, buscando
identificar oportunidades de melhoria e pontos de atenção
para a gestão comercial.

## Dados utilizados

O cenário contempla seis conjuntos de dados:

- Clientes
- Produtos
- Pedidos
- Itens de pedidos
- Pagamentos
- Devoluções

A base simulada contém:

- 500 clientes.
- 80 produtos.
- 2.000 pedidos.
- 4.000 itens de pedidos.
- 2.000 registros de pagamentos.
- 314 registros de devoluções.

Os dados abrangem o período de 01/01/2025 a 07/12/2026.

A geração dos dados utiliza Python, Pandas e Faker, com
semente aleatória definida para permitir reprodutibilidade.

## Arquitetura da solução

O projeto está organizado em quatro etapas principais:

1. **Banco operacional:** armazenamento dos dados comerciais
   e aplicação de regras de integridade.
2. **Staging:** extração dos dados operacionais, carga completa
   e validação da qualidade.
3. **Data Warehouse:** organização dos dados em dimensões
   e tabela fato para consultas analíticas.
4. **Análises SQL:** consultas para investigação de indicadores
   comerciais e identificação de oportunidades.

## Tecnologias utilizadas

- **Python:** geração, integração e validação dos dados.
- **SQL:** criação de estruturas, regras de negócio e análises.
- **PostgreSQL:** banco de dados operacional, staging e
  Data Warehouse.
- **Pandas:** manipulação de dados.
- **SQLAlchemy:** integração entre Python e PostgreSQL.
- **Faker:** geração de dados simulados.
- **Docker e Docker Compose:** execução do ambiente de banco
  de dados.
- **Git e GitHub:** versionamento do projeto.

## Modelagem de dados

A solução utiliza três camadas:

### Banco operacional

Contém seis tabelas:

- `clientes`
- `produtos`
- `pedidos`
- `itens_pedido`
- `pagamentos`
- `devolucoes`

Essa camada armazena os registros comerciais e aplica
restrições de integridade, relacionamentos e regras de negócio.

### Staging

Recebe os dados da camada operacional para processamento
e validação.

Contém seis tabelas correspondentes às entidades operacionais.

A carga é realizada de forma transacional, com limpeza
e recarga dos dados.

### Data Warehouse

O modelo dimensional utiliza:

**Dimensões:**

- `dim_clientes`
- `dim_produtos`
- `dim_tempo`

**Tabela fato:**

- `fato_vendas`

O grão da tabela fato corresponde a um item de pedido entregue.

Essa estrutura permite analisar vendas, custos, descontos,
devoluções e rentabilidade por diferentes dimensões.

## Regras de negócio e indicadores

As análises de vendas consideram exclusivamente pedidos
com status `entregue`.

Os principais critérios utilizados são:

- Faturamento bruto: quantidade vendida multiplicada
  pelo preço unitário.
- Faturamento líquido: faturamento bruto menos descontos
  e devoluções.
- CMV: custo das unidades efetivamente mantidas pelos clientes.
- Lucro bruto: faturamento líquido menos CMV.
- Margem bruta: lucro bruto dividido pelo faturamento líquido,
  multiplicado por 100.
- Ticket médio: faturamento líquido dividido pela quantidade
  de pedidos entregues.

O custo utilizado nas análises corresponde ao custo histórico
registrado no momento da venda.

As unidades devolvidas são consideradas no cálculo do
faturamento líquido e não permanecem no CMV.

Os pagamentos são analisados separadamente dos indicadores
de vendas realizadas. Pagamentos pendentes e estornados não
são considerados receitas recebidas.

**Observação:** lucro bruto e margem bruta não representam
lucro líquido. As análises não descontam despesas administrativas,
operacionais, financeiras ou tributos.

As regras completas estão disponíveis em
`documentacao/regras_negocio.md`.

## Análises SQL desenvolvidas

Foram desenvolvidas 20 consultas analíticas, abrangendo:

### Vendas e rentabilidade

1. Evolução mensal das vendas.
2. Rentabilidade por categoria.
3. Rentabilidade por produto.
4. Desempenho regional.
5. Comportamento e concentração de clientes.
6. Desempenho dos canais de venda.
7. Indicadores gerais de vendas.

### Pagamentos e devoluções

8. Desempenho dos pagamentos.
9. Análise de devoluções.
10. Evolução mensal das devoluções.

### Análises geográficas e de clientes

11. Desempenho por região.
12. Ranking de estados por margem.
13. Ranking de produtos por devoluções.
14. Classificação ABC de clientes.
15. Rentabilidade por classe ABC.
16. Evolução mensal da classificação ABC.

### Análises avançadas de rentabilidade

17. Evolução mensal da rentabilidade.
18. Impacto dos descontos na rentabilidade.
19. Rentabilidade por produto e descontos.
20. Identificação de oportunidades comerciais por produto.

As consultas estão disponíveis individualmente no diretório:

`sql/analises/`

## Indicadores consolidados

Os resultados obtidos após a carga e processamento dos dados
foram:

| Indicador | Resultado |
|---|---:|
| Pedidos entregues | 1.796 |
| Itens de pedidos | 3.589 |
| Unidades vendidas | 4.769 |
| Unidades devolvidas | 349 |
| Unidades líquidas | 4.420 |
| Faturamento bruto | R$ 9.022.392,40 |
| Descontos concedidos | R$ 367.674,49 |
| Valor das devoluções | R$ 662.663,06 |
| Faturamento líquido | R$ 7.992.054,85 |
| CMV | R$ 5.692.216,92 |
| Lucro bruto | R$ 2.299.837,93 |
| Margem bruta | 28,78% |
| Ticket médio | R$ 4.449,92 |

Os resultados consideram dados de 01/01/2025 a 07/12/2026.

Dezembro de 2026 representa um período parcial.

## Como executar

### 1. Preparar o ambiente

Clone o repositório:

```bash
git clone https://github.com/alisonangelogs-wq/projeto-inteligencia-comercial.git
cd projeto-inteligencia-comercial
```

Crie e ative o ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

### 2. Configurar as variáveis de ambiente

Crie o arquivo `.env` a partir do modelo:

```bash
cp .env.example .env
```

Edite o arquivo e defina uma senha forte para o PostgreSQL:

```bash
nano .env
```

A variável necessária é:

```env
POSTGRES_PASSWORD=sua_senha_forte
```

O arquivo `.env` é ignorado pelo Git e não deve ser publicado.

### 3. Iniciar o PostgreSQL

Inicie o serviço:

```bash
docker compose up -d
```

Verifique o estado do container:

```bash
docker compose ps
```

A conexão utilizada pelo projeto é:

- Banco: `comercial_horizonte`
- Usuário: `comercial_admin`
- Host: `localhost`
- Porta: `5434`

### 4. Criar a estrutura do banco

Execute os arquivos SQL na ordem indicada.

**Camada operacional:**

```bash
docker exec -i comercial_horizonte_postgres psql -U comercial_admin -d comercial_horizonte < sql/operacional/01_criar_tabelas.sql
docker exec -i comercial_horizonte_postgres psql -U comercial_admin -d comercial_horizonte < sql/operacional/02_validar_devolucoes.sql
docker exec -i comercial_horizonte_postgres psql -U comercial_admin -d comercial_horizonte < sql/operacional/03_validar_pagamentos.sql
docker exec -i comercial_horizonte_postgres psql -U comercial_admin -d comercial_horizonte < sql/operacional/04_proteger_itens_devolvidos.sql
docker exec -i comercial_horizonte_postgres psql -U comercial_admin -d comercial_horizonte < sql/operacional/05_proteger_status_pedidos.sql
```

**Camada staging:**

```bash
docker exec -i comercial_horizonte_postgres psql -U comercial_admin -d comercial_horizonte < sql/staging/01_criar_tabelas.sql
```

**Data Warehouse:**

```bash
docker exec -i comercial_horizonte_postgres psql -U comercial_admin -d comercial_horizonte < sql/dw/01_criar_data_warehouse.sql
docker exec -i comercial_horizonte_postgres psql -U comercial_admin -d comercial_horizonte < sql/dw/02_ajustar_dimensoes.sql
docker exec -i comercial_horizonte_postgres psql -U comercial_admin -d comercial_horizonte < sql/dw/03_ajustar_precisao_financeira.sql
```

### 5. Gerar os dados simulados

Execute os geradores na ordem abaixo:

```bash
python -m scripts.gerar_referencias
python -m scripts.gerar_vendas
python -m scripts.gerar_pagamentos
python -m scripts.gerar_devolucoes
```

Os arquivos CSV serão criados em `dados/brutos/`:

- `clientes.csv`
- `produtos.csv`
- `pedidos.csv`
- `itens_pedido.csv`
- `pagamentos.csv`
- `devolucoes.csv`

### 6. Carregar os dados operacionais

Execute:

```bash
python -m scripts.carregar_dados
```

O processo verifica se as tabelas operacionais estão vazias antes de inserir os registros e confere as quantidades carregadas.

### 7. Carregar e validar a camada staging

Execute:

```bash
python -m scripts.carregar_staging
```

Em seguida, valide os dados:

```bash
python -m scripts.validar_staging
```

A validação verifica integridade referencial, consistência dos registros e regras de negócio.

### 8. Carregar o Data Warehouse

Carregue primeiro as dimensões:

```bash
python -m scripts.carregar_dimensoes_dw
```

Depois, carregue a tabela fato:

```bash
python -m scripts.carregar_fato_vendas
```

### 9. Executar as análises SQL

As 20 consultas analíticas estão disponíveis em:

`sql/analises/`

Elas podem ser executadas individualmente em uma ferramenta de administração PostgreSQL, como DBeaver ou pgAdmin, utilizando a conexão configurada para o banco.

### 10. Executar as validações SQL complementares

Os arquivos disponíveis em `sql/validacoes/` permitem verificar as regras de devoluções, pagamentos e proteções implementadas no banco.

Execute-os individualmente após a preparação e carga dos dados, conforme o objetivo da validação.

## Testes automatizados

O projeto possui testes automatizados com Pytest para os geradores, processos de carga e validações.

Para executar toda a suíte:

```bash
python -m pytest -v
```

Ou, para uma saída resumida:

```bash
python -m pytest -q
```

**Resultado da execução em 08/12/2026:**

- 114 testes aprovados.
- Nenhum teste com falha.
- Testes dos processos de carga executados com dependências de banco simuladas (*mocks*), evitando alterações no banco real.

## Observações importantes

- Os dados do projeto são simulados e reproduzíveis por meio de uma semente aleatória fixa.
- Os scripts geradores recriam os arquivos CSV em `dados/brutos/`.
- O carregamento operacional exige tabelas vazias e não deve ser repetido sobre uma base já preenchida.
- O carregamento da camada staging utiliza `TRUNCATE` antes de copiar os dados operacionais.
- As cargas do Data Warehouse devem respeitar a ordem de dimensões antes da tabela fato.
- O projeto utiliza dados simulados para fins de demonstração técnica e análise de negócio.

