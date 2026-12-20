import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm
from statsmodels.stats.multitest import multipletests

from data_utils import ALPHA, save_figure, save_table, standalone


def simple_effects(data):
    rows = []
    for dose, group in data.groupby("dose"):
        oj = group.loc[group["supp"] == "OJ", "len"]
        vc = group.loc[group["supp"] == "VC", "len"]
        t, p = stats.ttest_ind(oj, vc, equal_var=False)
        rows.append([dose, oj.mean() - vc.mean(), t, p])
    tests = pd.DataFrame(rows, columns=["dose", "OJ_minus_VC", "t", "p"])
    tests["p_holm"] = multipletests(tests["p"], method="holm")[1]
    print("Krahasimet OJ − VC sipas dozës | testi t i Welch me korrigjim Holm")
    for row in tests.itertuples():
        print(f"{row.dose:g} mg/ditë | diferenca = {row.OJ_minus_VC:.2f}, p i korrigjuar = {row.p_holm:.4f}")
    save_table(tests, "simple_effects")


def run(data):
    model = ols("len ~ C(dose) * C(supp)", data=data).fit()
    table = anova_lm(model, typ=2).rename(index={
        "C(dose)": "Doza", "C(supp)": "Forma",
        "C(dose):C(supp)": "Ndërveprimi", "Residual": "Mbetjet",
    }, columns={"sum_sq": "SS", "PR(>F)": "p"})
    print("\nANOVA me dy faktorë | SS është shuma e katrorëve dhe df janë shkallët e lirisë.")
    print(table.to_string(na_rep="—", formatters={
        "SS": "{:.3f}".format, "df": "{:.0f}".format, "F": "{:.3f}".format,
        "p": lambda p: "< 0.001" if p < 0.001 else f"{p:.5f}",
    }))
    save_table(table.rename_axis("Burimi").reset_index(), "two_way_anova")
    for factor in ["Doza", "Forma"]:
        result = "domethënës" if table.loc[factor, "p"] < ALPHA else "jo domethënës"
        print(f"{factor} | efekti mesatar është statistikisht {result}.")
    if table.loc["Ndërveprimi", "p"] < ALPHA:
        print("Diferenca mes formave ndryshon sipas dozës. Shqyrtojmë secilën dozë veçmas.")
        simple_effects(data)
    else:
        print("Nuk u gjet ndërveprim statistikisht domethënës mes dozës dhe formës.")

    means = data.groupby(["dose", "supp"])["len"].mean().unstack()
    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    for method, label in [("OJ", "Lëng portokalli (OJ)"), ("VC", "Acid askorbik (VC)")]:
        ax.plot(means.index, means[method], marker="o", label=label)
    ax.set(xticks=means.index, xlabel="Doza e vitaminës C (mg/ditë)",
           ylabel="Gjatësia mesatare e odontoblasteve", title="Ndërveprimi i dozës me formën e dhënies")
    ax.legend()
    save_figure(fig, "two_way_anova")


if __name__ == "__main__":
    standalone(run)
