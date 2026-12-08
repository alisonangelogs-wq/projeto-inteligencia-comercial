from datetime import timedelta
from unittest.mock import MagicMock, call, patch

from scripts.config import START_DATE, END_DATE
from scripts.carregar_dimensoes_dw import (
    MESES,
    DIAS_SEMANA,
    gerar_calendario,
    carregar_clientes,
    carregar_produtos,
    carregar_tempo,
    main,
)


# =====================================================
# TESTES DA GERAÇÃO DO CALENDÁRIO
# =====================================================

def test_calendario_contem_todas_as_datas():
    calendario = gerar_calendario()

    quantidade_esperada = (END_DATE - START_DATE).days + 1

    assert len(calendario) == quantidade_esperada


def test_calendario_comeca_na_data_inicial():
    calendario = gerar_calendario()

    assert calendario[0]["data"] == START_DATE


def test_calendario_termina_na_data_final():
    calendario = gerar_calendario()

    assert calendario[-1]["data"] == END_DATE


def test_calendario_tem_datas_sequenciais():
    calendario = gerar_calendario()

    for anterior, atual in zip(calendario, calendario[1:]):
        assert atual["data"] - anterior["data"] == timedelta(days=1)


def test_calendario_tem_chaves_esperadas():
    calendario = gerar_calendario()

    chaves = {
        "tempo_sk",
        "data",
        "ano",
        "semestre",
        "trimestre",
        "mes",
        "nome_mes",
        "ano_mes",
        "semana_ano",
        "dia",
        "dia_semana",
        "nome_dia_semana",
        "fim_de_semana",
    }

    assert set(calendario[0].keys()) == chaves


def test_calendario_tem_chave_surrogate_correta():
    calendario = gerar_calendario()

    for registro in calendario:
        assert registro["tempo_sk"] == int(
            registro["data"].strftime("%Y%m%d")
        )


def test_calendario_classifica_semestre_e_trimestre():
    calendario = gerar_calendario()

    for registro in calendario:
        data = registro["data"]

        semestre_esperado = 1 if data.month <= 6 else 2
        trimestre_esperado = (data.month - 1) // 3 + 1

        assert registro["semestre"] == semestre_esperado
        assert registro["trimestre"] == trimestre_esperado


def test_calendario_classifica_mes_e_dia_da_semana():
    calendario = gerar_calendario()

    for registro in calendario:
        data = registro["data"]

        assert registro["nome_mes"] == MESES[data.month - 1]
        assert registro["dia_semana"] == data.weekday() + 1
        assert registro["nome_dia_semana"] == DIAS_SEMANA[
            data.weekday()
        ]


def test_calendario_identifica_fins_de_semana():
    calendario = gerar_calendario()

    for registro in calendario:
        assert registro["fim_de_semana"] == (
            registro["data"].weekday() >= 5
        )


def test_calendario_tem_ano_mes_e_semana_corretos():
    calendario = gerar_calendario()

    for registro in calendario:
        data = registro["data"]

        assert registro["ano"] == data.year
        assert registro["ano_mes"] == data.strftime("%Y-%m")
        assert registro["semana_ano"] == data.isocalendar().week


# =====================================================
# TESTES DA CARGA DE CLIENTES
# =====================================================

def test_carregar_clientes_executa_comando_sql():
    conn = MagicMock()
    conn.execute.return_value.rowcount = 500

    carregar_clientes(conn)

    conn.execute.assert_called_once()


def test_carregar_clientes_utiliza_tabela_staging():
    conn = MagicMock()
    conn.execute.return_value.rowcount = 500

    carregar_clientes(conn)

    sql = str(conn.execute.call_args.args[0]).upper()

    assert "STAGING.CLIENTES" in sql
    assert "DW.DIM_CLIENTES" in sql
    assert "ON CONFLICT" in sql
    assert "DO UPDATE" in sql


# =====================================================
# TESTES DA CARGA DE PRODUTOS
# =====================================================

def test_carregar_produtos_executa_comando_sql():
    conn = MagicMock()
    conn.execute.return_value.rowcount = 80

    carregar_produtos(conn)

    conn.execute.assert_called_once()


def test_carregar_produtos_utiliza_tabela_staging():
    conn = MagicMock()
    conn.execute.return_value.rowcount = 80

    carregar_produtos(conn)

    sql = str(conn.execute.call_args.args[0]).upper()

    assert "STAGING.PRODUTOS" in sql
    assert "DW.DIM_PRODUTOS" in sql
    assert "ON CONFLICT" in sql
    assert "DO UPDATE" in sql


# =====================================================
# TESTES DA CARGA DE TEMPO
# =====================================================

def test_carregar_tempo_executa_comando_sql():
    conn = MagicMock()
    conn.execute.return_value.rowcount = 706

    carregar_tempo(conn)

    conn.execute.assert_called_once()


def test_carregar_tempo_insere_todos_os_registros():
    conn = MagicMock()
    conn.execute.return_value.rowcount = 706

    carregar_tempo(conn)

    parametros = conn.execute.call_args.args[1]

    assert parametros == gerar_calendario()
    assert len(parametros) == 706


def test_carregar_tempo_utiliza_dimensao_correta():
    conn = MagicMock()
    conn.execute.return_value.rowcount = 706

    carregar_tempo(conn)

    sql = str(conn.execute.call_args.args[0]).upper()

    assert "DW.DIM_TEMPO" in sql
    assert "ON CONFLICT" in sql
    assert "DO UPDATE" in sql


# =====================================================
# TESTES DA ORQUESTRAÇÃO
# =====================================================

@patch("scripts.carregar_dimensoes_dw.carregar_tempo")
@patch("scripts.carregar_dimensoes_dw.carregar_produtos")
@patch("scripts.carregar_dimensoes_dw.carregar_clientes")
@patch("scripts.carregar_dimensoes_dw.engine")
def test_main_executa_todas_as_cargas(
    mock_engine,
    mock_clientes,
    mock_produtos,
    mock_tempo,
):
    conn = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conn

    main()

    mock_clientes.assert_called_once_with(conn)
    mock_produtos.assert_called_once_with(conn)
    mock_tempo.assert_called_once_with(conn)


@patch("scripts.carregar_dimensoes_dw.carregar_tempo")
@patch("scripts.carregar_dimensoes_dw.carregar_produtos")
@patch("scripts.carregar_dimensoes_dw.carregar_clientes")
@patch("scripts.carregar_dimensoes_dw.engine")
def test_main_executa_cargas_na_ordem_correta(
    mock_engine,
    mock_clientes,
    mock_produtos,
    mock_tempo,
):
    conn = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conn

    main()

    assert mock_clientes.call_count == 1
    assert mock_produtos.call_count == 1
    assert mock_tempo.call_count == 1

    assert mock_clientes.call_args.args[0] is conn
    assert mock_produtos.call_args.args[0] is conn
    assert mock_tempo.call_args.args[0] is conn


@patch("scripts.carregar_dimensoes_dw.carregar_tempo")
@patch("scripts.carregar_dimensoes_dw.carregar_produtos")
@patch("scripts.carregar_dimensoes_dw.carregar_clientes")
@patch("scripts.carregar_dimensoes_dw.engine")
def test_main_utiliza_uma_transacao(
    mock_engine,
    mock_clientes,
    mock_produtos,
    mock_tempo,
):
    conn = MagicMock()
    mock_engine.begin.return_value.__enter__.return_value = conn

    main()

    mock_engine.begin.assert_called_once_with()
