import pandas as pd
from sqlalchemy import text

from scripts.config import RAW_DATA_DIR
from scripts.database import engine


ARQUIVOS = [
    ("clientes", "cliente_id", ["data_cadastro"]),
    ("produtos", "produto_id", []),
    ("pedidos", "pedido_id", ["data_pedido"]),
    ("itens_pedido", "item_id", []),
    ("pagamentos", "pagamento_id", ["data_pagamento"]),
    ("devolucoes", "devolucao_id", ["data_devolucao"]),
]


def carregar_dados():
    with engine.begin() as conexao:

        # Verifica se as tabelas estão vazias
        for tabela, _, _ in ARQUIVOS:
            quantidade = conexao.execute(
                text(f"SELECT COUNT(*) FROM operacional.{tabela}")
            ).scalar_one()

            if quantidade > 0:
                raise RuntimeError(
                    f"A tabela {tabela} não está vazia. "
                    "Carga cancelada."
                )

        # Carrega os arquivos na ordem das dependências
        for tabela, coluna_id, colunas_data in ARQUIVOS:
            arquivo = RAW_DATA_DIR / f"{tabela}.csv"

            df = pd.read_csv(arquivo)

            for coluna in colunas_data:
                df[coluna] = pd.to_datetime(
                    df[coluna],
                    errors="raise",
                ).dt.date

            df.to_sql(
                name=tabela,
                con=conexao,
                schema="operacional",
                if_exists="append",
                index=False,
                method="multi",
                chunksize=500,
            )

            quantidade_banco = conexao.execute(
                text(f"SELECT COUNT(*) FROM operacional.{tabela}")
            ).scalar_one()

            if quantidade_banco != len(df):
                raise RuntimeError(
                    f"Quantidade divergente na tabela {tabela}."
                )

            print(
                f"{tabela}: {quantidade_banco} registros carregados."
            )

        # Atualiza as sequências dos identificadores
        for tabela, coluna_id, _ in ARQUIVOS:
            sequencia = conexao.execute(
                text(
                    """
                    SELECT pg_get_serial_sequence(
                        :tabela,
                        :coluna
                    )
                    """
                ),
                {
                    "tabela": f"operacional.{tabela}",
                    "coluna": coluna_id,
                },
            ).scalar_one()

            if sequencia:
                maior_id = conexao.execute(
                    text(
                        f"SELECT MAX({coluna_id}) "
                        f"FROM operacional.{tabela}"
                    )
                ).scalar_one()

                if maior_id is not None:
                    conexao.execute(
                        text(
                            """
                            SELECT setval(
                                CAST(:sequencia AS regclass),
                                :maior_id,
                                true
                            )
                            """
                        ),
                        {
                            "sequencia": sequencia,
                            "maior_id": maior_id,
                        },
                    )

        print("\nCARGA CONCLUÍDA COM SUCESSO.")


if __name__ == "__main__":
    carregar_dados()
