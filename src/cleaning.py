"""Carga, limpieza y unión de los tres datasets de Vanguard."""
import pandas as pd


# ---------------------------------------------------------------------------
# Carga
# ---------------------------------------------------------------------------
def load_raw_data(cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Carga los datos originales.

    Las dos partes de los datos web (pt_1 y pt_2) se juntan en una sola tabla.

    Args:
        cfg: configuración del proyecto (ver ``config.yaml``).

    Returns:
        Tupla ``(demo, experiment, web)`` con los datos sin limpiar.
    """
    raw = cfg["paths"]["raw"]
    demo = pd.read_csv(raw / cfg["files"]["demo"])
    experiment = pd.read_csv(raw / cfg["files"]["experiment"])
    web = pd.concat(
        [pd.read_csv(raw / f) for f in cfg["files"]["web_parts"]],
        ignore_index=True,
    )
    return demo, experiment, web


def quality_report(df: pd.DataFrame, name: str) -> pd.DataFrame:
    """Resume la calidad de un DataFrame: tipo, nulos y valores únicos por columna.

    Args:
        df: tabla a revisar.
        name: nombre que se muestra en la cabecera.

    Returns:
        DataFrame con una fila por columna.
    """
    print(f"{name}: {df.shape[0]:,} filas x {df.shape[1]} columnas | "
          f"duplicados exactos: {df.duplicated().sum():,}")
    return pd.DataFrame({
        "tipo": df.dtypes.astype(str),
        "nulos": df.isna().sum(),
        "% nulos": (df.isna().mean() * 100).round(2),
        "valores_unicos": df.nunique(),
    })


# ---------------------------------------------------------------------------
# Limpieza
# ---------------------------------------------------------------------------
def clean_demo(demo: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Limpia el dataset de clientes.

    Pasos:
        1. Renombra las columnas a nombres claros.
        2. Elimina los clientes sin edad (14 tienen todo vacío y 1 solo la edad;
           son el 0,02 % de los clientes, así que no afecta al análisis).
        3. Unifica el género: el valor "X" (3 casos) pasa a "U" (desconocido).
        4. Pasa a número entero las columnas que son conteos.

    Args:
        demo: dataset de clientes original.
        cfg: configuración del proyecto.

    Returns:
        Dataset de clientes limpio.
    """
    df = demo.rename(columns=cfg["demo_rename"]).copy()
    df = df.dropna(subset=["age"])
    df["gender"] = df["gender"].replace({"X": "U"})
    int_cols = ["tenure_years", "tenure_months", "num_accounts", "calls_6m", "logons_6m"]
    df[int_cols] = df[int_cols].astype(int)
    return df.reset_index(drop=True)


def clean_experiment(experiment: pd.DataFrame) -> pd.DataFrame:
    """Limpia la lista del experimento.

    Se quitan los clientes sin grupo (NaN): no participaron en el test A/B,
    así que no sirven para comparar Control y Test.

    Args:
        experiment: lista original de clientes y su grupo.

    Returns:
        Tabla con ``client_id`` y ``variation`` (Control / Test).
    """
    df = experiment.rename(columns={"Variation": "variation"})
    return df.dropna(subset=["variation"]).reset_index(drop=True)


def clean_web(web: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Limpia los datos de navegación web.

    Pasos:
        1. Elimina las filas duplicadas exactas (mismo cliente, visita,
           paso y segundo: es el mismo clic registrado dos veces).
        2. Convierte ``date_time`` de texto a fecha.
        3. Añade ``step_num`` (0 = start ... 4 = confirm) para poder
           ordenar los pasos y detectar cuándo un cliente vuelve atrás.
        4. Ordena por visita y hora.

    Args:
        web: datos web con las dos partes ya unidas.
        cfg: configuración del proyecto.

    Returns:
        Datos web limpios.
    """
    df = web.drop_duplicates().copy()
    df["date_time"] = pd.to_datetime(df["date_time"])
    df["step_num"] = df["process_step"].map(cfg["step_order"])
    return df.sort_values(["client_id", "visit_id", "date_time"]).reset_index(drop=True)


def add_groups(demo: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Añade grupos de edad y de antigüedad para la demografía.

    Args:
        demo: dataset de clientes limpio.
        cfg: configuración (cortes y etiquetas de los grupos).

    Returns:
        Copia del dataset con ``age_group`` y ``tenure_group``.
    """
    df = demo.copy()
    df["age_group"] = pd.cut(df["age"], bins=cfg["age_bins"],
                             labels=cfg["age_labels"], right=False)
    df["tenure_group"] = pd.cut(df["tenure_years"], bins=cfg["tenure_bins"],
                                labels=cfg["tenure_labels"], right=False)
    return df


# ---------------------------------------------------------------------------
# Unión
# ---------------------------------------------------------------------------
def build_experiment_tables(demo: pd.DataFrame, experiment: pd.DataFrame,
                            web: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Une las tablas limpias para el análisis del experimento.

    Se usa ``inner join``: solo se quedan los clientes que están en el
    experimento y tienen datos (los 13 clientes del experimento sin datos
    demográficos se quitan de la tabla de clientes, pero su navegación se
    mantiene porque sí sabemos su grupo).

    Args:
        demo: clientes limpios.
        experiment: lista del experimento limpia.
        web: datos web limpios.

    Returns:
        Tupla ``(clients, web_exp)``:
        ``clients`` = perfil + grupo de cada cliente del experimento;
        ``web_exp`` = cada clic de los clientes del experimento con su grupo.
    """
    clients = demo.merge(experiment, on="client_id", how="inner")
    web_exp = web.merge(experiment, on="client_id", how="inner")
    return clients, web_exp


def save_clean(df: pd.DataFrame, name: str, cfg: dict) -> None:
    """Guarda una tabla limpia como CSV en ``data/clean``.

    Args:
        df: tabla a guardar.
        name: nombre del archivo (sin extensión).
        cfg: configuración del proyecto.
    """
    out = cfg["paths"]["clean"] / f"{name}.csv"
    df.to_csv(out, index=False)
    print(f"Guardado: {out.name} ({len(df):,} filas)")
