"""
Exporta os resultados das queries analíticas (03_analises.sql) para um arquivo
JSON, que é consumido pelo dashboard HTML (dashboard/index.html).

Como usar:
    python3 exportar_para_dashboard.py
"""

import sqlite3
import json

DB_PATH = "sustentacao.db"
OUTPUT_PATH = "../dashboard/dados.json"


def rows_to_dicts(cur):
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    resultado = {}

    cur.execute("SELECT status, COUNT(*) AS qtd FROM chamados GROUP BY status ORDER BY qtd DESC")
    resultado["por_status"] = rows_to_dicts(cur)

    cur.execute("SELECT tipo, COUNT(*) AS qtd FROM chamados GROUP BY tipo ORDER BY qtd DESC")
    resultado["por_tipo"] = rows_to_dicts(cur)

    cur.execute("""
        SELECT prioridade,
               ROUND(AVG((julianday(data_fechamento) - julianday(data_abertura)) * 24), 1) AS tempo_medio_horas,
               COUNT(*) AS qtd_chamados
        FROM chamados
        WHERE data_fechamento IS NOT NULL
        GROUP BY prioridade
        ORDER BY tempo_medio_horas DESC
    """)
    resultado["tempo_resolucao_por_prioridade"] = rows_to_dicts(cur)

    cur.execute("""
        SELECT prioridade,
               COUNT(*) AS total_fechados,
               SUM(CASE WHEN (julianday(data_fechamento) - julianday(data_abertura)) * 24 > sla_horas THEN 1 ELSE 0 END) AS qtd_fora_sla,
               ROUND(100.0 * SUM(CASE WHEN (julianday(data_fechamento) - julianday(data_abertura)) * 24 > sla_horas THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_fora_sla
        FROM chamados
        WHERE data_fechamento IS NOT NULL
        GROUP BY prioridade
        ORDER BY pct_fora_sla DESC
    """)
    resultado["sla_por_prioridade"] = rows_to_dicts(cur)

    cur.execute("""
        SELECT cl.nome_cliente, COUNT(*) AS qtd_chamados
        FROM chamados ch
        JOIN clientes cl ON cl.id_cliente = ch.id_cliente
        GROUP BY cl.nome_cliente
        ORDER BY qtd_chamados DESC
        LIMIT 5
    """)
    resultado["top_clientes"] = rows_to_dicts(cur)

    cur.execute("""
        SELECT p.modulo, COUNT(*) AS qtd_chamados
        FROM chamados ch
        JOIN produtos p ON p.id_produto = ch.id_produto
        GROUP BY p.modulo
        ORDER BY qtd_chamados DESC
    """)
    resultado["por_modulo"] = rows_to_dicts(cur)

    cur.execute("""
        SELECT strftime('%Y-%m', data_abertura) AS mes, COUNT(*) AS qtd_chamados
        FROM chamados
        GROUP BY mes
        ORDER BY mes
    """)
    resultado["evolucao_mensal"] = rows_to_dicts(cur)

    cur.execute("""
        SELECT COALESCE(responsavel, 'Sem responsavel') AS responsavel, COUNT(*) AS qtd_chamados_ativos
        FROM chamados
        WHERE status IN ('Aberto', 'Em Andamento')
        GROUP BY responsavel
        ORDER BY qtd_chamados_ativos DESC
    """)
    resultado["responsaveis_ativos"] = rows_to_dicts(cur)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

    print(f"Dados exportados para: {OUTPUT_PATH}")
    conn.close()


if __name__ == "__main__":
    main()
