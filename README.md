# Analiza statistikore e të dhënave eksperimentale ToothGrowth

Si ndryshon gjatësia mesatare e odontoblasteve te kaviet sipas dozës së vitaminës C dhe formës së dhënies?

[ToothGrowth](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/ToothGrowth.html) përmban 60 matje për tri doza ditore (0.5, 1 dhe 2 mg) dhe dy forma të dhënies së vitaminës C, lëng portokalli dhe acid askorbik. [Të dhënat](data/dataset.csv) përfshihen në projekt.

## Ekzekutimi

Me Python 3.14, ekzekuto këto komanda në dosjen e projektit.

```bash
python -m pip install -r requirements.txt
python main.py
```

Në PyCharm zgjidh **Run** te `main.py`. Për t’i ruajtur figurat pa hapur dritare, përdor `python main.py --no-show`.

## Analiza dhe rezultatet

Projekti përfshin analizën përshkruese, kontrollin e supozimeve, ANOVA-n me një dhe dy faktorë, testet joparametrike, korrelacionin e Spearman-it dhe krahasimin e qasjes klasike me atë Bayesiane.

Të dyja qasjet tregojnë se doza 2 mg/ditë ka mesataren më të lartë. Lëngu i portokallit dha mesatare më të lartë në dy dozat e para. Në 2 mg/ditë, dallimi mes formave nuk ishte statistikisht domethënës.

[8 figurat](rezultate/figura/) · [14 tabelat](rezultate/tabela/)
