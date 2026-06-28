# Painel de Sustentação de Chamados (projeto simulado)

Projeto de portfólio criado para praticar habilidades comuns em vagas de
**Analista/Consultor(a) Júnior de Dados** voltadas a sustentação,
implantação e evolução de sistemas (ERPs, sistemas de gestão, produtos
internos de empresas em geral).

> **Importante:** todo o conteúdo deste projeto é fictício. A base de
> dados é sintética, gerada por script, e o "produto", os "módulos" e
> os "clientes" usados aqui não representam nenhuma empresa ou sistema
> real — servem apenas para simular o tipo de rotina comum nesse tipo
> de vaga (chamados, SLA, módulos de um sistema, clientes, etc.).

## O que esse projeto demonstra

Vagas desse perfil costumam pedir experiência com SQL, investigação de
inconsistências de dados, regras de negócio, dashboards e documentação
técnica. Para exercitar isso, simulei um cenário de **sustentação de um
sistema de gestão (ERP)**, com uma base de chamados/tickets cheia de
problemas reais de qualidade de dados — de propósito — para poder
investigá-los, documentá-los e corrigi-los.

| Habilidade comum nesse tipo de vaga | Onde está neste projeto |
|---|---|
| Consultas SQL para extração, tratamento e validação de dados | `sql/01_investigacao_inconsistencias.sql`, `sql/02_tratamento_dados.sql` |
| Investigação de inconsistências de dados e regras de negócio | `docs/regras_de_negocio.md` + queries de investigação |
| Criação e manutenção de relatórios e dashboards | `dashboard/index.html` |
| Documentação de atividades, soluções e regras de negócio | pasta `docs/` |
| Conhecimento básico em modelagem de dados / banco relacional | `data/gerar_dados.py` (schema com 3 tabelas relacionadas) |
| Noções de front-end (HTML/CSS) | `dashboard/index.html` |

## Estrutura do projeto

```
painel-sustentacao-dados/
├── data/
│   ├── gerar_dados.py              # cria o banco SQLite com dados simulados (e inconsistências de propósito)
│   ├── exportar_para_dashboard.py  # exporta os resultados das análises para JSON
│   └── sustentacao.db              # banco gerado (não versionar se preferir; ver .gitignore)
├── sql/
│   ├── 01_investigacao_inconsistencias.sql  # queries que encontram os problemas na base
│   ├── 02_tratamento_dados.sql              # queries que corrigem/tratam os problemas encontrados
│   └── 03_analises.sql                      # queries analíticas (as que alimentam o dashboard)
├── docs/
│   └── regras_de_negocio.md        # documentação de cada inconsistência e a regra aplicada
├── dashboard/
│   ├── index.html               # dashboard pronto para uso: ABRA ESTE com duplo clique, já tem os dados embutidos
│   ├── index_com_servidor.html  # versão alternativa que busca dados.json via fetch (precisa de servidor local)
│   └── dados.json               # gerado por exportar_para_dashboard.py (usado pela versão com servidor)
└── README.md
```

## Modelo de dados

Banco relacional simples com 3 tabelas:

- **clientes** — empresas que abrem chamados
- **produtos** — módulos do sistema (ex: Financeiro, Estoque, Vendas, Fiscal, RH)
- **chamados** — tickets de suporte/sustentação, com tipo, status, prioridade,
  SLA, datas de abertura/fechamento e responsável

```
clientes 1───* chamados *───1 produtos
```

## Como visualizar o dashboard (mais simples)

Basta abrir o arquivo `dashboard/index.html` com duplo clique. Ele já tem
os dados embutidos diretamente no código, então funciona sem precisar
instalar Python, Node ou qualquer outra ferramenta, e sem precisar de
servidor local.

## Como regenerar os dados (opcional, requer Python)

Se você quiser alterar o script de geração de dados (`gerar_dados.py`) e
ver o efeito no dashboard, será necessário ter Python 3 instalado (usa só
biblioteca padrão: `sqlite3` e `json`).

```bash
# 1. Gerar a base de dados simulada
cd data
python3 gerar_dados.py

# 2. (Opcional) Rodar a investigação de inconsistências antes do tratamento
#    -- pode abrir sustentacao.db em qualquer cliente SQLite e rodar
#    sql/01_investigacao_inconsistencias.sql

# 3. Aplicar o tratamento de dados
python3 -c "
import sqlite3
conn = sqlite3.connect('sustentacao.db')
conn.executescript(open('../sql/02_tratamento_dados.sql', encoding='utf-8').read())
conn.commit()
"

# 4. Exportar os dados tratados para o dashboard (gera dashboard/dados.json)
python3 exportar_para_dashboard.py

# 5a. Ver com a versão simples: apenas abra dashboard/index.html no navegador
#     -- mas note que ela usa os dados embutidos do passo anterior à
#     regeneração, então você precisará atualizar esse embed manualmente
#     (ou usar a opção 5b)

# 5b. Ou usar a versão com servidor, que sempre lê o dados.json mais recente:
cd ../dashboard
python3 -m http.server 8000
# depois acessar http://localhost:8000/index_com_servidor.html no navegador
```

## Principais achados (a partir da base simulada)

Depois de gerar e tratar a base, o dashboard mostra, por exemplo:
- Distribuição de chamados por status, tipo e módulo do produto
- % de chamados que descumpriram o SLA, por prioridade
- Top clientes por volume de chamados
- Carga de chamados ativos por responsável (incluindo quantos estão sem
  responsável atribuído — um indicador de atenção operacional)

Os números exatos variam a cada execução de `gerar_dados.py` (a geração
usa uma seed fixa para reprodutibilidade, mas pode ser alterada no script).

## Próximos passos possíveis

- Trocar SQLite por Postgres/MySQL para simular um ambiente mais próximo
  de produção
- Adicionar testes automatizados nas queries de tratamento (ex: garantir
  que após o tratamento não sobra nenhum status fora do domínio)
- Evoluir o dashboard para consumir os dados via uma API simples em vez
  de um JSON estático
