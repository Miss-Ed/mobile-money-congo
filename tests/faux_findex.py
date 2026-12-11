"""Génération d'un FAUX fichier au format Findex, pour tester la chaîne sans les vraies données.

Chiffres inventés, sans aucune valeur d'analyse.
Usage : python tests/faux_findex.py <dossier_sortie>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
lignes = []
for code, nom in [("COG", "Congo, Rep."), ("CMR", "Cameroon"), ("GAB", "Gabon"),
                  ("COD", "Congo, Dem. Rep."), ("KEN", "Kenya")]:
    for annee in [2017, 2021, 2024]:
        n = 1000
        inc = rng.integers(1, 6, n)
        educ = rng.choice([1, 2, 3, 4], n, p=[0.3, 0.6, 0.08, 0.02])
        urb = rng.choice([1, 2], n)
        # forme en cloche inventée pour vérifier que le test la détecte
        logit = -1 + 0.08 * (annee - 2017) + 0.9 * inc - 0.15 * inc ** 2 + 0.3 * (urb == 2)
        mm = rng.random(n) < 1 / (1 + np.exp(-(logit + 1.5)))
        banque = rng.random(n) < (0.05 + 0.08 * inc)
        lignes.append(pd.DataFrame({
            "year": annee, "economy": nom, "economycode": code, "wgt": rng.uniform(0.3, 2.5, n),
            "female": rng.choice([1, 2], n), "age": rng.choice(list(range(15, 80)) + [100], n),
            "educ": educ, "inc_q": inc, "emp_in": rng.choice([0, 1], n), "urbanicity": urb,
            "account_fin": banque.astype(int), "account_mob": mm.astype(int),
            "account": (banque | mm).astype(int),
            "fin2": np.where(banque, rng.choice([1, 2, 3], n), np.nan),
            "fin10": np.where(banque, rng.choice([1, 2], n), np.nan),
            "con1": rng.choice([1, 2], n, p=[0.85, 0.15]), "internet_use": rng.choice([1, 2], n),
        }))
df = pd.concat(lignes)
df = pd.concat([df, df.head(3)])  # quelques doublons volontaires
sortie = Path(sys.argv[1]) / "faux_findex.csv"
df.to_csv(sortie, index=False)
print(f"Faux fichier écrit : {sortie} ({len(df)} lignes)")
