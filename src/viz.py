"""Configuração visual padronizada e helpers de plotagem.

Paleta inspirada em material executivo: azul corporativo + tons quentes para destaque.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = PROJECT_ROOT / "reports" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

PALETTE = {
    "primary": "#1f4e79",
    "secondary": "#2e75b6",
    "accent": "#c00000",
    "positive": "#548235",
    "neutral": "#7f7f7f",
    "highlight": "#ed7d31",
}

CATEGORICAL = [
    "#1f4e79",
    "#ed7d31",
    "#548235",
    "#c00000",
    "#7030a0",
    "#2e75b6",
    "#bf9000",
    "#385723",
]


def setup():
    """Aplica o estilo padrão. Chamar uma vez por notebook."""
    sns.set_theme(style="whitegrid", context="talk")
    plt.rcParams.update(
        {
            "figure.figsize": (12, 6),
            "figure.dpi": 100,
            "savefig.dpi": 150,
            "savefig.bbox": "tight",
            "axes.titleweight": "bold",
            "axes.titlesize": 14,
            "axes.labelsize": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "font.family": "DejaVu Sans",
        }
    )
    sns.set_palette(CATEGORICAL)


def save(fig, name: str) -> Path:
    """Salva figura em reports/figures e retorna o caminho."""
    path = FIG_DIR / f"{name}.png"
    fig.savefig(path)
    return path


def fmt_brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_int(valor: float) -> str:
    return f"{int(valor):,}".replace(",", ".")
