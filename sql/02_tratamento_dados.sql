/*
============================================================
 02 - TRATAMENTO DOS DADOS
============================================================
 Objetivo: corrigir as inconsistências identificadas no script
 01_investigacao_inconsistencias.sql, normalizando a base.

 IMPORTANTE: em ambiente real de produção, esse tipo de UPDATE
 deveria sempre ser validado com a área de negócio antes de ser
 aplicado, e idealmente feito em uma cópia/staging da base antes
 do ambiente definitivo. Aqui está simplificado para fins de
 demonstração.
============================================================
*/

-- 1. Normalizar status fora do padrão para o domínio correto
UPDATE chamados SET status = 'Resolvido' WHERE TRIM(LOWER(status)) = 'resolvido';
UPDATE chamados SET status = 'Aberto'    WHERE TRIM(LOWER(status)) = 'aberto';
UPDATE chamados SET status = 'Cancelado' WHERE TRIM(LOWER(status)) = 'fechado';
-- (aqui assumimos, como regra de negócio, que "fechado" == "Cancelado";
--  em um caso real essa equivalência seria validada com o time de produto)


-- 2. Corrigir SLA negativo, assumindo erro de sinal na entrada do dado
UPDATE chamados
SET sla_horas = ABS(sla_horas)
WHERE sla_horas < 0;


-- 3. Marcar para revisão manual os chamados com fechamento antes da abertura
-- (não é seguro "adivinhar" a data correta automaticamente -- aqui apenas
--  sinalizamos o caso para o time de negócio confirmar)
UPDATE chamados
SET descricao = descricao || ' [REVISAR: data de fechamento anterior a abertura]'
WHERE data_fechamento IS NOT NULL
  AND data_fechamento < data_abertura;


-- 4. Padronizar nomes de clientes duplicados (mantendo o cadastro mais antigo)
-- Exemplo prático para o caso "Comercial Aurora Ltda" vs "Comercial Aurora LTDA"
UPDATE chamados
SET id_cliente = (
    SELECT MIN(c2.id_cliente)
    FROM clientes c2
    WHERE UPPER(TRIM(c2.nome_cliente)) = (
        SELECT UPPER(TRIM(c1.nome_cliente)) FROM clientes c1 WHERE c1.id_cliente = chamados.id_cliente
    )
)
WHERE id_cliente IN (
    SELECT id_cliente FROM clientes
    WHERE UPPER(TRIM(nome_cliente)) IN (
        SELECT UPPER(TRIM(nome_cliente)) FROM clientes
        GROUP BY UPPER(TRIM(nome_cliente))
        HAVING COUNT(*) > 1
    )
    AND id_cliente NOT IN (
        SELECT MIN(id_cliente) FROM clientes GROUP BY UPPER(TRIM(nome_cliente))
    )
);

DELETE FROM clientes
WHERE id_cliente NOT IN (
    SELECT MIN(id_cliente) FROM clientes GROUP BY UPPER(TRIM(nome_cliente))
);
