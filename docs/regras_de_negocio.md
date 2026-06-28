# Regras de negócio e inconsistências tratadas

Este documento registra as inconsistências encontradas na base simulada de
chamados e as regras de negócio aplicadas para tratá-las. O objetivo é
simular o tipo de documentação esperada na sustentação de um produto: toda
correção de dados deve ter uma regra explícita por trás, não um "ajuste
silencioso".

## 1. Status fora do domínio esperado

**Problema encontrado:** alguns registros continham valores como `resolvido `
(com espaço), `ABERTO` (caixa alta) e `fechado` (termo fora do vocabulário
padrão), em vez dos quatro status válidos: `Aberto`, `Em Andamento`,
`Resolvido`, `Cancelado`.

**Causa provável:** erro de digitação manual ou importação de uma base
legada com nomenclatura diferente.

**Regra aplicada:**
- Variações de grafia/caixa de `resolvido` e `aberto` foram normalizadas
  para `Resolvido` e `Aberto`.
- `fechado` foi tratado como equivalente a `Cancelado`. **Esta é uma
  decisão que, em um cenário real, precisaria ser validada com o time de
  produto/negócio** — pode ser que "fechado" devesse, na verdade, mapear
  para "Resolvido" dependendo do fluxo do sistema de origem.

## 2. SLA (prazo em horas) negativo

**Problema encontrado:** ~2% dos chamados tinham `sla_horas` negativo,
o que não tem significado de negócio válido (um prazo não pode ser negativo).

**Causa provável:** erro de sinal na entrada do dado, possivelmente um bug
de integração ou erro de digitação.

**Regra aplicada:** valor convertido para positivo (`ABS()`), assumindo que
o número em si estava correto e só o sinal estava errado. Isso é uma
suposição razoável para este exercício, mas em produção seria importante
confirmar com a área responsável pelo cadastro de SLAs antes de aplicar
em massa.

## 3. Data de fechamento anterior à data de abertura

**Problema encontrado:** alguns chamados tinham `data_fechamento` anterior
à `data_abertura`, o que é logicamente impossível.

**Regra aplicada:** **não foi feita correção automática**, pois não é
seguro inferir qual das duas datas está errada sem mais contexto. Em vez
disso, os registros foram sinalizados na própria descrição do chamado
com a marca `[REVISAR: data de fechamento anterior a abertura]`, para
que alguém com acesso ao sistema de origem confirme a data correta.

> Esse é um exemplo deliberado de "quando não corrigir automaticamente" —
> parte do trabalho de um analista é saber quando uma inconsistência exige
> validação humana em vez de uma correção automática.

## 4. Clientes duplicados por variação de grafia

**Problema encontrado:** o mesmo cliente aparecia cadastrado duas vezes
com pequenas variações ("Comercial Aurora Ltda" vs. "Comercial Aurora LTDA").

**Causa provável:** cadastros manuais feitos por pessoas diferentes, sem
padronização ou validação de duplicidade no momento do cadastro.

**Regra aplicada:**
1. Identificação de duplicidade por comparação *case-insensitive* e sem
   espaços nas pontas (`UPPER(TRIM(nome_cliente))`).
2. Todos os chamados do cadastro duplicado foram reatribuídos ao cadastro
   mais antigo (menor `id_cliente`), preservando o histórico.
3. O cadastro duplicado foi removido da tabela `clientes`.

## 5. Chamados duplicados (mesmo cliente, produto, tipo e data de abertura)

**Problema encontrado:** alguns chamados apareciam repetidos com o mesmo
cliente, produto, tipo e data/hora de abertura — um forte indício de erro
de importação (o mesmo chamado entrando duas vezes no sistema).

**Regra aplicada:** a query de investigação (`01_investigacao_inconsistencias.sql`,
item 5) identifica esses casos via `GROUP BY` + `HAVING COUNT(*) > 1`. Como
remover automaticamente um chamado "duplicado" pode apagar um chamado real
por engano, esta etapa foi mantida como **identificação**, não como
exclusão automática — fica para uma decisão de negócio caso a caso.

## 6. Chamados sem responsável atribuído

**Problema encontrado:** parte dos chamados ativos (`Aberto` /
`Em Andamento`) não tinha nenhum responsável atribuído.

**Tratamento:** não foi feita nenhuma correção (não há como "adivinhar"
quem deveria ser o responsável). O dado foi apenas exposto no dashboard
como um indicador de atenção operacional (ver KPI "Sem responsável").
