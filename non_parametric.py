from itertools import combinations

import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from data_utils import ALPHA, save_figure, save_table, standalone


def run(data):
    groups = list(data.groupby("dose")["len"])
    samples = [values for _, values in groups]
    h, p = stats.kruskal(*samples)
    print("\nKruskal-Wallis | krahasim i shpërndarjeve sipas rangjeve në grupe të pavarura")
    print(f"H = {h:.3f}, df = {len(samples) - 1}, p = {p:.3g}")
    save_table(pd.DataFrame([{"H": h, "df": len(samples) - 1, "p": p}]), "non_parametric")
    if p < ALPHA:
        print("Të paktën një shpërndarje ndryshon. Krahasojmë çiftet me Mann-Whitney U dhe Holm.")
        rows = []
        for (dose_a, a), (dose_b, b) in combinations(groups, 2):
            u, p_pair = stats.mannwhitneyu(a, b, alternative="two-sided", method="asymptotic")
            rows.append([dose_a, dose_b, u, p_pair])
        pairs = pd.DataFrame(rows, columns=["dose_a", "dose_b", "U", "p"])
        pairs["p_holm"] = multipletests(pairs["p"], method="holm")[1]
        for row in pairs.itertuples():
            print(f"{row.dose_a:g} dhe {row.dose_b:g} mg/ditë | U = {row.U:.1f}, p i korrigjuar = {row.p_holm:.8f}")
        save_table(pairs, "mann_whitney")
    else:
        print("Nuk ka dëshmi të mjaftueshme për dallim mes shpërndarjeve.")

    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    ax.violinplot(samples, showmedians=True, showextrema=False, widths=0.8)
    ax.set_xticks(range(1, len(groups) + 1), [f"{dose:g}" for dose, _ in groups])
    ax.set(xlabel="Doza e vitaminës C (mg/ditë)", ylabel="Gjatësia e odontoblasteve",
           title="Shpërndarja sipas dozës dhe mediana e secilit grup")
    save_figure(fig, "non_parametric")


if __name__ == "__main__":
    standalone(run)
