"""Carga de la configuración del proyecto (config.yaml)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def load_config(path: Path = ROOT / "config.yaml") -> dict:
    """Lee config.yaml y devuelve un diccionario.

    Las rutas de la sección ``paths`` se convierten en rutas absolutas
    a partir de la carpeta raíz del proyecto, para que funcionen igual
    desde un notebook o desde un script.

    Args:
        path: ruta al archivo de configuración.

    Returns:
        Diccionario con toda la configuración.
    """
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    cfg["paths"] = {k: ROOT / v for k, v in cfg["paths"].items()}
    return cfg
