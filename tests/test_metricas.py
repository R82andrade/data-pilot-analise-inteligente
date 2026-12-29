"""Testes das funções de métrica sobre base pequena conhecida."""
import pandas as pd
import pytest

from src import metricas
from src.preparacao import limpar


@pytest.fixture
def df():
    bruto = pd.DataFrame([
        # pedido, data, cliente, cidade, categoria, produto, qtd, preço, status
        [1, "2025-01-10", "Ana", "São Paulo", "Livros", "Livro de Python", 2, 50.0, "concluído"],
        [2, "2025-01-20", "Bruno", "Recife", "Esporte", "Tapete de Yoga", 1, 100.0, "Concluído"],
        [3, "2025-02-05", "Ana", "São Paulo", "Livros", "Livro de Dados", 1, 200.0, "CONCLUÍDO"],
        [4, "2025-02-15", "Carla", "Recife", "Beleza", "Perfume 100ml", 1, 300.0, "cancelado"],
        [5, "2025-03-01", "Diego", "Curitiba", "Esporte", "Halteres 10kg", 1, 150.0, "pendente"],
        [1, "2025-01-10", "Ana", "São Paulo", "Livros", "Livro de Python", 2, 50.0, "concluído"],  # duplicado
    ], columns=["pedido_id", "data", "cliente", "cidade", "categoria",
                "produto", "quantidade", "preco_unitario", "status"])
    return limpar(bruto)


def test_limpeza_remove_duplicado_e_padroniza(df):
    assert len(df) == 5
    assert set(df["status"]) == {"concluído", "cancelado", "pendente"}


def test_receita_total(df):
    assert metricas.receita_total(df) == 400.0  # 100 + 100 + 200


def test_total_pedidos_e_ticket(df):
    assert metricas.total_pedidos(df) == 3
    assert metricas.ticket_medio(df) == pytest.approx(133.33)


def test_clientes_e_media_por_cliente(df):
    assert metricas.clientes_unicos(df) == 2
    assert metricas.receita_media_por_cliente(df) == 200.0


def test_taxa_cancelamento(df):
    assert metricas.taxa_cancelamento(df) == 20.0


def test_receita_por_mes_e_categoria(df):
    assert metricas.receita_por_mes(df) == {"2025-01": 200.0, "2025-02": 200.0}
    assert metricas.receita_por_categoria(df) == {"Livros": 300.0, "Esporte": 100.0}


def test_top_cidades(df):
    assert metricas.top_cidades(df, n=1) == {"São Paulo": 300.0}


def test_receita_por_periodo(df):
    r = metricas.receita_por_periodo(df, "2025-02-01", "2025-02-28")
    assert r == {"data_inicio": "2025-02-01", "data_fim": "2025-02-28",
                 "receita": 200.0, "pedidos": 1}
