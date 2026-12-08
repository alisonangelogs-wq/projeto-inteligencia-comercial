from sqlalchemy import text

from scripts.database import engine


TABELAS = {
    "clientes": [
        "cliente_id",
        "nome",
        "tipo_cliente",
        "email",
        "cidade",
        "estado",
        "regiao",
        "data_cadastro",
    ],
    "produtos": [
        "produto_id",
        "sku",
        "nome_produto",
        "categoria",
        "custo_unitario",
        "preco_referencia",
        "ativo",
    ],
    "pedidos": [
        "pedido_id",
        "cliente_id",
        "data_pedido",
        "status_pedido",
        "canal_venda",
    ],
    "itens_pedido": [
        "item_id",
        "pedido_id",
        "produto_id",
        "quantidade",
        "preco_unitario",
        "custo_unitario_venda",
        "desconto_total",
    ],
    "pagamentos": [
        "pagamento_id",
        "pedido_id",
        "data_pagamento",
        "forma_pagamento",
        "valor_pagamento",
        "status_pagamento",
    ],
    "devolucoes": [
        "devolucao_id",
        "item_id",
        "data_devolucao",
        "quantidade_devolvida",
        "motivo",
    ],
}


def carregar_staging():
    with engine.begin() as conexao:

        # Limpa os dados anteriores em uma única transação.
        tabelas_sql = ", ".join(
            f"staging.{tabela}" for tabela in TABELAS
        )

        conexao.execute(
            text(f"TRUNCATE TABLE {tabelas_sql}")
        )

        print("CARGA DA CAMADA STAGING\n")

        for tabela, colunas in TABELAS.items():
            colunas_sql = ", ".join(colunas)

            comando = text(f"""
                INSERT INTO staging.{tabela} ({colunas_sql})
                SELECT {colunas_sql}
                FROM operacional.{tabela}
            """)

            conexao.execute(comando)

            origem = conexao.execute(
                text(f"""
                    SELECT COUNT(*)
                    FROM operacional.{tabela}
                """)
            ).scalar_one()

            destino = conexao.execute(
                text(f"""
                    SELECT COUNT(*)
                    FROM staging.{tabela}
                """)
            ).scalar_one()

            if origem != destino:
                raise RuntimeError(
                    f"Falha na conferência de {tabela}: "
                    f"origem={origem}, staging={destino}"
                )

            print(
                f"{tabela}: {destino} registros carregados "
                f"e conferidos."
            )

    print("\nCARGA STAGING CONCLUÍDA COM SUCESSO.")


if __name__ == "__main__":
    carregar_staging()
