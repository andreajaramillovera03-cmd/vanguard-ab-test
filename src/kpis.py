"""Métricas (KPIs) para comparar el grupo Control y el grupo Test."""
import pandas as pd


def mark_backward_steps(web_exp: pd.DataFrame) -> pd.DataFrame:
    """Marca los clics en los que el cliente vuelve a un paso anterior.

    Dentro de cada visita se compara el paso actual con el anterior.
    Si el número de paso baja (por ejemplo de step_2 a step_1), lo
    contamos como un "error": el cliente tuvo que volver atrás.

    Args:
        web_exp: datos web del experimento, ordenados por visita y hora.

    Returns:
        Copia con la columna booleana ``went_back``.
    """
    df = web_exp.sort_values(["visit_id", "date_time"]).copy()
    prev_step = df.groupby("visit_id")["step_num"].shift()
    df["went_back"] = df["step_num"] < prev_step
    return df


def client_summary(web_exp: pd.DataFrame) -> pd.DataFrame:
    """Resume el comportamiento de cada cliente en una fila.

    Args:
        web_exp: datos web con ``went_back`` (ver ``mark_backward_steps``).

    Returns:
        Una fila por cliente con: grupo, si completó el proceso,
        nº de visitas, nº de clics, paso más lejano y si volvió atrás.
    """
    g = web_exp.groupby(["client_id", "variation"])
    out = g.agg(
        visits=("visit_id", "nunique"),
        clicks=("process_step", "size"),
        max_step=("step_num", "max"),
        went_back=("went_back", "any"),
    ).reset_index()
    out["completed"] = out["max_step"] == 4
    return out


def completion_rate(summary: pd.DataFrame) -> pd.DataFrame:
    """Tasa de finalización por grupo.

    Tasa de finalización = clientes que llegan a ``confirm`` / clientes del grupo.

    Args:
        summary: salida de ``client_summary``.

    Returns:
        Tabla con clientes, completados y tasa (%) por grupo.
    """
    t = summary.groupby("variation")["completed"].agg(clients="size", completed="sum")
    t["completion_rate_%"] = (t["completed"] / t["clients"] * 100).round(2)
    return t


def funnel(web_exp: pd.DataFrame, step_order: dict) -> pd.DataFrame:
    """Embudo: % de clientes de cada grupo que llega a cada paso.

    Args:
        web_exp: datos web del experimento.
        step_order: diccionario paso -> número (de ``config.yaml``).

    Returns:
        Tabla con los pasos en filas, los grupos en columnas y el % de clientes.
    """
    reached = (web_exp.groupby(["variation", "process_step"])["client_id"].nunique()
               .unstack(0))
    total = web_exp.groupby("variation")["client_id"].nunique()
    pct = (reached / total * 100).round(2)
    return pct.loc[list(step_order)]


def step_durations(web_exp: pd.DataFrame) -> pd.DataFrame:
    """Calcula cuánto tarda cada cliente en pasar de un paso al siguiente.

    Solo se cuentan los avances "limpios" (de un paso al inmediatamente
    siguiente dentro de la misma visita), para no mezclar con las vueltas
    atrás ni con visitas abandonadas.

    Args:
        web_exp: datos web del experimento.

    Returns:
        Tabla con una fila por avance: grupo, paso de origen y segundos.
    """
    df = web_exp.sort_values(["visit_id", "date_time"]).copy()
    nxt = df.groupby("visit_id")
    df["next_step_num"] = nxt["step_num"].shift(-1)
    df["seconds"] = (nxt["date_time"].shift(-1) - df["date_time"]).dt.total_seconds()
    forward = df[df["next_step_num"] == df["step_num"] + 1]
    return forward[["client_id", "variation", "process_step", "seconds"]]


def error_rate(web_exp: pd.DataFrame) -> pd.DataFrame:
    """Tasa de error por grupo: % de visitas con al menos una vuelta atrás.

    Args:
        web_exp: datos web con ``went_back``.

    Returns:
        Tabla con visitas, visitas con error y tasa (%) por grupo.
    """
    v = web_exp.groupby(["variation", "visit_id"])["went_back"].any()
    t = v.groupby("variation").agg(visits="size", visits_with_error="sum")
    t["error_rate_%"] = (t["visits_with_error"] / t["visits"] * 100).round(2)
    return t
