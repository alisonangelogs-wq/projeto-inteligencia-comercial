from datetime import date
from pathlib import Path

# =====================================================
# PROJETO: INTELIGÊNCIA COMERCIAL
# EMPRESA: COMERCIAL HORIZONTE
# =====================================================

# Diretórios
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "dados"
RAW_DATA_DIR = DATA_DIR / "brutos"
PROCESSED_DATA_DIR = DATA_DIR / "processados"

# Identificação da simulação
PROJECT_NAME = "Inteligência Comercial e Rentabilidade"
COMPANY_NAME = "Comercial Horizonte"
DATA_TYPE = "SIMULADOS"

# Período de análise
START_DATE = date(2025, 1, 1)
END_DATE = date(2026, 12, 7)

# Volume de dados
TOTAL_CLIENTES = 500
TOTAL_PRODUTOS = 80
TOTAL_PEDIDOS = 2000
MEDIA_ITENS_POR_PEDIDO = 2

# Reprodutibilidade
RANDOM_SEED = 42
FAKER_LOCALE = "pt_BR"

# Configuração regional
ESTADOS_POR_REGIAO = {
    "Norte": ["AM", "PA", "RO", "RR", "AP", "AC", "TO"],
    "Nordeste": [
        "AL", "BA", "CE", "MA", "PB",
        "PE", "PI", "RN", "SE"
    ],
    "Centro-Oeste": ["DF", "GO", "MT", "MS"],
    "Sudeste": ["ES", "MG", "RJ", "SP"],
    "Sul": ["PR", "RS", "SC"],
}

# Categorias comerciais
CATEGORIAS = [
    "Computadores",
    "Notebooks",
    "Monitores",
    "Armazenamento",
    "Periféricos",
    "Componentes",
    "Impressoras",
    "Acessórios",
]

# Status de pedidos
STATUS_PEDIDOS = [
    "entregue",
    "enviado",
    "em_processamento",
    "cancelado",
]

# Canais de venda
CANAIS_VENDA = [
    "loja_fisica",
    "e_commerce",
]

# Formas de pagamento
FORMAS_PAGAMENTO = [
    "pix",
    "cartao_credito",
    "cartao_debito",
    "boleto",
]
