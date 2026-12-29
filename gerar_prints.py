"""Gera os prints de evidência (prévia do painel e do chat) com matplotlib,
a partir dos mesmos dados e funções usados pelo app."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src import metricas as m
from src.preparacao import carregar

TEAL, DOURADO, FUNDO, TEXTO = "#0f766e", "#d4a017", "#f7f5ef", "#14313a"
plt.rcParams.update({"font.size": 15, "text.color": TEXTO,
                     "axes.edgecolor": "#cbd5d1", "axes.labelcolor": TEXTO,
                     "xtick.color": TEXTO, "ytick.color": TEXTO})
df = carregar()


def brl(v):
    return "R\\$ " + f"{v:,.0f}".replace(",", ".")


# --- Print 1: painel ---
fig = plt.figure(figsize=(16, 9), facecolor=FUNDO)
gs = fig.add_gridspec(2, 2, height_ratios=[1, 2.2])
axes = [[fig.add_subplot(gs[0, :]), None],
        [fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])]]
fig.suptitle("Data Pilot — Painel de Vendas (prévia)", fontsize=26,
             fontweight="bold", color=TEXTO, x=0.06, ha="left")
kpis = [("Receita total", brl(m.receita_total(df))),
        ("Pedidos concluídos", f"{m.total_pedidos(df)}"),
        ("Ticket médio", brl(m.ticket_medio(df))),
        ("Clientes únicos", f"{m.clientes_unicos(df)}"),
        ("Cancelamento", f"{m.taxa_cancelamento(df):.1f}%")]
ax = axes[0][0]
ax.axis("off")
for i, (rotulo, valor) in enumerate(kpis):
    x = i / len(kpis)
    ax.text(x, 0.62, valor, fontsize=21, fontweight="bold", color=TEAL,
            transform=ax.transAxes)
    ax.text(x, 0.28, rotulo, fontsize=13, transform=ax.transAxes)

meses = m.receita_por_mes(df)
ax = axes[1][0]
ax.set_facecolor("white")
ax.bar([k[5:] + "/25" for k in meses], list(meses.values()), color=TEAL)
ax.set_title("Receita por mês (R$)", fontsize=18, fontweight="bold", loc="left")
ax.tick_params(axis="x", rotation=45)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)

cidades = m.top_cidades(df)
ax = axes[1][1]
ax.set_facecolor("white")
ax.barh(list(cidades)[::-1], list(cidades.values())[::-1], color=DOURADO)
ax.set_title("Top 5 cidades por receita (R$)", fontsize=18,
             fontweight="bold", loc="left")
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)

fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig("imagens/01_painel.png", dpi=112, facecolor=FUNDO)

# --- Print 2: chat ---
fig, ax = plt.subplots(figsize=(16, 9), facecolor=FUNDO)
ax.axis("off")
ax.set_title("Data Pilot — Conversar com os dados (prévia)", fontsize=26,
             fontweight="bold", color=TEXTO, loc="left", pad=24)
cats = m.receita_por_categoria(df)
top_cat = next(iter(cats))
periodo = m.receita_por_periodo(df, "2025-11-01", "2025-12-31")
conversa = [
    ("Você", "Qual foi a receita total e o ticket médio?", TEAL),
    ("Data Pilot", f"A receita total dos pedidos concluídos foi de "
                   f"{brl(m.receita_total(df))}, com ticket médio de "
                   f"{brl(m.ticket_medio(df))} em {m.total_pedidos(df)} pedidos.", DOURADO),
    ("Você", "Qual categoria vende mais?", TEAL),
    ("Data Pilot", f"{top_cat} lidera com {brl(cats[top_cat])} de receita.", DOURADO),
    ("Você", "E entre 2025-11-01 e 2025-12-31?", TEAL),
    ("Data Pilot", f"Foram {brl(periodo['receita'])} em {periodo['pedidos']} "
                   f"pedidos concluídos — dezembro é o mês mais forte do ano.", DOURADO),
]
y = 0.92
for quem, texto, cor in conversa:
    ax.text(0.02, y, quem, fontsize=16, fontweight="bold", color=cor,
            transform=ax.transAxes)
    ax.text(0.02, y - 0.045, texto, fontsize=16, transform=ax.transAxes,
            wrap=True)
    y -= 0.155
ax.text(0.02, 0.02, "O Python calcula; a IA só explica — nenhum número é inventado.",
        fontsize=14, style="italic", transform=ax.transAxes)
fig.tight_layout()
fig.savefig("imagens/02_chat.png", dpi=112, facecolor=FUNDO)
print("prints gerados")
