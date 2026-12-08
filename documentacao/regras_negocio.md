
# Regras de Negócio — Comercial Horizonte

## 1. Identificação do projeto

**Projeto:** Inteligência Comercial e Rentabilidade  
**Empresa:** Comercial Horizonte  
**Segmento:** Comércio varejista de informática e eletrônicos  
**Tipo de estudo:** Estudo de caso com dados simulados  
**Período de análise:** 01/01/2025 a 07/12/2026  
**Moeda:** Real brasileiro (BRL)

## 2. Objetivo de negócio

Desenvolver uma solução de Business Intelligence para
analisar o desempenho comercial da empresa, identificar
oportunidades de melhoria na rentabilidade e fornecer
informações que apoiem a tomada de decisões gerenciais.

## 3. Regras de vendas

- Cada pedido deverá possuir um identificador único.
- Um cliente poderá realizar vários pedidos.
- Cada pedido poderá conter um ou mais itens.
- Cada item deverá identificar o produto comercializado.
- Os pedidos deverão registrar data, canal de venda e status.
- Os preços e descontos deverão ser registrados por item.

### 3.1 Status dos pedidos

Serão utilizados os seguintes status:

- Entregue: pedido concluído e elegível para análise de vendas.
- Enviado: pedido ainda não confirmado como entregue.
- Em processamento: pedido em preparação.
- Cancelado: pedido não realizado comercialmente.

Somente pedidos com status Entregue serão considerados
nas métricas de vendas realizadas.

Pedidos enviados ou em processamento serão acompanhados
separadamente e não integrarão o faturamento realizado.

Pedidos cancelados serão excluídos dos indicadores de vendas.

## 4. Regras de faturamento

### 4.1 Receita bruta

Representa o valor dos produtos vendidos antes dos descontos.

Fórmula:

Quantidade vendida × Preço unitário.

### 4.2 Descontos

Os descontos serão registrados em valores monetários
por item do pedido.

A soma dos descontos de um item não poderá superar
o valor bruto daquele item.

### 4.3 Receita líquida

Representa a receita após a dedução dos descontos
e das devoluções.

Fórmula:

Receita bruta - Descontos - Devoluções.

O valor devolvido considera o valor líquido original
do item, distribuído proporcionalmente entre as unidades
vendidas.

Fórmula utilizada:

Valor devolvido =
((Valor bruto do item - Desconto total do item)
 / Quantidade vendida)
 × Quantidade devolvida.

Dessa forma, cada unidade devolvida incorpora
proporcionalmente o desconto concedido na venda original.


## 5. Regras de custos e rentabilidade

### 5.1 Custo dos produtos

Cada produto terá um custo unitário de referência
cadastrado no catálogo.

O custo unitário efetivamente praticado deverá ser
registrado também em cada item do pedido, preservando
o custo histórico da operação.

O custo das mercadorias vendidas será calculado
considerando as quantidades efetivamente mantidas
pelos clientes e o custo registrado no momento da venda.

Alterações posteriores no custo cadastrado do produto
não deverão modificar os resultados históricos.

### 5.2 Lucro bruto

Fórmula:

Receita líquida - Custo das mercadorias vendidas.

### 5.3 Margem bruta

Fórmula:

(Lucro bruto / Receita líquida) × 100.

Quando a receita líquida for igual a zero,
a margem deverá ser apresentada como não aplicável.

**Importante:** margem bruta não representa lucro líquido.
Despesas administrativas, operacionais, financeiras e
tributos não serão considerados nesta etapa do projeto.

## 6. Regras de devoluções

- Uma devolução deverá identificar o pedido e o item original.
- Um item poderá apresentar devolução parcial ou integral.
- A quantidade devolvida não poderá superar a quantidade vendida.
- A devolução deverá registrar data, quantidade e motivo.
- O valor devolvido deverá considerar o desconto original
  aplicado ao item.
- Os custos correspondentes às unidades devolvidas
  serão excluídos do custo das mercadorias vendidas.

As devoluções serão relacionadas à venda original para
o cálculo da receita líquida e da rentabilidade.

A data efetiva da devolução também será preservada
para análises operacionais.

## 7. Regras de clientes

- Cada cliente terá identificador único.
- Os clientes serão classificados em pessoa física
  ou pessoa jurídica.
- Cada cliente terá cidade, estado e região cadastrados.
- A frequência será calculada pela quantidade de pedidos
  entregues por cliente.
- O ticket médio individual será calculado pela receita
  líquida do cliente dividida pelos seus pedidos entregues.

## 8. Regras de produtos

Cada produto deverá possuir:

- Identificador único.
- Nome comercial.
- Categoria.
- Custo unitário.
- Preço de referência.

Os produtos serão classificados por categoria para
permitir análises de faturamento e rentabilidade.

## 9. Regras de pagamentos

- Cada pagamento deverá estar associado a um pedido.
- Serão registradas as formas de pagamento.
- Os pagamentos poderão apresentar diferentes status.
- Pagamentos pendentes não serão considerados
  recebimentos confirmados.
- O faturamento comercial será calculado pelas vendas
  elegíveis, independentemente da data de recebimento.

Os recebimentos serão analisados separadamente
do faturamento comercial.

## 10. Indicadores de desempenho (KPIs)

| Indicador | Definição |
|---|---|
| Receita bruta | Valor dos produtos antes dos descontos |
| Receita líquida | Receita após descontos e devoluções |
| Lucro bruto | Receita líquida menos custo das mercadorias |
| Margem bruta | Lucro bruto dividido pela receita líquida |
| Pedidos entregues | Quantidade de pedidos concluídos |
| Ticket médio | Receita líquida dividida pelos pedidos entregues |
| Desconto médio | Total de descontos dividido pela receita bruta |
| Taxa de devolução | Quantidade devolvida dividida pela quantidade vendida |
| Frequência de compra | Quantidade de pedidos por cliente |
| Participação por categoria | Receita líquida da categoria sobre a receita total |

## 11. Qualidade dos dados

Os dados deverão atender aos seguintes critérios:

- Identificadores únicos e não nulos.
- Integridade entre pedidos, clientes e produtos.
- Datas válidas e compatíveis com o período analisado.
- Quantidades positivas nos registros de venda.
- Preços e custos não negativos.
- Descontos compatíveis com o valor dos itens.
- Devoluções vinculadas a vendas existentes.
- Ausência de duplicidade indevida.
- Consistência entre valores dos pedidos e seus itens.

Registros inválidos deverão ser identificados,
documentados e tratados antes das análises.

## 12. Limitações do estudo

Este projeto utiliza dados simulados para fins
de demonstração de competências técnicas e analíticas.

Os resultados representam exclusivamente o cenário
fictício da Comercial Horizonte.

As análises não devem ser interpretadas como resultados
financeiros de uma empresa real.
