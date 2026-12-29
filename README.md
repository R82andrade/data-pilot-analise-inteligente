# Data Pilot — Análise Inteligente de Dados com Agentes de IA

Projeto da trilha **Santander Dados com Python e IA** (DIO): uma aplicação
Streamlit com painel de vendas e um chat em português que conversa com os
dados usando um modelo de IA via **OpenRouter** com *function calling* —
sem framework de agentes.

> **Regra central: o Python calcula, a IA só explica.**
> O modelo escolhe qual função de métrica chamar; quem devolve o número é
> o código Python. Nenhum valor é inventado pelo modelo.

## O que faz

Dois menus na barra lateral:

1. **Painel** — cards de receita total, pedidos concluídos, ticket médio,
   clientes únicos e taxa de cancelamento; filtro por categoria; gráfico
   Plotly de receita por mês e top 5 cidades por receita.
2. **Conversar com os dados** — chat em português. O modelo recebe as
   descrições das ferramentas, escolhe a função (e os parâmetros), o
   Python executa sobre a base limpa e o resultado volta para o modelo
   explicar. Sem chave configurada, entra um **modo demonstração local**
   que responde perguntas simples chamando as mesmas funções.

## De onde vêm os dados

Base **sintética de estudo**, gerada para este projeto por
[`gerar_dados.py`](gerar_dados.py) com seed fixa (determinística):
2.000 pedidos de uma loja brasileira ao longo de 2025, com colunas
`pedido_id, data, cliente, cidade, categoria, produto, quantidade,
preco_unitario, status`. A base bruta (`dados/sales.csv`) traz de propósito
variações de caixa no status (`Concluído`, `CONCLUÍDO`…) e 15 duplicados,
para a limpeza ter o que fazer.

A preparação ([`src/preparacao.py`](src/preparacao.py)) usa pandas para
remover duplicados, padronizar o status, converter datas e criar a coluna
`receita`, salvando `dados/sales_limpo.csv` no formato brasileiro
(separador `;`, decimal `,`), lido do mesmo jeito.

### Números reais da base (pedidos concluídos)

| Indicador | Valor |
|---|---|
| Receita total | R$ 727.182,70 |
| Pedidos concluídos | 1.659 de 2.000 |
| Ticket médio | R$ 438,33 |
| Clientes únicos | 398 |
| Taxa de cancelamento | 9,6% |
| Receita média por cliente | R$ 1.827,09 |
| Melhor categoria | Esporte — R$ 261.335,50 |
| Melhor cidade | Fortaleza — R$ 101.040,30 |
| Melhor mês | Dezembro/2025 — R$ 123.393,80 |

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env   # preencha OPENROUTER_API_KEY (opcional p/ demonstração)
streamlit run app.py
```

O `.env` fica fora do versionamento (está no `.gitignore`); o repositório
traz apenas o `.env.example`. Sem chave, o painel funciona normalmente e o
chat responde em modo demonstração local.

## Ferramentas que o modelo pode chamar

Definidas em [`src/ferramentas.py`](src/ferramentas.py), implementadas em
[`src/metricas.py`](src/metricas.py) — uma função pura por pergunta,
considerando só pedidos concluídos:

| Ferramenta | O que responde |
|---|---|
| `receita_total` | Receita total dos pedidos concluídos |
| `total_pedidos` | Quantidade de pedidos concluídos |
| `ticket_medio` | Valor médio por pedido |
| `clientes_unicos` | Clientes únicos com pedido concluído |
| `taxa_cancelamento` | Percentual de pedidos cancelados |
| `receita_por_mes` | Receita por mês |
| `receita_por_categoria` | Receita por categoria de produto |
| `top_cidades` | Cidades com maior receita |
| `receita_media_por_cliente` | Receita média por cliente |
| `receita_por_periodo` | Receita entre duas datas (com parâmetros) |

## Melhorias escolhidas

- **Métrica nova:** `receita_media_por_cliente`.
- **Gráfico novo:** top 5 cidades por receita no painel (`top_cidades`).
- **Ferramenta nova com parâmetro:** `receita_por_periodo(data_inicio, data_fim)`,
  que o modelo chama preenchendo as datas da pergunta.
- **Modo demonstração local** sem chave de API, reutilizando as mesmas funções.
- **Testes automatizados** das métricas com pytest (`tests/test_metricas.py`, 8 testes).

## Prints de evidência

Prévias geradas a partir dos mesmos dados e funções do app
([`gerar_prints.py`](gerar_prints.py)):

![Painel de vendas](imagens/01_painel.png)

![Chat com os dados](imagens/02_chat.png)

## Estrutura

```
app.py                  # aplicação Streamlit (painel + chat)
gerar_dados.py          # gera a base sintética (seed fixa)
gerar_prints.py         # prints de evidência
dados/sales.csv         # base bruta
dados/sales_limpo.csv   # base limpa (; e decimal ,)
src/preparacao.py       # limpeza com pandas
src/metricas.py         # uma função por pergunta
src/ferramentas.py      # descrições p/ function calling
tests/test_metricas.py  # testes com pytest
imagens/                # prints do painel e do chat
```

## Autor

**Rodrigo Andrade** — [github.com/R82andrade](https://github.com/R82andrade)
