import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from scripts.config import PROJECT_ROOT


# Carrega as variáveis do arquivo .env
load_dotenv(PROJECT_ROOT / ".env")

# Recupera a senha sem expô-la no código
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")

if not DB_PASSWORD:
    raise RuntimeError(
        "A variável POSTGRES_PASSWORD não foi encontrada no arquivo .env."
    )

# Parâmetros de conexão
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username="comercial_admin",
    password=DB_PASSWORD,
    host="localhost",
    port=5434,
    database="comercial_horizonte",
)

# Criação do mecanismo de conexão
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False,
)
