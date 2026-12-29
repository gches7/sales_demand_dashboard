"""Gera as seis figuras do one-pager a partir da base de pedidos.

Execução (de qualquer pasta):  python onepager/gerar_figuras.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

AQUI = Path(__file__).resolve().parent
CSV = AQUI.parent / "data" / "dados_pedidos_fake - dados_pedidos_fake.csv"

AZUL, LARANJA, CLARO = "#1F4E9E", "#EA580C", "#A9BDDF"
TINTA, CINZA, GRADE = "#1F2937", "#4B5563", "#E5E7EB"
CM = 1 / 2.54
PEQUENA = (5.9 * CM, 4.7 * CM)  # tamanho final na página

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 6, "text.color": TINTA,
    "axes.edgecolor": GRADE, "axes.linewidth": 0.6, "axes.titlesize": 7,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": TINTA,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "xtick.color": CINZA, "ytick.color": CINZA, "xtick.major.size": 0, "ytick.major.size": 0,
    "grid.color": GRADE, "grid.linewidth": 0.5, "axes.axisbelow": True,
})


def br(x: float, casas: int = 1) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def salvar(fig, nome: str) -> None:
    fig.savefig(AQUI / nome, dpi=400, facecolor="white")
    plt.close(fig)


def evolucao_mensal(df):
    s = df.set_index("data_pedido")["valor_total"].resample("MS").sum() / 1e6
    fig, ax = plt.subplots(figsize=PEQUENA, layout="constrained")
    ax.plot(s.index, s, color=AZUL, lw=1.6, marker="o", ms=3)
    for mes, dy in (("2025-02", -8), ("2025-11", 5), ("2026-02", -8), ("2026-06", 5)):
        d = pd.Timestamp(mes)
        ax.annotate(br(s[d], 2), (d, s[d]), xytext=(0, dy), textcoords="offset points",
                    ha="center", fontweight="bold")
    ax.set(title="Faturamento mensal (R$ milhões)", ylim=(0, 1.2))
    ax.set_yticks([0, 0.4, 0.8, 1.2], ["0", "0,4", "0,8", "1,2"])
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(2, 8)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
    ax.grid(axis="y")
    salvar(fig, "fig_evolucao_mensal.png")


def dia_semana(df):
    diario = df.groupby("data_pedido")["valor_total"].sum()
    m = diario.groupby(diario.index.dayofweek).mean() / 1e3
    dias = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    fig, ax = plt.subplots(figsize=PEQUENA, layout="constrained")
    ax.bar(dias, m, width=0.62, color=[AZUL] * 5 + [CLARO, LARANJA])
    for i, v in enumerate(m):
        ax.text(i, v + 0.6, br(v), ha="center", fontweight="bold")
    ax.set(title="Faturamento médio por dia (R$ mil)", ylim=(0, 35), yticks=[])
    salvar(fig, "fig_dia_semana.png")


def heatmap_regiao_dia(df):
    dias = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    calendario = pd.Series(pd.date_range(df["data_pedido"].min(), df["data_pedido"].max()))
    t = (df.groupby(["regiao", df["data_pedido"].dt.weekday])["order_id"].nunique().unstack(fill_value=0)
         / calendario.dt.weekday.value_counts().sort_index())
    t = t.loc[t.sum(axis=1).sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=PEQUENA, layout="constrained")
    ax.pcolormesh(t.values, cmap=LinearSegmentedColormap.from_list("azul", ["#EEF3FB", AZUL]),
                  edgecolor="white", linewidth=1.2)
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            v = t.iat[i, j]
            ax.text(j + 0.5, i + 0.5, br(v, 0), ha="center", va="center", fontsize=5.5,
                    color="white" if v > t.values.max() * 0.55 else TINTA)
    ax.set_xticks([j + 0.5 for j in range(7)], dias)
    ax.set_yticks([i + 0.5 for i in range(t.shape[0])], [r.replace("Centro-", "Centro-\n") for r in t.index])
    ax.invert_yaxis()
    ax.spines["bottom"].set_visible(False)
    fig.suptitle("Pedidos por dia: região × dia", x=0.01, ha="left", fontsize=7, fontweight="bold")
    salvar(fig, "fig_heatmap_regiao_dia.png")


def media_movel_categoria(df):
    d = (df.pivot_table(index="data_pedido", columns="categoria", values="valor_total", aggfunc="sum")
         .asfreq("D").fillna(0).rolling(7).mean() / 1e3)
    fig, ax = plt.subplots(figsize=PEQUENA, layout="constrained")
    for c in d:
        cor = {"Eletrônicos": AZUL, "Casa e Decoração": LARANJA}.get(c, "#B6BCC6")
        ax.plot(d.index, d[c], color=cor, lw=1 if cor != "#B6BCC6" else 0.7)
    x = pd.Timestamp("2025-01-10")
    ax.text(x, 21, "Eletrônicos", fontweight="bold")
    ax.text(x, 6.2, "Casa e Decoração", fontweight="bold")
    ax.text(d.index[-1], -2.3, "Demais categorias em cinza", ha="right", color=CINZA, fontsize=5.5)
    ax.set(title="Média móvel de 7 dias (R$ mil/dia)", ylim=(-3.2, 27), yticks=[0, 10, 20])
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
    ax.grid(axis="y")
    salvar(fig, "fig_media_movel_categoria.png")


def vendas_canal(df):
    s = df.groupby("canal_venda")["valor_total"].sum().sort_values(ascending=False) / 1e6
    fig, ax = plt.subplots(figsize=PEQUENA, layout="constrained")
    ax.bar(s.index, s, width=0.58, color=AZUL)
    for i, v in enumerate(s):
        ax.text(i, v + 0.15, f"{br(v)}\n({br(v / s.sum() * 100)}%)", ha="center", va="bottom",
                fontweight="bold")
    ax.set(title="Faturamento por canal (R$ milhões)", ylim=(0, 9.6), yticks=[])
    salvar(fig, "fig_vendas_canal.png")


def heatmap_categoria_regiao(df):
    t = df.pivot_table(index="categoria", columns="regiao", values="valor_total", aggfunc="sum") / 1e6
    t = t.loc[t.sum(axis=1).sort_values(ascending=False).index, t.sum().sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=PEQUENA, layout="constrained")
    ax.pcolormesh(t.values, cmap=LinearSegmentedColormap.from_list("azul", ["#EEF3FB", AZUL]),
                  edgecolor="white", linewidth=1.2)
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            v = t.iat[i, j]
            ax.text(j + 0.5, i + 0.5, br(v, 2), ha="center", va="center", fontsize=5.5,
                    color="white" if v > t.values.max() * 0.45 else TINTA)
    siglas = {"Sudeste": "SE", "Nordeste": "NE", "Sul": "S", "Centro-Oeste": "CO", "Norte": "N"}
    ax.set_xticks([j + 0.5 for j in range(t.shape[1])], [siglas[c] for c in t.columns])
    ax.set_yticks([i + 0.5 for i in range(t.shape[0])],
                  [c.replace(" e ", " e\n").replace("Higiene ", "Higiene\n") for c in t.index])
    ax.invert_yaxis()
    ax.spines["bottom"].set_visible(False)
    fig.suptitle("Categoria × região (R$ milhões)", x=0.01, ha="left", fontsize=7, fontweight="bold")
    salvar(fig, "fig_heatmap_categoria_regiao.png")


if __name__ == "__main__":
    pedidos = pd.read_csv(CSV, parse_dates=["data_pedido"])
    for figura in (evolucao_mensal, dia_semana, heatmap_regiao_dia, media_movel_categoria,
                   vendas_canal, heatmap_categoria_regiao):
        figura(pedidos)
