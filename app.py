"""Data Pilot — Análise Inteligente de Dados com Agentes de IA.

Aplicação Streamlit com dois menus:
1. Painel de vendas (KPIs, filtro por categoria, gráficos Plotly).
2. Chat em português: o modelo (OpenRouter, function calling, sem
   framework de agentes) escolhe qual função de métrica chamar.
   O Python calcula; a IA só explica, sem inventar números.
Sem chave configurada, o chat entra em modo demonstração local,
respondendo perguntas simples com as mesmas funções.
"""
import json
import os
import re

import plotly.express as px
import requests
import streamlit as st
from dotenv import load_dotenv

from src import metricas
from src.ferramentas import FUNCOES, esquemas
from src.preparacao import carregar

load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
MODELO = os.getenv("OPENROUTER_MODEL", "openrouter/free")
URL_API = "https://openrouter.ai/api/v1/chat/completions"

st.set_page_config(page_title="Data Pilot", layout="wide")
df = carregar()


def brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def painel() -> None:
    st.title("📊 Painel de Vendas")
    categorias = ["Todas"] + sorted(df["categoria"].unique())
    escolha = st.selectbox("Filtrar por categoria", categorias)
    dados = df if escolha == "Todas" else df[df["categoria"] == escolha]

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Receita total", brl(metricas.receita_total(dados)))
    c2.metric("Pedidos concluídos", metricas.total_pedidos(dados))
    c3.metric("Ticket médio", brl(metricas.ticket_medio(dados)))
    c4.metric("Clientes únicos", metricas.clientes_unicos(dados))
    c5.metric("Cancelamento", f"{metricas.taxa_cancelamento(dados):.1f}%")

    por_mes = metricas.receita_por_mes(dados)
    fig = px.bar(x=list(por_mes), y=list(por_mes.values()),
                 labels={"x": "Mês", "y": "Receita (R$)"},
                 title="Receita por mês")
    st.plotly_chart(fig, use_container_width=True)

    cidades = metricas.top_cidades(dados)
    fig2 = px.bar(x=list(cidades.values()), y=list(cidades), orientation="h",
                  labels={"x": "Receita (R$)", "y": "Cidade"},
                  title="Top 5 cidades por receita")
    st.plotly_chart(fig2, use_container_width=True)


def executar(nome: str, argumentos: dict):
    funcao = FUNCOES[nome]
    return funcao(df, **argumentos)


def perguntar_modelo(pergunta: str) -> str:
    sistema = ("Você é um analista de dados. Responda em português. "
               "Use as ferramentas para obter os números; nunca invente "
               "valores. Explique o resultado de forma simples.")
    mensagens = [{"role": "system", "content": sistema},
                 {"role": "user", "content": pergunta}]
    cabecalho = {"Authorization": f"Bearer {API_KEY}",
                 "Content-Type": "application/json"}
    for _ in range(4):  # no máximo 4 rodadas de ferramentas
        r = requests.post(URL_API, headers=cabecalho, timeout=60, json={
            "model": MODELO, "messages": mensagens, "tools": esquemas(),
        })
        r.raise_for_status()
        msg = r.json()["choices"][0]["message"]
        chamadas = msg.get("tool_calls") or []
        if not chamadas:
            return msg.get("content", "")
        mensagens.append(msg)
        for chamada in chamadas:
            nome = chamada["function"]["name"]
            argumentos = json.loads(chamada["function"].get("arguments") or "{}")
            resultado = executar(nome, argumentos)
            mensagens.append({
                "role": "tool",
                "tool_call_id": chamada["id"],
                "content": json.dumps(resultado, ensure_ascii=False),
            })
    return "Não consegui concluir a análise. Tente reformular a pergunta."


def demonstracao_local(pergunta: str) -> str:
    """Modo sem chave: regras simples chamando as mesmas funções."""
    p = pergunta.lower()
    if "cancel" in p:
        return (f"A taxa de cancelamento é de "
                f"{metricas.taxa_cancelamento(df):.2f}% dos pedidos.")
    if "ticket" in p or "médio" in p or "medio" in p:
        return f"O ticket médio é de {brl(metricas.ticket_medio(df))} por pedido concluído."
    if "cidade" in p:
        cidades = metricas.top_cidades(df)
        linhas = "\n".join(f"- {c}: {brl(v)}" for c, v in cidades.items())
        return f"As cidades com maior receita são:\n{linhas}"
    if "categoria" in p:
        cats = metricas.receita_por_categoria(df)
        linhas = "\n".join(f"- {c}: {brl(v)}" for c, v in cats.items())
        return f"Receita por categoria:\n{linhas}"
    if "cliente" in p:
        return (f"São {metricas.clientes_unicos(df)} clientes únicos, com "
                f"receita média de {brl(metricas.receita_media_por_cliente(df))} por cliente.")
    if "pedido" in p:
        return f"Foram {metricas.total_pedidos(df)} pedidos concluídos."
    datas = re.findall(r"\d{4}-\d{2}-\d{2}", pergunta)
    if len(datas) == 2:
        r = metricas.receita_por_periodo(df, datas[0], datas[1])
        return (f"Entre {datas[0]} e {datas[1]}: {brl(r['receita'])} "
                f"em {r['pedidos']} pedidos concluídos.")
    return (f"A receita total dos pedidos concluídos é de "
            f"{brl(metricas.receita_total(df))}.")


def chat() -> None:
    st.title("💬 Conversar com os dados")
    if not API_KEY:
        st.info("Chave do OpenRouter não configurada: modo demonstração "
                "local ativo. Configure OPENROUTER_API_KEY no arquivo .env "
                "para conversar com o modelo de IA.")
    if "historico" not in st.session_state:
        st.session_state.historico = []
    for papel, texto in st.session_state.historico:
        st.chat_message(papel).write(texto)
    pergunta = st.chat_input("Pergunte sobre as vendas…")
    if pergunta:
        st.session_state.historico.append(("user", pergunta))
        st.chat_message("user").write(pergunta)
        try:
            resposta = (perguntar_modelo(pergunta) if API_KEY
                        else demonstracao_local(pergunta))
        except Exception as erro:  # rede/modelo indisponível
            resposta = (f"Não consegui falar com o modelo ({erro}). "
                        f"Resposta local: {demonstracao_local(pergunta)}")
        st.session_state.historico.append(("assistant", resposta))
        st.chat_message("assistant").write(resposta)


menu = st.sidebar.radio("Menu", ["Painel", "Conversar com os dados"])
if menu == "Painel":
    painel()
else:
    chat()
