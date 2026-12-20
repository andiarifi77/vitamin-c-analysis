# Vitamina C dhe gjatësia e odontoblasteve te kaviet

**Projekti 3 · Analiza e të dhënave · Universiteti i Prishtinës**

Andi Arifi dhe Feride Uka

Si ndryshon gjatësia mesatare e odontoblasteve mes dozave 0.5, 1 dhe 2 mg/ditë? A varet dallimi mes lëngut të portokallit (OJ) dhe acidit askorbik (VC) nga doza?

[ToothGrowth](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/ToothGrowth.html) ka 60 kavie, nga 10 për secilin kombinim. Kopja lokale e [CSV-së](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/datasets/ToothGrowth.csv) ruan indeksin origjinal. Matja `len` përshkruan qelizat që formojnë dentinën, në shkallën e burimit. Faktorët janë `dose` dhe `supp`.

## Ekzekutimi

Për analizën e plotë duhen të dhjetë skedarët Python në të njëjtën dosje. Për të provuar vetëm analizën fillestare, ekzekuto `python eda.py` pas instalimit.

Me Python 3.14.3, hap këtë dosje në PyCharm, zgjidh interpretuesin e projektit dhe instalo paketat në terminalin e tij.

```sh
python -m pip install -r requirements.txt
python main.py
```

Në PyCharm përdor **Run** mbi `main.py` ose mbi cilindo skript të analizës më poshtë. Për ruajtje pa dritare përdor `python main.py --no-show` ose, për shembull, `python spearman.py --no-show`. Pas instalimit, analiza punon pa internet. `data_utils.py` lexon të dhënat dhe ruan daljet sipas vendndodhjes së skriptit.

## Analizat dhe rezultatet

| Skripti | Metoda dhe rezultati kryesor | Grafiku |
|---|---|---|
| [eda.py](eda.py) | 20 matje për dozë, mesataret 10.605, 19.735 dhe 26.100 | [Histogrami dhe kutitë](rezultate/figura/eda.png) |
| [assumption_tests.py](assumption_tests.py) | Shapiro–Wilk dhe Levene, të katër vlerat p mbi 0.05 | [Mbetjet Q-Q](rezultate/figura/assumption_tests.png) |
| [one_way_anova.py](one_way_anova.py) | F(2, 57) = 67.416, η² = 0.703. Tukey dallon të tria çiftet | [Mesataret dhe CI](rezultate/figura/one_way_anova.png) |
| `two_way_anova.py` | Ndërveprimi dozë × formë ka p = 0.02186 | Ndërveprimi |
| `non_parametric.py` | Kruskal–Wallis H = 40.669 dhe Mann–Whitney me Holm | Shpërndarjet |
| `spearman.py` | ρ = 0.828, p = 0.0004 me 4 999 permutime | Matjet individuale |
| [bayesian.py](bayesian.py) | Normal–Inverse-Gamma. Probabiliteti që 2 mg/ditë të ketë mesataren më të lartë kalon 99.99% | [Priori dhe posteriorët](rezultate/figura/bayesian.png) |
| `comparison.py` | Të dyja qasjet japin të njëjtën renditje të mesatareve | CI dhe CrI 95% |

Në 0.5 dhe 1 mg/ditë, OJ ka mesatare më të lartë se VC. Në 2 mg/ditë diferenca është −0.08 dhe testi i Welch me korrigjim Holm jep p = 0.9639. Analiza Bayesiane krahason dozat me të dyja format të përfaqësuara njësoj.

[Tabelat CSV](rezultate/tabela/) · [Studimi i Crampton, 1947](https://doi.org/10.1093/jn/33.5.491) · [ANOVA në statsmodels](https://www.statsmodels.org/stable/generated/statsmodels.stats.anova.anova_lm.html) · [Testet në SciPy](https://docs.scipy.org/doc/scipy/reference/stats.html)
