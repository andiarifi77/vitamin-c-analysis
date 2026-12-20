import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from data_utils import ALPHA, save_figure, save_table, standalone


def run(data):
    print("\nA ka lidhje monotone mes dozës dhe gjatësisë së odontoblasteve?")
    print("H0: Nuk ka korrelacion të rangjeve në popullatë (ρ = 0).")
    print("H1: Ekziston lidhje monotone pozitive ose negative (ρ ≠ 0).")
    dose = data["dose"].to_numpy()
    length = data["len"].to_numpy()

    # Spearman është korrelacioni Pearson i rangjeve. Permutojmë vetëm rangjet e dozës.
    ranks = stats.rankdata(length)

    def correlation(dose_ranks, axis):
        return stats.pearsonr(dose_ranks, ranks, axis=axis).statistic

    test = stats.permutation_test(
        (stats.rankdata(dose),), correlation, permutation_type="pairings",
        alternative="two-sided", n_resamples=4999, rng=42,
    )
    rho, p = test.statistic, test.pvalue
    print(f"Spearman ρ = {rho:.3f}, p = {p:.4g} (test dyanësh, 4 999 permutime).")
    if p < ALPHA:
        direction = "pozitive" if rho > 0 else "negative"
        if abs(rho) >= 0.7:
            strength = "e fortë"
        elif abs(rho) >= 0.3:
            strength = "mesatare"
        else:
            strength = "e dobët"
        print(f"Refuzojmë H0 në nivelin 0.05. Lidhja është {direction} dhe {strength}.")
    else:
        print("Në nivelin 0.05 provat janë të pamjaftueshme për të refuzuar H0.")
    print("Analiza përfshin të dy suplementet së bashku.")
    save_table(pd.DataFrame([{"n": len(data), "rho": rho, "p_permutation": p,
                              "permutations": 4999}]), "spearman")

    fig, ax = plt.subplots(figsize=(8, 4.7), layout="constrained")
    rng = np.random.default_rng(42)
    for supp, group in data.groupby("supp"):
        offset = rng.uniform(-0.06, 0.06, len(group))
        ax.scatter(group["dose"] + offset, group["len"], label=supp, alpha=0.8)
    ax.set_xticks(sorted(data["dose"].unique()))
    ax.set(title=f"Doza dhe gjatësia e odontoblasteve (Spearman ρ = {rho:.3f})",
           xlabel="Doza (mg/ditë)\nPikat janë zhvendosur pak horizontalisht për lexueshmëri.",
           ylabel="Gjatësia e odontoblasteve")
    ax.legend(title="Suplementi")
    save_figure(fig, "spearman")


if __name__ == "__main__":
    standalone(run)
