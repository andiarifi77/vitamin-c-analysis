from itertools import combinations

import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

from assumption_tests import diagnostics
from data_utils import ALPHA, save_figure, save_table, standalone


def intervals(data):
    groups = data.groupby("dose")["len"]
    means = groups.mean()
    margin = stats.t.ppf(1 - ALPHA / 2, groups.count() - 1) * groups.sem()
    return pd.DataFrame({"mean": means, "low": means - margin, "high": means + margin}).reset_index()


def run(data):
    print("\nANOVA me një faktor | H0: mesataret janë të barabarta për të tria dozat.")
    groups = data.groupby("dose")["len"]
    samples = [values for _, values in groups]
    f, p = stats.f_oneway(*samples)
    df1, df2 = len(samples) - 1, len(data) - len(samples)
    eta2 = f * df1 / (f * df1 + df2)
    print(f"F({df1}, {df2}) = {f:.3f}, p = {p:.3g}, η² = {eta2:.4f} ({eta2:.1%})")
    print("H0 refuzohet. Të paktën një mesatare ndryshon." if p < ALPHA else "H0 nuk refuzohet.")
    save_table(pd.DataFrame([{"df1": df1, "df2": df2, "F": f, "p": p, "eta2": eta2}]), "one_way_anova")

    ci = intervals(data)
    save_table(ci, "dose_intervals")
    _, _, p_normal, _, p_equal = diagnostics(data, ["dose"])
    if p < ALPHA and min(p_normal, p_equal) >= ALPHA:
        tukey = stats.tukey_hsd(*samples)
        bounds = tukey.confidence_interval(confidence_level=1 - ALPHA)
        rows = []
        print("Tukey HSD | Diferenca e mesatareve për dozën më të lartë kundrejt më të ulëtës")
        for i, j in combinations(range(len(samples)), 2):
            low_dose, high_dose = ci.loc[i, "dose"], ci.loc[j, "dose"]
            diff, adjusted = tukey.statistic[j, i], tukey.pvalue[j, i]
            p_text = "p < 0.001" if adjusted < 0.001 else f"p = {adjusted:.4g}"
            reported = "<0.001" if adjusted == 0 else adjusted
            rows.append([high_dose, low_dose, diff, bounds.low[j, i], bounds.high[j, i], reported])
            print(f"{high_dose:g} − {low_dose:g} mg/ditë | diferenca = {diff:.3f}, "
                  f"CI 95% [{bounds.low[j, i]:.3f}, {bounds.high[j, i]:.3f}], {p_text}")
        columns = ["dose_high", "dose_low", "difference", "low", "high", "p_tukey"]
        save_table(pd.DataFrame(rows, columns=columns), "tukey")

    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    ax.errorbar(ci["dose"], ci["mean"], yerr=ci["high"] - ci["mean"], fmt="o", capsize=6)
    ax.set(xticks=ci["dose"], xlabel="Doza e vitaminës C (mg/ditë)", ylabel="Gjatësia e odontoblasteve",
           title="Mesataret sipas dozës me intervale besimi 95%")
    ax.margins(x=0.2)
    save_figure(fig, "one_way_anova")


if __name__ == "__main__":
    standalone(run)
