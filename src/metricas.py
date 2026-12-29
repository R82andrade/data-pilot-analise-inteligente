"""Funções de métrica: uma por pergunta, só pedidos concluídos.

Regra central do projeto: o Python calcula, a IA só explica.
Todas as funções são puras e retornam números ou dicts.
"""
import pandas as pd


def _concluidos(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"] == "concluído"]


def receita_total(df: pd.DataFrame) -> float:
    return round(float(_concluidos(df)["receita"].sum()), 2)


def total_pedidos(df: pd.DataFrame) -> int:
    return int(len(_concluidos(df)))


def ticket_medio(df: pd.DataFrame) -> float:
    c = _concluidos(df)
    return round(float(c["receita"].mean()), 2) if len(c) else 0.0


def clientes_unicos(df: pd.DataFrame) -> int:
    return int(_concluidos(df)["cliente"].nunique())


def taxa_cancelamento(df: pd.DataFrame) -> float:
    """Percentual de pedidos cancelados sobre o total (0 a 100)."""
    if not len(df):
        return 0.0
    return round(float((df["status"] == "cancelado").mean() * 100), 2)


def receita_por_mes(df: pd.DataFrame) -> dict:
    c = _concluidos(df).copy()
    c["mes"] = c["data"].dt.strftime("%Y-%m")
    s = c.groupby("mes")["receita"].sum().sort_index()
    return {k: round(float(v), 2) for k, v in s.items()}


def receita_por_categoria(df: pd.DataFrame) -> dict:
    s = (_concluidos(df).groupby("categoria")["receita"].sum()
         .sort_values(ascending=False))
    return {k: round(float(v), 2) for k, v in s.items()}


def top_cidades(df: pd.DataFrame, n: int = 5) -> dict:
    """Melhoria: gráfico novo de receita por cidade."""
    s = (_concluidos(df).groupby("cidade")["receita"].sum()
         .sort_values(ascending=False).head(n))
    return {k: round(float(v), 2) for k, v in s.items()}


def receita_media_por_cliente(df: pd.DataFrame) -> float:
    """Melhoria: métrica nova — quanto cada cliente gasta em média."""
    c = _concluidos(df)
    clientes = c["cliente"].nunique()
    return round(float(c["receita"].sum() / clientes), 2) if clientes else 0.0


def receita_por_periodo(df: pd.DataFrame, data_inicio: str,
                        data_fim: str) -> dict:
    """Melhoria: ferramenta com parâmetro — receita entre duas datas."""
    c = _concluidos(df)
    mascara = (c["data"] >= pd.Timestamp(data_inicio)) & \
              (c["data"] <= pd.Timestamp(data_fim))
    sel = c[mascara]
    return {
        "data_inicio": data_inicio,
        "data_fim": data_fim,
        "receita": round(float(sel["receita"].sum()), 2),
        "pedidos": int(len(sel)),
    }
