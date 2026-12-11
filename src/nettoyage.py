"""Nettoyage des microdonnées Global Findex 2025 (Congo, Cameroun, Gabon, RDC).

Reprise des décisions prises et justifiées dans notebooks/01_nettoyage.ipynb,
pour refaire tout le nettoyage d'un seul coup à partir des fichiers bruts.

Lancement, depuis le dossier du projet : python src/nettoyage.py
Entrée : les fichiers CSV des dossiers data/raw/<PAYS>_2024_FINDEX_v02_M_CSV, jamais modifiés.
La base agrégée GlobalFindexDatabase2025.csv, rangée elle aussi dans data/raw, n'est pas lue ici.
Sortie : data/clean/findex_propre.csv, 17 colonnes, une ligne par répondant.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
DOSSIER_BRUT = RACINE / "data" / "raw"
DOSSIER_PROPRE = RACINE / "data" / "clean"

COLONNES_BRUTES = [
    "economy", "economycode", "year", "wgt",
    "female", "age", "educ", "inc_q", "urbanicity",
    "account_mob", "account_fin", "fin2",
    "fin13_1", "fin17a", "fin17b",
]

COLONNES_FINALES = [
    "economy", "economycode", "year", "wgt",
    "sexe", "age", "tranche_age",
    "educ", "educ_groupe", "inc_q", "urbanicity",
    "account_mob", "account_fin", "carte_debit",
    "souhaite_banque", "epargne_banque", "epargne_mm",
]


def charger_bruts():
    """Lecture et assemblage des microdonnées des quatre pays, limitées aux 15 colonnes utiles."""
    fichiers = sorted(DOSSIER_BRUT.glob("*_FINDEX_*_CSV/*.csv"))
    if not fichiers:
        raise SystemExit("Aucun fichier CSV dans data/raw (sources listées dans data/raw/README.md).")
    for f in fichiers:
        print(f"Lecture : {f.name}")
    brut = pd.concat(
        [pd.read_csv(f, encoding="utf-8-sig", low_memory=False) for f in fichiers],
        ignore_index=True,
    )
    return brut[COLONNES_BRUTES].copy()


def nettoyer_age(df):
    """Âges conservés tels quels, dont 8 à 99-100 ans (âges probablement inconnus) ; analyse par tranches."""
    df["tranche_age"] = pd.cut(
        df["age"],
        bins=[14, 24, 34, 44, 54, 64, 120],
        labels=["15-24", "25-34", "35-44", "45-54", "55-64", "65+"],
    )
    return df


def nettoyer_education(df):
    """Libellés du niveau d'études, puis regroupement « Secondaire et plus » (12 diplômés du supérieur au Congo)."""
    df["educ"] = df["educ"].map(
        {1: "Primaire ou moins", 2: "Secondaire", 3: "Supérieur"}
    ).fillna("Non renseigné")
    df["educ_groupe"] = df["educ"].replace({
        "Secondaire": "Secondaire et plus",
        "Supérieur": "Secondaire et plus",
        "Non renseigné": np.nan,
    })
    return df


def nettoyer_sexe(df):
    """Codes 1 = femme et 2 = homme remplacés par des libellés ; colonne renommée en sexe."""
    df["female"] = df["female"].map({1: "Femme", 2: "Homme"})
    return df.rename(columns={"female": "sexe"})


def nettoyer_milieu(df):
    """Milieu de vie selon la grille de densité OCDE-UE : 1 = rural, 2 = urbain."""
    df["urbanicity"] = df["urbanicity"].map({1: "Rural", 2: "Urbain"})
    return df


def nettoyer_carte(df):
    """Carte de débit en 0/1. « Ne sait pas » et refus en valeur manquante,
    sauf pour les personnes sans compte en banque, qui ne peuvent pas avoir de carte de débit."""
    df["carte_debit"] = df["fin2"].map({1: 1, 2: 0})
    sans_compte = (df["account_fin"] == 0) & (df["carte_debit"].isna())
    df.loc[sans_compte, "carte_debit"] = 0
    return df


def afficher_codes_bruts(brut):
    """Codes réellement présents dans les fichiers pour les trois questions ajoutées, avant tout recodage,
    puis qui a répondu à fin13_1 et fin17b selon les comptes détenus."""
    for variable in ["fin13_1", "fin17a", "fin17b"]:
        print(f"\n{variable}, codes bruts :\n{brut[variable].value_counts(dropna=False).sort_index().to_string()}")
    for variable in ["fin13_1", "fin17b"]:
        repondu = brut[variable].notna().map({True: "répondu", False: "vide"})
        print(f"\n{variable} selon account_mob et account_fin (effectifs) :")
        print(pd.crosstab([brut["account_mob"], brut["account_fin"]], repondu).to_string())


def nettoyer_banque_epargne(df):
    """Souhait d'ouvrir un compte en banque (fin13_1, posée aux détenteurs de mobile money sans compte en banque)
    et épargne à la banque ou sur mobile money (fin17a, fin17b). Oui = 1, non = 0 ;
    « ne sait pas » et refus en valeur manquante."""
    df["souhaite_banque"] = df["fin13_1"].map({2: 1, 1: 0})
    df["epargne_banque"] = df["fin17a"].map({1: 1, 2: 0})
    df["epargne_mm"] = df["fin17b"].map({1: 1, 2: 0})
    return df


def controler(propre):
    """Contrôles de fin : taille, valeurs manquantes, taux pondérés à comparer aux chiffres publiés."""
    print(f"\nFichier propre : {propre.shape[0]} lignes, {propre.shape[1]} colonnes")
    vides = propre.isna().sum()
    print("Valeurs manquantes :", vides[vides > 0].to_dict())
    for variable in ["account_mob", "account_fin"]:
        taux = propre.groupby("economy").apply(
            lambda g: np.average(g[variable], weights=g["wgt"]) * 100
        ).round(1)
        print(f"\n{variable}, % pondéré :\n{taux.to_string()}")


def main():
    df = charger_bruts()
    afficher_codes_bruts(df)
    df = nettoyer_age(df)
    df = nettoyer_education(df)
    df = nettoyer_sexe(df)
    df = nettoyer_milieu(df)
    df = nettoyer_carte(df)
    df = nettoyer_banque_epargne(df)
    propre = df[COLONNES_FINALES].copy()

    DOSSIER_PROPRE.mkdir(parents=True, exist_ok=True)
    propre.to_csv(DOSSIER_PROPRE / "findex_propre.csv", index=False)
    controler(propre)


if __name__ == "__main__":
    main()
