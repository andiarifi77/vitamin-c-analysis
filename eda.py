import matplotlib.pyplot as plt

from data_utils import save_figure, save_table, standalone


def summarize(data, keys):
    return data.groupby(keys, as_index=False).agg(
        n=("len", "size"),
        mean=("len", "mean"),
        median=("len", "median"),
        std=("len", "std"),
        minimum=("len", "min"),
        maximum=("len", "max"),
        outliers=("outlier", "sum"),
    )


def run(data):
    print("\nSi ndryshon gjatësia e odontoblasteve sipas dozës së vitaminës C?")
    print("H0: Gjatësitë mesatare janë të barabarta për të tria dozat.")
    print("H1: Të paktën një mesatare ndryshon.")
    print(f"Vëzhgime: {len(data)} | Vlera që mungojnë: {data.isna().sum().sum()}")
    repeated = data.duplicated(["dose", "supp", "len"]).sum()
    print(f"Rreshta që përsërisin të njëjtat vlera: {repeated}. "
          "I ruajmë sepse kafshë të ndryshme mund të kenë matje të njëjta.")

    cells = data.groupby(["dose", "supp"])["len"]
    q1 = cells.transform("quantile", q=0.25)
    q3 = cells.transform("quantile", q=0.75)
    margin = 1.5 * (q3 - q1)
    flagged = ~data["len"].between(q1 - margin, q3 + margin)
    print(f"Vlera ekstreme sipas rregullit 1.5 × IQR brenda çdo kombinimi "
          f"dozë–suplement: {flagged.sum()}. Të gjitha matjet përfshihen në analizë.")
    for row in data[flagged].itertuples():
        print(f"Vlera skajore {row.len:g} | {row.supp}, {row.dose:g} mg/ditë")

    checked = data.assign(outlier=flagged)
    doses = summarize(checked, ["dose"])
    details = summarize(checked, ["dose", "supp"])
    names = {"dose": "Doza", "supp": "Forma", "mean": "Mesatarja", "median": "Mediana",
             "std": "Dev. std.", "minimum": "Min", "maximum": "Maks", "outliers": "Skajore"}
    print("\nSipas dozës (mg/ditë)\n", doses.rename(columns=names).round(3).to_string(index=False))
    print("\nSipas dozës dhe formës\n", details.rename(columns=names).round(3).to_string(index=False))
    save_table(doses, "eda")
    save_table(details, "eda_sipas_suplementit")

    fig, (hist, box) = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
    hist.hist(data["len"], bins=8, edgecolor="white")
    hist.set(title="Shpërndarja e matjeve", xlabel="Gjatësia e odontoblasteve",
             ylabel="Numri i vëzhgimeve")
    samples = [values for _, values in cells]
    labels = [f"{dose:g}\n{supp}" for (dose, supp), _ in cells]
    box.boxplot(samples, whis=1.5)
    box.set_xticks(range(1, len(labels) + 1), labels)
    box.set(title="Krahasimi i grupeve", xlabel="Doza (mg/ditë) dhe suplementi",
            ylabel="Gjatësia e odontoblasteve")
    save_figure(fig, "eda")


if __name__ == "__main__":
    standalone(run)
