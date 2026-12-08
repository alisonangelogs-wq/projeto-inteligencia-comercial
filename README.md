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

A base simulada contém 500 clientes, 80 produtos, 2.000 pedidos
e 4.000 itens de pedidos, abrangendo o período de
01/01/2025 a 07/12/2026.

## Arquitetura da solução

O projeto está organizado em quatro etapas principais:

1. **Banco operacional:** armazenamento dos dados comerciais e aplicação de regras de integridade.
2. **Staging:** extração dos dados operacionais, carga completa e validação da qualidade.
3. **Data Warehouse:** organização dos dados em dimensões e tabela fato para consultas analíticas.
4. **Análises SQL:** consultas para investigação de indicadores comerciais e identificação de oportunidades.

## Tecnologias utilizadas

- **Python:** geração, integração e validação dos dados.
- **SQL:** criação de estruturas, regras de negócio e análises.
- **PostgreSQL:** banco de dados operacional, staging e Data Warehouse.
- **Pandas:** manipulação de dados.
- **SQLAlchemy:** integração entre Python e PostgreSQL.
- **Docker e Docker Compose:** execução do ambiente de banco de dados.
- **Git e GitHub:** versionamento do projeto.

## Modelagem de dados

A solução utiliza três camadas:

- **Operacional:** seis tabelas responsáveis pelos registros comerciais.
- **Staging:** seis tabelas intermediárias utilizadas na integração e validação.
- **Data Warehouse:** modelo dimensional composto por três dimensões
  (`dim_clientes`, `dim_produtos` e `dim_tempo`) e uma tabela fato
  (`fato_vendas`).

A granularidade da tabela fato corresponde a um item de pedido entregue.

## Regras de negócio e indicadores

As análises consideram:

- Apenas pedidos entregues no cálculo das vendas realizadas.
- Faturamento líquido após descontos e devoluções.
- CMV calculado com o custo histórico registrado no item da venda.
- Exclusão do custo das unidades devolvidas no cálculo do CMV.
- Lucro bruto calculado pela diferença entre faturamento líquido e CMV.
- Margem bruta calculada sobre o faturamento líquido.

**Nota:** lucro bruto e margem bruta não representam lucro líquido.
O projeto não contempla todas as despesas administrativas,
operacionais, financeiras e tributárias da empresa.

## Análises SQL desenvolvidas

Foram desenvolvidas 20 consultas analíticas, abrangendo:

1. Evolução mensal das vendas.
2. Rentabilidade por categoria.
3. Rentabilidade por produto.
4. Desempenho regional por estado.
5. Comportamento e concentração de clientes.
6. Desempenho por canal de vendas.
7. Indicadores gerais do negócio.
8. Desempenho dos pagamentos.
9. Análise de devoluções.
10. Evolução mensal das devoluções.
11. Desempenho por região geográfica.
12. Ranking de estados por margem bruta.
13. Ranking de produtos por devoluções.
14. Classificação ABC de clientes.
15. Rentabilidade por classe ABC.
16. Evolução mensal das classes ABC.
17. Evolução mensal da rentabilidade.
18. Impacto dos descontos na rentabilidade.
19. Rentabilidade por produto e descontos.
20. Identificação de oportunidades comerciais por produto.

As consultas estão organizadas em `sql/analises/`.

## Indicadores consolidados

Resultados obtidos a partir dos pedidos entregues:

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

## Documentação complementar

- [Regras de negócio](documentacao/regras_negocio.md)
- [Dicionário de dados](documentacao/dicionario_dados.md)
- [Modelo entidade-relacionamento](documentacao/modelo_entidade_relacionamento.md)

## Status do projeto

- [x] Geração de dados simulados.
- [x] Modelagem do banco operacional.
- [x] Implementação de regras de integridade.
- [x] Carga e validação da camada staging.
- [x] Construção e carga do Data Warehouse.
- [x] Desenvolvimento de 20 análises SQL.
- [x] Documentação técnica e de negócio.

