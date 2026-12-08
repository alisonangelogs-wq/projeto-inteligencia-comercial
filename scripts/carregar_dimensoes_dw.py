from datetime import timedelta

from sqlalchemy import text

from scripts.config import START_DATE, END_DATE
from scripts.database import engine


# =====================================================
# CARGA DAS DIMENSÕES DO DATA WAREHOUSE
# =====================================================

MESES = [
    "Janeiro", "Fevereiro", "Março", "Abril",
    "Maio", "Junho", "Julho", "Agosto",
    "Setembro", "Outubro", "Novembro", "Dezembro",
]

DIAS_SEMANA = [
    "Segunda-feira", "Terça-feira", "Quarta-feira",
    "Quinta-feira", "Sexta-feira", "Sábado", "Domingo",
]


def gerar_calendario():
    """Gera os registros da dimensão de tempo."""

    calendario = []
    data_atual = START_DATE

    while data_atual <= END_DATE:
        dia_semana = data_atual.weekday()

        calendario.append({
            "tempo_sk": int(data_atual.strftime("%Y%m%d")),
            "data": data_atual,
            "ano": data_atual.year,
            "semestre": 1 if data_atual.month <= 6 else 2,
            "trimestre": (data_atual.month - 1) // 3 + 1,
            "mes": data_atual.month,
            "nome_mes": MESES[data_atual.month - 1],
            "ano_mes": data_atual.strftime("%Y-%m"),
            "semana_ano": data_atual.isocalendar().week,
            "dia": data_atual.day,
            "dia_semana": dia_semana + 1,
            "nome_dia_semana": DIAS_SEMANA[dia_semana],
            "fim_de_semana": dia_semana >= 5,
        })

        data_atual += timedelta(days=1)

    return calendario


def carregar_clientes(conn):
    """Carrega e atualiza a dimensão de clientes."""

    sql = text("""
        INSERT INTO dw.dim_clientes (
            cliente_id,
            nome,
            tipo_cliente,
            cidade,
            estado,
            regiao,
            data_cadastro
        )
        SELECT
            cliente_id,
            nome,
            tipo_cliente,
            cidade,
            estado,
            regiao,
            data_cadastro
        FROM staging.clientes
        ON CONFLICT (cliente_id)
        DO UPDATE SET
            nome = EXCLUDED.nome,
            tipo_cliente = EXCLUDED.tipo_cliente,
            cidade = EXCLUDED.cidade,
            estado = EXCLUDED.estado,
            regiao = EXCLUDED.regiao,
            data_cadastro = EXCLUDED.data_cadastro;
    """)

    resultado = conn.execute(sql)
    print(f"Clientes processados: {resultado.rowcount}")


def carregar_produtos(conn):
    """Carrega e atualiza a dimensão de produtos."""

    sql = text("""
        INSERT INTO dw.dim_produtos (
            produto_id,
            sku,
            nome_produto,
            categoria,
            preco_referencia,
            custo_unitario_atual,
            ativo
        )
        SELECT
            produto_id,
            sku,
            nome_produto,
            categoria,
            preco_referencia,
            custo_unitario,
            ativo
        FROM staging.produtos
        ON CONFLICT (produto_id)
        DO UPDATE SET
            sku = EXCLUDED.sku,
            nome_produto = EXCLUDED.nome_produto,
            categoria = EXCLUDED.categoria,
            preco_referencia = EXCLUDED.preco_referencia,
            custo_unitario_atual = EXCLUDED.custo_unitario_atual,
            ativo = EXCLUDED.ativo;
    """)

    resultado = conn.execute(sql)
    print(f"Produtos processados: {resultado.rowcount}")


def carregar_tempo(conn):
    """Carrega e atualiza a dimensão de tempo."""

    calendario = gerar_calendario()

    sql = text("""
        INSERT INTO dw.dim_tempo (
            tempo_sk,
            data,
            ano,
            semestre,
            trimestre,
            mes,
            nome_mes,
            ano_mes,
            semana_ano,
            dia,
            dia_semana,
            nome_dia_semana,
            fim_de_semana
        )
        VALUES (
            :tempo_sk,
            :data,
            :ano,
            :semestre,
            :trimestre,
            :mes,
            :nome_mes,
            :ano_mes,
            :semana_ano,
            :dia,
            :dia_semana,
            :nome_dia_semana,
            :fim_de_semana
        )
        ON CONFLICT (data)
        DO UPDATE SET
            tempo_sk = EXCLUDED.tempo_sk,
            ano = EXCLUDED.ano,
            semestre = EXCLUDED.semestre,
            trimestre = EXCLUDED.trimestre,
            mes = EXCLUDED.mes,
            nome_mes = EXCLUDED.nome_mes,
            ano_mes = EXCLUDED.ano_mes,
            semana_ano = EXCLUDED.semana_ano,
            dia = EXCLUDED.dia,
            dia_semana = EXCLUDED.dia_semana,
            nome_dia_semana = EXCLUDED.nome_dia_semana,
            fim_de_semana = EXCLUDED.fim_de_semana;
    """)

    resultado = conn.execute(sql, calendario)
    print(f"Datas processadas: {resultado.rowcount}")


def main():
    """Executa a carga das dimensões em uma única transação."""

    print("=" * 55)
    print("CARGA DAS DIMENSÕES DO DATA WAREHOUSE")
    print("=" * 55)

    with engine.begin() as conn:
        carregar_clientes(conn)
        carregar_produtos(conn)
        carregar_tempo(conn)

    print("-" * 55)
    print("CARGA DAS DIMENSÕES CONCLUÍDA COM SUCESSO.")


if __name__ == "__main__":
    main()
