/*
============================================================
 01 - INVESTIGAÇÃO DE INCONSISTÊNCIAS
============================================================
 Objetivo: identificar problemas de qualidade de dados na base
 de chamados, como apareceria no dia a dia de sustentação de
 um sistema ERP (dados com erro de cadastro, duplicidade,
 inconsistência de regra de negócio etc.)

 Banco: sustentacao.db (SQLite)
============================================================
*/

-- 1. Chamados com status fora do padrão esperado
-- (ex: digitado errado, com espaço extra, fora do domínio de valores)
SELECT id_chamado, status, tipo, data_abertura
FROM chamados
WHERE status NOT IN ('Aberto', 'Em Andamento', 'Resolvido', 'Cancelado');


-- 2. Chamados com SLA (prazo em horas) negativo
-- Regra de negócio: sla_horas nunca deveria ser negativo, independente da prioridade
SELECT id_chamado, prioridade, sla_horas
FROM chamados
WHERE sla_horas < 0;


-- 3. Chamados com data de fechamento ANTERIOR à data de abertura
-- Inconsistência clássica de erro de digitação/importação
SELECT id_chamado, data_abertura, data_fechamento
FROM chamados
WHERE data_fechamento IS NOT NULL
  AND data_fechamento < data_abertura;


-- 4. Chamados "Resolvido"/"Cancelado" sem data de fechamento preenchida
-- Regra de negócio: todo chamado finalizado deveria ter data de fechamento
SELECT id_chamado, status, data_abertura, data_fechamento
FROM chamados
WHERE status IN ('Resolvido', 'Cancelado')
  AND data_fechamento IS NULL;


-- 5. Possíveis chamados duplicados
-- (mesmo cliente, produto, tipo e data de abertura -- forte indício de duplicidade
--  por erro de importação, mesmo com id_chamado diferente)
SELECT id_cliente, id_produto, tipo, data_abertura, COUNT(*) AS qtd_repeticoes
FROM chamados
GROUP BY id_cliente, id_produto, tipo, data_abertura
HAVING COUNT(*) > 1;


-- 6. Possíveis clientes duplicados por nome semelhante
-- (mesmo nome com pequenas variações de grafia/maiúsculas -- comum em bases legadas)
SELECT nome_cliente, COUNT(*) AS qtd
FROM clientes
GROUP BY UPPER(TRIM(nome_cliente))
HAVING COUNT(*) > 1;


-- 7. Chamados sem responsável atribuído (pode indicar falha no fluxo de atribuição)
SELECT id_chamado, status, prioridade, responsavel
FROM chamados
WHERE responsavel IS NULL;
