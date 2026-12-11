"""Phase 3 : nettoyage des microdonnées Findex, reproductible d'un seul coup depuis les fichiers bruts.

Usage :
    python src/nettoyage.py                    # tous les fichiers Findex de data/raw
    python src/nettoyage.py data/raw/a.csv ... # fichiers choisis

Sortie : data/clean/findex_micro.csv (une ligne par répondant, colonnes en français, codes décodés).
Chaque décision est notée dans DECISIONS ci-dessous et recopiée dans docs/journal_nettoyage.md.
Le fichier brut n'est jamais modifié.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (CODES, CODES_MANQUANTS, COLONNES,  # noqa: E402
                    DOSSIER_PROPRE, JOURNAL, OUI_NON_1_2, PAYS)
from inventaire import fichiers_bruts, lire_brut  # noqa: E402

# Journal : (problème repéré, décision prise, raison). Complété au fil des étapes.
DECISIONS: list[tuple[str, str, str]] = []


def noter(probleme: str, decision: str, raison: str) -> None:
    DECISIONS.append((probleme, decision, raison))
    print(f"- {probleme} -> {decision}")


def nettoyer(df: pd.DataFrame, source: str) -> pd.DataFrame:
    # 1. Sélection et renommage des colonnes utiles
    presentes = [c for c in COLONNES if c in df.columns]
    absentes = [c for c in COLONNES if c not in df.columns]
    if absentes:
        noter(f"{source} : colonnes absentes {absentes}",
              "créées vides", "garder la même structure pour toutes les éditions")
    df = df[presentes].rename(columns=COLONNES).copy()
    for c in absentes:
        df[COLONNES[c]] = np.nan
    df["source"] = source

    # 2. Pays étudiés
    avant = len(df)
    df = df[df["pays_code"].isin(PAYS)]
    if len(df) < avant:
        noter(f"{source} : {avant - len(df)} lignes hors des pays étudiés",
              "retirées", "le projet compare Congo, Cameroun, Gabon et RDC")
    df["pays"] = df["pays_code"].map(PAYS)

    # 3. « Ne sait pas » et « refus » traités comme valeurs manquantes
    for col, codes in CODES_MANQUANTS.items():
        n = df[col].isin(codes).sum()
        if n:
            df.loc[df[col].isin(codes), col] = np.nan
            noter(f"{source} : {n} réponses « ne sait pas / refus » dans {col}",
                  "mises en valeur manquante", "ce ne sont ni des oui ni des non")

    # 4. Questions oui/non : passage du codage 1/2 au codage 1/0
    for col in OUI_NON_1_2:
        df[col] = df[col].map({1: 1, 2: 0})

    # 5. Cartes : la question n'est posée qu'aux détenteurs d'un compte (filtre du questionnaire).
    #    Sans compte en banque, on ne peut pas avoir de carte de ce compte -> 0 et non manquant.
    for col in ["carte_debit", "carte_credit"]:
        masque = df[col].isna() & (df["compte_banque"] == 0)
        if masque.any():
            df.loc[masque, col] = 0
            noter(f"{source} : {masque.sum()} valeurs vides dans {col} chez des personnes sans compte",
                  "remplacées par 0", "question filtrée : pas de compte, donc pas de carte")
    df["carte"] = df[["carte_debit", "carte_credit"]].max(axis=1, skipna=True)

    # 6. Âge limité à 15-99 ans
    hors = ~df["age"].between(15, 99) & df["age"].notna()
    if hors.any():
        df.loc[hors, "age"] = np.nan
        noter(f"{source} : {hors.sum()} âges hors de 15-99 ans",
              "mis en valeur manquante", "codes spéciaux probables (refus, ne sait pas)")
    df["tranche_age"] = pd.cut(df["age"], [14, 24, 34, 44, 54, 64, 120],
                               labels=["15-24", "25-34", "35-44", "45-54", "55-64", "65+"])

    # 7. Décodage des catégories en libellés lisibles (codes conservés dans *_code)
    for col, table in CODES.items():
        df[f"{col}_code"] = df[col]
        df[col] = df[col].map(table)

    # 8. Doublons
    n = df.duplicated().sum()
    if n:
        df = df.drop_duplicates()
        noter(f"{source} : {n} lignes en double", "supprimées", "un répondant compté deux fois")

    return df


def ecrire_journal() -> None:
    entete = ("# Journal de nettoyage\n\nGénéré par `src/nettoyage.py`. "
              "Problème repéré, décision prise, raison.\n\n"
              "| Problème | Décision | Raison |\n|---|---|---|\n")
    lignes = "".join(f"| {p} | {d} | {r} |\n" for p, d, r in DECISIONS)
    JOURNAL.write_text(entete + lignes, encoding="utf-8")


def main(arguments: list[str]) -> pd.DataFrame:
    fichiers = [Path(a) for a in arguments] or [
        p for p in fichiers_bruts() if "findex" in p.name.lower()]
    if not fichiers:
        sys.exit("Aucun fichier Findex dans data/raw (sources listées dans data/raw/README.md).")
    morceaux = [nettoyer(lire_brut(f), f.name) for f in fichiers]
    propre = pd.concat(morceaux, ignore_index=True)
    DOSSIER_PROPRE.mkdir(parents=True, exist_ok=True)
    sortie = DOSSIER_PROPRE / "findex_micro.csv"
    propre.to_csv(sortie, index=False)
    ecrire_journal()
    print(f"\n{len(propre)} répondants -> {sortie}")
    print(propre.groupby(["pays", "annee"]).size().to_string())
    return propre


if __name__ == "__main__":
    main(sys.argv[1:])
