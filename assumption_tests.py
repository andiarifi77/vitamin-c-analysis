import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

from data_utils import ALPHA, save_figure, save_table, standalone


def diagnostics(data, factors):
    groups = data.groupby(factors)["len"]
    residuals = data["len"] - groups.transform("mean")
    w, p_normal = stats.shapiro(residuals)
    f, p_equal = stats.levene(*(values for _, values in groups), center="median")
    return residuals, w, p_normal, f, p_equal


def run(data):
    print("\nKontrolli i supozimeve të ANOVA-s (α = 0.05)")
    print("Çdo kafshë mori një trajtim. Pavarësia vlerësohet nga dizajni i eksperimentit.")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    rows = []
    models = [("Sipas dozës", ["dose"]), ("Sipas dozës dhe formës", ["dose", "supp"])]
    for ax, (name, factors) in zip(axes, models):
        residuals, w, p_normal, f, p_equal = diagnostics(data, factors)
        rows.append([name, w, p_normal, f, p_equal])
        print(f"{name} | Shapiro-Wilk W = {w:.4f}, p = {p_normal:.4g} | Levene F = {f:.4f}, p = {p_equal:.4g}")
        if p_normal < ALPHA:
            print("Ka shenja devijimi nga normaliteti i mbetjeve.")
        if p_equal < ALPHA:
            print("Ka dëshmi për varianca të ndryshme.")
        if min(p_normal, p_equal) >= ALPHA:
            print("Testet nuk zbulojnë shkelje në nivelin 5%. Kontrolloni edhe skajet e grafikut Q-Q.")

        (expected, observed), (slope, intercept, _) = stats.probplot(residuals)
        ax.scatter(expected, observed, s=22, alpha=0.8)
        ax.plot(expected, slope * expected + intercept, color="C1")
        ax.set(title=name, xlabel="Kuantilet teorike normale", ylabel="Mbetjet e renditura")

    fig.suptitle("Grafikët Q-Q të mbetjeve")
    columns = ["Modeli", "W_Shapiro", "p_Shapiro", "F_Levene", "p_Levene"]
    save_table(pd.DataFrame(rows, columns=columns), "assumption_tests")
    save_figure(fig, "assumption_tests")


if __name__ == "__main__":
    standalone(run)
