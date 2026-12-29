"""Gera a base sintética de vendas (seed fixa, determinística).

Base de estudo criada para este projeto: ~2.000 pedidos de uma loja
brasileira ao longo de 2025. Inclui variações de caixa no status e
alguns duplicados propositais para a etapa de limpeza fazer sentido.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
N_PEDIDOS = 2000
DUPLICADOS = 15

CIDADES = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba",
           "Salvador", "Fortaleza", "Porto Alegre", "Recife", "Brasília",
           "Campinas"]
CATALOGO = {
    "Eletrônicos": [("Fone Bluetooth", 199.90), ("Smartwatch", 499.90),
                    ("Caixa de Som", 349.90), ("Teclado Mecânico", 289.90)],
    "Casa e Cozinha": [("Air Fryer", 429.90), ("Liquidificador", 189.90),
                       ("Jogo de Panelas", 599.90), ("Cafeteira", 279.90)],
    "Esporte": [("Tênis de Corrida", 399.90), ("Bicicleta Urbana", 1499.90),
                ("Halteres 10kg", 249.90), ("Tapete de Yoga", 119.90)],
    "Beleza": [("Kit Skincare", 159.90), ("Secador de Cabelo", 229.90),
               ("Perfume 100ml", 319.90)],
    "Livros": [("Livro de Python", 89.90), ("Livro de Dados", 109.90),
               ("Romance Nacional", 49.90)],
}
STATUS = ["concluído", "Concluído", "CONCLUÍDO", "cancelado", "Cancelado",
          "pendente", "Pendente"]
PESOS_STATUS = [70, 8, 4, 6, 3, 6, 3]
NOMES = ["Ana", "Bruno", "Carla", "Diego", "Elisa", "Felipe", "Gabi",
         "Heitor", "Iara", "João", "Karina", "Lucas", "Maria", "Nina",
         "Otávio", "Paula", "Rafael", "Sofia", "Thiago", "Vera"]
SOBRENOMES = ["Silva", "Santos", "Oliveira", "Souza", "Costa", "Pereira",
              "Almeida", "Ferreira", "Rodrigues", "Gomes"]


def gerar(caminho: Path) -> None:
    rng = random.Random(SEED)
    clientes = [f"{rng.choice(NOMES)} {rng.choice(SOBRENOMES)} "
                f"{rng.choice(SOBRENOMES)}" for _ in range(450)]
    categorias = list(CATALOGO)
    inicio = date(2025, 1, 1)
    linhas = []
    for i in range(1, N_PEDIDOS + 1):
        categoria = rng.choice(categorias)
        produto, preco = rng.choice(CATALOGO[categoria])
        # sazonalidade leve: mais pedidos no fim do ano
        dia = min(364, int(abs(rng.gauss(200, 120))))
        linhas.append({
            "pedido_id": i,
            "data": (inicio + timedelta(days=dia)).isoformat(),
            "cliente": rng.choice(clientes),
            "cidade": rng.choice(CIDADES),
            "categoria": categoria,
            "produto": produto,
            "quantidade": rng.choices([1, 2, 3], weights=[70, 22, 8])[0],
            "preco_unitario": f"{preco:.2f}",
            "status": rng.choices(STATUS, weights=PESOS_STATUS)[0],
        })
    # duplicados propositais (documentados no README)
    linhas += [dict(l) for l in rng.sample(linhas, DUPLICADOS)]
    rng.shuffle(linhas)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)
    print(f"{len(linhas)} linhas -> {caminho}")


if __name__ == "__main__":
    gerar(Path(__file__).parent / "dados" / "sales.csv")
