/*
============================================================
 03 - ANÁLISES (após tratamento dos dados)
============================================================
 Objetivo: extrair indicadores de negócio a partir da base já
 tratada, simulando o tipo de análise usada para acompanhar a
 saúde dos chamados/sustentação de um produto.
============================================================
*/

-- 1. Quantidade de chamados por status
SELECT status, COUNT(*) AS qtd
FROM chamados
GROUP BY status
ORDER BY qtd DESC;


-- 2. Quantidade de chamados por tipo
SELECT tipo, COUNT(*) AS qtd
FROM chamados
GROUP BY tipo
ORDER BY qtd DESC;


-- 3. Tempo médio de resolução (em horas), por prioridade
-- Considera apenas chamados que já foram fechados
SELECT
    prioridade,
    ROUND(AVG(
        (julianday(data_fechamento) - julianday(data_abertura)) * 24
    ), 1) AS tempo_medio_resolucao_horas,
    COUNT(*) AS qtd_chamados
FROM chamados
WHERE data_fechamento IS NOT NULL
GROUP BY prioridade
ORDER BY tempo_medio_resolucao_horas DESC;


-- 4. Percentual de chamados que descumpriram o SLA
-- (tempo de resolução real maior que o sla_horas definido)
SELECT
    prioridade,
    COUNT(*) AS total_fechados,
    SUM(
        CASE WHEN (julianday(data_fechamento) - julianday(data_abertura)) * 24 > sla_horas
        THEN 1 ELSE 0 END
    ) AS qtd_fora_do_sla,
    ROUND(100.0 * SUM(
        CASE WHEN (julianday(data_fechamento) - julianday(data_abertura)) * 24 > sla_horas
        THEN 1 ELSE 0 END
    ) / COUNT(*), 1) AS pct_fora_do_sla
FROM chamados
WHERE data_fechamento IS NOT NULL
GROUP BY prioridade
ORDER BY pct_fora_do_sla DESC;


-- 5. Top 5 clientes com mais chamados abertos
SELECT
    cl.nome_cliente,
    COUNT(*) AS qtd_chamados
FROM chamados ch
JOIN clientes cl ON cl.id_cliente = ch.id_cliente
GROUP BY cl.nome_cliente
ORDER BY qtd_chamados DESC
LIMIT 5;


-- 6. Distribuição de chamados por módulo do produto
SELECT
    p.modulo,
    COUNT(*) AS qtd_chamados
FROM chamados ch
JOIN produtos p ON p.id_produto = ch.id_produto
GROUP BY p.modulo
ORDER BY qtd_chamados DESC;


-- 7. Evolução mensal de chamados abertos
SELECT
    strftime('%Y-%m', data_abertura) AS mes,
    COUNT(*) AS qtd_chamados
FROM chamados
GROUP BY mes
ORDER BY mes;


-- 8. Responsáveis com maior volume de chamados em aberto/andamento
SELECT
    COALESCE(responsavel, 'Sem responsavel') AS responsavel,
    COUNT(*) AS qtd_chamados_ativos
FROM chamados
WHERE status IN ('Aberto', 'Em Andamento')
GROUP BY responsavel
ORDER BY qtd_chamados_ativos DESC;
