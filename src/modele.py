"""Phase 5 : prédiction de la détention d'un compte mobile money.

Usage : python src/modele.py   (à partir du fichier produit par src/nettoyage.py)

Régression logistique (lisible) comparée à une forêt aléatoire. Séparation entraînement/test
AVANT tout calcul, graine fixe, poids d'enquête utilisés à l'entraînement et à l'évaluation.
Variables explicatives : uniquement des caractéristiques de la personne, pas d'autres produits
financiers (sinon le modèle « triche » : avoir une banque et avoir du mobile money se décident ensemble).
"""
import json
import pickle
import sys
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import DOSSIER_PROPRE, DOSSIER_TABLES, GRAINE, RACINE  # noqa: E402

CIBLE = "mobile_money"
# Le quintile est traité comme une catégorie : une forme en cloche reste possible,
# ce qu'une seule pente (variable numérique) interdirait.
NUMERIQUES = ["age"]
CATEGORIELLES = ["pays", "femme", "education", "zone", "actif", "quintile_revenu_code"]


def preparer(df: pd.DataFrame):
    df = df.dropna(subset=[CIBLE, "poids"])
    df = df[df["annee"] == df["annee"].max()]  # dernière enquête : mêmes questions pour tous
    X = df[NUMERIQUES + CATEGORIELLES].copy()
    X["actif"] = X["actif"].map({1: "Oui", 0: "Non"})
    X["quintile_revenu_code"] = X["quintile_revenu_code"].astype("Int64")
    X[CATEGORIELLES] = X[CATEGORIELLES].astype(str)
    return X, df[CIBLE].astype(int), df["poids"]


def pretraitement() -> ColumnTransformer:
    return ColumnTransformer([
        ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUMERIQUES),
        ("cat", OneHotEncoder(handle_unknown="ignore", drop="if_binary"), CATEGORIELLES),
    ])


def evaluer(modele, X, y, w) -> dict:
    proba = modele.predict_proba(X)[:, 1]
    pred = (proba >= 0.5).astype(int)
    return {"precision": precision_score(y, pred, sample_weight=w, zero_division=0),
            "rappel": recall_score(y, pred, sample_weight=w),
            "auc": roc_auc_score(y, proba, sample_weight=w),
            "base_hasard_auc": 0.5}


def main() -> None:
    X, y, w = preparer(pd.read_csv(DOSSIER_PROPRE / "findex_micro.csv"))
    X_tr, X_te, y_tr, y_te, w_tr, w_te = train_test_split(
        X, y, w, test_size=0.25, stratify=y, random_state=GRAINE)

    modeles = {
        "logistique": make_pipeline(pretraitement(), LogisticRegression(max_iter=1000)),
        "foret": make_pipeline(pretraitement(), RandomForestClassifier(
            n_estimators=300, min_samples_leaf=20, random_state=GRAINE)),
    }
    resultats = {}
    for nom, m in modeles.items():
        m.fit(X_tr, y_tr, **{f"{m.steps[-1][0]}__sample_weight": w_tr})
        resultats[nom] = evaluer(m, X_te, y_te, w_te)
        imp = permutation_importance(m, X_te, y_te, sample_weight=w_te, scoring="roc_auc",
                                     n_repeats=20, random_state=GRAINE)
        (pd.DataFrame({"variable": X.columns, "importance": imp.importances_mean,
                       "ecart_type": imp.importances_std})
         .sort_values("importance", ascending=False)
         .to_csv(DOSSIER_TABLES / f"importance_{nom}.csv", index=False))

    DOSSIER_TABLES.mkdir(parents=True, exist_ok=True)
    (DOSSIER_TABLES / "metriques_modeles.json").write_text(json.dumps(resultats, indent=2))
    (RACINE / "app").mkdir(exist_ok=True)
    with open(RACINE / "app" / "modele_logistique.pkl", "wb") as f:
        pickle.dump(modeles["logistique"], f)  # utilisé par le simulateur Streamlit
    print(pd.DataFrame(resultats).round(3))


if __name__ == "__main__":
    main()
