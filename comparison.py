import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import f_oneway

import bayesian
import one_way_anova
from data_utils import ALPHA, save_figure, save_table, standalone


def run(data):
    classic = one_way_anova.intervals(data)
    models = bayesian.posteriors(data)
    bayes = bayesian.intervals(models)
    table = classic.merge(bayes, on="dose", suffixes=("_ci", "_cri")).sort_values("dose")
    save_table(table, "comparison")
    print("\nMesataret sipas dozës, intervalet e besimit (CI) dhe të kredibilitetit (CrI) 95%")
    display = table.round(3)
    display.columns = ["Doza", "Mesatarja", "CI poshtë", "CI lart", "Mes. post.", "CrI poshtë", "CrI lart"]
    print(display.to_string(index=False))

    samples = [values for _, values in data.groupby("dose")["len"]]
    p = f_oneway(*samples).pvalue
    decision = "refuzojmë" if p < ALPHA else "nuk e refuzojmë"
    print(f"ANOVA: p = {p:.3g}. Në nivelin 0.05 {decision} hipotezën e mesatareve të barabarta.")
    print("Vlera p mat sa i pazakontë është një F kaq i madh ose më i madh nën H0.")
    print("Me përsëritje të eksperimentit, rreth 95% e CI-ve do të mbulonin mesataren reale.")
    print("Sipas modelit dhe prior-it, secili CrI përmban 95% të probabilitetit posterior të mesatares.")
    lowest, highest = min(models), max(models)
    prob = bayesian.probability_above(models[highest], [models[lowest]])
    print(f"P(mesatarja për {highest:g} mg > mesatarja për {lowest:g} mg): "
          f"{bayesian.format_probability(prob)}.")
    if table.mean_ci.is_monotonic_increasing and table.mean_cri.is_monotonic_increasing:
        print("Të dyja qasjet japin mesatare në rritje me dozën, duke bashkuar të dy suplementet.")
    print("ANOVA teston të tria dozat së bashku. Probabiliteti më sipër krahason dy doza.")

    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    positions = np.arange(len(table))
    for key, label, offset in [("ci", "Klasike (CI)", -0.08), ("cri", "Bayesiane (CrI)", 0.08)]:
        mean = table[f"mean_{key}"]
        errors = [mean - table[f"low_{key}"], table[f"high_{key}"] - mean]
        ax.errorbar(positions + offset, mean, yerr=errors, fmt="o", capsize=5, label=label)
    ax.set_xticks(positions, [f"{dose:g}" for dose in table.dose])
    ax.set(title="Mesataret dhe intervalet 95% sipas dozës", xlabel="Doza (mg/ditë)",
           ylabel="Gjatësia e odontoblasteve")
    ax.legend()
    save_figure(fig, "comparison")


if __name__ == "__main__":
    standalone(run)
