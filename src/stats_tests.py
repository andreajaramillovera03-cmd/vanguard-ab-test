"""Tests de hipótesis usados en el proyecto.

Todas las funciones devuelven un diccionario con el estadístico, el p-valor
y la conclusión en palabras, para poder mostrarlo fácilmente en una tabla.
"""
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize, proportions_ztest


def _verdict(p_value: float, alpha: float) -> str:
    """Traduce el p-valor a una conclusión en palabras."""
    if p_value < alpha:
        return "Se rechaza H0 (diferencia significativa)"
    return "No se rechaza H0 (sin evidencia suficiente)"


def completion_ztest(successes: list, totals: list, alpha: float) -> dict:
    """Test z de dos proporciones (unilateral): ¿Test completa más que Control?

    H0: tasa_Test <= tasa_Control
    H1: tasa_Test >  tasa_Control

    Args:
        successes: [completados_Test, completados_Control].
        totals: [clientes_Test, clientes_Control].
        alpha: nivel de significación.

    Returns:
        Diccionario con tasas, diferencia, estadístico z, p-valor y conclusión.
    """
    z, p = proportions_ztest(successes, totals, alternative="larger")
    p_t, p_c = successes[0] / totals[0], successes[1] / totals[1]
    return {"test": "Tasa de finalización Test > Control",
            "tasa_test_%": round(p_t * 100, 2), "tasa_control_%": round(p_c * 100, 2),
            "diferencia_pp": round((p_t - p_c) * 100, 2),
            "estadistico": round(z, 3), "p_valor": p, "conclusion": _verdict(p, alpha)}


def threshold_ztest(successes: list, totals: list, threshold: float, alpha: float) -> dict:
    """¿La mejora de Test sobre Control supera el umbral de Vanguard?

    H0: tasa_Test - tasa_Control <= umbral
    H1: tasa_Test - tasa_Control >  umbral

    Se usa un test z con la diferencia desplazada por el umbral
    (error estándar sin agrupar, porque bajo H0 las tasas no son iguales).

    Args:
        successes: [completados_Test, completados_Control].
        totals: [clientes_Test, clientes_Control].
        threshold: mejora mínima exigida (0.05 = 5 puntos porcentuales).
        alpha: nivel de significación.

    Returns:
        Diccionario con la diferencia, el intervalo de confianza, z, p-valor y conclusión.
    """
    p_t, p_c = successes[0] / totals[0], successes[1] / totals[1]
    diff = p_t - p_c
    se = np.sqrt(p_t * (1 - p_t) / totals[0] + p_c * (1 - p_c) / totals[1])
    z = (diff - threshold) / se
    p = 1 - stats.norm.cdf(z)
    margin = stats.norm.ppf(1 - alpha / 2) * se
    return {"test": f"Mejora > {threshold * 100:.2f} puntos",
            "diferencia_pp": round(diff * 100, 2),
            "IC95_pp": f"[{(diff - margin) * 100:.2f} ; {(diff + margin) * 100:.2f}]",
            "estadistico": round(z, 3), "p_valor": p, "conclusion": _verdict(p, alpha)}


def normality_test(sample: pd.Series, alpha: float) -> dict:
    """Test de normalidad de D'Agostino-Pearson.

    H0: los datos siguen una distribución normal.
    Sirve para decidir si usar un t-test (normal) o Mann-Whitney (no normal).

    Args:
        sample: valores numéricos.
        alpha: nivel de significación.

    Returns:
        Diccionario con estadístico, p-valor y si es normal.
    """
    stat, p = stats.normaltest(sample.dropna())
    return {"variable": sample.name, "estadistico": round(stat, 1), "p_valor": p,
            "es_normal": p >= alpha}


def compare_groups(a: pd.Series, b: pd.Series, name: str, alpha: float) -> dict:
    """Compara una variable numérica entre dos grupos (bilateral).

    Primero comprueba la normalidad. Si alguno de los grupos no es normal,
    usa Mann-Whitney U (no paramétrico); si los dos lo son, usa el t-test
    de Welch (no supone varianzas iguales).

    Args:
        a: valores del grupo Test.
        b: valores del grupo Control.
        name: nombre de la variable para la tabla.
        alpha: nivel de significación.

    Returns:
        Diccionario con medianas, test usado, p-valor y conclusión.
    """
    normal = (stats.normaltest(a.dropna())[1] >= alpha
              and stats.normaltest(b.dropna())[1] >= alpha)
    if normal:
        stat, p = stats.ttest_ind(a, b, equal_var=False)
        used = "t-test de Welch"
    else:
        stat, p = stats.mannwhitneyu(a, b, alternative="two-sided")
        used = "Mann-Whitney U"
    return {"variable": name, "mediana_test": round(a.median(), 2),
            "mediana_control": round(b.median(), 2), "test_usado": used,
            "p_valor": p, "conclusion": _verdict(p, alpha)}


def chi2_independence(df: pd.DataFrame, col: str, group_col: str, alpha: float) -> dict:
    """Test chi-cuadrado: ¿la variable categórica se reparte igual en los grupos?

    H0: ``col`` es independiente del grupo.

    Args:
        df: tabla con las dos columnas.
        col: variable categórica (por ejemplo, ``gender``).
        group_col: columna del grupo (``variation``).
        alpha: nivel de significación.

    Returns:
        Diccionario con chi2, p-valor y conclusión.
    """
    table = pd.crosstab(df[col], df[group_col])
    chi2, p, dof, _ = stats.chi2_contingency(table)
    return {"variable": col, "chi2": round(chi2, 2), "gl": dof, "p_valor": p,
            "conclusion": _verdict(p, alpha)}


def spearman_table(df: pd.DataFrame, cols: list, alpha: float) -> pd.DataFrame:
    """Correlaciones de Spearman con su p-valor para cada par de variables.

    Se usa Spearman (y no Pearson) porque las variables no son normales.

    Args:
        df: tabla de clientes.
        cols: columnas numéricas a correlacionar.
        alpha: nivel de significación.

    Returns:
        Tabla con un par por fila, ordenada por fuerza de la correlación.
    """
    rows = []
    for i, x in enumerate(cols):
        for y in cols[i + 1:]:
            rho, p = stats.spearmanr(df[x], df[y])
            rows.append({"var_1": x, "var_2": y, "rho": round(rho, 3),
                         "p_valor": p, "significativa": p < alpha})
    return (pd.DataFrame(rows).sort_values("rho", key=abs, ascending=False)
            .reset_index(drop=True))


def power_analysis(p_control: float, p_test: float, n_test: int, n_control: int,
                   alpha: float) -> dict:
    """Potencia estadística y tamaño de muestra necesario (bonus).

    La potencia es la probabilidad de detectar una diferencia que existe.
    Lo habitual es pedir al menos un 80 %.

    Args:
        p_control: tasa de finalización de Control.
        p_test: tasa de finalización de Test.
        n_test: clientes en Test.
        n_control: clientes en Control.
        alpha: nivel de significación.

    Returns:
        Diccionario con el tamaño del efecto (h de Cohen), la potencia
        alcanzada y los clientes por grupo necesarios para un 80 %.
    """
    h = proportion_effectsize(p_test, p_control)
    analysis = NormalIndPower()
    power = analysis.power(effect_size=h, nobs1=n_test, alpha=alpha,
                           ratio=n_control / n_test, alternative="larger")
    needed = analysis.solve_power(effect_size=h, power=0.8, alpha=alpha,
                                  ratio=1, alternative="larger")
    return {"h_cohen": round(h, 3), "potencia": round(power, 4),
            "clientes_por_grupo_para_80%": int(np.ceil(needed))}
