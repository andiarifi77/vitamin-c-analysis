import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "rezultate"
ALPHA = 0.05


def load_data():
    data = pd.read_csv(ROOT / "data" / "dataset.csv", index_col="rownames")
    if not data.index.is_unique or data.isna().any().any():
        raise ValueError("Kontrollo identifikuesit dhe vlerat që mungojnë në dataset.csv.")
    cells = pd.crosstab(data["dose"], data["supp"])
    if cells.shape != (3, 2) or not cells.eq(10).all().all():
        raise ValueError("ToothGrowth duhet të ketë 10 matje për secilin nga 6 kombinimet.")
    return data


def save_table(table, stem):
    folder = OUTPUT / "tabela"
    folder.mkdir(parents=True, exist_ok=True)
    table.to_csv(folder / f"{stem}.csv", index=False, encoding="utf-8-sig")


def save_figure(fig, stem):
    folder = OUTPUT / "figura"
    folder.mkdir(parents=True, exist_ok=True)
    fig.savefig(folder / f"{stem}.png", dpi=200, bbox_inches="tight")


def standalone(run):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Analiza e të dhënave ToothGrowth")
    parser.add_argument("--no-show", action="store_true", help="Ruaj figurat pa hapur dritare.")
    args = parser.parse_args()
    if args.no_show:
        plt.switch_backend("Agg")
    plt.rcParams.update({
        "axes.prop_cycle": plt.cycler(color=["#116B79", "#C05828", "#6253A1", "#847233"]),
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titleweight": "bold", "axes.titlepad": 12,
        "axes.labelcolor": "#203A47", "text.color": "#203A47",
        "legend.frameon": False, "figure.constrained_layout.use": True,
    })
    run(load_data())
    print(f"\nRezultatet u ruajtën në {OUTPUT}")
    if args.no_show:
        plt.close("all")
    else:
        plt.show()
