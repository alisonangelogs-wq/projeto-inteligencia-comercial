import random

import pandas as pd
from faker import Faker

from scripts.config import (
    CATEGORIAS,
    ESTADOS_POR_REGIAO,
    FAKER_LOCALE,
    RANDOM_SEED,
    START_DATE,
    TOTAL_CLIENTES,
    TOTAL_PRODUTOS,
)
from scripts.config import RAW_DATA_DIR


# =====================================================
# CONFIGURAÇÃO DE REPRODUTIBILIDADE
# =====================================================

rng = random.Random(RANDOM_SEED)

fake = Faker(FAKER_LOCALE)
fake.seed_instance(RANDOM_SEED)


# =====================================================
# DADOS DE REFERÊNCIA
# =====================================================

CIDADES_POR_ESTADO = {
    "PE": ["Recife", "Paulista", "Olinda", "Caruaru", "Petrolina"],
    "PB": ["João Pessoa", "Campina Grande", "Patos"],
    "AL": ["Maceió", "Arapiraca", "Rio Largo"],
    "BA": ["Salvador", "Feira de Santana", "Vitória da Conquista"],
    "CE": ["Fortaleza", "Juazeiro do Norte", "Sobral"],
    "RN": ["Natal", "Mossoró", "Parnamirim"],
    "SE": ["Aracaju", "Itabaiana", "Lagarto"],
    "PI": ["Teresina", "Parnaíba", "Picos"],
    "MA": ["São Luís", "Imperatriz", "Caxias"],
    "SP": ["São Paulo", "Campinas", "Santos", "Ribeirão Preto"],
    "RJ": ["Rio de Janeiro", "Niterói", "Petrópolis"],
    "MG": ["Belo Horizonte", "Uberlândia", "Juiz de Fora"],
    "ES": ["Vitória", "Vila Velha", "Serra"],
    "PR": ["Curitiba", "Londrina", "Maringá"],
    "SC": ["Florianópolis", "Joinville", "Blumenau"],
    "RS": ["Porto Alegre", "Caxias do Sul", "Pelotas"],
    "GO": ["Goiânia", "Anápolis", "Rio Verde"],
    "MT": ["Cuiabá", "Rondonópolis", "Sinop"],
    "MS": ["Campo Grande", "Dourados", "Três Lagoas"],
    "DF": ["Brasília"],
    "AM": ["Manaus", "Parintins"],
    "PA": ["Belém", "Santarém", "Marabá"],
    "RO": ["Porto Velho", "Ji-Paraná"],
    "RR": ["Boa Vista"],
    "AP": ["Macapá"],
    "AC": ["Rio Branco"],
    "TO": ["Palmas", "Araguaína"],
}

PRODUTOS_POR_CATEGORIA = {
    "Computadores": [
        "Desktop Corporativo",
        "Desktop Gamer",
        "Mini PC",
    ],
    "Notebooks": [
        "Notebook Básico",
        "Notebook Intermediário",
        "Notebook Profissional",
        "Notebook Gamer",
    ],
    "Monitores": [
        "Monitor LED 21",
        "Monitor LED 24",
        "Monitor Full HD 27",
        "Monitor UltraWide",
    ],
    "Armazenamento": [
        "SSD 240GB",
        "SSD 480GB",
        "SSD 1TB",
        "HD Externo 1TB",
    ],
    "Periféricos": [
        "Teclado USB",
        "Mouse Óptico",
        "Headset USB",
        "Webcam HD",
    ],
    "Componentes": [
        "Memória RAM 8GB",
        "Memória RAM 16GB",
        "Placa de Vídeo",
        "Placa-Mãe",
        "Processador",
    ],
    "Impressoras": [
        "Impressora Jato de Tinta",
        "Impressora Laser",
        "Multifuncional",
    ],
    "Acessórios": [
        "Adaptador USB",
        "Hub USB",
        "Cabo HDMI",
        "Suporte para Monitor",
        "Nobreak",
    ],
}

FAIXAS_PRECO = {
    "Computadores": (1800, 6500),
    "Notebooks": (2200, 8500),
    "Monitores": (450, 2200),
    "Armazenamento": (120, 950),
    "Periféricos": (40, 450),
    "Componentes": (180, 2800),
    "Impressoras": (450, 2500),
    "Acessórios": (25, 900),
}


# =====================================================
# GERAÇÃO DE CLIENTES
# =====================================================

def gerar_clientes():
    rng.seed(RANDOM_SEED)
    fake.seed_instance(RANDOM_SEED)
    fake.unique.clear()

    clientes = []

    estados = [
        (regiao, estado)
        for regiao, lista_estados in ESTADOS_POR_REGIAO.items()
        for estado in lista_estados
    ]

    for cliente_id in range(1, TOTAL_CLIENTES + 1):
        regiao, estado = rng.choice(estados)
        cidade = rng.choice(CIDADES_POR_ESTADO[estado])

        tipo_cliente = rng.choices(
            ["PF", "PJ"],
            weights=[80, 20],
            k=1,
        )[0]

        data_cadastro = fake.date_between(
             start_date=START_DATE.replace(year=2023),
             end_date=START_DATE,
        )

        clientes.append({
            "cliente_id": cliente_id,
            "nome": (
                fake.name()
                if tipo_cliente == "PF"
                else fake.company()
            ),
            "tipo_cliente": tipo_cliente,
            "email": fake.unique.email(),
            "cidade": cidade,
            "estado": estado,
            "regiao": regiao,
            "data_cadastro": data_cadastro,
        })

    return pd.DataFrame(clientes)


# =====================================================
# GERAÇÃO DE PRODUTOS
# =====================================================

def gerar_produtos():
    rng.seed(RANDOM_SEED)

    produtos = []

    categorias_distribuidas = (
        CATEGORIAS * (TOTAL_PRODUTOS // len(CATEGORIAS))
        + CATEGORIAS[:TOTAL_PRODUTOS % len(CATEGORIAS)]
    )

    rng.shuffle(categorias_distribuidas)

    for produto_id, categoria in enumerate(
        categorias_distribuidas,
        start=1,
    ):
        descricao = rng.choice(PRODUTOS_POR_CATEGORIA[categoria])

        preco_referencia = round(
            rng.uniform(*FAIXAS_PRECO[categoria]),
            2,
        )

        margem_custo = rng.uniform(0.55, 0.82)

        custo_unitario = round(
            preco_referencia * margem_custo,
            2,
        )

        produtos.append({
            "produto_id": produto_id,
            "sku": f"CH-{produto_id:05d}",
            "nome_produto": f"{descricao} {produto_id:03d}",
            "categoria": categoria,
            "custo_unitario": custo_unitario,
            "preco_referencia": preco_referencia,
            "ativo": True,
        })

    return pd.DataFrame(produtos)

# =====================================================
# EXECUÇÃO E EXPORTAÇÃO
# =====================================================

def main():
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    clientes = gerar_clientes()
    produtos = gerar_produtos()

    clientes.to_csv(
        RAW_DATA_DIR / "clientes.csv",
        index=False,
        encoding="utf-8-sig",
    )

    produtos.to_csv(
        RAW_DATA_DIR / "produtos.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("Geração de dados de referência concluída.")
    print(f"Clientes: {len(clientes)}")
    print(f"Produtos: {len(produtos)}")
    print(f"Arquivos salvos em: {RAW_DATA_DIR}")


if __name__ == "__main__":
    main()
