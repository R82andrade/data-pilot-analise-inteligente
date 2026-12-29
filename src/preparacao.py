"""Limpeza da base de vendas com pandas.

Lê dados/sales.csv, padroniza tipos e status, remove duplicados,
cria a coluna receita e salva dados/sales_limpo.csv no formato
brasileiro (separador ';', decimal ','). A leitura do arquivo limpo
usa o mesmo formato.
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
BRUTO = RAIZ / "dados" / "sales.csv"
LIMPO = RAIZ / "dados" / "sales_limpo.csv"


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="pedido_id").copy()
    df["data"] = pd.to_datetime(df["data"])
    df["status"] = df["status"].str.strip().str.lower()
    df["quantidade"] = df["quantidade"].astype(int)
    df["preco_unitario"] = df["preco_unitario"].astype(float)
    df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)
    return df.sort_values("data").reset_index(drop=True)


def preparar() -> pd.DataFrame:
    df = limpar(pd.read_csv(BRUTO))
    df.to_csv(LIMPO, sep=";", decimal=",", index=False)
    return df


def carregar() -> pd.DataFrame:
    """Lê a base limpa; gera a partir da bruta se ainda não existir."""
    if not LIMPO.exists():
        return preparar()
    df = pd.read_csv(LIMPO, sep=";", decimal=",", parse_dates=["data"])
    return df


if __name__ == "__main__":
    df = preparar()
    print(f"{len(df)} pedidos limpos -> {LIMPO}")
    print(df["status"].value_counts().to_dict())
