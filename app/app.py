"""Phase 6 : application Streamlit (première version).

Lancement : streamlit run app/app.py   (utilise les sorties de nettoyage.py, indicateurs.py et modele.py)
"""
import pickle
from pathlib import Path

import pandas as pd
import streamlit as st

RACINE = Path(__file__).resolve().parents[1]
TABLES = RACINE / "reports" / "tables"

st.set_page_config(page_title="Mobile money au Congo", layout="wide")
page = st.sidebar.radio("Page", ["Accueil", "Progression", "Revenu et banque", "Simulateur", "Méthode et limites"])

if page == "Accueil":
    st.title("Le mobile money au Congo")
    st.write("Comment le mobile money progresse-t-il au Congo par rapport au Cameroun, au Gabon "
             "et à la RDC, et qui l'utilise ? Source : Global Findex, Banque mondiale.")

elif page == "Progression":
    t = pd.read_csv(TABLES / "q1_progression.csv")
    pays = st.multiselect("Pays", sorted(t["pays"].unique()), default=sorted(t["pays"].unique()))
    t = t[t["pays"].isin(pays)]
    st.line_chart(t.pivot(index="annee", columns="pays", values="part") * 100)

elif page == "Revenu et banque":
    t = pd.read_csv(TABLES / "q2_revenu.csv")
    pays = st.selectbox("Pays", sorted(t["pays"].unique()))
    annee = st.selectbox("Année", sorted(t["annee"].unique(), reverse=True))
    g = t[(t["pays"] == pays) & (t["annee"] == annee)]
    st.line_chart(g.pivot(index="quintile_revenu_code", columns="indicateur", values="part") * 100)
    st.caption("Quintile 1 = 20 % les plus pauvres du pays, 5 = 20 % les plus riches.")

elif page == "Simulateur":
    with open(RACINE / "app" / "modele_logistique.pkl", "rb") as f:
        modele = pickle.load(f)
    c1, c2 = st.columns(2)
    profil = pd.DataFrame([{
        "pays": c1.selectbox("Pays", ["Congo (Rép.)", "Cameroun", "Gabon", "RDC"]),
        "age": c1.slider("Âge", 15, 80, 30),
        "quintile_revenu_code": str(c1.slider("Quintile de revenu", 1, 5, 3)),
        "femme": c2.selectbox("Genre", ["Femme", "Homme"]),
        "education": c2.selectbox("Éducation", ["Primaire ou moins", "Secondaire", "Supérieur"]),
        "zone": c2.selectbox("Zone", ["Urbain", "Rural"]),
        "actif": "Oui" if c2.checkbox("Actif sur le marché du travail", True) else "Non",
    }])
    p = modele.predict_proba(profil)[0, 1]
    st.metric("Probabilité d'avoir un compte mobile money", f"{p:.0%}")
    st.caption("Estimation d'un modèle simple : une association, pas une cause.")

else:
    st.markdown((RACINE / "docs" / "methode_et_limites.md").read_text(encoding="utf-8"))
