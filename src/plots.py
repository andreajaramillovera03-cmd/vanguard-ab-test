"""Gráficos del proyecto. Cada función dibuja un gráfico y lo guarda en ``figures/``."""
import matplotlib.pyplot as plt
import pandas as pd

TEXT = "#1F2937"
MUTED = "#6B7280"
GRID = "#E5E7EB"


def set_style() -> None:
    """Aplica un estilo limpio y común a todos los gráficos."""
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
        "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.edgecolor": GRID,
        "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID,
        "axes.axisbelow": True, "text.color": TEXT, "legend.frameon": False,
    })


def _save(fig: plt.Figure, name: str, cfg: dict) -> None:
    """Guarda la figura en la carpeta de figuras con el nombre indicado."""
    fig.savefig(cfg["paths"]["figures"] / f"{name}.png")


def _label_bars(ax: plt.Axes, bars, fmt: str = "{:.1f}%") -> None:
    """Escribe el valor encima de cada barra."""
    for b in bars:
        ax.annotate(fmt.format(b.get_height()), (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", xytext=(0, 3), textcoords="offset points",
                    fontsize=10, color=TEXT)


def plot_age_hist(clients: pd.DataFrame, cfg: dict) -> plt.Figure:
    """Histograma de la edad de los clientes con la mediana marcada."""
    fig, ax = plt.subplots(figsize=(8, 4))
    counts, _, _ = ax.hist(clients["age"], bins=range(15, 100, 5),
                           color=cfg["colors"]["single"], edgecolor="white", linewidth=2)
    ax.set_ylim(0, counts.max() * 1.18)
    med = clients["age"].median()
    ax.axvline(med, color=TEXT, linestyle="--", linewidth=1.5)
    ax.annotate(f"Mediana: {med:.0f} años", (med, ax.get_ylim()[1] * 0.97),
                xytext=(6, 0), textcoords="offset points", fontsize=10, va="top",
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=GRID))
    ax.set(title="Edad de los clientes del experimento", xlabel="Edad (años)",
           ylabel="Nº de clientes")
    _save(fig, "01_edad_histograma", cfg)
    return fig


def plot_share(clients: pd.DataFrame, col: str, title: str, xlabel: str,
               name: str, cfg: dict) -> plt.Figure:
    """Barras con el % de clientes en cada categoría de ``col``."""
    share = clients[col].value_counts(normalize=True, sort=False).sort_index() * 100
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(share.index.astype(str), share.values, color=cfg["colors"]["single"],
                  width=0.6)
    _label_bars(ax, bars)
    ax.set(title=title, xlabel=xlabel, ylabel="% de clientes")
    ax.set_ylim(0, share.max() * 1.18)
    _save(fig, name, cfg)
    return fig


def plot_median_by_group(clients: pd.DataFrame, value: str, by: str, title: str,
                         ylabel: str, name: str, cfg: dict, fmt: str = "{:,.0f}") -> plt.Figure:
    """Barras con la mediana de ``value`` para cada categoría de ``by``."""
    med = clients.groupby(by, observed=True)[value].median()
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(med.index.astype(str), med.values, color=cfg["colors"]["single"], width=0.6)
    _label_bars(ax, bars, fmt)
    ax.set(title=title, xlabel="Grupo de edad (años)", ylabel=ylabel)
    ax.set_ylim(0, med.max() * 1.18)
    _save(fig, name, cfg)
    return fig


def plot_group_bars(table: pd.Series, title: str, ylabel: str, name: str,
                    cfg: dict) -> plt.Figure:
    """Dos barras (Control y Test) con su valor encima."""
    fig, ax = plt.subplots(figsize=(5.5, 4))
    groups = ["Control", "Test"]
    bars = ax.bar(groups, table.loc[groups].values,
                  color=[cfg["colors"][g] for g in groups], width=0.55)
    _label_bars(ax, bars)
    ax.set(title=title, ylabel=ylabel)
    ax.set_ylim(0, table.max() * 1.2)
    _save(fig, name, cfg)
    return fig


def plot_funnel(funnel_df: pd.DataFrame, cfg: dict) -> plt.Figure:
    """Embudo: % de clientes que llega a cada paso, Control vs Test."""
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for g, marker in [("Control", "o"), ("Test", "s")]:
        ax.plot(funnel_df.index, funnel_df[g], marker=marker, markersize=8, linewidth=2,
                color=cfg["colors"][g], label=g)
        last = funnel_df[g].iloc[-1]
        ax.annotate(f"{g}: {last:.1f}%", (len(funnel_df) - 1, last), xytext=(10, 0),
                    textcoords="offset points", va="center", fontsize=10)
    ax.set(title="Clientes que llegan a cada paso del proceso",
           xlabel="Paso del proceso", ylabel="% de clientes del grupo")
    ax.set_ylim(50, 102)
    ax.set_xlim(-0.2, len(funnel_df) - 0.2)
    ax.legend(loc="lower left")
    _save(fig, "08_embudo_control_test", cfg)
    return fig


def plot_step_times(durations: pd.DataFrame, cfg: dict) -> plt.Figure:
    """Mediana de segundos en cada paso, Control vs Test (barras agrupadas)."""
    med = (durations.groupby(["process_step", "variation"])["seconds"].median()
           .unstack()[["Control", "Test"]].loc[["start", "step_1", "step_2", "step_3"]])
    fig, ax = plt.subplots(figsize=(9, 4.5))
    x = range(len(med))
    w = 0.38
    for i, g in enumerate(["Control", "Test"]):
        bars = ax.bar([p + (i - 0.5) * (w + 0.02) for p in x], med[g], width=w,
                      color=cfg["colors"][g], label=g)
        _label_bars(ax, bars, "{:.0f}s")
    ax.set_xticks(list(x), ["start → 1", "1 → 2", "2 → 3", "3 → confirm"])
    ax.set(title="Tiempo mediano para pasar al siguiente paso",
           xlabel="Transición", ylabel="Segundos (mediana)")
    ax.set_ylim(0, med.values.max() * 1.2)
    ax.legend(loc="upper left")
    _save(fig, "10_tiempo_por_paso", cfg)
    return fig


def plot_weekly_clients(web_exp: pd.DataFrame, cfg: dict) -> plt.Figure:
    """Clientes distintos por semana en cada grupo (para valorar la duración)."""
    weekly = (web_exp.set_index("date_time").groupby("variation")
              .resample("W")["client_id"].nunique().unstack(0))
    fig, ax = plt.subplots(figsize=(9, 4))
    for g in ["Control", "Test"]:
        ax.plot(weekly.index, weekly[g], linewidth=2, color=cfg["colors"][g], label=g)
    ax.set(title="Clientes por semana en cada grupo (15 mar – 20 jun 2017)",
           ylabel="Clientes distintos")
    ax.legend(loc="upper right")
    fig.autofmt_xdate()
    _save(fig, "12_clientes_por_semana", cfg)
    return fig
