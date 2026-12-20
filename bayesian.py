from itertools import combinations
from math import prod, sqrt

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.stats import t

from data_utils import save_figure, save_table, standalone


# Normal-Inverse-Gamma: i njëjti prior për secilën dozë.
MU, KAPPA, ALPHA, BETA = 20, 0.1, 2, 25


def posteriors(data):
    models = {}
    for dose, values in data.groupby("dose")["len"]:
        n, average = len(values), values.mean()
        kappa = KAPPA + n
        mu = (KAPPA * MU + n * average) / kappa
        alpha = ALPHA + n / 2
        beta = BETA + ((values - average) ** 2).sum() / 2
        beta += KAPPA * n * (average - MU) ** 2 / (2 * kappa)
        models[dose] = t(2 * alpha, loc=mu, scale=sqrt(beta / (alpha * kappa)))
    return models


def intervals(models):
    rows = [(dose, model.mean(), *model.interval(0.95)) for dose, model in models.items()]
    return pd.DataFrame(rows, columns=["dose", "mean", "low", "high"])


def probability_above(model, others):
    # Për çdo vlerë të mesatares, shumëzojmë probabilitetet që të tjerat janë më të ulëta.
    def density(x):
        return model.pdf(x) * prod(other.cdf(x) for other in others)

    center = model.mean()
    left = quad(density, -np.inf, center, epsabs=1e-24, epsrel=1e-11)[0]
    right = quad(density, center, np.inf, epsabs=1e-24, epsrel=1e-11)[0]
    return left + right


def format_probability(p):
    if p > 0.999999:
        return "> 0.999999"
    if p < 0.0001:
        return "< 0.0001"
    return f"{p:.6f}"


def run(data):
    models = posteriors(data)
    results = intervals(models)
    results["p_best"] = [
        probability_above(model, [m for d, m in models.items() if d != dose])
        for dose, model in models.items()
    ]
    pairs = [(b, a, probability_above(models[b], [models[a]]))
             for a, b in combinations(models, 2)]
    pair_table = pd.DataFrame(pairs, columns=["dose_b", "dose_a", "p_b_above_a"])
    save_table(results, "bayesian")
    save_table(pair_table, "bayesian_pairs")

    print("\nAnaliza Bayesiane e mesatareve sipas dozës")
    print(f"Priori për secilën dozë: σ² ~ Inverse-Gamma({ALPHA}, {BETA}), μ | σ² ~ Normal({MU}, σ²/{KAPPA}).")
    print(f"Pesha paraprake është {KAPPA} vëzhgime. Varianca e pritur është {BETA / (ALPHA - 1):g}.")
    print("Për secilën dozë supozojmë matje normale me mesatare dhe variancë të panjohur.")
    print("Intervali 95% dhe probabiliteti që secila dozë të ketë mesataren më të lartë")
    display = results.round(3).assign(p_best=results.p_best.map(format_probability))
    display.columns = ["Doza", "Mesatarja", "Kufiri i poshtëm", "Kufiri i sipërm", "P(maksimum)"]
    print(display.to_string(index=False))
    for b, a, p in pairs:
        print(f"P(mesatarja për {b:g} mg > mesatarja për {a:g} mg): {format_probability(p)}")

    prior = t(2 * ALPHA, loc=MU, scale=sqrt(BETA / (ALPHA * KAPPA)))
    fig, (curves, bars) = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    x = np.linspace(*prior.interval(0.95), 800)
    curves.plot(x, prior.pdf(x), "--", color="gray", label="Prior")
    for dose, model in models.items():
        curves.plot(x, model.pdf(x), label=f"Posterior, {dose:g} mg")
    curves.set(title="Priori dhe posteriorët e mesatareve",
               xlabel="Gjatësia e odontoblasteve", ylabel="Dendësia")
    curves.legend()
    bars.errorbar(results.dose.astype(str), results["mean"], yerr=results.high - results["mean"],
                  fmt="o", capsize=6)
    bars.set(title="Intervalet e kredibilitetit 95%", xlabel="Doza (mg/ditë)",
             ylabel="Gjatësia e odontoblasteve")
    bars.margins(x=0.2)
    save_figure(fig, "bayesian")


if __name__ == "__main__":
    standalone(run)
