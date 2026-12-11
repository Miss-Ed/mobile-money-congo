"""Paramètres communs du projet : chemins, pays, colonnes et codes des variables Findex.

Les codes viennent du dictionnaire de données Findex 2025, Congo (Rép.), 2024
(https://microdata.worldbank.org/catalog/7888/data-dictionary/F1).
Les codes peuvent varier d'un pays ou d'une édition à l'autre.
"""
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
DOSSIER_BRUT = RACINE / "data" / "raw"
DOSSIER_PROPRE = RACINE / "data" / "clean"
DOSSIER_TABLES = RACINE / "reports" / "tables"
DOSSIER_FIGURES = RACINE / "reports" / "figures"
JOURNAL = RACINE / "docs" / "journal_nettoyage.md"

GRAINE = 42  # graine aléatoire fixe pour des résultats reproductibles

# Pays comparés (code ISO3 utilisé dans la colonne `economycode`)
PAYS = {
    "COG": "Congo (Rép.)",
    "CMR": "Cameroun",
    "GAB": "Gabon",
    "COD": "RDC",
}

# Colonnes Findex utiles -> nom en français dans le fichier propre
COLONNES = {
    "economycode": "pays_code",
    "economy": "pays",
    "year": "annee",
    "wgt": "poids",
    "female": "femme",
    "age": "age",
    "educ": "education",
    "inc_q": "quintile_revenu",
    "emp_in": "actif",
    "urbanicity": "zone",
    "account_fin": "compte_banque",
    "account_mob": "mobile_money",
    "account": "compte_total",
    "fin2": "carte_debit",
    "fin10": "carte_credit",
    "con1": "telephone",
    "internet_use": "internet",
}

# Décodage des variables catégorielles (codes du dictionnaire Congo 2024)
CODES = {
    "femme": {1: "Femme", 2: "Homme"},
    "education": {1: "Primaire ou moins", 2: "Secondaire", 3: "Supérieur"},
    "zone": {1: "Rural", 2: "Urbain"},
    "quintile_revenu": {1: "Q1 (20 % les plus pauvres)", 2: "Q2", 3: "Q3", 4: "Q4",
                        5: "Q5 (20 % les plus riches)"},
}

# Codes « ne sait pas » / « refus », traités comme valeurs manquantes.
# Hypothèse, d'après le dictionnaire Congo 2024 : 4 = ne sait pas, 5 = refus pour educ ;
# 3 = ne sait pas, 4 = refus pour les questions oui/non (fin2, fin10, con1…).
CODES_MANQUANTS = {
    "education": [4, 5],
    "carte_debit": [3, 4],
    "carte_credit": [3, 4],
    "telephone": [3, 4],
    "internet": [3, 4],
}

# Variables oui/non codées 1 = oui, 2 = non dans les questions « fin » et « con ».
# Les indicateurs construits (account_*) sont déjà en 0/1.
OUI_NON_1_2 = ["carte_debit", "carte_credit", "telephone", "internet"]

# En dessous de cet effectif non pondéré, un pourcentage est signalé comme fragile.
EFFECTIF_MINIMUM = 50
