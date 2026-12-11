-- Nesse arquivo estarão as principais consultas utilizadas para análise de dados do projeto.
USE erp_sap;
-- 1. Quantos clientes temos por segmento?

SELECT segmento, COUNT(*) AS total_clientes
FROM clientes
GROUP BY segmento;


-- 2. Quantos pedidos há em cada status, e qual o percentual de cancelados?

SELECT          -- nesse caso pude praticar o uso de ROUND para calcular %
  status,
  COUNT(*) AS total_pedidos,
  ROUND(
    COUNT(*) * 100 / SUM(COUNT(*)) OVER (),
  ) AS pct_total
FROM pedidos_venda
GROUP BY status
ORDER BY total_pedidos DESC;


-- 3. Quais materiais tem margem de mais de 50% sobre o custo?

SELECT
  descricao AS produto, 
  preco_venda,                -- aqui mais um caso de uso de ROUND, dessa vez usando WHERE e AND para delimitar as buscas para
  preco_custo,                -- atender as condições da pergunta
  ROUND(
    ((preco_venda - preco_custo) / NULLIF(preco_custo, 0)) * 100, 
    2
  ) AS margem_venda
FROM materiais
WHERE preco_custo > 0
  AND ((preco_venda - preco_custo) / preco_custo) > 0.50
ORDER BY produto DESC;
  

-- 4. Quantos pedidos foram feitos em cada mês de cada ano?

SELECT                   -- nesse caso tive um bom aprendizado de uso da dimensão de tempo (calendario)
  c.ano,                 -- pude aprender um pouco mais sobre o INNER JOIN e usar colunas que tem o mesmo tipo de valor
  c.mes,                      -- embora não tivessem necessariamente a mesma chave
  c.nome_mes,
  COUNT(p.pedido_id) AS n_pedidos
  FROM pedidos_venda AS p
  INNER JOIN calendario AS c
    ON p.data_pedido = c.data
  GROUP BY
    c.ano,
    c.mes,
    c.nome_mes
  ORDER BY
    c.ano DESC
    c.mes DESC;

-- 5. Quais títulos a receber estão em aberto e já vendidos?
-- Mapa mental para decidir como fazer a consulta
-- tabelas e chaves - titulos_receber (fatura_id), pedidos_venda (pedido_id), faturas (fatura_id | pedido_id)
-- quais colunas - titulo_id, valor, status, data_vencimento

SELECT
  tr.titulo_id,
  tr.valor,
  pv.status,
  tr.data_vencimento
FROM titulos_receber AS tr
INNER JOIN faturas AS f
  ON tr.fatura_id = f.fatura_id
INNER JOIN pedidos_venda AS pv
  ON f.pedido_id = pv.pedido_id
WHERE tr.data_pagamento IS NULL
  AND pv.status <> "Cancelado"
ORDER BY tr.valor DESC;

-- 6. Qual o preço de venda médio, mínimo e máximo por categoria de material?

-- 7. Qual o faturamento por região?

-- 8. Quais são os 10 clientes que mais faturam?

-- 9. Qual a receita por categoria de material?

-- 10. Existem clientes que nunca fizeram pedido?

-- 11. Qual o lead time médio por fornecedor?

-- 12. Quanto foi gasto em compras por categoria de material?

-- 13. Quais os 3 maiores clientes de cada região?

-- 14. Qual o faturamento mensal e a variação percentual contra o mês anterior?

-- 15. Qual o faturamento acumulado dentro de cada ano?

-- 16. Qual a média móvel de 3 meses do faturamento?

-- 17. Quantos dias, em média, separam dois pedidos consecutivos de um mesmo cliente?

-- 18. Qual a participação (%) de cada região no faturamento total?

-- 19. Em qual quartil de faturamento cada cliente está?

-- 20. Curva ABC de clientes: quem compõe os primeiros 80% do faturamento (A), até 95% (B) e o restante (C)?

-- 21. Aging de contas a receber: quanto está em aberto por faixa (a vencer, 1–30, 31–60 e 60+ dias de atraso)?

-- 22. Prazo médio de recebimento: quantos dias, em média, entre a emissão da fatura e o pagamento?

-- 23. Pontualidade de entrega: qual o percentual de pedidos entregues no prazo, por mês e por região?

-- 24. Pior fornecedor em pontualidade: quais têm a menor taxa de entrega no prazo (com pelo menos 20 pedidos)?

-- 25. Margem bruta por categoria: receita menos custo (quantidade × preco_custo)?