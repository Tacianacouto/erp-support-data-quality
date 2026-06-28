"""
Script para gerar uma base de dados simulada de um sistema de chamados/tickets,
no estilo do que seria usado num produto de gestão (ERP).

Inclui inconsistências propositais (datas trocadas, status inválidos, clientes
duplicados, SLA negativo etc.) para servir de exercício de investigação e
tratamento de dados — uma das atividades centrais do dia a dia de sustentação.

Como usar:
    python3 gerar_dados.py

Gera o arquivo: sustentacao.db (na mesma pasta)
"""

import sqlite3
import random
from datetime import datetime, timedelta

random.seed(42)

DB_PATH = "sustentacao.db"


def criar_schema(conn):
    cur = conn.cursor()

    cur.executescript("""
    DROP TABLE IF EXISTS chamados;
    DROP TABLE IF EXISTS clientes;
    DROP TABLE IF EXISTS produtos;

    CREATE TABLE clientes (
        id_cliente INTEGER PRIMARY KEY,
        nome_cliente TEXT NOT NULL,
        segmento TEXT,
        data_cadastro TEXT
    );

    CREATE TABLE produtos (
        id_produto INTEGER PRIMARY KEY,
        nome_produto TEXT NOT NULL,
        modulo TEXT
    );

    CREATE TABLE chamados (
        id_chamado INTEGER PRIMARY KEY,
        id_cliente INTEGER,
        id_produto INTEGER,
        tipo TEXT,          -- Incidente, Duvida, Solicitacao, Melhoria
        status TEXT,        -- Aberto, Em Andamento, Resolvido, Cancelado
        prioridade TEXT,    -- Baixa, Media, Alta, Critica
        data_abertura TEXT,
        data_fechamento TEXT,
        sla_horas INTEGER,
        responsavel TEXT,
        descricao TEXT,
        FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente),
        FOREIGN KEY (id_produto) REFERENCES produtos(id_produto)
    );
    """)
    conn.commit()


def popular_clientes(conn):
    segmentos = ["Varejo", "Industria", "Servicos", "Educacao", "Saude"]
    nomes = [
        "Comercial Aurora Ltda", "Industria Bertoni S.A.", "Grupo Castelo",
        "Rede Delta Varejo", "Educare Sistemas", "Clinica Vitamax",
        "Atacado Nova Era", "Metalurgica Sul", "Distribuidora Horizonte",
        "Colegio Saber Mais", "Hospital Sao Lucas", "Comercial Aurora LTDA",
        # ^ duplicado de propósito (grafia ligeiramente diferente)
        "Soluções Norte Ltda", "Mercado Bom Preco", "Construtora Pilar",
    ]

    rows = []
    for i, nome in enumerate(nomes, start=1):
        data_cad = (datetime(2022, 1, 1) + timedelta(days=random.randint(0, 900))).strftime("%Y-%m-%d")
        rows.append((i, nome, random.choice(segmentos), data_cad))

    conn.executemany(
        "INSERT INTO clientes (id_cliente, nome_cliente, segmento, data_cadastro) VALUES (?,?,?,?)",
        rows,
    )
    conn.commit()


def popular_produtos(conn):
    produtos = [
        (1, "Sistema ERP", "Financeiro"),
        (2, "Sistema ERP", "Estoque"),
        (3, "Sistema ERP", "Vendas"),
        (4, "Sistema ERP", "Fiscal"),
        (5, "Sistema ERP", "RH"),
    ]
    conn.executemany(
        "INSERT INTO produtos (id_produto, nome_produto, modulo) VALUES (?,?,?)",
        produtos,
    )
    conn.commit()


def popular_chamados(conn, n=400):
    tipos = ["Incidente", "Duvida", "Solicitacao", "Melhoria"]
    status_validos = ["Aberto", "Em Andamento", "Resolvido", "Cancelado"]
    status_invalidos = ["resolvido ", "ABERTO", "fechado"]  # inconsistências de propósito
    prioridades = ["Baixa", "Media", "Alta", "Critica"]
    responsaveis = ["Ana Souza", "Bruno Lima", "Carla Dias", "Diego Rocha", None]

    n_clientes = 14
    n_produtos = 5

    rows = []
    for i in range(1, n + 1):
        id_cliente = random.randint(1, n_clientes)
        id_produto = random.randint(1, n_produtos)
        tipo = random.choice(tipos)

        # ~5% dos registros recebem status "sujo" de propósito
        if random.random() < 0.05:
            status = random.choice(status_invalidos)
        else:
            status = random.choice(status_validos)

        prioridade = random.choice(prioridades)

        abertura = datetime(2024, 1, 1) + timedelta(
            days=random.randint(0, 500), hours=random.randint(0, 23)
        )

        # Define fechamento (alguns ficam abertos, ou seja, sem data)
        if status in ("Resolvido", "Cancelado", "resolvido ", "fechado"):
            horas_resolucao = random.randint(1, 200)
            fechamento = abertura + timedelta(hours=horas_resolucao)

            # ~3% dos casos: inconsistência proposital -> fechamento ANTES da abertura
            if random.random() < 0.03:
                fechamento = abertura - timedelta(hours=random.randint(1, 48))

            fechamento_str = fechamento.strftime("%Y-%m-%d %H:%M:%S")
        else:
            fechamento_str = None

        sla_map = {"Baixa": 72, "Media": 48, "Alta": 24, "Critica": 8}
        sla_horas = sla_map.get(prioridade, 48)

        # ~2% dos casos: SLA negativo (erro de cadastro), de propósito
        if random.random() < 0.02:
            sla_horas = -sla_horas

        responsavel = random.choice(responsaveis)
        descricao = f"Chamado referente a {tipo.lower()} no modulo do produto {id_produto}."

        rows.append((
            i, id_cliente, id_produto, tipo, status, prioridade,
            abertura.strftime("%Y-%m-%d %H:%M:%S"), fechamento_str,
            sla_horas, responsavel, descricao,
        ))

    # Duplicar de propósito alguns chamados (chamado "clonado" por erro de importação).
    # Mantém um novo id_chamado (pois é PK), mas repete todos os demais dados --
    # simula o cenário real de duplicidade que aparece em bases de produção.
    proximo_id = n + 1
    originais_para_duplicar = random.sample(rows, 6)
    for original in originais_para_duplicar:
        duplicado = (proximo_id,) + original[1:]
        rows.append(duplicado)
        proximo_id += 1

    conn.executemany(
        """INSERT INTO chamados
           (id_chamado, id_cliente, id_produto, tipo, status, prioridade,
            data_abertura, data_fechamento, sla_horas, responsavel, descricao)
           VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
        rows,
    )
    conn.commit()


def main():
    conn = sqlite3.connect(DB_PATH)
    criar_schema(conn)
    popular_clientes(conn)
    popular_produtos(conn)
    popular_chamados(conn)
    conn.close()
    print(f"Base gerada com sucesso em: {DB_PATH}")


if __name__ == "__main__":
    main()
